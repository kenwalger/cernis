"""How the people-facing reports arrange a run (Session 13): shared by Markdown and HTML.

Both reports show each pair as one subject (the original, the copy, and the
pair check together), then every other page; a page in several pairs is
shown with the first. They take the report's title from the audited page.
Nothing here escapes text: each renderer escapes for its own format.
"""

from dataclasses import dataclass

from cernis.model import Finding, Run, RunPair, Status

PAIR_CHECK = "epi.pair.canonical"
"""The pair check, whose findings are shown with their pair, not their page."""


@dataclass(frozen=True, kw_only=True)
class Part:
    """One part of a group: a page's findings, or a pair's pair-check findings.

    :param role: ``Original``, ``Copy``, or ``The pair`` in a pair; ``None``
        for a page on its own.
    :param subject: The subject whose findings the part shows.
    :param pair_check: Whether it shows that subject's pair-check findings
        rather than its page findings.
    """

    role: str | None
    subject: str
    pair_check: bool

    def holds(self, finding: Finding) -> bool:
        """Tell whether a finding belongs to this part.

        :param finding: The finding.
        :return: Whether it is about this part's subject and of its kind.
        """
        return (
            finding.subject_url == self.subject
            and (finding.check_id == PAIR_CHECK) is self.pair_check
        )


@dataclass(frozen=True, kw_only=True)
class Group:
    """A pair, or a page on its own.

    :param pair: The pair, or ``None`` for a page on its own.
    :param subject: The page, for a page on its own.
    :param parts: Its parts, in order.
    """

    pair: RunPair | None
    subject: str | None
    parts: tuple[Part, ...]


def page_groups(run: Run) -> list[Group]:
    """Arrange the subjects: each pair as one group, then the rest, one group each.

    :param run: The run.
    :return: The groups, in report order.
    """
    groups: list[Group] = []
    shown: set[str] = set()
    for pair in run.pairs:
        parts: list[Part] = []
        for role, url in (("Original", pair.original), ("Copy", pair.copy)):
            if url not in shown:
                parts.append(Part(role=role, subject=url, pair_check=False))
                shown.add(url)
        parts.append(Part(role="The pair", subject=pair.copy, pair_check=True))
        groups.append(Group(pair=pair, subject=None, parts=tuple(parts)))
    for subject in run.subjects:
        if subject not in shown:
            groups.append(
                Group(
                    pair=None,
                    subject=subject,
                    parts=(Part(role=None, subject=subject, pair_check=False),),
                )
            )
    return groups


def page_title(run: Run, subject: str) -> str | None:
    """Return a subject page's title, if it was read.

    :param run: The run.
    :param subject: The subject URL.
    :return: The title, whitespace collapsed, or ``None``.
    """
    for finding in run.findings:
        if (
            finding.check_id == "peri.title"
            and finding.status is Status.OBSERVED
            and finding.subject_url == subject
        ):
            observed = finding.evidence[0].observed
            if observed and observed.strip():
                return " ".join(observed.split())
    return None


def report_title(run: Run) -> str | None:
    """Return the audited page's title for the report's heading, if there is one.

    :param run: The run.
    :return: The title for one page, or one pair (the original's, else the
        copy's); else ``None``.
    """
    if len(run.subjects) == 1:
        return page_title(run, run.subjects[0])
    if len(run.pairs) == 1 and len(run.subjects) == 2:
        pair = run.pairs[0]
        return page_title(run, pair.original) or page_title(run, pair.copy)
    return None
