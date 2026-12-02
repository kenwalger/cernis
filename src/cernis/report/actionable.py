"""What you can act on (Session 13): the one definition both people-facing reports use.

A finding is in the set when the author can act on it:

- an ``OBSERVED`` finding with ``defect`` true and actor ``AUTHOR``;
- a ``RECOMMENDATION`` with actor ``AUTHOR``.

Nothing else: not a fact, not a not-determinable question, and not a finding
whose actor is the platform or unknown. The set presents findings the run
already holds, in the run's order; it creates none and changes none, and it
is not part of the JSON report (the contract), which has every finding.

``--fail-on`` (:func:`fail_on_met`) reads the same set, and defects, from the
same findings.
"""

from cernis.model import Actor, Finding, Run, Status

NOTHING = "Nothing here for you to act on."
"""What the section says when the set is empty, and nothing more."""

ASSUMED_PAGES = "Some pages were assumed to be yours; declare them to confirm."
"""What the section says once at its top when any site was assumed ``owned``."""

FAIL_ON = ("never", "author-defect", "author-actionable", "any-defect")
"""The values of ``--fail-on``."""


def is_actionable(finding: Finding) -> bool:
    """Tell whether the author can act on a finding.

    :param finding: The finding.
    :return: Whether it is an ``AUTHOR`` defect or an ``AUTHOR`` recommendation.
    """
    if finding.actor is not Actor.AUTHOR:
        return False
    if finding.status is Status.RECOMMENDATION:
        return True
    return finding.status is Status.OBSERVED and finding.defect


def actionable(run: Run) -> tuple[Finding, ...]:
    """Return what the author can act on, in the run's order.

    :param run: The run.
    :return: The findings in the set.
    """
    return tuple(finding for finding in run.findings if is_actionable(finding))


def any_assumed(run: Run) -> bool:
    """Tell whether any site of the run was assumed ``owned``.

    :param run: The run.
    :return: Whether a site record says ``assumed``.
    """
    return any(site.assumed for site in run.sites)


def fail_on_met(run: Run, condition: str) -> bool:
    """Tell whether a run meets a ``--fail-on`` condition.

    ``NOT_DETERMINABLE`` findings never meet one: an open question is not a
    defect.

    :param run: The run.
    :param condition: One of :data:`FAIL_ON`.
    :return: Whether the condition holds.
    :raises ValueError: For a condition not in :data:`FAIL_ON`.
    """
    defects = [f for f in run.findings if f.status is Status.OBSERVED and f.defect]
    if condition == "never":
        return False
    if condition == "author-defect":
        return any(f.actor is Actor.AUTHOR for f in defects)
    if condition == "author-actionable":
        return bool(actionable(run))
    if condition == "any-defect":
        return bool(defects)
    raise ValueError(f"not a --fail-on condition: {condition!r}")
