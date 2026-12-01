import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tools/deploy-dev.sh"
THEME = ROOT / "themes/boberopia.yaml"
TOKEN = "sekret-token-123"

# Stands in for curl: records argv and stdin, prints the status from FAKE_STATUS.
FAKE_CURL = """#!/usr/bin/env bash
printf '%s\\n' "$@" > "$FAKE_LOG.args"
cat > "$FAKE_LOG.stdin"
printf '%s' "$FAKE_STATUS"
[[ $FAKE_STATUS != 000 ]]
"""


@pytest.fixture
def run(tmp_path):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    curl = bin_dir / "curl"
    curl.write_text(FAKE_CURL)
    curl.chmod(0o755)
    log = tmp_path / "curl"

    def _run(target, status="200", **env):
        full = {
            "PATH": f"{bin_dir}:{os.environ['PATH']}",
            "HOME": str(tmp_path / "home"),
            "HA_URL": "http://ha.local:8123/",
            "HA_TOKEN": TOKEN,
            "FAKE_LOG": str(log),
            "FAKE_STATUS": status,
        }
        if target is not None:
            full["BOBEROPIA_THEME_TARGET"] = str(target)
        full.update(env)
        full = {k: v for k, v in full.items() if v is not None}
        result = subprocess.run([str(SCRIPT)], env=full, capture_output=True, text=True)
        args = log.with_suffix(".args")
        stdin = log.with_suffix(".stdin")
        result.curl_args = args.read_text() if args.exists() else None
        result.curl_stdin = stdin.read_text() if stdin.exists() else None
        return result

    return _run


def themes_dir(tmp_path):
    """The existing parent folder of the deploy target."""
    themes = tmp_path / "themes"
    themes.mkdir(exist_ok=True)
    return themes


def test_copies_theme_and_reloads(run, tmp_path):
    target = themes_dir(tmp_path) / "boberopia"
    r = run(target)
    assert r.returncode == 0, r.stderr
    assert r.stdout == "200\n"
    assert (target / "boberopia.yaml").read_bytes() == THEME.read_bytes()
    assert "http://ha.local:8123/api/services/frontend/reload_themes" in r.curl_args
    assert "POST" in r.curl_args


def test_redeploys_into_an_existing_target(run, tmp_path):
    target = themes_dir(tmp_path) / "boberopia"
    target.mkdir()
    r = run(target)
    assert r.returncode == 0, r.stderr
    assert (target / "boberopia.yaml").read_bytes() == THEME.read_bytes()


def test_refuses_missing_parent(run, tmp_path):
    target = tmp_path / "missing/themes/boberopia"
    r = run(target)
    assert r.returncode != 0
    assert "parent folder" in r.stderr
    assert "does not exist" in r.stderr
    assert r.stdout == ""
    assert not (tmp_path / "missing").exists()
    assert r.curl_args is None


def test_token_never_in_argv_or_output(run, tmp_path):
    r = run(themes_dir(tmp_path) / "boberopia", status="401")
    assert r.returncode != 0
    assert r.stdout == "401\n"
    assert TOKEN not in r.curl_args
    assert TOKEN not in r.stdout + r.stderr
    assert r.curl_stdin == f"Authorization: Bearer {TOKEN}\n"


def test_connection_failure_fails(run, tmp_path):
    r = run(themes_dir(tmp_path) / "boberopia", status="000")
    assert r.returncode != 0
    assert r.stdout == "000\n"


@pytest.mark.parametrize("missing", ["HA_URL", "HA_TOKEN"])
def test_needs_ha_url_and_token(run, tmp_path, missing):
    target = themes_dir(tmp_path) / "boberopia"
    r = run(target, **{missing: None})
    assert r.returncode != 0
    assert not target.exists()
    assert r.curl_args is None


@pytest.mark.parametrize(
    "target",
    [
        None,
        "",
        "   ",
        "/",
        "themes/boberopia",
        "/srv/ha/themes",
        "/srv/ha/themes/boberopia-old",
        "/srv/ha/bober-terminal/boberopia",
        "/srv/ha/themes/boberopia/../bober-terminal",
        "/srv/ha/themes/../boberopia",
    ],
)
def test_refuses_unsafe_targets(run, target):
    r = run(target)
    assert r.returncode != 0
    assert r.stdout == ""
    assert r.curl_args is None


def test_refuses_home(run, tmp_path):
    home = tmp_path / "boberopia"
    r = run(home, HOME=str(home))
    assert r.returncode != 0
    assert r.curl_args is None


def test_refuses_symlink_into_terminal_folder(run, tmp_path):
    (tmp_path / "bober-terminal").mkdir()
    (tmp_path / "link").symlink_to(tmp_path / "bober-terminal")
    r = run(tmp_path / "link/boberopia")
    assert r.returncode != 0
    assert not (tmp_path / "bober-terminal/boberopia").exists()
    assert r.curl_args is None
