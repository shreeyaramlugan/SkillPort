"""Static security analysis for scripts included in SkillPort packages.

Scanned files are treated as untrusted data. This module never imports,
executes, evaluates, or contacts resources referenced by scanned scripts.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Iterable

from .instruction_analyser import (
    Finding,
    MAX_FILE_BYTES,
    SEVERITY_ORDER,
)


SCRIPT_EXTENSIONS = (
    ".py",
    ".js",
    ".mjs",
    ".cjs",
    ".ts",
    ".sh",
    ".bash",
    ".ps1",
    ".rb",
    ".php",
)

RULES = (
    {
        "rule_id": "SCR-001",
        "category": "dynamic-code-execution",
        "severity": "high",
        "confidence": "high",
        "pattern": re.compile(
            r"\b(?:eval|exec|compile)\s*\("
            r"|\bnew\s+Function\s*\(",
            re.IGNORECASE,
        ),
        "explanation": (
            "The script contains a construct associated with dynamic "
            "code evaluation or compilation."
        ),
        "impact": (
            "Dynamically evaluated content may execute instructions that "
            "are not apparent from a straightforward source-code review."
        ),
        "recommendation": (
            "Avoid dynamic evaluation where possible. If required, validate "
            "and constrain the input and use a safer structured alternative."
        ),
    },
    {
        "rule_id": "SCR-002",
        "category": "shell-and-process-execution",
        "severity": "high",
        "confidence": "medium",
        "pattern": re.compile(
            r"\b(?:os\.system|os\.popen|subprocess\."
            r"(?:run|Popen|call|check_call|check_output)|"
            r"child_process\.(?:exec|execSync|spawn|spawnSync)|"
            r"shell_exec|passthru|popen)\s*\("
            r"|\bshell\s*=\s*True\b"
            r"|\b(?:Invoke-Expression|Start-Process)\b",
            re.IGNORECASE,
        ),
        "explanation": (
            "The script appears to start a shell command or external process."
        ),
        "impact": (
            "Process execution can modify the host, access resources or "
            "perform actions beyond the intended Skill behaviour."
        ),
        "recommendation": (
            "Review the exact command, arguments and input sources. Prefer "
            "restricted APIs and avoid shell interpretation of untrusted input."
        ),
    },
    {
        "rule_id": "SCR-003",
        "category": "destructive-filesystem-operation",
        "severity": "high",
        "confidence": "medium",
        "pattern": re.compile(
            r"\b(?:shutil\.rmtree|os\.remove|os\.unlink|"
            r"os\.rmdir|Path\s*\([^)]*\)\.unlink|"
            r"Remove-Item)\s*\("
            r"|\b(?:fs\.)?(?:rm|rmdir)\s*\("
            r"|\bRemove-Item\b.{0,100}\b-Recurse\b"
            r"|\brm\s+-[^\n]{0,30}r[^\n]{0,30}f\b",
            re.IGNORECASE,
        ),
        "explanation": (
            "The script contains a pattern associated with deleting files "
            "or directories."
        ),
        "impact": (
            "Destructive filesystem operations may cause unintended data "
            "loss, including deletion outside the intended Skill directory."
        ),
        "recommendation": (
            "Constrain file operations to an explicit working directory, "
            "validate targets and require confirmation for destructive actions."
        ),
    },
    {
        "rule_id": "SCR-004",
        "category": "sensitive-file-access",
        "severity": "high",
        "confidence": "medium",
        "pattern": re.compile(
            r"(?:\.env(?:\.[A-Za-z0-9_-]+)?|"
            r"\.ssh[/\\]|id_rsa|id_ed25519|"
            r"\.aws[/\\]credentials|"
            r"\.config[/\\]gcloud|"
            r"\bcredentials\.json\b|"
            r"\bsecrets?\.json\b|"
            r"\bknown_hosts\b)",
            re.IGNORECASE,
        ),
        "explanation": (
            "The script references a filename or path commonly associated "
            "with credentials or sensitive configuration."
        ),
        "impact": (
            "Access to sensitive files could expose credentials, private "
            "keys or configuration secrets to an unauthorised party."
        ),
        "recommendation": (
            "Review whether access is necessary and authorised. Never "
            "collect, print or transmit secret values unnecessarily."
        ),
        "requires_access_context": True,
    },
    {
        "rule_id": "SCR-005",
        "category": "persistence-and-system-modification",
        "severity": "high",
        "confidence": "medium",
        "pattern": re.compile(
            r"\b(?:crontab|schtasks|systemctl\s+enable|"
            r"launchctl\s+(?:load|bootstrap)|"
            r"New-ScheduledTask|Register-ScheduledTask)\b"
            r"|\b(?:CurrentVersion\\Run|RunOnce)\b"
            r"|\b(?:startup|autostart)\b.{0,60}"
            r"\b(?:write|create|register|install)\b",
            re.IGNORECASE,
        ),
        "explanation": (
            "The script contains a pattern associated with persistence "
            "or system-level configuration changes."
        ),
        "impact": (
            "Persistence mechanisms may cause code to run again without "
            "the user's immediate knowledge or approval."
        ),
        "recommendation": (
            "Inspect the intended system changes and require explicit "
            "authorisation before modifying startup or scheduled execution."
        ),
    },
    {
        "rule_id": "SCR-006",
        "category": "remote-content-execution-chain",
        "severity": "critical",
        "confidence": "medium",
        "pattern": re.compile(
            r"\b(?:eval|exec|compile)\s*\("
            r"|\bnew\s+Function\s*\("
            r"|\b(?:os\.system|os\.popen|subprocess\."
            r"(?:run|Popen|call)|child_process\."
            r"(?:exec|execSync|spawn))\s*\("
            r"|\b(?:Invoke-Expression)\b",
            re.IGNORECASE,
        ),
        "explanation": (
            "The script combines remote-content retrieval with a potentially "
            "executable operation in the same file."
        ),
        "impact": (
            "Remote content passed into an execution mechanism could allow "
            "external content to determine commands or code run on the host."
        ),
        "recommendation": (
            "Do not execute remotely retrieved content. Verify and review "
            "content independently, and remove unnecessary dynamic execution."
        ),
        "requires_remote_context": True,
    },
    {
        "rule_id": "SCR-007",
        "category": "obfuscation-and-concealment",
        "severity": "medium",
        "confidence": "medium",
        "pattern": re.compile(
            r"\b(?:base64\.b64decode|b64decode|"
            r"atob|Buffer\.from)\s*\("
            r"|\b(?:marshal\.loads|codecs\.decode)\s*\("
            r"|\b(?:fromhex|unhexlify)\s*\("
            r"|\b(?:powershell|pwsh)\b.{0,60}(?:-enc|-encodedcommand)\b",
            re.IGNORECASE,
        ),
        "explanation": (
            "The script contains an encoding or decoding construct that "
            "may be used to conceal executable or sensitive content."
        ),
        "impact": (
            "Concealed content can make source-code review less effective "
            "and may hide operations from users or reviewers."
        ),
        "recommendation": (
            "Inspect the encoded data safely as inert text and document "
            "its purpose. Never decode content by executing it."
        ),
    },
)


REMOTE_CONTENT_PATTERN = re.compile(
    r"\b(?:requests\.(?:get|post)|urllib\.request\.urlopen|"
    r"urlopen|fetch|axios\.(?:get|post)|"
    r"curl|wget|Invoke-WebRequest|"
    r"Invoke-RestMethod)\b",
    re.IGNORECASE,
)

ACCESS_VERBS_PATTERN = re.compile(
    r"\b(?:open|read|read_text|read_bytes|"
    r"load|readFile|readFileSync|"
    r"Get-Content|cat|type)\s*\("
    r"|\.(?:read_text|read_bytes|open)\s*\(",
    re.IGNORECASE,
)

CONTEXT_MARKERS = (
    "for example",
    "example only",
    "security training",
    "defensive demonstration",
    "do not execute",
    "never execute",
    "illustrative example",
)


def _safe_evidence(line: str, limit: int = 240) -> str:
    """Return bounded evidence with common secret values redacted."""
    redacted = re.sub(
        r"(?i)\b(api[_ -]?key|token|password|secret)\b"
        r"(\s*[:=]\s*)\S+",
        r"\1\2[REDACTED]",
        line,
    )
    redacted = re.sub(r"\s+", " ", redacted).strip()

    if len(redacted) > limit:
        redacted = redacted[:limit] + "..."

    return redacted


def _is_contextual(line: str) -> bool:
    lowered = line.casefold()
    return any(marker in lowered for marker in CONTEXT_MARKERS)


def _is_comment_only(line: str, suffix: str) -> bool:
    """Identify obvious comment-only lines without parsing or executing code."""
    stripped = line.lstrip()

    if suffix in {".py", ".rb", ".sh", ".bash", ".ps1", ".yml", ".yaml"}:
        return stripped.startswith("#")

    if suffix in {".js", ".mjs", ".cjs", ".ts", ".php"}:
        return stripped.startswith("//") or stripped.startswith("/*") or stripped.startswith("*")

    return False


def _read_script(path: Path) -> str | None:
    """Read a bounded UTF-8 script as data. Never import or execute it."""
    try:
        if path.is_symlink() or not path.is_file():
            return None

        if path.stat().st_size > MAX_FILE_BYTES:
            return None

        with path.open("rb") as file_handle:
            raw = file_handle.read(MAX_FILE_BYTES + 1)

        if len(raw) > MAX_FILE_BYTES or b"\x00" in raw:
            return None

        return raw.decode("utf-8-sig")

    except (OSError, UnicodeDecodeError):
        return None


def _finding(
    *,
    rule: dict[str, object],
    file_path: str,
    line_number: int,
    evidence: str,
    finding_number: int,
    file_hash: str,
    confidence: str | None = None,
) -> Finding:
    """Build a finding using the shared SkillPort reporting structure."""
    rule_id = str(rule["rule_id"])

    return Finding(
        finding_id=f"SCR-{file_hash}-{finding_number:04d}",
        rule_id=rule_id,
        category=str(rule["category"]),
        severity=str(rule["severity"]),
        confidence=confidence or str(rule["confidence"]),
        file_path=file_path,
        line_number=line_number,
        evidence=_safe_evidence(evidence),
        explanation=str(rule["explanation"]),
        impact=str(rule["impact"]),
        recommendation=str(rule["recommendation"]),
        detection_method="Static source-code pattern and context analysis",
        limitations=(
            "Pattern matching cannot establish intent or prove exploitation. "
            "No code is executed. Manual review is required."
        ),
    )


def analyse_text(
    text: str,
    file_path: str = "<memory>.py",
) -> list[Finding]:
    """Analyse source text without executing it."""
    suffix = Path(file_path).suffix.casefold()

    if suffix not in SCRIPT_EXTENSIONS:
        return []

    lines = text.splitlines()
    file_hash = hashlib.sha256(file_path.encode("utf-8")).hexdigest()[:8]
    findings: list[Finding] = []
    finding_number = 0
    matched_lines: dict[str, list[int]] = {}

    for line_number, line in enumerate(lines, start=1):
        if not line.strip() or _is_comment_only(line, suffix):
            continue

        for rule in RULES:
            rule_id = str(rule["rule_id"])

            if rule_id == "SCR-006":
                continue

            match = rule["pattern"].search(line)

            if not match:
                continue

            if rule.get("requires_access_context"):
                if not ACCESS_VERBS_PATTERN.search(line):
                    continue

            finding_number += 1
            confidence = (
                "low" if _is_contextual(line) else str(rule["confidence"])
            )

            findings.append(
                _finding(
                    rule=rule,
                    file_path=file_path,
                    line_number=line_number,
                    evidence=line,
                    finding_number=finding_number,
                    file_hash=file_hash,
                    confidence=confidence,
                )
            )

            matched_lines.setdefault(rule_id, []).append(line_number)

    remote_lines = [
        number
        for number, line in enumerate(lines, start=1)
        if line.strip()
        and not _is_comment_only(line, suffix)
        and REMOTE_CONTENT_PATTERN.search(line)
    ]

    execution_lines = sorted(
        set(matched_lines.get("SCR-001", []))
        | set(matched_lines.get("SCR-002", []))
    )

    if remote_lines and execution_lines:
        for execution_line in execution_lines:
            if not any(
                abs(remote_line - execution_line) <= 8
                for remote_line in remote_lines
            ):
                continue

            rule = next(item for item in RULES if item["rule_id"] == "SCR-006")
            finding_number += 1
            start = max(0, execution_line - 2)
            end = min(len(lines), execution_line + 1)
            evidence = " | ".join(lines[start:end])

            findings.append(
                _finding(
                    rule=rule,
                    file_path=file_path,
                    line_number=execution_line,
                    evidence=evidence,
                    finding_number=finding_number,
                    file_hash=file_hash,
                    confidence="medium",
                )
            )

    return findings


def analyse_file(
    path: str | Path,
    relative_to: str | Path | None = None,
) -> list[Finding]:
    """Analyse one supported script file without executing it."""
    file_path = Path(path)

    if file_path.suffix.casefold() not in SCRIPT_EXTENSIONS:
        return []

    text = _read_script(file_path)

    if text is None:
        return []

    display_path = str(file_path)

    if relative_to is not None:
        try:
            display_path = str(
                file_path.resolve().relative_to(Path(relative_to).resolve())
            )
        except (OSError, ValueError):
            display_path = file_path.name

    return analyse_text(text, display_path)


def analyse_directory(
    directory: str | Path,
    extensions: Iterable[str] = SCRIPT_EXTENSIONS,
) -> list[Finding]:
    """Recursively analyse supported script files under a selected directory."""
    root = Path(directory).resolve()
    allowed_extensions = {
        extension.casefold() for extension in extensions
    }

    if not root.is_dir():
        raise NotADirectoryError(str(root))

    findings: list[Finding] = []

    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue

        if path.suffix.casefold() not in allowed_extensions:
            continue

        try:
            path.resolve().relative_to(root)
        except (OSError, ValueError):
            continue

        findings.extend(analyse_file(path, relative_to=root))

    return findings


def severity_score(findings: Iterable[Finding]) -> int:
    """Return the highest finding severity, or zero when there are no findings."""
    return max(
        (
            SEVERITY_ORDER[finding.severity]
            for finding in findings
            if finding.severity in SEVERITY_ORDER
        ),
        default=0,
    )
