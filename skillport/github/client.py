"""Safe, unauthenticated access to the public GitHub REST API."""

from __future__ import annotations

import base64
import binascii
import json
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import (
    HTTPRedirectHandler,
    Request,
    build_opener,
)

from skillport.github.repository import (
    GitHubRepositoryRef,
    validate_branch_name,
    validate_subdirectory,
)


API_BASE_URL = "https://api.github.com"
DEFAULT_TIMEOUT_SECONDS = 15
DEFAULT_MAX_RESPONSE_BYTES = 8 * 1024 * 1024
DEFAULT_MAX_FILE_BYTES = 1024 * 1024


@dataclass(frozen=True)
class GitHubRepositoryMetadata:
    owner: str
    repository: str
    default_branch: str
    html_url: str
    description: str | None


@dataclass(frozen=True)
class GitHubTreeEntry:
    path: str
    mode: str
    entry_type: str
    sha: str
    size: int | None


@dataclass(frozen=True)
class GitHubRepositoryTree:
    branch: str
    commit_sha: str
    entries: tuple[GitHubTreeEntry, ...]
    truncated: bool


@dataclass(frozen=True)
class GitHubFile:
    path: str
    branch: str
    sha: str
    size: int
    content: bytes


class GitHubAPIError(Exception):
    """A structured error returned while accessing the GitHub API."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        rate_limit_remaining: int | None = None,
        rate_limit_reset: int | None = None,
        retry_after: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.rate_limit_remaining = rate_limit_remaining
        self.rate_limit_reset = rate_limit_reset
        self.retry_after = retry_after


class _RejectRedirectHandler(HTTPRedirectHandler):
    """Prevent requests from following redirects to another host."""

    def redirect_request(
        self,
        request: Request,
        file_pointer: Any,
        code: int,
        message: str,
        headers: Any,
        new_url: str,
    ) -> None:
        raise HTTPError(
            request.full_url,
            code,
            "HTTP redirects are not permitted",
            headers,
            file_pointer,
        )


class GitHubClient:
    """Read public GitHub repository metadata, trees and individual files.

    The client does not authenticate, execute retrieved content, install
    dependencies, or download complete repository archives.
    """

    def __init__(
        self,
        *,
        timeout: int = DEFAULT_TIMEOUT_SECONDS,
        max_response_bytes: int = DEFAULT_MAX_RESPONSE_BYTES,
        max_file_bytes: int = DEFAULT_MAX_FILE_BYTES,
        opener: Any | None = None,
    ) -> None:
        if timeout <= 0:
            raise ValueError("Timeout must be greater than zero")

        if max_response_bytes <= 0:
            raise ValueError("Maximum response size must be positive")

        if max_file_bytes <= 0:
            raise ValueError("Maximum file size must be positive")

        self.timeout = timeout
        self.max_response_bytes = max_response_bytes
        self.max_file_bytes = max_file_bytes
        self._opener = opener or build_opener(_RejectRedirectHandler())

    def _headers(self) -> dict[str, str]:
        return {
            "Accept": "application/vnd.github+json",
            "User-Agent": "SkillPort",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    @staticmethod
    def _header_int(headers: Any, name: str) -> int | None:
        try:
            value = headers.get(name)
            return int(value) if value is not None else None
        except (TypeError, ValueError, AttributeError):
            return None

    def _error_from_http(self, error: HTTPError) -> GitHubAPIError:
        headers = error.headers

        remaining = self._header_int(headers, "X-RateLimit-Remaining")
        reset = self._header_int(headers, "X-RateLimit-Reset")

        retry_after = None
        if headers is not None:
            retry_after = headers.get("Retry-After")

        message = f"GitHub API returned HTTP {error.code}"

        try:
            body = error.read(self.max_response_bytes + 1)
            if len(body) <= self.max_response_bytes:
                payload = json.loads(body.decode("utf-8"))
                if isinstance(payload, dict):
                    api_message = payload.get("message")
                    if isinstance(api_message, str) and api_message:
                        message = api_message
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            pass

        if error.code == 403 and remaining == 0:
            message = "GitHub unauthenticated API rate limit exceeded"

        return GitHubAPIError(
            message,
            status_code=error.code,
            rate_limit_remaining=remaining,
            rate_limit_reset=reset,
            retry_after=retry_after,
        )

    def _request_json(
        self,
        endpoint: str,
        *,
        query: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        if not endpoint.startswith("/") or endpoint.startswith("//"):
            raise ValueError("API endpoint must be a relative API path")

        url = f"{API_BASE_URL}{endpoint}"

        if query:
            url = f"{url}?{urlencode(query)}"

        request = Request(
            url,
            headers=self._headers(),
            method="GET",
        )

        try:
            with self._opener.open(
                request,
                timeout=self.timeout,
            ) as response:
                body = response.read(self.max_response_bytes + 1)

        except HTTPError as error:
            raise self._error_from_http(error) from error

        except (URLError, TimeoutError, OSError) as error:
            raise GitHubAPIError(
                f"Unable to contact GitHub API: {error}"
            ) from error

        if len(body) > self.max_response_bytes:
            raise GitHubAPIError(
                "GitHub API response exceeded the configured size limit"
            )

        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise GitHubAPIError(
                "GitHub API returned an invalid JSON response"
            ) from error

        if not isinstance(payload, dict):
            raise GitHubAPIError(
                "GitHub API returned an unexpected response structure"
            )

        return payload

    def get_repository(
        self,
        repository: GitHubRepositoryRef,
    ) -> GitHubRepositoryMetadata:
        endpoint = (
            f"/repos/{quote(repository.owner, safe='')}"
            f"/{quote(repository.repository, safe='')}"
        )

        payload = self._request_json(endpoint)

        default_branch = payload.get("default_branch")
        html_url = payload.get("html_url")
        description = payload.get("description")

        if not isinstance(default_branch, str) or not default_branch:
            raise GitHubAPIError(
                "Repository response did not contain a valid default branch"
            )

        if not isinstance(html_url, str):
            raise GitHubAPIError(
                "Repository response did not contain a valid HTML URL"
            )

        try:
            validated_default_branch = validate_branch_name(default_branch)
        except ValueError as error:
            raise GitHubAPIError(
                "Repository response contained an invalid default branch"
            ) from error

        return GitHubRepositoryMetadata(
            owner=repository.owner,
            repository=repository.repository,
            default_branch=validated_default_branch,
            html_url=html_url,
            description=(
                description if isinstance(description, str) else None
            ),
        )

    def get_tree(
        self,
        repository: GitHubRepositoryRef,
    ) -> GitHubRepositoryTree:
        metadata = self.get_repository(repository)
        branch = validate_branch_name(
            repository.branch or metadata.default_branch
        )

        branch_endpoint = (
            f"/repos/{quote(repository.owner, safe='')}"
            f"/{quote(repository.repository, safe='')}"
            f"/branches/{quote(branch, safe='')}"
        )

        branch_payload = self._request_json(branch_endpoint)
        commit = branch_payload.get("commit")

        if not isinstance(commit, dict):
            raise GitHubAPIError(
                "GitHub branch response did not contain commit information"
            )

        commit_sha = commit.get("sha")

        if not isinstance(commit_sha, str) or not commit_sha:
            raise GitHubAPIError(
                "GitHub branch response did not contain a commit SHA"
            )

        tree_endpoint = (
            f"/repos/{quote(repository.owner, safe='')}"
            f"/{quote(repository.repository, safe='')}"
            f"/git/trees/{quote(commit_sha, safe='')}"
        )

        tree_payload = self._request_json(
            tree_endpoint,
            query={"recursive": "1"},
        )

        raw_entries = tree_payload.get("tree")
        if not isinstance(raw_entries, list):
            raise GitHubAPIError(
                "GitHub tree response did not contain a valid tree"
            )

        entries: list[GitHubTreeEntry] = []

        for index, item in enumerate(raw_entries):
            if not isinstance(item, dict):
                raise GitHubAPIError(
                    f"GitHub tree entry at index {index} was not an object"
                )

            path = item.get("path")
            mode = item.get("mode")
            entry_type = item.get("type")
            sha = item.get("sha")
            size = item.get("size")

            if not all(
                isinstance(value, str) and value
                for value in (path, mode, entry_type, sha)
            ):
                raise GitHubAPIError(
                    f"GitHub tree entry at index {index} "
                    "contained invalid required fields"
                )

            if size is not None and (
                not isinstance(size, int)
                or isinstance(size, bool)
                or size < 0
            ):
                raise GitHubAPIError(
                    f"GitHub tree entry at index {index} "
                    "contained an invalid size"
                )

            entries.append(
                GitHubTreeEntry(
                    path=path,
                    mode=mode,
                    entry_type=entry_type,
                    sha=sha,
                    size=size,
                )
            )

        if "truncated" not in tree_payload:
            raise GitHubAPIError(
                "GitHub tree response did not contain a truncation flag"
            )

        truncated = tree_payload["truncated"]

        if not isinstance(truncated, bool):
            raise GitHubAPIError(
                "GitHub tree response contained an invalid truncated flag"
            )

        return GitHubRepositoryTree(
            branch=branch,
            commit_sha=commit_sha,
            entries=tuple(entries),
            truncated=truncated,
        )

    def get_file(
        self,
        repository: GitHubRepositoryRef,
        path: str,
    ) -> GitHubFile:
        validated_path = validate_subdirectory(path)

        metadata = self.get_repository(repository)
        branch = validate_branch_name(
            repository.branch or metadata.default_branch
        )

        endpoint = (
            f"/repos/{quote(repository.owner, safe='')}"
            f"/{quote(repository.repository, safe='')}"
            f"/contents/{quote(validated_path, safe='/')}"
        )

        payload = self._request_json(
            endpoint,
            query={"ref": branch},
        )

        if payload.get("type") != "file":
            raise GitHubAPIError(
                "The requested GitHub path is not a file"
            )

        encoding = payload.get("encoding")
        encoded_content = payload.get("content")
        file_sha = payload.get("sha")
        reported_size = payload.get("size")

        if encoding != "base64" or not isinstance(encoded_content, str):
            raise GitHubAPIError(
                "GitHub did not return Base64 file content; "
                "the file may exceed the supported Contents API size"
            )

        if not isinstance(file_sha, str) or not file_sha:
            raise GitHubAPIError(
                "GitHub file response did not contain a valid SHA"
            )

        if (
            not isinstance(reported_size, int)
            or isinstance(reported_size, bool)
            or reported_size < 0
        ):
            raise GitHubAPIError(
                "GitHub file response did not contain a valid file size"
            )

        if reported_size > self.max_file_bytes:
            raise GitHubAPIError(
                "Requested file exceeds the configured file-size limit"
            )

        try:
            compact_content = "".join(encoded_content.split())
            content = base64.b64decode(
                compact_content,
                validate=True,
            )
        except (binascii.Error, ValueError) as error:
            raise GitHubAPIError(
                "GitHub returned invalid Base64 file content"
            ) from error

        if len(content) != reported_size:
            raise GitHubAPIError(
                "Decoded file size does not match GitHub metadata"
            )

        if len(content) > self.max_file_bytes:
            raise GitHubAPIError(
                "Decoded file exceeds the configured file-size limit"
            )

        return GitHubFile(
            path=validated_path,
            branch=branch,
            sha=file_sha,
            size=reported_size,
            content=content,
        )
