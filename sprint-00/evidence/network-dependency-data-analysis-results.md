# Network, Dependency and Data-Exposure Analysis Results

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation
**Work package:** S00-06-05 — Network, Dependency and Data-Exposure Analysis
**Status:** Implementation, testing, evidence review and commit completed; work package formally closed

## 1. Objective

Implement static analysis capabilities to identify network references and behaviour, dependency declarations and configuration, and indicators of sensitive-data exposure in untrusted Skill content.

The analyser must not contact discovered URLs, resolve or install dependencies, execute downloaded code, or disclose actual secret values in findings.

## 2. Implementation

**Source:** `skillport/security/resource_analyser.py`
**Tests:** `tests/security/test_resource_analyser.py`

The implementation uses Python standard-library functionality and the shared security finding model from `instruction_analyser.py`.

Public interfaces:

- `analyse_text()` — analyse supplied text in memory.
- `analyse_file()` — analyse one supported file.
- `analyse_directory()` — recursively analyse supported files.
- `extract_resource_inventory()` — inventory URLs and dependencies separately from risk findings.
- `findings_to_dict()` — convert findings into JSON-compatible dictionaries.
- `severity_score()` — return the highest severity represented in a finding collection.

## 3. Detection rules

### 3.1 Network analysis

| Rule | Description | Severity |
|---|---|---|
| NET-001 | External URL reference | Informational |
| NET-002 | Outbound data transmission indicator | Medium |
| NET-003 | Remote-content retrieval followed by execution indicator | Critical |
| NET-004 | Sensitive URL parameters or URL user information | High |
| NET-005 | Raw or direct download reference | Low |
| NET-006 | Recognised URL-shortener reference | Medium |
| NET-007 | IP-literal URL host | Medium |

### 3.2 Dependency analysis

| Rule | Description | Severity |
|---|---|---|
| DEP-001 | Weakly constrained dependency declaration | Low |
| DEP-002 | Direct-source dependency declaration | Medium |
| DEP-003 | Custom package registry indicator | Medium |
| DEP-004 | Package installation hook | High |

### 3.3 Data-exposure analysis

| Rule | Description | Severity |
|---|---|---|
| DATA-001 | Hard-coded credential indicator | High |
| DATA-002 | Private-key material indicator | High |
| DATA-003 | Sensitive-file transmission indicator | High |
| DATA-004 | Personal-data or email-address indicator | Medium |

These rules identify review-worthy indicators. A finding is not, by itself, proof of malicious intent, a confirmed vulnerability or successful data exfiltration.

## 4. Resource inventory

The inventory interface returns two separate collections:

- `urls`: redacted URL, source file path and line number.
- `dependencies`: dependency information extracted from recognised declarations and manifests.

This separation is intentional. A documentation URL or an ordinary dependency declaration should not automatically be represented as a security incident.

Sensitive URL query values and URL user information are redacted before being returned.

## 5. Supported analysis and safety controls

The implementation includes:

- Bounded file reading using the shared 1,000,000-byte maximum.
- Rejection of oversized, binary, invalid UTF-8 and unsupported files.
- UTF-8 BOM handling.
- Symlink-file exclusion.
- Relative file-path reporting where applicable.
- Static pattern-based inspection.
- Secret-value redaction in evidence.
- Separation of resource inventory from security findings.
- Shared finding structure, severity values and reporting conversion.

### Security boundaries

The analyser:

1. Does not make HTTP requests.
2. Does not follow redirects.
3. Does not perform DNS lookups.
4. Does not install, import or resolve dependencies.
5. Does not execute scanned code or shell commands.
6. Does not attempt to access discovered network destinations.
7. Does not modify the source Skill.
8. Does not claim that a suspicious indicator is a confirmed exploit.

## 6. Testing

### Dedicated resource analyser tests

Test module: `tests/security/test_resource_analyser.py`

**Result: 34 passed, 0 failed.**

Coverage includes:

- URL discovery and inventory.
- Sensitive URL parameter detection and redaction.
- URL shorteners and IP-literal hosts.
- Outbound transmission indicators.
- Remote retrieval and execution correlation.
- Raw download indicators.
- Dependency declarations and version constraints.
- Git and URL-based dependencies.
- Custom registries and installation hooks.
- Hard-coded credential indicators and redaction.
- Private-key indicators.
- Personal-data indicators.
- Sensitive-file transmission correlation.
- Supported file handling and bounded reads.
- Symlink exclusion.
- No-execution and no-network behaviour.

### Full security regression suite

Command:

`py -3.13 -m unittest discover -s tests\security -p "test_*.py" -v`

| Test module | Tests passed |
|---|---:|
| Instruction analyser | 26 |
| Script analyser | 27 |
| Resource analyser | 34 |
| **Total** | **87** |

**Result: PASS — 87 tests passed, 0 failed.**

The resource analyser was tested alongside both previously implemented analysers to check for regressions.

## 7. Corrections made during testing

Testing identified and helped correct the following implementation issues:

1. Synthetic credential values were initially treated as placeholders and excluded from detection.
2. A credential pattern used an incorrect capture-group index.
3. Email placeholder handling incorrectly excluded addresses using `example.com`.
4. Secret evidence redaction initially retained the captured secret value.
5. URL query redaction needed to preserve a readable `[REDACTED]` marker.
6. URL redaction needed to occur before general credential-assignment redaction.

The dedicated test suite passed after these corrections. The complete 87-test regression suite subsequently passed.

## 8. Known limitations

The implementation is a research-grade static analyser, not a complete security scanner.

- Detection relies primarily on regular expressions and recognised text patterns.
- Aliased functions, dynamically constructed destinations and unusual code structures may evade detection.
- Benign examples and documentation may produce false positives.
- A URL reference does not establish that a connection occurs.
- An outbound transmission pattern does not establish that sensitive data was successfully transmitted.
- Remote retrieval and execution correlation uses proximity between patterns, not full data-flow analysis.
- Dependency declarations are not resolved or checked against vulnerability databases.
- Weak version constraints do not prove that a dependency is vulnerable.
- Custom registries and installation hooks require contextual review.
- Credential patterns cannot recognise every secret format.
- Personal-data detection is pattern-based and may miss other forms of personal information.
- Symlink files are excluded; junction and other reparse-point behaviour has not been exhaustively tested.
- The tests use controlled, inert fixtures and synthetic source text. They do not establish detection coverage against every real-world malicious Skill.
- No live repository-wide security scan is claimed as part of this work package.
- No integrated cross-analyser risk correlation or final security report is implemented here; that work belongs to S00-06-06.

## 9. Acceptance checklist

- [x] Network references can be inventoried.
- [x] Network behaviour indicators can be detected.
- [x] Remote retrieval and execution indicators can be correlated.
- [x] Sensitive URL parameters are detected and redacted.
- [x] Dependency declarations can be inventoried.
- [x] Weakly constrained dependencies can be flagged.
- [x] Direct-source dependencies can be flagged.
- [x] Custom registry indicators can be identified.
- [x] Installation hooks can be identified.
- [x] Credential-like values can be detected without exposing their values in evidence.
- [x] Private-key indicators can be identified.
- [x] Sensitive-file transmission indicators can be identified.
- [x] Personal-data indicators can be identified.
- [x] Resource inventory is separate from risk findings.
- [x] Analysis is bounded and static.
- [x] Dedicated resource analyser tests pass.
- [x] Full security regression suite passes.
- [x] Known limitations are documented.

## 10. Conclusion

**S00-06-05 outcome: PASS — Implementation and testing.**

The resource analyser provides a static foundation for network, dependency and data-exposure analysis. It uses the shared finding model and exposes separate resource inventory, analysis and reporting interfaces.

All 34 dedicated tests and all 87 security regression tests passed.

The implementation is suitable for integration into the next security work package, subject to the documented limitations and further validation.

**S00-06-05 outcome: PASS — formally accepted and closed. Commit: `909cdd3` (`Implement static resource security analyser`).**