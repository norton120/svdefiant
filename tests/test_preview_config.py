"""Guards that the Claude Code preview config matches docker-compose.yml."""

import json
import re
from pathlib import Path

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
