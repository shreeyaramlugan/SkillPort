"""Unit tests for GitHub repository-reference validation."""

import unittest

from skillport.github.repository import (
    GitHubRepositoryRef,
    parse_repository_reference,
    validate_branch_name,
    validate_subdirectory,
)


class RepositoryURLTests(unittest.TestCase):

    def test_basic_repository_url(self):
        result = parse_repository_reference(
            "https://github.com/anthropics/skills"
        )
        self.assertEqual(
            result,
            GitHubRepositoryRef("anthropics", "skills"),
        )

    def test_git_suffix_is_removed(self):
        result = parse_repository_reference(
            "https://github.com/anthropics/skills.git"
        )
        self.assertEqual(result.repository, "skills")

    def test_trailing_slash_is_accepted(self):
        result = parse_repository_reference(
            "https://github.com/anthropics/skills/"
        )
        self.assertEqual(result.repository, "skills")

    def test_owner_and_repository_case_are_preserved(self):
        result = parse_repository_reference(
            "https://github.com/Anthropics/Skills"
        )
        self.assertEqual(result.owner, "Anthropics")
        self.assertEqual(result.repository, "Skills")

    def test_optional_branch_and_subdirectory(self):
        result = parse_repository_reference(
            "https://github.com/anthropics/skills",
            branch="feature/security-review",
            subdirectory="skills/example",
        )
        self.assertEqual(result.branch, "feature/security-review")
        self.assertEqual(result.subdirectory, "skills/example")

    def test_empty_url_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference("")

    def test_non_string_url_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference(None)

    def test_http_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference(
                "http://github.com/anthropics/skills"
            )

    def test_lookalike_host_is_rejected(self):
        invalid_urls = (
            "https://github.com.example.com/owner/repo",
            "https://notgithub.com/owner/repo",
            "https://example.com/owner/repo",
        )
        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    parse_repository_reference(url)

    def test_credentials_are_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference(
                "https://user:password@github.com/owner/repo"
            )

    def test_explicit_port_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference(
                "https://github.com:443/owner/repo"
            )

    def test_query_string_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference(
                "https://github.com/owner/repo?tab=readme"
            )

    def test_fragment_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference(
                "https://github.com/owner/repo#readme"
            )

    def test_file_specific_url_is_rejected(self):
        invalid_urls = (
            "https://github.com/owner/repo/tree/main",
            "https://github.com/owner/repo/blob/main/SKILL.md",
            "https://github.com/owner/repo/releases",
        )
        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    parse_repository_reference(url)

    def test_encoded_repository_path_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_repository_reference(
                "https://github.com/owner/re%70o"
            )

    def test_missing_owner_or_repository_is_rejected(self):
        invalid_urls = (
            "https://github.com/owner",
            "https://github.com/",
            "https://github.com//repo",
        )
        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    parse_repository_reference(url)

    def test_invalid_owner_is_rejected(self):
        invalid_urls = (
            "https://github.com/-owner/repo",
            "https://github.com/owner-/repo",
            "https://github.com/" + ("a" * 40) + "/repo",
        )
        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    parse_repository_reference(url)

    def test_invalid_repository_name_is_rejected(self):
        invalid_urls = (
            "https://github.com/owner/.",
            "https://github.com/owner/..",
            "https://github.com/owner/repo.",
            "https://github.com/owner/repo..name",
        )
        for url in invalid_urls:
            with self.subTest(url=url):
                with self.assertRaises(ValueError):
                    parse_repository_reference(url)


class BranchValidationTests(unittest.TestCase):

    def test_simple_branch_is_accepted(self):
        self.assertEqual(validate_branch_name("main"), "main")

    def test_nested_branch_is_accepted(self):
        branch = "feature/security-review"
        self.assertEqual(validate_branch_name(branch), branch)

    def test_branch_with_dot_and_hyphen_is_accepted(self):
        branch = "release/v1.2-fix"
        self.assertEqual(validate_branch_name(branch), branch)

    def test_empty_branch_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_branch_name("")

    def test_invalid_branch_sequences_are_rejected(self):
        invalid_branches = (
            "@",
            "/main",
            "main/",
            "main//fix",
            "main..fix",
            "main@{1}",
            ".hidden",
            "feature/.hidden",
            "main.lock",
            "main.",
            "feature/name with spaces",
            "feature\\name",
            "feature?name",
        )
        for branch in invalid_branches:
            with self.subTest(branch=branch):
                with self.assertRaises(ValueError):
                    validate_branch_name(branch)


class SubdirectoryValidationTests(unittest.TestCase):

    def test_simple_subdirectory_is_accepted(self):
        self.assertEqual(
            validate_subdirectory("skills/example"),
            "skills/example",
        )

    def test_nested_subdirectory_is_accepted(self):
        path = "skills/example/references"
        self.assertEqual(validate_subdirectory(path), path)

    def test_spaces_in_directory_names_are_preserved(self):
        path = "skills/my example/resources"
        self.assertEqual(validate_subdirectory(path), path)

    def test_empty_subdirectory_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_subdirectory("")

    def test_absolute_path_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_subdirectory("/skills/example")

    def test_traversal_and_invalid_components_are_rejected(self):
        invalid_paths = (
            "../outside",
            "skills/../outside",
            "./skills",
            "skills//example",
            "skills/",
        )
        for path in invalid_paths:
            with self.subTest(path=path):
                with self.assertRaises(ValueError):
                    validate_subdirectory(path)

    def test_windows_separator_is_rejected(self):
        with self.assertRaises(ValueError):
            validate_subdirectory(r"skills\example")


if __name__ == "__main__":
    unittest.main()
