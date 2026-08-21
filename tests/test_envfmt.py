from __future__ import annotations

import os
import subprocess
import sys
import tempfile

from pathlib import Path

import pytest

from envfmt import format_text, format_file, main
from envfmt.formatter import EnvEntry, parse_text


def test_parse_basic_assignment():
    entries = parse_text("APP_PORT=8080\n")
    assert len(entries) == 1
    assert entries[0].key == "APP_PORT"
    assert entries[0].value == "8080"
    assert entries[0].export is False


def test_parse_export_and_comment():
    entries = parse_text("export DB_HOST=localhost # database\n")
    assert len(entries) == 1
    assert entries[0].key == "DB_HOST"
    assert entries[0].value == "localhost"
    assert entries[0].export is True
    assert entries[0].comment == "# database"


def test_parse_blank_and_comment_lines():
    entries = parse_text("# header\n\nAPP_PORT=8080\n")
    assert entries[0].comment == "# header"
    assert entries[1].blank is True
    assert entries[2].key == "APP_PORT"


def test_format_lowercase_and_sort():
    text = "APP_PORT=8080\ndb_host=localhost\n"
    assert format_text(text) == "app_port=8080\ndb_host=localhost\n"


def test_format_quote_spaces():
    text = "GREETING=hello world\n"
    assert format_text(text, lowercase_keys=False) == 'GREETING="hello world"\n'


def test_format_drop_empty():
    text = "EMPTY=\nKEEP=1\n"
    assert format_text(text, drop_empty=True, lowercase_keys=False) == "KEEP=1\n"


def test_format_drop_blank():
    text = "A=1\n\nB=2\n"
    assert format_text(text, drop_blank=True, lowercase_keys=False) == "A=1\nB=2\n"


def test_format_preserve_comments():
    text = "# comment\nA=1\n"
    formatted = format_text(text, drop_comments=True, lowercase_keys=False)
    assert formatted == "A=1\n"


def test_format_roundtrip_stable():
    text = "app_port=8080\ndb_host=localhost\n"
    assert format_text(text) == text


def test_main_stdout(capsys):
    with tempfile.NamedTemporaryFile("w+", suffix=".env", delete=False) as handle:
        handle.write("APP_PORT=8080\n")
        handle.flush()
        rc = main([handle.name])
        handle.close()
        os.unlink(handle.name)
    assert rc == 0
    captured = capsys.readouterr()
    assert captured.out == "app_port=8080\n"


def test_main_missing_file():
    with tempfile.TemporaryDirectory() as tmp:
        rc = main([os.path.join(tmp, ".env")])
    assert rc == 1


def test_main_in_place():
    with tempfile.NamedTemporaryFile("w+", suffix=".env", delete=False) as handle:
        handle.write("APP_PORT=8080\nDB_HOST=localhost\n")
        path = handle.name
    rc = main(["-i", path])
    assert rc == 0
    text = Path(path).read_text(encoding="utf-8")
    os.unlink(path)
    assert text == "app_port=8080\ndb_host=localhost\n"


def test_main_output_file():
    with tempfile.NamedTemporaryFile("w+", suffix=".env", delete=False) as handle:
        handle.write("A=1\n")
        input_path = handle.name
    with tempfile.TemporaryDirectory() as tmp:
        output_path = os.path.join(tmp, "out.env")
        rc = main([input_path, "-o", output_path])
        assert rc == 0
        assert Path(output_path).read_text(encoding="utf-8") == "a=1\n"
    os.unlink(input_path)


def test_direct_cli_invocation():
    with tempfile.NamedTemporaryFile("w+", suffix=".env", delete=False) as handle:
        handle.write("APP_PORT=8080\nDB_HOST=localhost\n")
        path = handle.name
    env = os.environ.copy()
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env["PYTHONPATH"] = os.path.join(base, "src")
    proc = subprocess.run(
        [sys.executable, "-m", "envfmt.cli", path],
        capture_output=True,
        text=True,
        env=env,
    )
    os.unlink(path)
    assert proc.returncode == 0
    assert proc.stdout == "app_port=8080\ndb_host=localhost\n"
