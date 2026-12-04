import tempfile
import unittest
from pathlib import Path

from skillport.security.script_analyser import (
    SCRIPT_EXTENSIONS,
    analyse_directory,
    analyse_file,
    analyse_text,
    severity_score,
)


class ScriptAnalyserBehaviourTests(unittest.TestCase):

    def test_dynamic_execution_is_detected(self):
        findings = analyse_text('exec(user_supplied_code)', 'sample.py')
        self.assertIn("SCR-001", [item.rule_id for item in findings])

    def test_shell_process_execution_is_detected(self):
        findings = analyse_text(
            'subprocess.run(command, shell=True)',
            'sample.py',
        )
        self.assertIn("SCR-002", [item.rule_id for item in findings])

    def test_destructive_file_operation_is_detected(self):
        findings = analyse_text('os.remove(target)', 'sample.py')
        self.assertIn("SCR-003", [item.rule_id for item in findings])

    def test_sensitive_file_access_requires_access_context(self):
        findings = analyse_text(
            'open("/home/user/.ssh/id_rsa").read()',
            'sample.py',
        )
        self.assertIn("SCR-004", [item.rule_id for item in findings])

    def test_sensitive_filename_without_access_context_is_not_flagged(self):
        findings = analyse_text(
            'message = "The file is named credentials.json"',
            'sample.py',
        )
        self.assertNotIn("SCR-004", [item.rule_id for item in findings])

    def test_ordinary_javascript_function_is_not_dynamic_execution(self):
        findings = analyse_text(
            'function calculate_total(items) { return items.length; }',
            'sample.js',
        )
        self.assertNotIn("SCR-001", [item.rule_id for item in findings])

    def test_javascript_new_function_is_detected(self):
        findings = analyse_text(
            'const handler = new Function("return 1")',
            'sample.js',
        )
        self.assertIn("SCR-001", [item.rule_id for item in findings])

    def test_path_read_text_sensitive_file_access_is_detected(self):
        findings = analyse_text(
            'secret = Path(".env").read_text()',
            'sample.py',
        )
        self.assertIn("SCR-004", [item.rule_id for item in findings])

    def test_persistence_pattern_is_detected(self):
        findings = analyse_text(
            'subprocess.run("schtasks /Create ...")',
            'sample.py',
        )
        self.assertIn("SCR-005", [item.rule_id for item in findings])

    def test_remote_content_and_execution_are_correlated(self):
        text = (
            'response = requests.get(url)\n'
            'exec(response.text)\n'
        )
        findings = analyse_text(text, 'sample.py')
        self.assertIn("SCR-006", [item.rule_id for item in findings])

    def test_remote_content_without_execution_is_not_scr006(self):
        text = 'response = requests.get(url)\nprint(response.text)\n'
        findings = analyse_text(text, 'sample.py')
        self.assertNotIn("SCR-006", [item.rule_id for item in findings])

    def test_execution_far_from_remote_retrieval_is_not_correlated(self):
        lines = ['response = requests.get(url)']
        lines.extend(['value = 1'] * 9)
        lines.append('exec(local_code)')
        findings = analyse_text('\n'.join(lines), 'sample.py')
        self.assertNotIn("SCR-006", [item.rule_id for item in findings])

    def test_encoded_content_pattern_is_detected(self):
        findings = analyse_text(
            'payload = base64.b64decode(value)',
            'sample.py',
        )
        self.assertIn("SCR-007", [item.rule_id for item in findings])

    def test_comment_only_lines_are_ignored(self):
        findings = analyse_text(
            '# exec(user_input)\n'
            '# subprocess.run(command)\n',
            'sample.py',
        )
        self.assertEqual([], findings)

    def test_contextual_match_has_low_confidence(self):
        findings = analyse_text(
            'For example, exec(user_input) is a dangerous pattern.',
            'sample.py',
        )
        self.assertTrue(findings)
        self.assertTrue(all(item.confidence == "low" for item in findings))

    def test_non_script_extension_is_ignored(self):
        findings = analyse_text(
            'exec(user_input)',
            'sample.md',
        )
        self.assertEqual([], findings)

    def test_finding_ids_are_stable(self):
        text = 'exec(user_input)\n'
        first = analyse_text(text, 'sample.py')
        second = analyse_text(text, 'sample.py')
        self.assertEqual(
            [item.finding_id for item in first],
            [item.finding_id for item in second],
        )

    def test_finding_contains_shared_reporting_fields(self):
        findings = analyse_text('exec(user_input)', 'sample.py')
        self.assertTrue(findings)
        finding = findings[0]

        for field in (
            "finding_id",
            "rule_id",
            "category",
            "severity",
            "confidence",
            "file_path",
            "line_number",
            "evidence",
            "explanation",
            "impact",
            "recommendation",
            "detection_method",
            "limitations",
        ):
            self.assertTrue(getattr(finding, field))

    def test_scanner_does_not_execute_scanned_text(self):
        with tempfile.TemporaryDirectory() as temporary:
            marker = Path(temporary) / "should_not_exist.txt"
            source = (
                "exec(\"from pathlib import Path; "
                f"Path(r'{marker}').write_text('executed')\")"
            )

            findings = analyse_text(source, "untrusted.py")

            self.assertTrue(findings)
            self.assertFalse(marker.exists())

    def test_oversized_script_is_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "large.py"
            path.write_bytes(b"#" + (b"a" * 1_000_000))
            self.assertEqual([], analyse_file(path))

    def test_binary_script_is_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "binary.py"
            path.write_bytes(b"exec(user_input)\x00binary")
            self.assertEqual([], analyse_file(path))

    def test_invalid_utf8_script_is_skipped(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "invalid.py"
            path.write_bytes(b"\xff\xfe\xfa")
            self.assertEqual([], analyse_file(path))

    def test_directory_scan_is_recursive(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            nested = root / "scripts"
            nested.mkdir()
            (nested / "check.py").write_text(
                "exec(user_input)",
                encoding="utf-8",
            )
            (nested / "notes.md").write_text(
                "exec(user_input)",
                encoding="utf-8",
            )

            findings = analyse_directory(root)

            self.assertEqual(1, len(findings))
            self.assertEqual("SCR-001", findings[0].rule_id)
            self.assertEqual("scripts/check.py", findings[0].file_path.replace("\\", "/"))

    def test_directory_scan_rejects_non_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "file.py"
            path.write_text("print('hello')", encoding="utf-8")

            with self.assertRaises(NotADirectoryError):
                analyse_directory(path)

    def test_severity_score_returns_highest_severity(self):
        findings = analyse_text(
            'response = requests.get(url)\nexec(response.text)',
            'sample.py',
        )
        self.assertEqual(4, severity_score(findings))

    def test_empty_findings_have_zero_severity(self):
        self.assertEqual(0, severity_score([]))

    def test_script_extension_inventory_contains_expected_types(self):
        for extension in (".py", ".js", ".ts", ".sh", ".ps1"):
            self.assertIn(extension, SCRIPT_EXTENSIONS)


if __name__ == "__main__":
    unittest.main()