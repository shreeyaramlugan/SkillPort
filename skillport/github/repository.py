"""Validation and parsing of public GitHub repository references."""

from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urlsplit


_OWNER_PATTERN = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$"
)
_REPOSITORY_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")

_INVALID_BRANCH_CHARACTERS = set(" ~^:?*[\\")


@dataclass(frozen=True)
class GitHubRepositoryRef:
    """A validated reference to a public GitHub repository."""

    owner: str
    repository: str
    branch: str | None = None
    subdirectory: str | None = None


def validate_branch_name(branch: str) -> str:
    """Validate a Git branch name using conservative Git ref-name rules."""
    if not isinstance(branch, str) or not branch:
        raise ValueError("Branch name must not be empty")

    if branch == "@":
        raise ValueError("Branch name '@' is not valid")

    if branch.startswith("/") or branch.endswith("/"):
        raise ValueError("Branch name must not start or end with '/'")

    if "//" in branch or ".." in branch or "@{" in branch:
        raise ValueError("Branch name contains an invalid sequence")

    if branch.endswith("."):
        raise ValueError("Branch name must not end with a dot")

    for character in branch:
        if ord(character) < 32 or ord(character) == 127:
            raise ValueError("Branch name contains a control character")
        if character in _INVALID_BRANCH_CHARACTERS:
            raise ValueError("Branch name contains an invalid character")

    components = branch.split("/")
    for component in components:
        if not component:
            raise ValueError("Branch name contains an empty component")
        if component.startswith("."):
            raise ValueError("Branch components must not start with a dot")
        if component.casefold().endswith(".lock"):
            raise ValueError("Branch components must not end with '.lock'")

    return branch


def validate_subdirectory(subdirectory: str) -> str:
    """Validate a repository-relative POSIX directory path."""
    if not isinstance(subdirectory, str) or not subdirectory:
        raise ValueError("Subdirectory must not be empty")

    if subdirectory.startswith("/"):
        raise ValueError("Subdirectory must be relative")

    if "\\" in subdirectory:
        raise ValueError("Subdirectory must use POSIX '/' separators")

    if "\x00" in subdirectory:
        raise ValueError("Subdirectory contains a NUL character")

    components = subdirectory.split("/")

    if any(component in ("", ".", "..") for component in components):
        raise ValueError("Subdirectory contains an invalid path component")

    if any(
        ord(character) < 32 or ord(character) == 127
        for character in subdirectory
    ):
        raise ValueError("Subdirectory contains a control character")

    return subdirectory


def parse_repository_reference(
    repository_url: str,
    branch: str | None = None,
    subdirectory: str | None = None,
) -> GitHubRepositoryRef:
    """Parse and validate a canonical public GitHub repository URL.

    Branch and subdirectory are separate optional inputs to avoid ambiguity
    when branch names themselves contain slashes.
    """
    if not isinstance(repository_url, str) or not repository_url:
        raise ValueError("Repository URL must not be empty")

    try:
        parsed = urlsplit(repository_url)
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Repository URL is malformed") from exc

    if parsed.scheme.casefold() != "https":
        raise ValueError("Only HTTPS GitHub repository URLs are supported")

    if hostname is None or hostname.casefold() != "github.com":
        raise ValueError("Only github.com repository URLs are supported")

    if parsed.username is not None or parsed.password is not None:
        raise ValueError("Embedded URL credentials are not permitted")

    if port is not None:
        raise ValueError("Explicit URL ports are not permitted")

    if parsed.query or parsed.fragment:
        raise ValueError("Repository URL must not contain a query or fragment")

    if "%" in parsed.path:
        raise ValueError("Percent-encoded repository paths are not supported")

    path = parsed.path
    if path.endswith("/"):
        path = path[:-1]

    components = path.split("/")

    if len(components) != 3 or components[0] != "":
        raise ValueError(
            "Expected a repository URL in the form "
            "https://github.com/owner/repository"
        )

    owner, repository = components[1], components[2]

    if not _OWNER_PATTERN.fullmatch(owner):
        raise ValueError("GitHub owner name is invalid")

    if repository.casefold().endswith(".git"):
        repository = repository[:-4]

    if (
        not _REPOSITORY_PATTERN.fullmatch(repository)
        or repository in (".", "..")
        or repository.endswith(".")
        or ".." in repository
    ):
        raise ValueError("GitHub repository name is invalid")

    validated_branch = (
        validate_branch_name(branch) if branch is not None else None
    )
    validated_subdirectory = (
        validate_subdirectory(subdirectory)
        if subdirectory is not None
        else None
    )

    return GitHubRepositoryRef(
        owner=owner,
        repository=repository,
        branch=validated_branch,
        subdirectory=validated_subdirectory,
    )
