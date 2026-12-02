"""Tests for internal errors: one clear line and a distinct exit code, never a traceback (14b)."""

from pathlib import Path

import pytest

from cernis import REPOSITORY_URL, cli
from cernis.cli import EXIT_FAIL_ON, EXIT_INTERNAL_ERROR, main
from cernis.model import RunError

ARGS = ["audit", "https://blog.example.com/a-post/", "--site-type", "owned"]


def explode(monkeypatch: pytest.MonkeyPatch, error: Exception) -> None:
    """Make the audit command raise an error Cernis did not expect.

    :param monkeypatch: The patcher.
    :param error: The error to raise.
    """

    def raise_it(*args: object, **kwargs: object) -> int:
        """Raise the error.

        :param *args: Ignored.
        :param **kwargs: Ignored.
        :return: Never.
        :raises error: The error given, whatever its type.
        """
        raise error

    monkeypatch.setattr(cli, "run_audit", raise_it)


def test_the_code_is_distinct() -> None:
    """It collides with no code a command returns: 0 to 4, and argparse's 2."""
    assert EXIT_INTERNAL_ERROR not in (0, 1, 2, 3, EXIT_FAIL_ON)


def test_a_run_error_is_one_line_and_a_code(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """The RunError's message, how to report it, and the code; no traceback."""
    explode(monkeypatch, RunError("Run 'x': findings 'f-1' and 'f-2' share a key"))

    code = main([*ARGS, "--store", str(tmp_path / "store")])

    captured = capsys.readouterr()
    lines = [line for line in captured.err.splitlines() if line.strip()]
    assert code == EXIT_INTERNAL_ERROR
    assert len(lines) == 1
    assert "internal error" in lines[0]
    assert "RunError" in lines[0]
    assert "share a key" in lines[0]
    assert "cernis --version" in lines[0]
    assert f"{REPOSITORY_URL}/issues" in lines[0]
    assert "--debug" in lines[0]
    assert "Traceback" not in captured.err


def test_any_unexpected_error_is_handled_the_same_way(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Not only RunError: any exception Cernis did not expect."""
    explode(monkeypatch, KeyError("surprise"))

    code = main([*ARGS, "--store", str(tmp_path / "store")])

    err = capsys.readouterr().err
    assert code == EXIT_INTERNAL_ERROR
    assert "KeyError" in err
    assert "Traceback" not in err


@pytest.mark.parametrize("where", ["first", "last"])
def test_debug_shows_the_traceback(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    where: str,
) -> None:
    """--debug, before or after the command, shows the full traceback, and the same code."""
    explode(monkeypatch, RunError("share a key"))
    argv = [*ARGS, "--store", str(tmp_path / "store")]
    argv = ["--debug", *argv] if where == "first" else [*argv, "--debug"]

    code = main(argv)

    err = capsys.readouterr().err
    assert code == EXIT_INTERNAL_ERROR
    assert "Traceback (most recent call last)" in err
    assert "RunError: share a key" in err


def test_help_documents_the_code(capsys: pytest.CaptureFixture[str]) -> None:
    """Cernis --help names the code and --debug."""
    with pytest.raises(SystemExit):
        main(["--help"])
    out = " ".join(capsys.readouterr().out.split())

    assert f"{EXIT_INTERNAL_ERROR} " in out
    assert "internal error" in out
    assert "--debug" in out


def test_audit_help_lists_it_with_the_other_codes(capsys: pytest.CaptureFixture[str]) -> None:
    """The auditing commands' exit codes include it."""
    with pytest.raises(SystemExit):
        main(["audit", "--help"])
    out = " ".join(capsys.readouterr().out.split())

    assert f"{EXIT_INTERNAL_ERROR} an internal error" in out
