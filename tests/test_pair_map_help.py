"""Tests for making ``pairs`` easier to run (Session 14): the example map, and map errors."""

from pathlib import Path

import pytest

from cernis.cli import main
from cernis.pairs import EXAMPLE_MAP, load_pair_map, parse_pair_map

ROOT = Path(__file__).resolve().parent.parent
POINTER = "cernis pairs --help"


def test_pairs_help_shows_a_complete_example_map(capsys: pytest.CaptureFixture[str]) -> None:
    """A WordPress site under /blog/ and a static site at the root, in the epilog."""
    with pytest.raises(SystemExit):
        main(["pairs", "--help"])
    out = capsys.readouterr().out

    for line in EXAMPLE_MAP.strip().splitlines():
        assert line in out, line
    assert 'prefix = "https://www.example.com/blog/"' in EXAMPLE_MAP
    assert 'type = "wordpress"' in EXAMPLE_MAP
    assert 'type = "owned"' in EXAMPLE_MAP


def test_the_example_map_is_valid_and_the_same_everywhere() -> None:
    """The help's map parses, and the copyable file and the README hold the same text."""
    parsed = parse_pair_map(EXAMPLE_MAP)

    assert {str(prefix.site) for prefix in parsed.sites} == {"wordpress", "owned"}
    assert (ROOT / "docs" / "examples" / "cernis-map.toml").read_text(
        encoding="utf-8"
    ) == EXAMPLE_MAP
    assert EXAMPLE_MAP.strip() in (ROOT / "README.md").read_text(encoding="utf-8")


def pairs_with(tmp_path: Path, path: Path) -> int:
    """Run ``cernis pairs --map`` on a map file.

    :param tmp_path: The test's directory.
    :param path: The map file.
    :return: The exit code.
    """
    return main(["pairs", "--map", str(path), "--store", str(tmp_path / "store")])


def test_a_missing_map_names_the_file_and_points_to_the_example(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A map that does not exist: said in words, with where to find an example."""
    code = pairs_with(tmp_path, tmp_path / "nowhere.toml")

    err = capsys.readouterr().err
    assert code == 2
    assert "nowhere.toml does not exist" in err
    assert POINTER in err


def test_an_unreadable_map_says_so_and_points_to_the_example(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A directory given as the map cannot be read."""
    code = pairs_with(tmp_path, tmp_path)

    err = capsys.readouterr().err
    assert code == 2
    assert "cannot read" in err
    assert POINTER in err


def test_a_map_that_is_not_toml_names_the_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A syntax error names its line."""
    bad = tmp_path / "map.toml"
    bad.write_text('format = 1\n[[site]]\nprefix = "https://x.example/\n', encoding="utf-8")

    code = pairs_with(tmp_path, bad)

    err = capsys.readouterr().err
    assert code == 2
    assert "line 3" in err
    assert POINTER in err


def test_a_map_with_an_unknown_key_names_the_key(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """A key Cernis does not know is named, with where it is."""
    bad = tmp_path / "map.toml"
    bad.write_text(
        'format = 1\n[[site]]\nprefix = "https://x.example/"\nkind = "wordpress"\n',
        encoding="utf-8",
    )

    code = pairs_with(tmp_path, bad)

    err = capsys.readouterr().err
    assert code == 2
    assert "kind" in err
    assert POINTER in err


def test_a_map_saved_with_a_byte_order_mark_is_read(tmp_path: Path) -> None:
    """Windows PowerShell 5.1's Set-Content -Encoding utf8 writes one; the map still loads."""
    path = tmp_path / "map.toml"
    path.write_bytes(b"\xef\xbb\xbf" + EXAMPLE_MAP.encode("utf-8"))

    assert load_pair_map(path).sites
