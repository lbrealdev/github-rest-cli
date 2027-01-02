import inspect
import os
import subprocess
import sys

import pytest

from github_rest_cli import api
from github_rest_cli import config as config_module
from github_rest_cli.config import DEFAULT_API_URL
from github_rest_cli.globals import get_api_url


def test_settings_files_are_basenames():
    source = inspect.getsource(config_module)
    assert 'settings_files=["settings.toml", ".secrets.toml"]' in source
    assert "../" not in source


def test_get_api_url_default(monkeypatch):
    monkeypatch.delenv("GITHUB_API_URL", raising=False)
    url = get_api_url()
    assert url == DEFAULT_API_URL.rstrip("/")
    assert not url.endswith("/")


def test_get_api_url_from_environment(monkeypatch):
    monkeypatch.setenv("GITHUB_API_URL", "https://github.example.com/api/v3/")
    assert get_api_url() == "https://github.example.com/api/v3"


def test_get_api_url_ignores_settings_file(tmp_path):
    (tmp_path / "settings.toml").write_text(
        '[default]\nAPI_URL = "http://127.0.0.1:9/api/v3"\n',
        encoding="utf-8",
    )
    env = os.environ.copy()
    env.pop("GITHUB_API_URL", None)
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from github_rest_cli.globals import get_api_url; print(get_api_url())",
        ],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.strip() == DEFAULT_API_URL


@pytest.mark.parametrize(
    "url",
    [
        "http://github.example.com/api/v3",
        "github.example.com/api/v3",
    ],
)
def test_get_api_url_rejects_non_https(monkeypatch, caplog, url):
    monkeypatch.setenv("GITHUB_API_URL", url)
    with pytest.raises(SystemExit) as exc_info:
        get_api_url()
    assert exc_info.value.code == 1
    assert "GITHUB_API_URL must use https://" in caplog.text


def test_build_url_uses_default_api_url(monkeypatch):
    monkeypatch.delenv("GITHUB_API_URL", raising=False)
    assert api.build_url("user") == f"{DEFAULT_API_URL}/user"
    assert api.build_url("repos", "owner", "repo") == (
        f"{DEFAULT_API_URL}/repos/owner/repo"
    )


def test_build_url_uses_custom_api_url(mocker):
    mocker.patch(
        "github_rest_cli.api.base.get_api_url",
        return_value="https://github.example.com/api/v3",
    )

    assert api.build_url("user") == "https://github.example.com/api/v3/user"


def test_build_url_uses_environment_api_url(monkeypatch):
    monkeypatch.setenv("GITHUB_API_URL", "https://github.example.com/api/v3/")
    assert api.build_url("user") == "https://github.example.com/api/v3/user"
