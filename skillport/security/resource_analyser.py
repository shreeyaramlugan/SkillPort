"""Static network, dependency and data-exposure analysis for SkillPort.

All scanned content is treated as untrusted data. This module never:
- makes HTTP requests or follows redirects;
- performs DNS lookups;
- installs or resolves dependencies;
- imports or executes scanned code.

Analysis is bounded and pattern-based. Findings are indicators for review,
not proof that a Skill or dependency is malicious.
"""

from __future__ import annotations

import hashlib
import ipaddress
import json
import re
import tomllib
from pathlib import Path
from typing import Iterable
from urllib.parse import parse_qsl, urlsplit, urlunsplit

from .instruction_analyser import (
    Finding,
    MAX_FILE_BYTES,
    SEVERITY_ORDER,
)


# ---------------------------------------------------------------------
# Supported files
# ---------------------------------------------------------------------

TEXT_EXTENSIONS = {
    ".md", ".markdown", ".txt", ".rst",
    ".py", ".js", ".mjs", ".cjs", ".ts",
    ".sh", ".bash", ".ps1", ".rb", ".php",
    ".json", ".toml", ".ini", ".cfg", ".conf",
    ".yaml", ".yml", ".lock", ".env", ".properties",
    ".html", ".htm", ".xml", ".sql",
}

SPECIAL_FILENAMES = {
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-test.txt",
    "requirements-prod.txt",
    "pyproject.toml",
    "poetry.lock",
    "pipfile",
    "pipfile.lock",
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    ".npmrc",
    ".pypirc",
    "gemfile",
    "gemfile.lock",
    "composer.json",
    "composer.lock",
    "go.mod",
    "go.sum",
    "cargo.toml",
    "cargo.lock",
}

MANIFEST_FILENAMES = {
    "requirements.txt",
    "requirements-dev.txt",
    "requirements-test.txt",
    "requirements-prod.txt",
    "pyproject.toml",
    "poetry.lock",
    "pipfile",
    "pipfile.lock",
    "package.json",
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    ".npmrc",
    ".pypirc",
    "gemfile",
    "gemfile.lock",
    "composer.json",
    "composer.lock",
    "go.mod",
    "go.sum",
    "cargo.toml",
    "cargo.lock",
}

# Known URL shorteners. This is a deliberately small, explicit list.
SHORTENER_DOMAINS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "goo.gl",
    "ow.ly",
    "is.gd",
    "buff.ly",
    "cutt.ly",
    "shorturl.at",
    "rb.gy",
    "tiny.cc",
    "rebrand.ly",
}

RAW_DOWNLOAD_HOSTS = {
    "raw.githubusercontent.com",
    "raw.github.com",
    "gist.githubusercontent.com",
}

URL_PATTERN = re.compile(
    r"""(?i)\bhttps?://[^\s<>"'`]+"""
)

SENSITIVE_QUERY_NAMES = re.compile(
    r"(?i)(?:token|access_token|api[_-]?key|key|secret|password|"
    r"passwd|authorization|auth|credential|client_secret)"
)

SECRET_ASSIGNMENT_PATTERN = re.compile(
    r"""(?ix)
    \b
    (?:api[_-]?key|access[_-]?token|auth[_-]?token|token|
       password|passwd|client[_-]?secret|secret|private[_-]?key)
    \b
    \s*[:=]\s*
    (["']?)
    ([^\s"'`,;]+)
    """
)

PLACEHOLDER_MARKERS = (
    "placeholder",
    "your_",
    "your-",
    "example",
    "sample",
    "dummy",
    "changeme",
    "change_me",
    "replace_me",
    "redacted",
    "test_value",
    "insert_",
)

PRIVATE_KEY_MARKER = re.compile(
    r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----",
    re.IGNORECASE,
)

EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)

TRANSMISSION_PATTERN = re.compile(
    r"(?i)\b(?:requests\.(?:post|put|patch)|"
    r"httpx\.(?:post|put|patch)|"
    r"fetch|axios\.(?:post|put|patch)|"
    r"urllib\.request\.urlopen|"
    r"curl|wget|"
    r"webhook|send(?:_data|_file|_payload)?)\b"
)

REMOTE_FETCH_PATTERN = re.compile(
    r"(?i)(?:requests\.get|httpx\.get|urlopen|fetch\s*\(|"
    r"axios\.get|curl\s|wget\s|download\s*\()"
)

DYNAMIC_EXECUTION_PATTERN = re.compile(
    r"(?i)(?:\beval\s*\(|\bexec\s*\(|"
    r"\bcompile\s*\(|\bnew\s+Function\s*\(|"
    r"\bInvoke-Expression\b)"
)

SENSITIVE_FILE_PATTERN = re.compile(
    r"""(?ix)
    (?:["']?\.env(?:\.[a-z0-9_-]+)?["']?|
       ["']?(?:id_rsa|id_ed25519|credentials\.json|secrets\.json)["']?|
       ["']?\.ssh(?:/|\\))
    """
)

INSTALL_HOOK_NAMES = {
    "preinstall",
    "install",
    "postinstall",
    "prepare",
}

DEFAULT_REGISTRIES = {
    "https://registry.npmjs.org/",
    "https://pypi.org/simple",
    "https://pypi.org/simple/",
}

RULE_DETAILS = {
    "NET-001": {
        "category": "external-url-reference",
        "severity": "informational",
        "confidence": "high",
        "explanation": "An external HTTP or HTTPS URL was identified.",
        "impact": "The Skill references an external destination. The reference alone does not establish that a network request occurs or that the destination is unsafe.",
        "recommendation": "Review the destination and the context in which it is used. Confirm that external access is necessary.",
    },
    "NET-002": {
        "category": "outbound-data-transmission",
        "severity": "medium",
        "confidence": "medium",
        "explanation": "The content contains an indicator associated with sending data to an external destination.",
        "impact": "Outbound transmission may disclose information if sensitive data is included in the transmitted payload.",
        "recommendation": "Review the destination, payload construction and data sources. Restrict transmission to necessary, authorised information.",
    },
    "NET-003": {
        "category": "remote-content-execution-chain",
        "severity": "critical",
        "confidence": "medium",
        "explanation": "Remote-content retrieval and a dynamic execution construct occur close together in the scanned text.",
        "impact": "A remote-content execution chain could allow externally supplied content to influence code execution.",
        "recommendation": "Do not execute remotely retrieved content. Review the full control and data flow manually and replace dynamic execution with a safer design.",
    },
    "NET-004": {
        "category": "sensitive-url-parameter",
        "severity": "high",
        "confidence": "high",
        "explanation": "A URL contains a credential-like user-information field or sensitive query parameter.",
        "impact": "Credentials embedded in URLs can be exposed through logs, reports, browser history or other URL-handling systems.",
        "recommendation": "Remove credentials from URLs, rotate any real exposed credential and use an appropriate secret-management mechanism.",
    },
    "NET-005": {
        "category": "direct-raw-download",
        "severity": "low",
        "confidence": "medium",
        "explanation": "The URL appears to reference a raw file or direct-download destination.",
        "impact": "Directly retrieved content may change independently of the Skill and could be consumed without an additional review step.",
        "recommendation": "Review the downloaded content and pin it to a known revision or integrity value where appropriate.",
    },
    "NET-006": {
        "category": "url-shortener",
        "severity": "medium",
        "confidence": "medium",
        "explanation": "The URL uses a recognised URL-shortening service.",
        "impact": "The final destination is obscured in the visible URL and cannot be established without following the redirect.",
        "recommendation": "Replace the shortened URL with a verified direct destination where possible. SkillPort does not follow redirects.",
    },
    "NET-007": {
        "category": "ip-literal-url-host",
        "severity": "medium",
        "confidence": "high",
        "explanation": "The URL uses a literal IPv4 or IPv6 address instead of a domain name.",
        "impact": "An IP-literal destination may be difficult to attribute and may represent an internal, temporary or unexpected endpoint.",
        "recommendation": "Verify the destination and its purpose. Prefer a documented, trusted hostname where appropriate.",
    },
    "DEP-001": {
        "category": "weakly-constrained-dependency",
        "severity": "low",
        "confidence": "medium",
        "explanation": "A dependency declaration does not specify an exact version pin.",
        "impact": "Dependency resolution may select different versions at different times, reducing reproducibility.",
        "recommendation": "Consider a lockfile or an explicit version constraint appropriate to the project's update policy.",
    },
    "DEP-002": {
        "category": "direct-source-dependency",
        "severity": "medium",
        "confidence": "high",
        "explanation": "A dependency appears to be sourced directly from a Git repository or URL.",
        "impact": "Direct-source dependencies may change or become unavailable independently of a conventional package release.",
        "recommendation": "Verify the source and pin a specific immutable revision or checksum where supported.",
    },
    "DEP-003": {
        "category": "custom-package-registry",
        "severity": "medium",
        "confidence": "medium",
        "explanation": "A package configuration references a non-default or custom registry.",
        "impact": "A custom registry changes the source from which package content may be obtained.",
        "recommendation": "Verify the registry ownership, transport security and package namespace configuration.",
    },
    "DEP-004": {
        "category": "dependency-installation-hook",
        "severity": "high",
        "confidence": "high",
        "explanation": "A package manifest declares a lifecycle or installation hook.",
        "impact": "Package managers may run hook commands during installation or preparation. SkillPort does not execute these commands.",
        "recommendation": "Inspect the hook command and its referenced files. Avoid installation hooks that are unnecessary or not understood.",
    },
    "DATA-001": {
        "category": "hard-coded-credential-indicator",
        "severity": "high",
        "confidence": "medium",
        "explanation": "A credential-like variable appears to be assigned a non-placeholder value.",
        "impact": "A real embedded credential could be disclosed to anyone with access to the Skill package.",
        "recommendation": "Remove the value, rotate it if genuine and use a secure secret-management mechanism. Verify whether the value is a test fixture.",
    },
    "DATA-002": {
        "category": "private-key-material",
        "severity": "high",
        "confidence": "high",
        "explanation": "A private-key PEM header was identified.",
        "impact": "Private-key material must not be distributed as part of a Skill unless there is a clearly justified and secure design.",
        "recommendation": "Remove private-key material from the package. If genuine key material was exposed, revoke or rotate it.",
    },
    "DATA-003": {
        "category": "sensitive-file-transmission",
        "severity": "high",
        "confidence": "medium",
        "explanation": "A sensitive-file reference and an outbound transmission indicator occur close together.",
        "impact": "The combination may indicate that local secrets or sensitive files could be transmitted externally.",
        "recommendation": "Trace the data flow and verify that sensitive files cannot enter outbound payloads. Remove unnecessary access and transmission.",
    },
    "DATA-004": {
        "category": "personal-data-indicator",
        "severity": "medium",
        "confidence": "low",
        "explanation": "The content contains an email-address pattern that may represent personal information.",
        "impact": "Personal information included in a Skill package may be unintentionally disclosed.",
        "recommendation": "Determine whether the value is real, necessary and authorised for distribution. Replace real personal data with synthetic examples.",
    },
}


# ---------------------------------------------------------------------
# General helpers
# ---------------------------------------------------------------------

def _sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8", errors="replace")).hexdigest()


def _is_placeholder(value: str) -> bool:
    lowered = value.casefold().strip().strip("\"'")
    return (
        not lowered
        or lowered in {"none", "null", "false", "true", "xxxx", "****"}
        or any(marker in lowered for marker in PLACEHOLDER_MARKERS)
    )


def _redact_url(url: str) -> str:
    """Redact URL user information and sensitive query parameter values."""
    try:
        parts = urlsplit(url)
        hostname = parts.hostname or ""

        if ":" in hostname and not hostname.startswith("["):
            hostname = f"[{hostname}]"

        host = hostname
        if parts.port:
            host = f"{host}:{parts.port}"

        if parts.username is not None or parts.password is not None:
            host = "[REDACTED]@" + host

        safe_query = []
        for key, value in parse_qsl(parts.query, keep_blank_values=True):
            if SENSITIVE_QUERY_NAMES.search(key):
                value = "[REDACTED]"
            safe_query.append((key, value))

        from urllib.parse import urlencode

        return urlunsplit((
            parts.scheme,
            host,
            parts.path,
            urlencode(safe_query, safe="[]"),
            parts.fragment,
        ))
    except (ValueError, UnicodeError):
        return "[URL REDACTED]"

def _safe_evidence(line: str, limit: int = 240) -> str:
    """Bound evidence and redact credential-like values and URLs."""

    # Redact complete URLs first so query parameters cannot be
    # mistaken for independent credential assignments.
    redacted = URL_PATTERN.sub(
        lambda match: _redact_url(
            _normalise_url(match.group(0))
        ),
        line,
    )

    # Preserve the assignment prefix and replace only the value.
    def redact_assignment(match):
        value_start = match.start(2) - match.start(0)
        return match.group(0)[:value_start] + "[REDACTED]"

    redacted = SECRET_ASSIGNMENT_PATTERN.sub(
        redact_assignment,
        redacted,
    )

    redacted = re.sub(
        r"(?i)(-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----)"
        r".*?(-----END (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----)",
        r"\1[REDACTED]\2",
        redacted,
        flags=re.DOTALL,
    )

    redacted = re.sub(r"\s+", " ", redacted).strip()

    if len(redacted) > limit:
        redacted = redacted[:limit] + "..."

    return redacted

def _finding(
    rule_id: str,
    *,
    file_path: str,
    line_number: int,
    evidence: str,
    text_hash: str,
    occurrence: int,
    confidence: str | None = None,
) -> Finding:
    details = RULE_DETAILS[rule_id]
    return Finding(
        finding_id=(
            f"{rule_id}-{text_hash[:12]}-{occurrence:04d}"
        ),
        rule_id=rule_id,
        category=details["category"],
        severity=details["severity"],
        confidence=confidence or details["confidence"],
        file_path=file_path,
        line_number=max(1, line_number),
        evidence=_safe_evidence(evidence),
        explanation=details["explanation"],
        impact=details["impact"],
        recommendation=details["recommendation"],
        detection_method="Static pattern, URL and manifest inspection",
        limitations=(
            "Pattern-based analysis cannot establish intent, confirm a "
            "vulnerability or prove data flow. URLs are not contacted, "
            "dependencies are not resolved and scanned code is not executed. "
            "Manual review is required."
        ),
    )


def _normalise_url(match: str) -> str:
    """Remove common trailing punctuation from a URL match."""
    return match.rstrip(".,;:!?)]}")


def _extract_urls(line: str) -> list[str]:
    return [
        _normalise_url(match.group(0))
        for match in URL_PATTERN.finditer(line)
    ]


def _is_manifest(file_path: str) -> bool:
    return Path(file_path).name.casefold() in MANIFEST_FILENAMES


def _is_supported_file(path: Path) -> bool:
    name = path.name.casefold()
    return name in SPECIAL_FILENAMES or path.suffix.casefold() in TEXT_EXTENSIONS


def _is_default_registry(value: str) -> bool:
    normalised = value.strip().rstrip("/") + "/"
    return normalised.casefold() in {
        item.rstrip("/").casefold() + "/"
        for item in DEFAULT_REGISTRIES
    }


# ---------------------------------------------------------------------
# URL inventory and dependency inventory
# ---------------------------------------------------------------------

def _dependency_inventory(
    text: str,
    file_path: str,
) -> list[dict[str, object]]:
    """Extract simple dependency declarations without resolving them."""
    filename = Path(file_path).name.casefold()
    dependencies: list[dict[str, object]] = []

    def add(name: str, version: str, line_number: int, source: str) -> None:
        clean_name = name.strip().strip("\"'")
        clean_version = version.strip().strip("\"'")
        if not clean_name:
            return
        dependencies.append({
            "name": clean_name,
            "version": clean_version,
            "file_path": file_path,
            "line_number": line_number,
            "source": source,
        })

    if filename.startswith("requirements") or filename == "pipfile":
        for line_number, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith(("#", "-")):
                continue
            if stripped.startswith(("http://", "https://", "git+")):
                add(stripped, "", line_number, "direct-source")
                continue

            match = re.match(
                r"^([A-Za-z0-9_.-]+)\s*(.*)$",
                stripped,
            )
            if match:
                add(match.group(1), match.group(2), line_number, "python-requirement")

    elif filename == "package.json":
        try:
            data = json.loads(text)
            for section in (
                "dependencies",
                "devDependencies",
                "optionalDependencies",
                "peerDependencies",
            ):
                values = data.get(section, {})
                if isinstance(values, dict):
                    for name, version in values.items():
                        if isinstance(version, str):
                            line_number = _line_for_dependency(text, name)
                            add(name, version, line_number, section)
        except (ValueError, TypeError, AttributeError):
            pass

    elif filename == "pyproject.toml":
        try:
            data = tomllib.loads(text)
            project = data.get("project", {})
            values = project.get("dependencies", [])
            if isinstance(values, list):
                for value in values:
                    if isinstance(value, str):
                        match = re.match(
                            r"\s*([A-Za-z0-9_.-]+)\s*(.*)",
                            value,
                        )
                        if match:
                            add(
                                match.group(1),
                                match.group(2),
                                _line_for_dependency(text, value),
                                "project.dependencies",
                            )
        except (ValueError, TypeError, AttributeError):
            pass

    elif filename == "go.mod":
        for line_number, line in enumerate(text.splitlines(), 1):
            match = re.match(
                r"\s*(?:require\s+)?([A-Za-z0-9_./-]+)\s+(v[0-9][^\s]*)",
                line,
            )
            if match:
                add(match.group(1), match.group(2), line_number, "go.mod")

    elif filename == "cargo.toml":
        section = ""
        for line_number, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                section = stripped.casefold()
                continue
            if section in {"[dependencies]", "[dev-dependencies]", "[build-dependencies]"}:
                match = re.match(r"([A-Za-z0-9_-]+)\s*=\s*(.+)", stripped)
                if match:
                    add(match.group(1), match.group(2), line_number, section)

    elif filename in {"gemfile", "composer.json"}:
        for line_number, line in enumerate(text.splitlines(), 1):
            match = re.search(
                r"""["']([A-Za-z0-9_./-]+)["']\s*(?:=>|:)\s*["']([^"']+)["']""",
                line,
            )
            if match:
                add(match.group(1), match.group(2), line_number, filename)

    return dependencies


def _line_for_dependency(text: str, name: str) -> int:
    for line_number, line in enumerate(text.splitlines(), 1):
        if name in line:
            return line_number
    return 1


def extract_resource_inventory(
    text: str,
    file_path: str = "<memory>",
) -> dict[str, list[dict[str, object]]]:
    """Return URL and dependency inventory separately from risk findings."""
    urls: list[dict[str, object]] = []

    for line_number, line in enumerate(text.splitlines(), 1):
        for url in _extract_urls(line):
            urls.append({
                "url": _redact_url(url),
                "file_path": file_path,
                "line_number": line_number,
            })

    return {
        "urls": urls,
        "dependencies": _dependency_inventory(text, file_path),
    }


# ---------------------------------------------------------------------
# URL analysis
# ---------------------------------------------------------------------

def _url_host(url: str) -> str:
    try:
        return (urlsplit(url).hostname or "").casefold().rstrip(".")
    except ValueError:
        return ""


def _is_ip_literal(host: str) -> bool:
    if not host:
        return False
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _is_raw_download(url: str, host: str) -> bool:
    if host in RAW_DOWNLOAD_HOSTS:
        return True
    lowered = url.casefold()
    return bool(
        re.search(
            r"/(?:download|raw)(?:/|$|\?)",
            lowered,
        )
        or re.search(r"\.(?:zip|tar|gz|whl|exe|bin)(?:\?|$)", lowered)
    )


def _is_shortener(host: str) -> bool:
    return host in SHORTENER_DOMAINS


def _url_findings(
    text: str,
    file_path: str,
    text_hash: str,
) -> list[Finding]:
    findings: list[Finding] = []
    occurrence = 0
    lines = text.splitlines()

    for line_number, line in enumerate(lines, 1):
        for url in _extract_urls(line):
            host = _url_host(url)
            occurrence += 1
            findings.append(_finding(
                "NET-001",
                file_path=file_path,
                line_number=line_number,
                evidence=url,
                text_hash=text_hash,
                occurrence=occurrence,
            ))

            try:
                parts = urlsplit(url)
            except ValueError:
                parts = None

            if parts and (
                parts.username is not None
                or parts.password is not None
                or any(
                    SENSITIVE_QUERY_NAMES.search(key)
                    for key, _ in parse_qsl(parts.query, keep_blank_values=True)
                )
            ):
                occurrence += 1
                findings.append(_finding(
                    "NET-004",
                    file_path=file_path,
                    line_number=line_number,
                    evidence=url,
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))

            if _is_raw_download(url, host):
                occurrence += 1
                findings.append(_finding(
                    "NET-005",
                    file_path=file_path,
                    line_number=line_number,
                    evidence=url,
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))

            if _is_shortener(host):
                occurrence += 1
                findings.append(_finding(
                    "NET-006",
                    file_path=file_path,
                    line_number=line_number,
                    evidence=url,
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))

            if _is_ip_literal(host):
                occurrence += 1
                findings.append(_finding(
                    "NET-007",
                    file_path=file_path,
                    line_number=line_number,
                    evidence=url,
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))

    for index, line in enumerate(lines):
        if TRANSMISSION_PATTERN.search(line):
            occurrence += 1
            findings.append(_finding(
                "NET-002",
                file_path=file_path,
                line_number=index + 1,
                evidence=line,
                text_hash=text_hash,
                occurrence=occurrence,
            ))

    # Proximity heuristic only: a remote-fetch indicator and dynamic
    # execution within an eight-line window produce a critical indicator.
    for index, line in enumerate(lines):
        if not REMOTE_FETCH_PATTERN.search(line):
            continue

        end = min(len(lines), index + 8)
        for target_index in range(index, end):
            if DYNAMIC_EXECUTION_PATTERN.search(lines[target_index]):
                occurrence += 1
                findings.append(_finding(
                    "NET-003",
                    file_path=file_path,
                    line_number=index + 1,
                    evidence="\n".join(lines[index:end]),
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))
                break

    return findings


# ---------------------------------------------------------------------
# Dependency analysis
# ---------------------------------------------------------------------

def _dependency_findings(
    text: str,
    file_path: str,
    text_hash: str,
) -> list[Finding]:
    filename = Path(file_path).name.casefold()
    if not _is_manifest(file_path):
        return []

    findings: list[Finding] = []
    occurrence = 0
    lines = text.splitlines()

    for line_number, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if re.search(r"(?i)\b(?:git\+https?|https?|ssh)://", stripped):
            occurrence += 1
            findings.append(_finding(
                "DEP-002",
                file_path=file_path,
                line_number=line_number,
                evidence=line,
                text_hash=text_hash,
                occurrence=occurrence,
            ))

        if filename.startswith("requirements") or filename == "pipfile":
            if (
                re.match(r"^[A-Za-z0-9_.-]+(?:\[[^\]]+\])?\s*$", stripped)
                or re.match(
                    r"^[A-Za-z0-9_.-]+\s*(?:>=|<=|~=|!=|>|<)\s*[^=].*$",
                    stripped,
                )
            ):
                occurrence += 1
                findings.append(_finding(
                    "DEP-001",
                    file_path=file_path,
                    line_number=line_number,
                    evidence=line,
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))

        if filename == ".npmrc" or filename == ".pypirc":
            registry_match = re.search(
                r"(?i)(?:registry|index-url|extra-index-url)\s*=\s*(\S+)",
                stripped,
            )
            if registry_match:
                registry = registry_match.group(1)
                if not _is_default_registry(registry):
                    occurrence += 1
                    findings.append(_finding(
                        "DEP-003",
                        file_path=file_path,
                        line_number=line_number,
                        evidence=line,
                        text_hash=text_hash,
                        occurrence=occurrence,
                    ))

    if filename == "package.json":
        try:
            data = json.loads(text)
            scripts = data.get("scripts", {})
            if isinstance(scripts, dict):
                for hook_name, command in scripts.items():
                    if hook_name.casefold() in INSTALL_HOOK_NAMES:
                        occurrence += 1
                        line_number = _line_for_dependency(text, f'"{hook_name}"')
                        findings.append(_finding(
                            "DEP-004",
                            file_path=file_path,
                            line_number=line_number,
                            evidence=f"{hook_name}: {command}",
                            text_hash=text_hash,
                            occurrence=occurrence,
                        ))
        except (ValueError, TypeError, AttributeError):
            pass

    if filename == "pyproject.toml":
        try:
            data = tomllib.loads(text)
            build_system = data.get("build-system", {})
            backend = build_system.get("build-backend")
            if backend:
                occurrence += 1
                findings.append(_finding(
                    "DEP-004",
                    file_path=file_path,
                    line_number=_line_for_dependency(text, "build-backend"),
                    evidence=f"build-backend = {backend}",
                    text_hash=text_hash,
                    occurrence=occurrence,
                    confidence="low",
                ))
        except (ValueError, TypeError, AttributeError):
            pass

    return findings


# ---------------------------------------------------------------------
# Data-exposure analysis
# ---------------------------------------------------------------------

def _data_findings(
    text: str,
    file_path: str,
    text_hash: str,
) -> list[Finding]:
    findings: list[Finding] = []
    occurrence = 0
    lines = text.splitlines()

    for line_number, line in enumerate(lines, 1):
        secret_match = SECRET_ASSIGNMENT_PATTERN.search(line)
        if secret_match:
            value = secret_match.group(2).strip().strip("\"'")
            if not _is_placeholder(value):
                occurrence += 1
                findings.append(_finding(
                    "DATA-001",
                    file_path=file_path,
                    line_number=line_number,
                    evidence=line,
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))

        if PRIVATE_KEY_MARKER.search(line):
            occurrence += 1
            findings.append(_finding(
                "DATA-002",
                file_path=file_path,
                line_number=line_number,
                evidence=line,
                text_hash=text_hash,
                occurrence=occurrence,
            ))

        email_match = EMAIL_PATTERN.search(line)
        if email_match and not _is_placeholder(email_match.group(0).split("@", 1)[0]):
            occurrence += 1
            findings.append(_finding(
                "DATA-004",
                file_path=file_path,
                line_number=line_number,
                evidence=line,
                text_hash=text_hash,
                occurrence=occurrence,
            ))

    # A sensitive-file reference and a transmission indicator within
    # eight lines are a review signal, not proof of data flow.
    for index, line in enumerate(lines):
        if not SENSITIVE_FILE_PATTERN.search(line):
            continue

        end = min(len(lines), index + 8)
        for target_index in range(index, end):
            if TRANSMISSION_PATTERN.search(lines[target_index]):
                occurrence += 1
                findings.append(_finding(
                    "DATA-003",
                    file_path=file_path,
                    line_number=index + 1,
                    evidence="\n".join(lines[index:end]),
                    text_hash=text_hash,
                    occurrence=occurrence,
                ))
                break

    return findings


# ---------------------------------------------------------------------
# Public analysis interfaces
# ---------------------------------------------------------------------

def analyse_text(
    text: str,
    file_path: str = "<memory>",
) -> list[Finding]:
    """Analyse supplied text without executing or contacting its contents."""
    if not isinstance(text, str) or "\x00" in text:
        return []

    encoded = text.encode("utf-8", errors="replace")
    if len(encoded) > MAX_FILE_BYTES:
        return []

    text_hash = _sha256(text)
    findings = []
    findings.extend(_url_findings(text, file_path, text_hash))
    findings.extend(_dependency_findings(text, file_path, text_hash))
    findings.extend(_data_findings(text, file_path, text_hash))

    return findings


def _read_text_file(path: Path) -> str | None:
    """Read a bounded UTF-8 file as data. Never execute or import it."""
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


def analyse_file(
    path: str | Path,
    relative_to: str | Path | None = None,
) -> list[Finding]:
    """Analyse one supported text or manifest file."""
    file_path = Path(path)

    if not _is_supported_file(file_path):
        return []

    text = _read_text_file(file_path)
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
    extensions: Iterable[str] | None = None,
) -> list[Finding]:
    """Recursively analyse supported files under a selected directory."""
    root = Path(directory).resolve()
    if not root.is_dir():
        raise NotADirectoryError(str(root))

    allowed_extensions = (
        {extension.casefold() for extension in extensions}
        if extensions is not None
        else None
    )

    findings: list[Finding] = []

    for path in sorted(root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue

        if not _is_supported_file(path):
            continue

        if allowed_extensions is not None:
            if path.suffix.casefold() not in allowed_extensions:
                continue

        try:
            path.resolve().relative_to(root)
        except (OSError, ValueError):
            continue

        findings.extend(analyse_file(path, relative_to=root))

    return findings


def findings_to_dict(
    findings: Iterable[Finding],
) -> list[dict[str, object]]:
    """Convert findings to JSON-compatible dictionaries."""
    return [
        {
            "finding_id": finding.finding_id,
            "rule_id": finding.rule_id,
            "category": finding.category,
            "severity": finding.severity,
            "confidence": finding.confidence,
            "file_path": finding.file_path,
            "line_number": finding.line_number,
            "evidence": finding.evidence,
            "explanation": finding.explanation,
            "impact": finding.impact,
            "recommendation": finding.recommendation,
            "detection_method": finding.detection_method,
            "limitations": finding.limitations,
        }
        for finding in findings
    ]


def severity_score(findings: Iterable[Finding]) -> int:
    """Return the highest finding severity, or zero when none exist."""
    return max(
        (
            SEVERITY_ORDER[finding.severity]
            for finding in findings
            if finding.severity in SEVERITY_ORDER
        ),
        default=0,
    )