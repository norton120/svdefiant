"""Guards that the Claude Code preview config matches docker-compose.yml."""

import json
import os
import re
import shlex
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _blog_published_port() -> int:
    """Host port published by the `blog` service in docker-compose.yml."""
    compose = (ROOT / "docker-compose.yml").read_text()
    blog = re.search(r"^  blog:\n((?:    .*\n|\s*\n)+)", compose, re.MULTILINE)
    assert blog, "docker-compose.yml has no `blog` service"
    port = re.search(r'-\s*"?(\d+):\d+"?', blog.group(1))
    assert port, "`blog` service publishes no port"
    return int(port.group(1))


def test_launch_config_runs_blog_service_on_published_port():
    config = json.loads((ROOT / ".claude" / "launch.json").read_text())
    (preview,) = config["configurations"]

    assert preview["runtimeExecutable"] == "docker"
    args = preview["runtimeArgs"]
    assert args[:2] == ["compose", "up"]
    assert args[-1] == "blog"
    assert "-d" not in args and "--detach" not in args
    assert preview["port"] == _blog_published_port() == 1313


# --- Factory demo preview (.factory/preview.yaml, see GitFury docs/previews.md) ---

def _factory_preview() -> dict:
    """Flat `key: value` entries of .factory/preview.yaml (no YAML lib here)."""
    spec = {}
    for line in (ROOT / ".factory" / "preview.yaml").read_text().splitlines():
        line = line.split("#", 1)[0].rstrip()
        if line and not line.startswith(" "):
            key, _, value = line.partition(":")
            spec[key.strip()] = value.strip()
    return spec


def _compose_blog_dockerfile() -> str:
    compose = (ROOT / "docker-compose.yml").read_text()
    match = re.search(r"^\s+dockerfile:\s*(\S+)", compose, re.MULTILINE)
    assert match, "docker-compose.yml builds no Dockerfile"
    return match.group(1)


def test_factory_preview_builds_compose_dockerfile_on_blog_port():
    spec = _factory_preview()

    assert spec["dockerfile"] == _compose_blog_dockerfile() == "Dockerfile"
    assert int(spec["port"]) == _blog_published_port()
    assert spec["health"] == "/"
    assert "migrate" not in spec and "seed" not in spec


def test_dockerfile_vendors_hugo_modules_for_offline_preview():
    dockerfile = (ROOT / "Dockerfile").read_text()

    assert re.search(r"^RUN hugo mod vendor\b", dockerfile, re.MULTILINE)


@pytest.fixture
def run_startup(tmp_path):
    """Run startup.sh with a stand-in `hugo` that prints the args it got."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    hugo = bin_dir / "hugo"
    hugo.write_text('#!/bin/sh\necho "HUGO $*"\n')
    hugo.chmod(hugo.stat().st_mode | stat.S_IEXEC)

    def run(*argv: str, port: str | None = None) -> list[str]:
        env = {k: v for k, v in os.environ.items() if k != "PORT"}
        env["PATH"] = f"{bin_dir}{os.pathsep}{env['PATH']}"
        if port is not None:
            env["PORT"] = port
        out = subprocess.run(
            argv, cwd=ROOT, env=env, capture_output=True, text=True, check=True
        ).stdout
        (line,) = [l for l in out.splitlines() if l.startswith("HUGO ")]
        return line.split()[1:]

    return run


def test_preview_mode_serves_on_factory_port_with_relative_links(run_startup):
    args = run_startup("sh", "./startup.sh", "preview", port="8000")

    assert args[0] == "server"
    assert "--bind=0.0.0.0" in args
    assert "--port=8000" in args
    assert "--baseURL=/" in args
    assert "--appendPort=false" in args
    assert "--disableLiveReload" in args


def test_preview_mode_defaults_to_port_1313(run_startup):
    args = run_startup("sh", "./startup.sh", "preview")

    assert "--port=1313" in args


def test_preview_command_starts_site_whether_or_not_entrypoint_is_kept(run_startup):
    command = _factory_preview()["command"]
    entrypoint = ["/bin/sh", "./startup.sh"]  # the Dockerfile's ENTRYPOINT

    alone = run_startup("sh", "-c", command, port="8000")
    after_entrypoint = run_startup(*entrypoint, *shlex.split(command), port="8000")
    shell_after_entrypoint = run_startup(*entrypoint, "sh", "-c", command, port="8000")

    assert alone == after_entrypoint == shell_after_entrypoint
    assert "--port=8000" in alone


def test_serve_mode_is_unchanged_for_local_compose(run_startup):
    args = run_startup("sh", "./startup.sh", "serve")

    assert args[0] == "server"
    assert "--bind=0.0.0.0" in args
    assert "--baseURL=http://0.0.0.0:1313" in args
