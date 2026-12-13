"""Unit tests for the unauthenticated GitHub API client."""

from __future__ import annotations

import base64
import json
import unittest
from io import BytesIO
from urllib.error import HTTPError, URLError
from urllib.request import Request

from skillport.github.client import (
    GitHubAPIError,
    GitHubClient,
    GitHubFile,
    GitHubRepositoryMetadata,
    GitHubRepositoryTree,
    _RejectRedirectHandler,
)
from skillport.github.repository import GitHubRepositoryRef


class FakeResponse(BytesIO):
    """Minimal context-manager-compatible HTTP response."""

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
        return False


class FakeOpener:
    """Return predetermined responses without making network requests."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def open(self, request, timeout):
        self.requests.append((request, timeout))

        if not self.responses:
            raise AssertionError("Unexpected additional HTTP request")

        response = self.responses.pop(0)

        if isinstance(response, Exception):
            raise response

        return response


def response(payload):
    return FakeResponse(json.dumps(payload).encode("utf-8"))


def repository_payload():
    return {
        "default_branch": "main",
        "html_url": "https://github.com/example/project",
        "description": "Test repository",
    }


def branch_payload(sha="commit123"):
    return {"commit": {"sha": sha}}


class GitHubClientConfigurationTests(unittest.TestCase):
    def test_invalid_timeout_is_rejected(self):
        with self.assertRaises(ValueError):
            GitHubClient(timeout=0)

    def test_invalid_response_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            GitHubClient(max_response_bytes=0)

    def test_invalid_file_limit_is_rejected(self):
        with self.assertRaises(ValueError):
            GitHubClient(max_file_bytes=0)


class GitHubMetadataTests(unittest.TestCase):
    def test_repository_metadata_is_parsed(self):
        opener = FakeOpener([response(repository_payload())])
        client = GitHubClient(opener=opener)

        result = client.get_repository(
            GitHubRepositoryRef("example", "project")
        )

        self.assertIsInstance(result, GitHubRepositoryMetadata)
        self.assertEqual(result.owner, "example")
        self.assertEqual(result.repository, "project")
        self.assertEqual(result.default_branch, "main")
        self.assertEqual(result.description, "Test repository")

    def test_request_uses_fixed_github_api_host(self):
        opener = FakeOpener([response(repository_payload())])
        client = GitHubClient(opener=opener)

        client.get_repository(
            GitHubRepositoryRef("example", "project")
        )

        request, timeout = opener.requests[0]

        self.assertEqual(
            request.full_url,
            "https://api.github.com/repos/example/project",
        )
        self.assertEqual(timeout, 15)

    def test_request_has_expected_headers_and_no_authorization(self):
        opener = FakeOpener([response(repository_payload())])
        client = GitHubClient(opener=opener)

        client.get_repository(
            GitHubRepositoryRef("example", "project")
        )

        request, _ = opener.requests[0]

        self.assertEqual(
            request.get_header("Accept"),
            "application/vnd.github+json",
        )
        self.assertEqual(request.get_header("User-agent"), "SkillPort")
        self.assertIsNone(request.get_header("Authorization"))

    def test_missing_default_branch_is_rejected(self):
        opener = FakeOpener([
            response({
                "html_url": "https://github.com/example/project"
            })
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )

    def test_invalid_default_branch_is_rejected(self):
        opener = FakeOpener([
            response({
                "default_branch": "../invalid",
                "html_url": "https://github.com/example/project",
            })
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )


class GitHubTreeTests(unittest.TestCase):
    def test_recursive_tree_uses_default_branch(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({
                "tree": [
                    {
                        "path": "skills/demo/SKILL.md",
                        "mode": "100644",
                        "type": "blob",
                        "sha": "file123",
                        "size": 120,
                    }
                ],
                "truncated": False,
            }),
        ])
        client = GitHubClient(opener=opener)

        result = client.get_tree(
            GitHubRepositoryRef("example", "project")
        )

        self.assertIsInstance(result, GitHubRepositoryTree)
        self.assertEqual(result.branch, "main")
        self.assertEqual(result.commit_sha, "commit123")
        self.assertFalse(result.truncated)
        self.assertEqual(len(result.entries), 1)
        self.assertEqual(
            result.entries[0].path,
            "skills/demo/SKILL.md",
        )

    def test_explicit_nested_branch_is_used(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({"tree": [], "truncated": False}),
        ])
        client = GitHubClient(opener=opener)

        result = client.get_tree(
            GitHubRepositoryRef(
                "example",
                "project",
                branch="feature/new-layout",
            )
        )

        self.assertEqual(result.branch, "feature/new-layout")

        branch_request, _ = opener.requests[1]
        self.assertIn(
            "feature%2Fnew-layout",
            branch_request.full_url,
        )

    def test_tree_truncation_is_preserved(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({"tree": [], "truncated": True}),
        ])
        client = GitHubClient(opener=opener)

        result = client.get_tree(
            GitHubRepositoryRef("example", "project")
        )

        self.assertTrue(result.truncated)

    def test_missing_tree_truncation_flag_is_rejected(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({"tree": []}),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_tree(
                GitHubRepositoryRef("example", "project")
            )

    def test_tree_request_uses_recursive_parameter(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({"tree": [], "truncated": False}),
        ])
        client = GitHubClient(opener=opener)

        client.get_tree(
            GitHubRepositoryRef("example", "project")
        )

        tree_request, _ = opener.requests[2]
        self.assertIn("recursive=1", tree_request.full_url)

    def test_missing_commit_sha_is_rejected(self):
        opener = FakeOpener([
            response(repository_payload()),
            response({"commit": {}}),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_tree(
                GitHubRepositoryRef("example", "project")
            )

    def test_malformed_tree_entry_is_rejected(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({
                "tree": [{
                    "path": "README.md",
                    "mode": "100644",
                    "type": "blob",
                    "sha": None,
                    "size": 10,
                }],
                "truncated": False,
            }),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_tree(
                GitHubRepositoryRef("example", "project")
            )

    def test_negative_tree_entry_size_is_rejected(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({
                "tree": [{
                    "path": "README.md",
                    "mode": "100644",
                    "type": "blob",
                    "sha": "file123",
                    "size": -1,
                }],
                "truncated": False,
            }),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_tree(
                GitHubRepositoryRef("example", "project")
            )

    def test_invalid_tree_structure_is_rejected(self):
        opener = FakeOpener([
            response(repository_payload()),
            response(branch_payload()),
            response({"tree": "not-a-list", "truncated": False}),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_tree(
                GitHubRepositoryRef("example", "project")
            )


class GitHubFileTests(unittest.TestCase):
    def test_file_content_is_decoded(self):
        content = b"# Example Skill\n\nInstructions."
        encoded = base64.b64encode(content).decode("ascii")

        opener = FakeOpener([
            response(repository_payload()),
            response({
                "type": "file",
                "encoding": "base64",
                "content": encoded,
                "sha": "file123",
                "size": len(content),
            }),
        ])
        client = GitHubClient(opener=opener)

        result = client.get_file(
            GitHubRepositoryRef("example", "project"),
            "skills/demo/SKILL.md",
        )

        self.assertIsInstance(result, GitHubFile)
        self.assertEqual(result.content, content)
        self.assertEqual(result.size, len(content))
        self.assertEqual(result.sha, "file123")
        self.assertEqual(result.branch, "main")

    def test_file_request_uses_selected_branch(self):
        content = b"hello"
        encoded = base64.b64encode(content).decode("ascii")

        opener = FakeOpener([
            response(repository_payload()),
            response({
                "type": "file",
                "encoding": "base64",
                "content": encoded,
                "sha": "file123",
                "size": len(content),
            }),
        ])
        client = GitHubClient(opener=opener)

        client.get_file(
            GitHubRepositoryRef(
                "example",
                "project",
                branch="release/v1",
            ),
            "README.md",
        )

        file_request, _ = opener.requests[1]
        self.assertIn("ref=release%2Fv1", file_request.full_url)

    def test_directory_response_is_rejected(self):
        opener = FakeOpener([
            response(repository_payload()),
            response({"type": "dir"}),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_file(
                GitHubRepositoryRef("example", "project"),
                "skills",
            )

    def test_invalid_base64_is_rejected(self):
        opener = FakeOpener([
            response(repository_payload()),
            response({
                "type": "file",
                "encoding": "base64",
                "content": "not valid base64!",
                "sha": "file123",
                "size": 5,
            }),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_file(
                GitHubRepositoryRef("example", "project"),
                "README.md",
            )

    def test_file_size_mismatch_is_rejected(self):
        encoded = base64.b64encode(b"hello").decode("ascii")

        opener = FakeOpener([
            response(repository_payload()),
            response({
                "type": "file",
                "encoding": "base64",
                "content": encoded,
                "sha": "file123",
                "size": 99,
            }),
        ])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_file(
                GitHubRepositoryRef("example", "project"),
                "README.md",
            )

    def test_oversized_file_is_rejected(self):
        encoded = base64.b64encode(b"123456").decode("ascii")

        opener = FakeOpener([
            response(repository_payload()),
            response({
                "type": "file",
                "encoding": "base64",
                "content": encoded,
                "sha": "file123",
                "size": 6,
            }),
        ])
        client = GitHubClient(
            opener=opener,
            max_file_bytes=5,
        )

        with self.assertRaises(GitHubAPIError):
            client.get_file(
                GitHubRepositoryRef("example", "project"),
                "README.md",
            )

    def test_path_traversal_is_rejected_before_request(self):
        opener = FakeOpener([])
        client = GitHubClient(opener=opener)

        with self.assertRaises(ValueError):
            client.get_file(
                GitHubRepositoryRef("example", "project"),
                "../outside.txt",
            )

        self.assertEqual(opener.requests, [])


class GitHubErrorHandlingTests(unittest.TestCase):
    def test_http_error_preserves_status(self):
        error = HTTPError(
            "https://api.github.com/repos/example/project",
            404,
            "Not Found",
            {},
            BytesIO(b'{"message":"Not Found"}'),
        )
        opener = FakeOpener([error])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError) as context:
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )

        self.assertEqual(context.exception.status_code, 404)

    def test_rate_limit_information_is_preserved(self):
        headers = {
            "X-RateLimit-Remaining": "0",
            "X-RateLimit-Reset": "1790000000",
            "Retry-After": "60",
        }
        error = HTTPError(
            "https://api.github.com/repos/example/project",
            403,
            "Forbidden",
            headers,
            BytesIO(b'{"message":"API rate limit exceeded"}'),
        )
        opener = FakeOpener([error])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError) as context:
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )

        result = context.exception
        self.assertEqual(result.status_code, 403)
        self.assertEqual(result.rate_limit_remaining, 0)
        self.assertEqual(result.rate_limit_reset, 1790000000)
        self.assertEqual(result.retry_after, "60")
        self.assertIn("rate limit", str(result).casefold())

    def test_network_error_is_reported(self):
        opener = FakeOpener([URLError("connection failed")])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )

    def test_oversized_response_is_rejected(self):
        opener = FakeOpener([
            FakeResponse(b'{"payload":"123456789"}')
        ])
        client = GitHubClient(
            opener=opener,
            max_response_bytes=10,
        )

        with self.assertRaises(GitHubAPIError):
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )

    def test_invalid_json_is_rejected(self):
        opener = FakeOpener([FakeResponse(b"not-json")])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )

    def test_non_object_json_is_rejected(self):
        opener = FakeOpener([FakeResponse(b"[]")])
        client = GitHubClient(opener=opener)

        with self.assertRaises(GitHubAPIError):
            client.get_repository(
                GitHubRepositoryRef("example", "project")
            )


class GitHubRedirectTests(unittest.TestCase):
    def test_redirects_are_rejected(self):
        handler = _RejectRedirectHandler()
        request = Request(
            "https://api.github.com/repos/example/project"
        )

        with self.assertRaises(HTTPError):
            handler.redirect_request(
                request,
                None,
                302,
                "Found",
                {},
                "https://example.com/redirect",
            )


if __name__ == "__main__":
    unittest.main()
