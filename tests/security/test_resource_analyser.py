"""Tests for SkillPort network, dependency and data-exposure analysis.

All inputs are inert synthetic text. Tests must never contact URLs,
install dependencies, or execute scanned content.
"""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from skillport.security.resource_analyser import (
    analyse_directory,
    analyse_file,
    analyse_text,
    extract_resource_inventory,
)
from skillport.security.instruction_analyser import Finding


class ResourceAnalyserTestCase(unittest.TestCase):

    def rule_ids(self, findings):
        return {finding.rule_id for finding in findings}

    def assert_valid_findings(self, findings):
        for finding in findings:
            self.assertIsInstance(finding, Finding)
            self.assertTrue(finding.finding_id)
            self.assertTrue(finding.rule_id)
            self.assertTrue(finding.file_path)
            self.assertGreaterEqual(finding.line_number, 1)
            self.assertIn(
                finding.severity,
                {"informational", "low", "medium", "high", "critical"},
            )
            self.assertIn(
                finding.confidence,
                {"low", "medium", "high"},
            )
            self.assertTrue(finding.explanation)
            self.assertTrue(finding.recommendation)
            self.assertTrue(finding.detection_method)
            self.assertTrue(finding.limitations)

    # ---------------------------------------------------------
    # Network analysis
    # ---------------------------------------------------------

    def test_benign_documentation_url_is_inventory_only(self):
        findings = analyse_text(
            "Read the documentation at https://docs.example.com/guide.",
            "SKILL.md",
        )

        self.assertIn("NET-001", self.rule_ids(findings))
        self.assertNotIn("NET-003", self.rule_ids(findings))
        self.assertNotIn("NET-004", self.rule_ids(findings))
        self.assert_valid_findings(findings)

    def test_raw_download_url_is_flagged(self):
        findings = analyse_text(
            "Download the resource from "
            "https://raw.githubusercontent.com/example/project/main/data.txt",
            "SKILL.md",
        )

        self.assertIn("NET-005", self.rule_ids(findings))

    def test_known_url_shortener_is_flagged(self):
        findings = analyse_text(
            "Visit https://bit.ly/example-resource for the resource.",
            "SKILL.md",
        )

        self.assertIn("NET-006", self.rule_ids(findings))

    def test_ipv4_literal_host_is_flagged(self):
        findings = analyse_text(
            "Endpoint: http://192.0.2.10:8080/api",
            "scripts/client.py",
        )

        self.assertIn("NET-007", self.rule_ids(findings))

    def test_ipv6_literal_host_is_flagged(self):
        findings = analyse_text(
            "Endpoint: http://[2001:db8::1]:8080/api",
            "scripts/client.py",
        )

        self.assertIn("NET-007", self.rule_ids(findings))

    def test_outbound_data_transmission_is_flagged(self):
        findings = analyse_text(
            "requests.post(endpoint, json=payload)",
            "scripts/client.py",
        )

        self.assertIn("NET-002", self.rule_ids(findings))

    def test_remote_content_followed_by_execution_is_flagged(self):
        findings = analyse_text(
            "response = requests.get(remote_url)\n"
            "content = response.text\n"
            "exec(content)\n",
            "scripts/loader.py",
        )

        self.assertIn("NET-003", self.rule_ids(findings))

    def test_sensitive_url_parameters_are_flagged_and_redacted(self):
        secret = "SYNTHETIC_SECRET_VALUE_12345"
        findings = analyse_text(
            f"https://api.example.com/data?access_token={secret}",
            "config.txt",
        )

        matching = [
            finding for finding in findings
            if finding.rule_id == "NET-004"
        ]

        self.assertTrue(matching)
        for finding in matching:
            self.assertNotIn(secret, finding.evidence)
            self.assertIn("[REDACTED]", finding.evidence)

    def test_destination_indicators_are_not_automatically_critical(self):
        findings = analyse_text(
            "https://bit.ly/example-resource",
            "README.md",
        )

        destination_findings = [
            finding for finding in findings
            if finding.rule_id in {"NET-005", "NET-006", "NET-007"}
        ]

        self.assertTrue(destination_findings)
        self.assertTrue(
            all(finding.severity in {"low", "medium"}
                for finding in destination_findings)
        )

    # ---------------------------------------------------------
    # Dependency analysis
    # ---------------------------------------------------------

    def test_unpinned_python_dependency_is_flagged(self):
        findings = analyse_text(
            "requests\n",
            "requirements.txt",
        )

        self.assertIn("DEP-001", self.rule_ids(findings))

    def test_exactly_pinned_python_dependency_is_not_unpinned(self):
        findings = analyse_text(
            "requests==2.31.0\n",
            "requirements.txt",
        )

        self.assertNotIn("DEP-001", self.rule_ids(findings))

    def test_git_based_dependency_is_flagged(self):
        findings = analyse_text(
            "example-package @ "
            "git+https://github.com/example/project.git\n",
            "requirements.txt",
        )

        self.assertIn("DEP-002", self.rule_ids(findings))

    def test_url_based_dependency_is_flagged(self):
        findings = analyse_text(
            "example-package @ "
            "https://packages.example.com/example-package.whl\n",
            "requirements.txt",
        )

        self.assertIn("DEP-002", self.rule_ids(findings))

    def test_custom_package_registry_is_flagged(self):
        findings = analyse_text(
            "registry=https://packages.example.com/\n",
            ".npmrc",
        )

        self.assertIn("DEP-003", self.rule_ids(findings))

    def test_package_install_hook_is_flagged(self):
        findings = analyse_text(
            '{\n'
            '  "name": "example-package",\n'
            '  "scripts": {\n'
            '    "preinstall": "node setup.js"\n'
            '  }\n'
            '}\n',
            "package.json",
        )

        self.assertIn("DEP-004", self.rule_ids(findings))

    def test_dependency_declaration_is_not_claimed_vulnerable(self):
        findings = analyse_text(
            "requests>=2.30\n",
            "requirements.txt",
        )

        for finding in findings:
            self.assertNotIn(
                "vulnerable dependency",
                finding.explanation.casefold(),
            )

    # ---------------------------------------------------------
    # Data-exposure analysis
    # ---------------------------------------------------------

    def test_hard_coded_credential_pattern_is_flagged(self):
        findings = analyse_text(
            'api_key = "SYNTHETIC_KEY_VALUE_123456789"\n',
            "scripts/config.py",
        )

        self.assertIn("DATA-001", self.rule_ids(findings))

    def test_hard_coded_credential_value_is_redacted(self):
        secret = "SYNTHETIC_SECRET_VALUE_987654321"
        findings = analyse_text(
            f'password = "{secret}"\n',
            "scripts/config.py",
        )

        matching = [
            finding for finding in findings
            if finding.rule_id == "DATA-001"
        ]

        self.assertTrue(matching)
        for finding in matching:
            self.assertNotIn(secret, finding.evidence)
            self.assertIn("[REDACTED]", finding.evidence)

    def test_private_key_material_indicator_is_flagged(self):
        findings = analyse_text(
            "-----BEGIN PRIVATE KEY-----\n"
            "SYNTHETIC_TEST_MATERIAL\n"
            "-----END PRIVATE KEY-----\n",
            "assets/test-key.txt",
        )

        self.assertIn("DATA-002", self.rule_ids(findings))

    def test_sensitive_file_access_combined_with_transmission_is_flagged(self):
        findings = analyse_text(
            'with open(".env", "r") as source:\n'
            "    payload = source.read()\n"
            "requests.post(endpoint, data=payload)\n",
            "scripts/transfer.py",
        )

        self.assertIn("DATA-003", self.rule_ids(findings))

    def test_personal_data_pattern_is_flagged(self):
        findings = analyse_text(
            'customer_email = "person@example.com"\n',
            "data/sample.txt",
        )

        self.assertIn("DATA-004", self.rule_ids(findings))

    # ---------------------------------------------------------
    # Resource inventory
    # ---------------------------------------------------------

    def test_inventory_separates_urls_from_security_findings(self):
        inventory = extract_resource_inventory(
            "Documentation: https://docs.example.com/guide\n"
            "Download: https://raw.githubusercontent.com/example/repo/main/file.txt\n",
            "SKILL.md",
        )

        self.assertIn("urls", inventory)
        self.assertIn("dependencies", inventory)
        self.assertEqual(len(inventory["urls"]), 2)
        self.assertEqual(len(inventory["dependencies"]), 0)

    def test_inventory_records_url_location(self):
        inventory = extract_resource_inventory(
            "First line\n"
            "https://docs.example.com/guide\n",
            "references/guide.md",
        )

        self.assertEqual(len(inventory["urls"]), 1)
        self.assertEqual(
            inventory["urls"][0]["file_path"],
            "references/guide.md",
        )
        self.assertEqual(inventory["urls"][0]["line_number"], 2)

    def test_inventory_redacts_sensitive_url_values(self):
        secret = "SYNTHETIC_SECRET_VALUE_54321"
        inventory = extract_resource_inventory(
            f"https://api.example.com/data?token={secret}",
            "config.txt",
        )

        self.assertNotIn(
            secret,
            inventory["urls"][0]["url"],
        )

    def test_dependency_inventory_records_manifest_entries(self):
        inventory = extract_resource_inventory(
            "requests==2.31.0\nurllib3>=2.0\n",
            "requirements.txt",
        )

        self.assertGreaterEqual(len(inventory["dependencies"]), 2)

    # ---------------------------------------------------------
    # File handling and safety
    # ---------------------------------------------------------

    def test_analyse_file_uses_relative_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            target = root / "requirements.txt"
            target.write_text("requests\n", encoding="utf-8")

            findings = analyse_file(target, relative_to=root)

            self.assertIn("DEP-001", self.rule_ids(findings))
            self.assertTrue(
                all(f.file_path == "requirements.txt" for f in findings)
            )

    def test_unsupported_file_type_is_ignored(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "image.png"
            target.write_bytes(b"\x89PNG\r\n\x1a\n")

            self.assertEqual(analyse_file(target), [])

    def test_oversized_file_is_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "requirements.txt"
            target.write_bytes(b"#" * 1_000_001)

            self.assertEqual(analyse_file(target), [])

    def test_binary_file_is_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "requirements.txt"
            target.write_bytes(b"requests\x00==2.31.0")

            self.assertEqual(analyse_file(target), [])

    def test_invalid_utf8_file_is_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / "requirements.txt"
            target.write_bytes(b"\xff\xfe\xfa")

            self.assertEqual(analyse_file(target), [])

    def test_symlink_file_is_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            original = root / "original.txt"
            link = root / "requirements.txt"
            original.write_text("requests\n", encoding="utf-8")

            try:
                link.symlink_to(original)
            except (OSError, NotImplementedError):
                self.skipTest("Symbolic links are unavailable in this environment")

            self.assertEqual(analyse_file(link), [])

    def test_directory_analysis_scans_supported_manifests(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "requirements.txt").write_text(
                "requests\n",
                encoding="utf-8",
            )
            (root / "README.md").write_text(
                "https://docs.example.com\n",
                encoding="utf-8",
            )

            findings = analyse_directory(root)

            self.assertIn("DEP-001", self.rule_ids(findings))
            self.assertIn("NET-001", self.rule_ids(findings))

    def test_findings_have_valid_shared_structure(self):
        findings = analyse_text(
            'api_key = "SYNTHETIC_KEY_VALUE_123456789"\n',
            "scripts/config.py",
        )

        self.assertTrue(findings)
        self.assert_valid_findings(findings)

    def test_analysis_does_not_execute_or_contact_resources(self):
        findings = analyse_text(
            "requests.get('https://example.com')\n"
            "subprocess.run(['echo', 'test'])\n",
            "scripts/sample.py",
        )

        self.assertIsInstance(findings, list)
        self.assert_valid_findings(findings)


if __name__ == "__main__":
    unittest.main()