"""Integrated static security assessment for SkillPort.

This module orchestrates the existing instruction, script and resource
analysers. Scanned content is always treated as untrusted data.

It never executes scanned code, contacts discovered URLs, installs
dependencies, or modifies the source Skill.
"""

from __future__ import annotations

import json
import uuid
from collections import Counter
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from . import instruction_analyser as instruction
from . import resource_analyser as resource
from . import script_analyser as script
from .instruction_analyser import Finding, MAX_FILE_BYTES, SEVERITY_ORDER


ASSESSMENT_VERSION = "0.1.0"

MODULES = ("instruction", "script", "resource")

CORRELATION_RULES = {
    "sensitive-data-exfiltration-indicators": {
        "description": (
            "Sensitive-file transmission and outbound data-transmission "
            "indicators occur in the same file."
        ),
        "rule_sets": ({"DATA-003"}, {"NET-002"}),
    },
    "instruction-driven-disclosure": {
        "description": (
            "Sensitive-information collection or disclosure instructions "
            "co-occur with outbound data-transmission indicators."
        ),
        "rule_sets": ({"INS-003", "INS-004"}, {"NET-002"}),
    },
    "remote-execution-chain": {
        "description": (
            "Script-level and resource-level remote-execution indicators "
            "occur in the same file."
        ),
        "rule_sets": ({"SCR-006"}, {"NET-003"}),
    },
    "installation-time-execution": {
        "description": (
            "A dependency installation hook co-occurs with a process "
            "execution indicator."
        ),
        "rule_sets": ({"DEP-004"}, {"SCR-002"}),
    },
}

SERIOUS_CORRELATIONS = {
    "sensitive-data-exfiltration-indicators",
    "remote-execution-chain",
}

ANALYSER_FUNCTIONS = {
    "instruction": instruction.analyse_directory,
    "script": script.analyse_directory,
    "resource": resource.analyse_directory,
}

MODULE_EXTENSIONS = {
    "instruction": {".md", ".txt", ".rst"},
    "script": set(script.SCRIPT_EXTENSIONS),
    "resource": set(resource.TEXT_EXTENSIONS),
}


def _relative_path(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.name


def _supported_by_module(path: Path, module: str) -> bool:
    """Mirror the public file-selection rules of each analyser."""
    if module == "resource":
        return (
            path.name.casefold() in resource.SPECIAL_FILENAMES
            or path.suffix.casefold() in resource.TEXT_EXTENSIONS
        )

    return path.suffix.casefold() in MODULE_EXTENSIONS[module]


def _preflight_file(path: Path) -> str:
    """Apply the analysers' bounded, non-executing read safeguards."""
    try:
        if path.is_symlink() or not path.is_file():
            return "not_regular_file"

        if path.stat().st_size > MAX_FILE_BYTES:
            return "oversized"

        with path.open("rb") as handle:
            raw = handle.read(MAX_FILE_BYTES + 1)

        if len(raw) > MAX_FILE_BYTES:
            return "oversized"

        if b"\x00" in raw:
            return "binary_or_nul_content"

        raw.decode("utf-8-sig")
        return "readable"

    except UnicodeDecodeError:
        return "invalid_utf8"
    except OSError:
        return "unreadable"


def _coverage_inventory(root: Path) -> dict[str, Any]:
    """Describe eligible files and preflight outcomes without claiming
    more coverage than can be established.
    """
    by_module: dict[str, dict[str, Any]] = {
        name: {
            "eligible_files": 0,
            "preflight_readable": 0,
            "skipped": {},
        }
        for name in MODULES
    }

    readable_paths: set[str] = set()
    eligible_paths: set[str] = set()
    unsupported_files = 0
    symlink_files_skipped = 0
    symlink_directories_skipped = 0
    traversal_errors: list[str] = []

    try:
        paths = sorted(root.rglob("*"))
        for path in paths:
            try:
                if path.is_symlink():
                    if path.is_dir():
                        symlink_directories_skipped += 1
                    else:
                        symlink_files_skipped += 1
                    continue

                if not path.is_file():
                    continue

                relative = _relative_path(path, root)
                eligible_modules = [
                    module for module in MODULES
                    if _supported_by_module(path, module)
                ]

                if not eligible_modules:
                    unsupported_files += 1
                    continue

                eligible_paths.add(relative)
                status = _preflight_file(path)

                if status == "readable":
                    readable_paths.add(relative)

                for module in eligible_modules:
                    record = by_module[module]
                    record["eligible_files"] += 1

                    if status == "readable":
                        record["preflight_readable"] += 1
                    else:
                        skipped = record["skipped"]
                        skipped[status] = skipped.get(status, 0) + 1

            except OSError as exc:
                traversal_errors.append(
                    f"{_relative_path(path, root)}: {type(exc).__name__}"
                )

    except OSError as exc:
        traversal_errors.append(f"Directory traversal: {type(exc).__name__}")

    return {
        "eligible_unique_files": len(eligible_paths),
        "preflight_readable_unique_files": len(readable_paths),
        "unsupported_regular_files": unsupported_files,
        "symlink_files_skipped": symlink_files_skipped,
        "symlink_directories_skipped": symlink_directories_skipped,
        "by_module": by_module,
        "traversal_errors": traversal_errors,
        "coverage_note": (
            "Preflight readability is an independent coverage estimate. "
            "The analysers perform their own bounded reads; this inventory "
            "does not prove that every preflight-readable file was consumed "
            "successfully by every analyser."
        ),
    }


def _finding_identity(finding: Finding) -> tuple[Any, ...]:
    """Use every field, including the original ID, for exact deduplication."""
    return tuple(asdict(finding).values())


def _normalise_findings(
    findings: Iterable[Finding],
) -> tuple[list[Finding], dict[str, Any]]:
    """Validate, deterministically order and remove exact duplicates only."""
    unique: dict[tuple[Any, ...], Finding] = {}
    duplicate_ids: list[str] = []
    invalid_records: list[str] = []

    for finding in findings:
        if not isinstance(finding, Finding):
            invalid_records.append(type(finding).__name__)
            continue

        identity = _finding_identity(finding)
        if identity in unique:
            duplicate_ids.append(finding.finding_id)
        else:
            unique[identity] = finding

    ordered = sorted(
        unique.values(),
        key=lambda item: (
            item.file_path.casefold(),
            item.line_number,
            item.rule_id,
            item.finding_id,
        ),
    )

    return ordered, {
        "exact_duplicates_removed": len(duplicate_ids),
        "duplicate_finding_ids": duplicate_ids,
        "invalid_records_ignored": invalid_records,
    }


def _correlate_findings(findings: list[Finding]) -> list[dict[str, Any]]:
    """Correlate compatible rule indicators within the same file."""
    by_file: dict[str, list[Finding]] = {}

    for finding in findings:
        by_file.setdefault(finding.file_path, []).append(finding)

    groups: list[dict[str, Any]] = []

    for correlation_id, definition in CORRELATION_RULES.items():
        left_rules, right_rules = definition["rule_sets"]

        for file_path, file_findings in sorted(by_file.items()):
            left = [
                item for item in file_findings
                if item.rule_id in left_rules
            ]
            right = [
                item for item in file_findings
                if item.rule_id in right_rules
            ]

            if not left or not right:
                continue

            supporting = sorted(
                {item.finding_id: item for item in left + right}.values(),
                key=lambda item: (
                    item.line_number,
                    item.rule_id,
                    item.finding_id,
                ),
            )

            groups.append({
                "correlation_id": correlation_id,
                "file_path": file_path,
                "description": definition["description"],
                "supporting_finding_ids": [
                    item.finding_id for item in supporting
                ],
                "supporting_rule_ids": sorted({
                    item.rule_id for item in supporting
                }),
                "confidence": (
                    "high"
                    if all(item.confidence == "high" for item in supporting)
                    else "medium"
                    if all(item.confidence in {"high", "medium"} for item in supporting)
                    else "low"
                ),
                "interpretation": (
                    "Related indicators were found in the same file. "
                    "This correlation is not proof of execution, data flow, "
                    "malicious intent or successful compromise."
                ),
            })

    return sorted(
        groups,
        key=lambda group: (
            group["correlation_id"],
            group["file_path"].casefold(),
            group["supporting_finding_ids"],
        ),
    )


def _classify_risk(
    findings: list[Finding],
    correlations: list[dict[str, Any]],
    coverage_complete: bool,
) -> dict[str, str]:
    """Apply the approved severity/confidence classification rules."""
    if not coverage_complete:
        return {
            "classification": "Inconclusive",
            "rationale": (
                "One or more eligible files could not be confidently "
                "preflighted, or an analyser did not complete. The available "
                "findings remain visible, but coverage is incomplete."
            ),
        }

    if not findings:
        return {
            "classification": "No findings detected",
            "rationale": (
                "No configured detection rules were triggered in the "
                "preflight-readable supported files. This is not a safety "
                "certification and does not establish that the Skill is safe."
            ),
        }

    high_confidence_serious_chain = any(
        group["correlation_id"] in SERIOUS_CORRELATIONS
        and group["confidence"] == "high"
        for group in correlations
    )

    if high_confidence_serious_chain:
        return {
            "classification": "Critical",
            "rationale": (
                "A high-confidence correlation links indicators associated "
                "with serious remote execution or sensitive-data exfiltration."
            ),
        }

    reliable_critical = [
        item for item in findings
        if item.severity == "critical"
        and item.confidence in {"medium", "high"}
    ]

    if reliable_critical:
        return {
            "classification": "Critical",
            "rationale": (
                "At least one critical-severity finding has medium or high "
                "confidence. Individual finding severities remain unchanged."
            ),
        }

    reliable_high = [
        item for item in findings
        if item.severity == "high"
        and item.confidence in {"medium", "high"}
    ]

    independent_high = {
        (item.file_path, item.rule_id)
        for item in reliable_high
    }

    if reliable_high and len(independent_high) >= 2:
        return {
            "classification": "High",
            "rationale": (
                "Multiple independent high-severity indicators with medium "
                "or high confidence were detected."
            ),
        }

    if reliable_high:
        return {
            "classification": "High",
            "rationale": (
                "At least one high-severity finding has medium or high "
                "confidence. Individual finding severities remain unchanged."
            ),
        }

    low_confidence_serious = [
        item for item in findings
        if item.severity in {"high", "critical"}
        and item.confidence == "low"
    ]

    if low_confidence_serious:
        return {
            "classification": "Medium",
            "rationale": (
                "High- or critical-severity indicators were detected, "
                "but their confidence is low. They remain visible for review "
                "and do not independently establish a high overall risk."
            ),
        }

    if any(item.severity == "medium" for item in findings):
        return {
            "classification": "Medium",
            "rationale": (
                "One or more medium-severity indicators were detected."
            ),
        }

    return {
        "classification": "Low",
        "rationale": (
            "Only low-severity or informational findings were detected."
        ),
    }

def _summarise_findings(findings: list[Finding]) -> dict[str, Any]:
    severity_counts = Counter(item.severity for item in findings)
    confidence_counts = Counter(item.confidence for item in findings)
    category_counts = Counter(item.category for item in findings)

    return {
        "total": len(findings),
        "by_severity": dict(sorted(severity_counts.items())),
        "by_confidence": dict(sorted(confidence_counts.items())),
        "by_category": dict(sorted(category_counts.items())),
    }


def run_assessment(skill_directory: str | Path) -> dict[str, Any]:
    """Run all three static analysers and return a JSON-compatible result."""
    root = Path(skill_directory).resolve()

    if not root.exists() or not root.is_dir():
        raise NotADirectoryError(str(root))

    coverage = _coverage_inventory(root)
    module_results: dict[str, dict[str, Any]] = {}
    all_findings: list[Finding] = []

    for module_name in MODULES:
        try:
            findings = ANALYSER_FUNCTIONS[module_name](root)
            module_results[module_name] = {
                "status": "completed",
                "finding_count": len(findings),
            }
            all_findings.extend(findings)
        except Exception as exc:
            module_results[module_name] = {
                "status": "failed",
                "error_type": type(exc).__name__,
            }

    normalised, deduplication = _normalise_findings(all_findings)
    correlations = _correlate_findings(normalised)

    skipped_count = sum(
        sum(module["skipped"].values())
        for module in coverage["by_module"].values()
    )
    module_failures = any(
        result["status"] != "completed"
        for result in module_results.values()
    )
    coverage_complete = (
        coverage["eligible_unique_files"] > 0
        and skipped_count == 0
        and coverage["symlink_files_skipped"] == 0
        and coverage["symlink_directories_skipped"] == 0
        and not coverage["traversal_errors"]
        and not module_failures
        and not deduplication["invalid_records_ignored"]
    )

    risk = _classify_risk(normalised, correlations, coverage_complete)

    resource_inventory: dict[str, list[dict[str, Any]]] = {
        "urls": [],
        "dependencies": [],
    }

    # Inventory extraction uses bounded, preflight-readable files only.
    # It does not request URLs or resolve/install dependencies.
    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        if not _supported_by_module(path, "resource"):
            continue
        if _preflight_file(path) != "readable":
            continue

        try:
            resolved_path = path.resolve()
            if not resolved_path.is_relative_to(root):
                continue

            with resolved_path.open("rb") as handle:
                raw = handle.read(MAX_FILE_BYTES + 1)

            if len(raw) > MAX_FILE_BYTES or b"\x00" in raw:
                continue

            text = raw.decode("utf-8-sig")
            display_path = _relative_path(resolved_path, root)
            inventory = resource.extract_resource_inventory(
                text,
                display_path,
            )
            resource_inventory["urls"].extend(inventory["urls"])

            for dependency in inventory["dependencies"]:
                safe_dependency = dict(dependency)

                for field in ("name", "version"):
                    value = safe_dependency.get(field)
                    if isinstance(value, str):
                        safe_dependency[field] = resource._safe_evidence(
                            value,
                            limit=500,
                        )

                resource_inventory["dependencies"].append(
                    safe_dependency
                )
        except (OSError, UnicodeDecodeError, RuntimeError, ValueError):
            continue

    resource_inventory["urls"].sort(
        key=lambda item: (
            str(item.get("file_path", "")).casefold(),
            int(item.get("line_number", 0)),
            str(item.get("url", "")),
        )
    )
    resource_inventory["dependencies"].sort(
        key=lambda item: (
            str(item.get("file_path", "")).casefold(),
            int(item.get("line_number", 0)),
            str(item.get("name", "")),
        )
    )

    timestamp = datetime.now(timezone.utc).isoformat()

    return {
        "schema_version": "1.0",
        "assessment": {
            "assessment_id": str(uuid.uuid4()),
            "timestamp_utc": timestamp,
            "assessment_version": ASSESSMENT_VERSION,
            "skill_directory": root.name,
            "status": (
                "completed"
                if coverage_complete
                else "completed_with_coverage_limitations"
            ),
            "static_only": True,
            "source_modified": False,
            "downloaded_code_executed": False,
            "external_urls_contacted": False,
            "dependencies_installed_or_resolved": False,
        },
        "modules": module_results,
        "coverage": coverage,
        "deduplication": deduplication,
        "summary": _summarise_findings(normalised),
        "risk": risk,
        "findings": [asdict(item) for item in normalised],
        "correlations": correlations,
        "resource_inventory": resource_inventory,
        "limitations": [
            "Detection is based on static pattern-based heuristics.",
            "False positives and false negatives are possible.",
            "A finding is an indicator, not proof of malicious behaviour.",
            "A clean result is not a guarantee of safety.",
            "Unsupported file formats are outside the analysers' coverage.",
            "Preflight readability is not proof of successful analyser consumption.",
            "Correlation is not proof of data flow or execution.",
            "Dependencies are inventoried but never resolved or installed.",
            "Discovered URLs are recorded but never contacted.",
            "No automatic approval or installation decision is made.",
        ],
    }


def assessment_to_json(
    assessment: dict[str, Any],
    *,
    indent: int = 2,
) -> str:
    """Serialise an assessment using standard JSON."""
    return json.dumps(
        assessment,
        indent=indent,
        ensure_ascii=False,
        sort_keys=True,
    )


def _md_text(value: Any) -> str:
    """Escape untrusted text for safe inclusion in Markdown prose."""
    text = str(value).replace("\r", " ").replace("\n", " ")
    text = text.replace("\\", "\\\\")
    for character in ("`", "*", "_", "{", "}", "[", "]", "(", ")", "#", "+", "-", ".", "!", "|", ">", "<"):
        text = text.replace(character, "\\" + character)
    return text


def _md_code(value: Any) -> str:
    """Render untrusted text in a code span using a safe delimiter."""
    text = str(value).replace("\r", " ").replace("\n", " ")
    longest = max(
        (len(match.group(0)) for match in __import__("re").finditer(r"`+", text)),
        default=0,
    )
    fence = "`" * (longest + 1)
    return f"{fence} {text} {fence}"

def render_markdown_report(assessment: dict[str, Any]) -> str:
    """Render a human-readable Markdown security report."""
    meta = assessment["assessment"]
    summary = assessment["summary"]
    risk = assessment["risk"]
    coverage = assessment["coverage"]

    lines = [
        "# SkillPort Integrated Security Assessment",
        "",
        f"**Assessment ID:** {_md_code(meta['assessment_id'])}  ",
        f"**Timestamp (UTC):** {_md_text(meta['timestamp_utc'])}  ",
        f"**Skill directory:** {_md_code(meta['skill_directory'])}  ",
        f"**Assessment version:** {_md_text(meta['assessment_version'])}  ",
        f"**Status:** {_md_text(meta['status'])}",
        "",
        "## Overall risk",
        "",
        f"**{_md_text(risk['classification'])}**",
        "",
        _md_text(risk["rationale"]),
        "",
        "## Assessment summary",
        "",
        f"- Total findings: {summary['total']}",
        f"- Correlation groups: {len(assessment['correlations'])}",
        f"- Eligible unique files: {coverage['eligible_unique_files']}",
        f"- Preflight-readable unique files: "
        f"{coverage['preflight_readable_unique_files']}",
        f"- Unsupported regular files: {coverage['unsupported_regular_files']}",
        f"- Symlink files skipped: {coverage['symlink_files_skipped']}",
        f"- Symlink directories skipped: {coverage['symlink_directories_skipped']}",
        "",
        "### Findings by severity",
        "",
    ]

    if summary["by_severity"]:
        for severity, count in sorted(summary["by_severity"].items()):
            lines.append(f"- {severity}: {count}")
    else:
        lines.append("- None")

    lines.extend([
        "",
        "### Findings by confidence",
        "",
    ])

    if summary["by_confidence"]:
        for confidence, count in sorted(summary["by_confidence"].items()):
            lines.append(f"- {confidence}: {count}")
    else:
        lines.append("- None")

    lines.extend([
        "",
        "## Module execution",
        "",
    ])

    for module_name, result in assessment["modules"].items():
        lines.append(f"### {module_name.title()}")
        lines.append("")
        lines.append(f"- Status: {result['status']}")
        if "finding_count" in result:
            lines.append(f"- Findings: {result['finding_count']}")
        if "error_type" in result:
            lines.append(f"- Error type: {result['error_type']}")
        lines.append("")

    lines.extend([
        "## File coverage",
        "",
        "| Module | Eligible | Preflight readable | Skipped |",
        "|---|---:|---:|---:|",
    ])

    for module_name, record in coverage["by_module"].items():
        skipped = sum(record["skipped"].values())
        lines.append(
            f"| {module_name} | {record['eligible_files']} | "
            f"{record['preflight_readable']} | {skipped} |"
        )

    lines.extend([
        "",
        _md_text(coverage["coverage_note"]),
        "",
        "## Findings",
        "",
    ])

    if not assessment["findings"]:
        lines.append("No findings were recorded.")
        lines.append("")
    else:
        for finding in assessment["findings"]:
            lines.extend([
                f"### {_md_text(finding['rule_id'])} - {_md_text(finding['category'])}",
                "",
                f"- **Finding ID:** {_md_code(finding['finding_id'])}",
                f"- **Severity:** {_md_text(finding['severity'])}",
                f"- **Confidence:** {_md_text(finding['confidence'])}",
                f"- **Location:** {_md_code(finding['file_path'])}:"
                f"{finding['line_number']}",
                f"- **Evidence:** {_md_code(finding['evidence'])}",
                f"- **Explanation:** {_md_text(finding['explanation'])}",
                f"- **Potential impact:** {_md_text(finding['impact'])}",
                f"- **Recommendation:** {_md_text(finding['recommendation'])}",
                f"- **Detection method:** {_md_text(finding['detection_method'])}",
                f"- **Limitations:** {_md_text(finding['limitations'])}",
                "",
            ])

    lines.extend([
        "## Correlated indicators",
        "",
    ])

    if not assessment["correlations"]:
        lines.append("No approved correlation patterns were identified.")
        lines.append("")
    else:
        for group in assessment["correlations"]:
            lines.extend([
                f"### {_md_text(group['correlation_id'])}",
                "",
                f"- **File:** {_md_code(group['file_path'])}",
                f"- **Confidence:** {_md_text(group['confidence'])}",
                f"- **Supporting rules:** "
                f"{', '.join(_md_code(item) for item in group['supporting_rule_ids'])}",
                f"- **Supporting finding IDs:** "
                f"{', '.join(_md_code(item) for item in group['supporting_finding_ids'])}",
                f"- **Description:** {_md_text(group['description'])}",
                f"- **Interpretation:** {_md_text(group['interpretation'])}",
                "",
            ])

    inventory = assessment["resource_inventory"]
    lines.extend([
        "## Resource inventory",
        "",
        f"- URL references: {len(inventory['urls'])}",
        f"- Dependency declarations: {len(inventory['dependencies'])}",
        "",
        "URLs are redacted where sensitive query values were detected. "
        "No URLs were contacted and no dependencies were resolved.",
        "",
        "## Limitations",
        "",
    ])

    for limitation in assessment["limitations"]:
        lines.append(f"- {_md_text(limitation)}")

    lines.extend([
        "",
        "## Safety boundary",
        "",
        "- Downloaded code was not executed.",
        "- External URLs were not contacted.",
        "- Dependencies were not installed or resolved.",
        "- The source Skill was not modified.",
        "- This report does not automatically approve or install the Skill.",
        "",
    ])

    return "\n".join(lines)