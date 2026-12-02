"""Snapshots: three hashes that let history tell who changed a page (DESIGN.md sections 3, 5).

A snapshot splits a page into three parts and hashes each after
normalization, so that a change in one part is not mistaken for a change in
another, and a change in nothing is not mistaken for a change at all.

**content_sha256**: the article body's visible text (:func:`visible_text`):
script, style, noscript, and template contents left out, every run of
whitespace collapsed to one space, Unicode NFC. ``None`` if the extractor
found no body. Text only: markup, attributes, and link targets inside the
body are not part of it.

**head_fields** and **head_sha256**: the page's metadata, as sorted
``(name, value)`` pairs, so element order and attribute order do not matter,
and ``head_sha256`` is :func:`~cernis.model.head_hash` of exactly those
pairs (Session 6c, normalization version 2):

- ``lang``: ``<html lang>``, normalized; no pair when the attribute is absent,
  so an absent ``lang`` and an empty one differ;
- ``title``: each ``<title>`` in ``<head>`` (normalized text);
- ``canonical``: each ``rel="canonical"`` link's ``href``;
- ``meta:<attribute>:<key>``: each ``meta`` with ``name``, ``property``, or
  ``http-equiv``, the key lowercased (``meta:property:og:title``), and its
  content normalized; ``meta:charset`` for a ``charset`` meta;
- ``json-ld``: each JSON-LD block's SHA-256, of its serialization with sorted
  keys if it parses (prefixed ``parsed:``), or of its normalized raw text if it
  does not (prefixed ``unparsed:``).

Canonical, ``meta``, and JSON-LD elements count wherever they are in the
document, ``<body>`` included, so a metadata change is never lost to the
frame, whose scripts are not hashed.

**frame_sha256**: the rest of the document, ``<head>`` included, minus the
metadata above, with the article body replaced by a placeholder (so moving
it is a frame change, editing it is not). It is a list of open tags (name
and sorted attributes), close tags, and text, after these steps:

- ``<html lang>`` left out (it is metadata);
- comments dropped, conditional comments included, wherever they are (they
  are never rendered); the contents of ``script``, ``style``, ``noscript``,
  and ``template`` dropped (the elements and their attributes kept);
- every hidden ``input`` (``type`` ``hidden``, in any case) kept with its
  ``name`` and other attributes but without its ``value``: hidden values are
  per-request tokens on most sites (nonces, CSRF tokens, anti-spam fields),
  and they are not part of the page's design (normalization version 3). The
  trade-off is deliberate: a hidden value that is not a token, such as a
  comment form's post id or a redirect target, can change without moving the
  frame. Adding, removing, or renaming a hidden input still moves it;
- text and attribute values normalized like text;
- **volatile tokens** replaced, because they change on every request:

  - ``nonce`` and ``integrity`` attributes, and any attribute whose name
    contains ``csrf``, are dropped;
  - the ``content`` of a ``meta`` whose name contains ``csrf`` becomes
    ``~``;
  - in URL attributes (``href``, ``src``, ``srcset``, ``action``,
    ``poster``, ``data-src``, ``data-srcset``), a run of 8 or more hex
    digits between ``-``, ``.``, or ``_`` and a delimiter (an asset
    fingerprint, as in ``base-4f2a...e1.js``) becomes ``~``, and so does
    the value of a cache-busting query parameter (``v``, ``ver``,
    ``version``, ``hash``, ``h``, ``cb``, ``t``, ``ts``, ``_``, ``rev``,
    ``build``).

The CSRF ``meta`` is metadata, so in ``head_sha256`` its content is ``~``
too.

**Render timestamps** (normalization version 4, Session 8): an extractor may
name head fields that say when the platform rendered the page, not what it
says (``dev.article``: ``head-cached-at`` and ``last-updated``). They are
kept on the snapshot as ``unhashed_head_fields`` and left out of
``head_fields`` and ``head_sha256``; and an attribute value in the frame that
is exactly one of their values (DEV repeats ``last-updated`` as the comments
section's ``data-updated-at``) becomes ``~``. No other extractor names any.

These rules are part of every extractor's recorded version: a snapshot's
``extractor_version`` is ``<extractor version>+n<NORMALIZATION_VERSION>``,
so changing a rule here shows in history as a ``CHECKER`` change.
"""

import hashlib
import json
import re
from collections.abc import Sequence
from typing import TYPE_CHECKING

from selectolax.lexbor import LexborHTMLParser, LexborNode

from cernis.model import ErrorKind, HeadFields, Receipt, Snapshot, head_hash
from cernis.parse.extractors import (
    SitePrefix,
    SiteType,
    excluded,
    find_body,
)
from cernis.parse.html import (
    NON_TEXT_ELEMENTS,
    is_json_ld,
    normalize_text,
    parse_tree,
    rel_tokens,
    visible_text,
)

if TYPE_CHECKING:
    from cernis.platforms import Resolution

NORMALIZATION_VERSION = "5"
"""The version of the normalization rules in this module, and of how a page is read.

Version 2 (Session 6c): ``head_sha256`` is the hash of the per-field head
values, which snapshots now keep; the values compared are the same.

Version 3 (Session 6e): the frame keeps no hidden input's ``value``, whatever
its name (version 2 replaced it only for names containing ``csrf``,
``token``, or ``nonce``).

Version 4 (Session 8): an extractor's render timestamps
(:attr:`~cernis.parse.extractors.Extractor.unhashed_head_fields`) are
recorded but not hashed, in the head or, by value, in the frame.

Version 5 (Session 14b): a page that answered ``304`` is read with the cached
response's headers, so it is decoded with the cached ``Content-Type``'s
charset, not the ``304``'s (which has none). The rules here are unchanged,
but what every page check and every snapshot reads from a cached page
changed, and this version is the one every extractor's recorded version
carries, so history calls that change ``CHECKER``, not a change in the page."""

_URL_ATTRIBUTES = frozenset(
    {"href", "src", "srcset", "action", "poster", "data-src", "data-srcset"}
)
_DROPPED_ATTRIBUTES = frozenset({"nonce", "integrity"})
_FINGERPRINT = re.compile(r"(?<=[-._])[0-9A-Fa-f]{8,}(?=[-._/?#,\s]|$)")
_CACHE_BUSTER = re.compile(
    r"([?&](?:v|ver|version|hash|h|cb|t|ts|_|rev|build)=)[^&#,\s]*", re.IGNORECASE
)
_TOKEN = "~"


class SnapshotError(ValueError):
    """Raised when a snapshot is asked for a receipt that has no whole body."""


def _sha256(value: object) -> str:
    """Hash a JSON-serializable value deterministically.

    :param value: The value.
    :return: The SHA-256 of its compact JSON (UTF-8, no ASCII escaping), hex.
    """
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def defingerprint(url: str) -> str:
    """Replace asset fingerprints and cache-busting values in a URL attribute.

    :param url: The attribute value (a URL, or a ``srcset`` list).
    :return: The value with each volatile part replaced by ``~``.
    """
    return _CACHE_BUSTER.sub(rf"\1{_TOKEN}", _FINGERPRINT.sub(_TOKEN, url))


def _is_metadata(node: LexborNode) -> bool:
    """Tell whether an element belongs to the head hash rather than the frame.

    :param node: An element.
    :return: Whether it is a canonical link, a ``meta``, a JSON-LD script, or
        a ``title`` in ``<head>``.
    """
    tag = node.tag
    if tag == "link":
        return "canonical" in rel_tokens(node)
    if tag == "meta":
        return True
    if tag == "script":
        return is_json_ld(node)
    if tag == "title":
        parent = node.parent
        return parent is not None and parent.tag == "head"
    return False


def _head_fields(tree: LexborHTMLParser) -> HeadFields:
    """List the page's metadata, by name, for ``head_fields`` and ``head_sha256``.

    :param tree: The parsed document.
    :return: The ``(name, value)`` pairs, sorted.
    """
    fields: list[tuple[str, str]] = []
    root = tree.css_first("html")
    lang = root.attributes.get("lang") if root is not None else None
    if root is not None and "lang" in root.attributes:
        fields.append(("lang", normalize_text(lang or "")))
    for node in tree.css("title, link, meta, script"):
        if not _is_metadata(node):
            continue
        attributes = node.attributes
        if node.tag == "title":
            fields.append(("title", normalize_text(node.text(deep=True))))
        elif node.tag == "link":
            fields.append(("canonical", normalize_text(attributes.get("href") or "")))
        elif node.tag == "script":
            raw = node.text(deep=True)
            try:
                value = json.loads(raw)
            except (ValueError, RecursionError):
                block = "unparsed:" + normalize_text(raw)
            else:
                block = "parsed:" + json.dumps(
                    value, ensure_ascii=False, separators=(",", ":"), sort_keys=True
                )
            fields.append(("json-ld", hashlib.sha256(block.encode("utf-8")).hexdigest()))
        else:
            for attribute in ("name", "property", "http-equiv", "charset"):
                if attribute in attributes:
                    key = normalize_text(attributes.get(attribute) or "").lower()
                    content = normalize_text(attributes.get("content") or "")
                    if attribute == "charset":
                        fields.append(("meta:charset", key))
                    else:
                        if "csrf" in key:
                            content = _TOKEN
                        fields.append((f"meta:{attribute}:{key}", content))
                    break
    return tuple(sorted(fields))


def _attributes(node: LexborNode, rendered: frozenset[str]) -> list[list[str]]:
    """Normalize an element's attributes for ``frame_sha256``.

    :param node: An element.
    :param rendered: Render timestamp values (normalization version 4); an
        attribute value equal to one of them becomes ``~``.
    :return: ``[name, value]`` pairs, sorted, with volatile tokens replaced.
    """
    attributes = node.attributes
    hidden = node.tag == "input" and (attributes.get("type") or "").strip().lower() == "hidden"
    pairs: list[list[str]] = []
    for name, value in attributes.items():
        name = name.lower()
        if name in _DROPPED_ATTRIBUTES or "csrf" in name:
            continue
        if node.tag == "html" and name == "lang":
            continue  # metadata: counted in head_sha256
        if hidden and name == "value":
            continue  # a per-request token on most sites (normalization version 3)
        text = value or ""
        if name in _URL_ATTRIBUTES:
            text = defingerprint(text)
        text = normalize_text(text)
        pairs.append([name, _TOKEN if text in rendered else text])
    return sorted(pairs)


def _frame_tokens(
    tree: LexborHTMLParser, body: LexborNode | None, rendered: frozenset[str] = frozenset()
) -> list[list[object]]:
    """Serialize the frame: the document minus metadata, with the body as a placeholder.

    :param tree: The parsed document.
    :param body: The article body element, or ``None``.
    :param rendered: Render timestamp values to replace in attributes.
    :return: The tokens, in document order.
    """
    tokens: list[list[object]] = []
    root = tree.root
    if root is None:
        return tokens
    skip_body = body.mem_id if body is not None else None
    stack: list[tuple[LexborNode, bool]] = [(root, False)]
    while stack:
        node, closing = stack.pop()
        tag = node.tag
        if closing:
            tokens.append(["close", tag])
            continue
        if tag == "-text":
            text = normalize_text(node.text_content or "")
            if text:
                tokens.append(["text", text])
            continue
        if tag is None or tag.startswith("-") or _is_metadata(node):
            continue
        if node.mem_id == skip_body:
            tokens.append(["article-body"])
            continue
        tokens.append(["open", tag, _attributes(node, rendered)])
        stack.append((node, True))
        if tag not in NON_TEXT_ELEMENTS:
            children = list(node.iter(include_text=True))
            stack.extend((child, False) for child in reversed(children))
    return tokens


def build_snapshot(
    receipt: Receipt,
    body: bytes,
    *,
    site: SiteType | None = None,
    prefixes: Sequence[SitePrefix] = (),
    resolution: "Resolution | None" = None,
) -> Snapshot:
    """Build the snapshot of a receipt's whole body.

    :param receipt: A receipt with a whole body: ``error_kind`` ``NONE`` and a
        ``body_sha256`` (a ``200``, or a ``304`` with its cached body).
    :param body: The body, which must hash to ``receipt.body_sha256``.
    :param site: The site type the author declared, if any.
    :param prefixes: Prefix rules from the pair map.
    :param resolution: How the run resolved the page's site type and
        extractor; if ``None``, it is resolved here from ``site``,
        ``prefixes``, and the built-in platforms (no plugins).
    :return: The snapshot.
    :raises SnapshotError: If the receipt has no whole body (it failed, was
        cut off at the size limit, or had no body) or ``body`` is not that
        body. ADR-003: a snapshot is never made from part of a page.
    """
    if receipt.error_kind is not ErrorKind.NONE or receipt.body_sha256 is None:
        raise SnapshotError(f"receipt {receipt.id} has no whole body to snapshot")
    if hashlib.sha256(body).hexdigest() != receipt.body_sha256:
        raise SnapshotError(f"the body given is not the body of receipt {receipt.id}")
    tree, _ = parse_tree(body, receipt.header("content-type"))
    if resolution is None:
        from cernis.platforms import load_platforms, page_signals

        url = receipt.final_url or receipt.requested_url
        resolution = load_platforms(entry_points=()).resolve(
            url, declared=site, prefixes=prefixes, page=page_signals(url, tree)
        )
    extractor = resolution.extractor
    every_field = _head_fields(tree)
    fields = tuple(p for p in every_field if p[0] not in extractor.unhashed_head_fields)
    unhashed = tuple(p for p in every_field if p[0] in extractor.unhashed_head_fields)
    rendered = frozenset(value for _, value in unhashed if value)
    match = find_body(tree, extractor)
    content = (
        None
        if match.node is None
        else _sha256(visible_text(match.node, excluded(match.node, extractor)))
    )
    return Snapshot(
        receipt_id=receipt.id,
        extractor_id=extractor.id,
        extractor_version=f"{extractor.version}+n{NORMALIZATION_VERSION}",
        extractor_selection=resolution.selection,
        content_sha256=content,
        head_sha256=head_hash(fields),
        frame_sha256=_sha256(_frame_tokens(tree, match.node, rendered)),
        head_fields=fields,
        unhashed_head_fields=unhashed,
        site_type=resolution.site.value,
        platform=resolution.platform,
    )
