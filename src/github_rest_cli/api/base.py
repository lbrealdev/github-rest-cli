import logging
from urllib.parse import urljoin, urlsplit

import requests

from github_rest_cli.globals import get_api_url, get_headers
from github_rest_cli.utils import rich_output

logger = logging.getLogger(__name__)

DEFAULT_PORTS = {"http": 80, "https": 443}


def request_with_handling(
    method,
    url,
    success_msg: str | None = None,
    error_msg: dict[int, str] | None = None,
    **kwargs,
):
    try:
        response = requests.request(method, url, **kwargs)
        response.raise_for_status()
        if success_msg:
            rich_output(success_msg)
        else:
            return response
    except requests.exceptions.HTTPError as e:
        status = e.response.status_code
        if error_msg and status in error_msg:
            rich_output(error_msg[status], format_str="bold red")
        else:
            rich_output(f"Request failed: status code {status}", format_str="bold red")
        return None
    except requests.exceptions.RequestException as e:
        rich_output(f"Request error: {e}", format_str="bold red")
        return None


def build_url(*segments: str) -> str:
    """
    Build a GitHub REST API endpoint

    Example:
      build_url("repos", "org", "repo", "environments", "prod")

    Result:
      https://api.github.com/repos/org/repo/environments/prod
    """
    base = get_api_url()
    path = "/".join(segment.strip("/") for segment in segments)
    return f"{base}/{path}"


def _origin(url: str) -> tuple[str, str | None, int | None]:
    # requests connects to the host of the prepared URL. For a link such as
    # "https://evil.example\@api.github.com/" that is evil.example, but urlsplit
    # alone would return api.github.com.
    parts = urlsplit(requests.Request("GET", url).prepare().url)
    return parts.scheme, parts.hostname, parts.port or DEFAULT_PORTS.get(parts.scheme)


def next_page_url(response: requests.Response) -> str | None:
    """
    Return the URL of the page after the response, or None if there is none

    The next page is requested with the token. A Link header that points to
    another origin than the API URL is reported and not followed.
    """
    link = response.links.get("next", {}).get("url")
    if not link:
        return None

    try:
        next_url = urljoin(response.url, link)
        if _origin(next_url) == _origin(get_api_url()):
            return next_url
    except ValueError:
        pass  # not a valid URL

    logger.error(
        "The list is incomplete. The next page %r is not on the same origin as %s.",
        link,
        get_api_url(),
    )
    return None


def fetch_user() -> str | None:
    headers = get_headers()
    url = build_url("user")
    response = request_with_handling("GET", url, headers=headers)
    if response:
        data = response.json()
        return data.get("login")
    return None
