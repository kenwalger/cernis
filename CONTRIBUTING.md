# Contributing to Cernis

Thanks for your interest in Cernis. It's an early, small project, and contributions of every size help: a bug report, a question, a new platform plugin, or a new check.

> *Primum cerne, deinde suade.* (First discern, then advise.)

## Ways to help

- **Star the repository** if Cernis is useful to you. It's the simplest signal that the project is worth more time.
- **Report a problem.** If a report got something wrong about a page, [open an issue](https://github.com/kenwalger/cernis/issues). Include the command you ran, the Cernis version (`cernis --version`), and the finding you think is wrong. A wrong finding is the most valuable bug there is, because the whole tool rests on findings being right.
- **Ask for a check or a platform.** Open an issue describing what you'd like Cernis to see, and on what kind of site. For a new check, include the published standard or guideline it would rest on, if you know one.
- **Write a platform plugin.** If you publish somewhere Cernis doesn't recognize, you can teach it. See [docs/PLATFORMS.md](docs/PLATFORMS.md) for the interface and a complete example. A plugin can live in its own package, so you don't need to change Cernis at all.
- **Send a pull request.** For anything beyond a small fix, please open an issue first, so we can agree on the approach before you spend time on it.

## The principles every change has to keep

Cernis is built on a few rules that aren't negotiable, because they're the reason its findings can be trusted. They're set out in full in [docs/DESIGN.md](docs/DESIGN.md), section 2. In short:

1. **Observed, recommended, or not determinable, never mixed.** Every finding is exactly one of the three, with the fields that status requires.
2. **No scores.** No grades, percentages, or summary numbers that pretend to rate a page. Plain counts only.
3. **No predicted outcomes.** A recommendation says what to change and why, citing a standard or guideline. It never says what will happen as a result. A test enforces this: recommendation text that promises an outcome ("will improve," "boost," "rank higher") fails the build.
4. **A defect means a violation of a published standard or of the author's own stated intent,** never a style preference. A long title is a fact, not a defect.
5. **Absence is evidence.** A check records what it searched and where, not only what it found.
6. **Every finding is a receipt:** what was fetched, when, a hash of what came back, and the evidence.
7. **Deterministic.** No model in the loop. Any judgment-based check would be a separate, stated experiment.
8. **Polite by default.** Cernis identifies itself, respects robots.txt, paces its requests, and is meant for content you're responsible for. Changes must keep it that way.
9. **Facts aren't reclassified after the fact.** A change to what counts as a defect is a new check version, made for its own reasons.

## Getting set up

You'll need Python 3.12 or later and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/kenwalger/cernis.git
cd cernis
uv sync
uv run cernis --version
```

Before opening a pull request, run the same checks CI runs (see `.github/workflows/`). Typically:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pydoclint src
uv run pytest
```

CI runs them on Python 3.12, 3.13, and 3.14, on Linux and Windows. Please make sure they pass locally on at least one version first.

## How changes are made here

- **Tests first.** A behavior change comes with a test that fails before the change and passes after. Please say in the pull request which tests failed first.
- **Fixtures are synthetic.** Test pages are written for the test, never copied from a real site, including your own.
- **Versions mean something.** Every check, extractor, and platform has a version, recorded in every run, so that history can tell a change in Cernis from a change in a page. If your change alters what a check or extractor reports, bump its version, and note it in the CHANGELOG.
- **Cite sources.** A rule that depends on a standard, a platform's behavior, or a guideline names its source in `docs/DESIGN.md`, with the date it was read. If the source is secondhand, say so.
- **Style:** type hints throughout, Sphinx-style docstrings on public functions, strict mypy, and ruff formatting. American English in docs and messages.
- **Docs travel with code.** Update `docs/DESIGN.md`, the README's check tables, and `CHANGELOG.md` (under Unreleased) when your change affects them.
- **Report formats are versioned.** If you change the JSON report, bump its `format_version` and list the change in the CHANGELOG. See [docs/REPORTS.md](docs/REPORTS.md).

## Security

If you find a security problem, such as a way to make Cernis fetch an address it should refuse, or to read files it shouldn't, please don't open a public issue. Use GitHub's private vulnerability reporting on this repository instead.

## License

Cernis is licensed under Apache-2.0. By contributing, you agree that your contributions are licensed under the same terms.