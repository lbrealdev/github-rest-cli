import logging
import os
from urllib.parse import urlsplit

from dynaconf.base import ValidationError

from github_rest_cli.config import AUTH_TOKEN_VALIDATOR, DEFAULT_API_URL, settings

logger = logging.getLogger(__name__)


def get_api_url() -> str:
    url = os.environ.get("GITHUB_API_URL", DEFAULT_API_URL).rstrip("/")
    if urlsplit(url).scheme.lower() != "https":
        logger.error(
            "GITHUB_API_URL must use https://. Please update it and try again."
        )
        raise SystemExit(1)
    return url


def get_headers():
    try:
        AUTH_TOKEN_VALIDATOR.validate(settings)
    except ValidationError as e:
        logger.error(str(e))
        raise SystemExit(1)

    return {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "Authorization": f"token {settings.AUTH_TOKEN}",
    }
