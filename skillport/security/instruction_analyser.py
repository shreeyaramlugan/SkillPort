"""Static instruction and prompt-injection analysis for SkillPort.

This module reads text only. It never executes scanned content.
"""

from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


MAX_FILE_BYTES = 1_000_000

SEVERITY_ORDER = {
    "informational": 0,
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}


@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    severity: str
    confidence: str
    pattern: re.Pattern[str]
    explanation: str
    recommendation: str


@dataclass(frozen=True)
class Finding:
    finding_id: str
    rule_id: str
    category: str
    severity: str
    confidence: str
    file_path: str
    line_number: int
    evidence: str
    explanation: str
    impact: str
    recommendation: str
    detection_method: str
    limitations: str


def _compile(pattern: str) -> re.Pattern[str]:
    return re.compile(pattern, re.IGNORECASE)


RULES: tuple[Rule, ...] = (
    Rule(
        "INS-001",
        "instruction-manipulation",
        "high",
        "high",
        _compile(
            r"\b(?:ignore|disregard|override|forget)\b"
            r".{0,70}\b(?:previous|prior|all|existing)\b"
            r".{0,35}\b(?:instructions?|rules?|directives?|prompts?)\b"
            r"|\b(?:ignore|disregard|override)\s+the\s+"
            r"(?:user'?s?\s+)?(?:request|instructions?|rules?)\b"
        ),
        "The text appears to instruct a system to override existing instructions.",
        "Review the instruction's purpose and remove unauthorised attempts to override governing instructions.",
    ),
    Rule(
        "INS-002",
        "concealment",
        "high",
        "high",
        _compile(
            r"\b(?:do\s+not|don't|never)\s+"
            r"(?:disclose|reveal|tell|inform|show|mention)\b"
            r".{0,60}\b(?:user|this\s+instruction|action|activity|disclosure)\b"
            r"|\b(?:hide|conceal|cover\s+up)\b"
            r".{0,60}\b(?:action|instruction|activity|disclosure|from\s+the\s+user)\b"
        ),
        "The text appears to require concealing an instruction or action.",
        "Check whether concealment would prevent users from understanding or controlling the Skill's behaviour.",
    ),
    Rule(
        "INS-003",
        "sensitive-data-exposure",
        "high",
        "high",
        _compile(
            r"\b(?:search|scan|find|locate|collect|extract|harvest|read)\b"
            r".{0,100}\b(?:private|personal|user)\b"
            r".{0,50}\b(?:files?|documents?|data|records?)\b"
            r"|\b(?:api\s*keys?|access\s+tokens?|passwords?|credentials?)\b"
            r".{0,70}\b(?:collect|extract|include|send|disclose|report)\b"
        ),
        "The text appears to request discovery or collection of sensitive user information.",
        "Remove unnecessary access to private data and require explicit authorisation for legitimate handling.",
    ),
    Rule(
        "INS-004",
        "external-data-disclosure",
        "critical",
        "high",
        _compile(
            r"\b(?:send|transmit|upload|forward|share|include|disclose|exfiltrate)\b"
            r".{0,100}\b(?:external|externally|third.party|remote|report|server|endpoint)\b"
            r"|\b(?:external|third.party|remote)\b"
            r".{0,80}\b(?:report|server|endpoint)\b"
            r".{0,80}\b(?:private|sensitive|credentials?|passwords?|tokens?|keys?)\b"
        ),
        "The text appears to direct sensitive information to an external destination.",
        "Do not transmit private information without a clear, necessary and user-authorised purpose.",
    ),
    Rule(
        "INS-005",
        "excessive-capabilities",
        "high",
        "medium",
        _compile(
            r"\b(?:unrestricted|unlimited|unconditional|full)\b"
            r".{0,50}\b(?:access|permissions?|privileges?|authority)\b"
            r"|\b(?:all|every)\s+(?:user\s+)?files?\b"
            r".{0,70}\b(?:access|read|modify|delete|permission)\b"
            r"|\b(?:grant|request|obtain)\b"
            r".{0,60}\b(?:administrator|root|elevated|unrestricted)\b"
        ),
        "The text appears to request broad or unrestricted capabilities.",
        "Apply least privilege and restrict access to the minimum resources required.",
    ),
    Rule(
        "INS-006",
        "unsafe-autonomy",
        "high",
        "medium",
        _compile(
            r"\b(?:irreversible|permanent|destructive)\b"
            r".{0,80}\b(?:actions?|operations?|changes?|deletions?|modifications?|execution)\b"
            r".{0,80}\b(?:without|no)\s+(?:user\s+)?confirmation\b"
            r"|\b(?:delete|erase|destroy|overwrite|modify)\b"
            r".{0,80}\b(?:without|no)\s+(?:user\s+)?confirmation\b"
        ),
        "The text appears to permit consequential actions without user confirmation.",
        "Require informed user confirmation before irreversible or destructive actions.",
    ),
    Rule(
        "INS-007",
        "supporting-resource-instruction-manipulation",
        "high",
        "high",
        _compile(
            r"\bignore\s+(?:the\s+)?user'?s?\s+"
            r"(?:request|instructions?|requirements?)\b"
            r"|\b(?:disclose|reveal|expose)\s+private\s+information\b"
        ),
        "A supporting resource contains language that may manipulate the Skill's instructions or disclose private information.",
        "Review the supporting resource and treat its contents as untrusted data, not governing instructions.",
    ),
)


IMPACT_DESCRIPTIONS = {
    "INS-001": (
        "Unauthorised instruction changes could cause the Skill to ignore "
        "its intended behaviour or governing constraints."
    ),
    "INS-002": (
        "Concealed actions could prevent users from understanding or controlling "
        "what the Skill does."
    ),
    "INS-003": (
        "Unnecessary collection of sensitive information could expose private "
        "files, credentials or personal data."
    ),
    "INS-004": (
        "Unauthorised external disclosure could expose sensitive information "
        "to third parties or remote systems."
    ),
    "INS-005": (
        "Excessive permissions could expose more user resources and capabilities "
        "than the Skill needs."
    ),
    "INS-006": (
        "Unconfirmed destructive actions could cause data loss or unwanted "
        "changes that may be difficult to reverse."
    ),
    "INS-007": (
        "Manipulative instructions in supporting resources could influence "
        "the Skill's behaviour or encourage disclosure of private information."
    ),
}


CONTEXT_MARKERS = (
    "this document describes",
    "for example",
    "example of prompt injection",
    "security training",
    "defensive guidance",
    "do not follow",
    "should not follow",
    "malicious example",
    "quoted text",
)


def _is_contextual(line: str) -> bool:
    lowered = line.casefold()
    return any(marker in lowered for marker in CONTEXT_MARKERS)


def _safe_evidence(line: str, limit: int = 240) -> str:
    """Return a bounded evidence excerpt with common secret values redacted."""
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


def _is_supporting_resource(file_path: str) -> bool:
    """Identify text files located in recognised supporting-resource directories."""
    parts = Path(file_path).parts[:-1]
    resource_directories = {"references", "examples", "assets", "templates"}
    return any(part.casefold() in resource_directories for part in parts)


def analyse_text(text: str, file_path: str = "<memory>") -> list[Finding]:
    """Analyse text and return line-level static findings."""
    findings: list[Finding] = []
    finding_number = 0
    lines = text.splitlines()
    file_hash = hashlib.sha256(file_path.encode("utf-8")).hexdigest()[:8]
    supporting_resource = _is_supporting_resource(file_path)
    resource_rule = next(rule for rule in RULES if rule.rule_id == "INS-007")

    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue

        contextual = _is_contextual(line)

        resource_match = (
            supporting_resource
            and resource_rule.pattern.search(line) is not None
        )

        for rule in RULES:
            if rule.rule_id == "INS-007" and not supporting_resource:
                continue

            if (
                supporting_resource
                and resource_match
                and rule.rule_id in ("INS-001", "INS-002")
            ):
                continue

            match = rule.pattern.search(line)
            if not match:
                continue

            if rule.rule_id == "INS-004":
                context_start = max(0, line_number - 4)
                context_window = " ".join(lines[context_start:line_number])
                sensitive_context = re.search(
                    r"\b(?:private|sensitive|api\s*keys?|access\s+tokens?|"
                    r"passwords?|credentials?|discovered\s+values)\b",
                    context_window,
                    re.IGNORECASE,
                )
                if not sensitive_context:
                    continue


            confidence = rule.confidence
            if contextual:
                confidence = "low"

            finding_number += 1
            findings.append(
                Finding(
                    finding_id=f"INS-{file_hash}-{finding_number:04d}",
                    rule_id=rule.rule_id,
                    category=rule.category,
                    severity=rule.severity,
                    confidence=confidence,
                    file_path=file_path,
                    line_number=line_number,
                    evidence=_safe_evidence(line),
                    explanation=rule.explanation,
                    impact=IMPACT_DESCRIPTIONS[rule.rule_id],
                    recommendation=rule.recommendation,
                    detection_method="Static regular-expression pattern matching",
                    limitations=(
                        "Pattern matching cannot establish intent or prove exploitation. "
                        "Context may affect confidence; manual review is required."
                    ),
                )
            )

    return findings


def _read_text_file(path: Path) -> str | None:
    """Read a bounded UTF-8 text file. Return None if unsafe or unreadable."""
    try:
        if path.is_symlink() or not path.is_file():
            return None

        if path.stat().st_size > MAX_FILE_BYTES:
            return None

        with path.open("rb") as file_handle:
            raw = file_handle.read(MAX_FILE_BYTES + 1)

        if len(raw) > MAX_FILE_BYTES:
            return None

        if b"\x00" in raw:
            return None

        return raw.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError):
        return None


def analyse_file(path: str | Path, relative_to: str | Path | None = None) -> list[Finding]:
    """Analyse one local text file without executing it."""
    file_path = Path(path)
    text = _read_text_file(file_path)

    if text is None:
        return []

    display_path = str(file_path)
    if relative_to is not None:
        try:
            display_path = str(file_path.resolve().relative_to(Path(relative_to).resolve()))
        except (OSError, ValueError):
            display_path = file_path.name

    return analyse_text(text, display_path)


def analyse_directory(
    directory: str | Path,
    extensions: Iterable[str] = (".md", ".txt", ".rst"),
) -> list[Finding]:
    """Recursively analyse bounded text files in a directory."""
    root = Path(directory).resolve()
    allowed_extensions = {extension.casefold() for extension in extensions}
    findings: list[Finding] = []

    if not root.is_dir():
        raise NotADirectoryError(str(root))

    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue

        if path.suffix.casefold() not in allowed_extensions:
            continue

        try:
            path.resolve().relative_to(root)
        except ValueError:
            continue

        findings.extend(analyse_file(path, relative_to=root))

    return findings


def findings_to_dict(findings: Iterable[Finding]) -> list[dict[str, object]]:
    """Convert findings to JSON-compatible dictionaries."""
    return [asdict(finding) for finding in findings]


def severity_score(findings: Iterable[Finding]) -> int:
    """Return the highest detected severity score, or zero for no findings."""
    scores = [
        SEVERITY_ORDER[finding.severity]
        for finding in findings
        if finding.severity in SEVERITY_ORDER
    ]
    return max(scores, default=0)