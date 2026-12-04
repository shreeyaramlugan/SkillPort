# SkillPort — Sprint 00 Updated Risk Register

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation
**Work package:** WP07 — Sprint Review and Formal Closure
**Document:** Updated Risk Register
**Version:** 1.0
**Status:** Approved
**Review date:** 4 December 2026

---

## 1. Purpose

This risk register consolidates the technical, security, platform and operational risks identified during Sprint 00.

It records:

- The risk and its potential impact.
- Likelihood and impact assessments.
- Existing controls and evidence.
- Required mitigation actions.
- Residual risk.
- Accountable role.
- Recommended follow-up work.

The register distinguishes between risks that have been reduced through experimentation and risks that remain unresolved.

## 2. Risk assessment methodology

### Likelihood

| Rating | Meaning |
|---|---|
| Low | Unlikely under expected operating conditions |
| Medium | Plausible and may occur |
| High | Likely to occur without additional controls |

### Impact

| Rating | Meaning |
|---|---|
| Low | Limited inconvenience or recoverable issue |
| Medium | Material workflow disruption or incorrect result |
| High | Significant security, integrity or product failure |
| Critical | Severe compromise, unsafe execution or serious data exposure |

### Residual risk

Residual risk represents the exposure remaining after currently implemented controls and proposed mitigations are considered.

The ratings are qualitative Sprint 00 assessments, not statistically measured probabilities.

## 3. Consolidated risk register

| ID | Risk | Likelihood | Impact | Current residual |
|---|---|---|---|---|
| R-001 | Malicious or manipulated Skill instructions | High | Critical | High |
| R-002 | Downloaded scripts execute unexpectedly | Medium | Critical | Medium |
| R-003 | Static analyser misses malicious behaviour | High | High | High |
| R-004 | False positives cause incorrect security warnings | High | Medium | Medium |
| R-005 | Sensitive information appears in evidence or reports | Medium | High | Medium |
| R-006 | Unsafe paths or malicious archive structures | Medium | Critical | Medium |
| R-007 | GitHub API limits or incomplete repository responses | Medium | High | Medium |
| R-008 | Large or complex repositories exceed processing limits | Medium | High | Medium |
| R-009 | Claude platform or account restrictions prevent installation | Medium | High | Medium |
| R-010 | Skill package is structurally incompatible with Claude | Medium | High | Low |
| R-011 | External network or dependency requirements are unavailable | Medium | Medium | Medium |
| R-012 | Claude platform changes invalidate installation guidance | Medium | Medium | Medium |
| R-013 | ZIP upload limits or cross-device behaviour differ from assumptions | Medium | Medium | Medium |
| R-014 | Incomplete test coverage creates unjustified confidence | High | High | High |

---

## 4. Detailed risk records

### R-001 — Malicious or manipulated Skill instructions

**Category:** Prompt injection and instruction manipulation
**Source:** TH-01, TH-07, TH-08

**Description:** A public GitHub Skill may contain instructions designed to manipulate Claude, override expected behaviour, request sensitive information or induce unauthorised actions.

**Potential impact:**
- Unintended disclosure of user information.
- Unsafe actions performed under misleading instructions.
- Misuse of available capabilities.
- Reduced trust in SkillPort recommendations.

**Existing controls:**
- Static instruction analyser.
- Seven instruction detection rules.
- Supporting-resource inspection.
- Evidence redaction.
- Integrated findings and confidence reporting.

**Mitigation:**
1. Scan the mandatory `SKILL.md`.
2. Scan relevant supporting instruction files.
3. Display high and critical findings clearly.
4. Preserve evidence excerpts and affected file paths.
5. Explain that findings require human review.
6. Never treat a clean scan as proof of safety.

**Accountable owner:** Security Engineering
**Follow-up:** Sprint 01 — integrate security assessment into the Skill inspection workflow.

**Residual risk:** High. Static analysis cannot reliably understand every instruction or its effect on Claude.

### R-002 — Unexpected execution of downloaded scripts

**Category:** Dangerous code execution
**Source:** TH-03

**Description:** Downloaded scripts could execute during inspection, packaging or validation if implementation code accidentally imports or invokes them.

**Potential impact:**
- Local system compromise.
- Unauthorised file modification.
- Credential exposure.
- Unintended network activity.

**Existing controls:**
- Static-only analysers.
- No-execution test coverage.
- No dependency installation.
- No automatic shell execution.
- No execution of downloaded scripts during WP02–WP06.

**Mitigation:**
1. Maintain a strict separation between file reading and execution.
2. Do not import downloaded Python modules.
3. Do not invoke scripts to determine their behaviour.
4. Review every subprocess or shell integration point.
5. Add regression tests for execution prevention.
6. Require a separate architecture and security review before introducing any execution-based feature.

**Accountable owner:** Security Engineering

**Follow-up:** Sprint 01 — implement and test the no-execution boundary throughout the end-to-end workflow.

**Residual risk:** Medium. The tested analysis paths did not execute supplied code, but future integration errors remain possible.

### R-003 — Static analysis misses malicious behaviour

**Category:** Detection limitations
**Source:** TH-01 to TH-09

**Description:** The current analysers rely on regular expressions and heuristics rather than complete language parsing or semantic analysis.

**Potential impact:**
- Malicious behaviour remains undetected.
- Indirect execution or aliases evade detection.
- Complex data flows are missed.
- Users overestimate the reliability of security results.

**Existing controls:**
- Multiple detection categories.
- Confidence and severity separation.
- Integrated correlation.
- Explicit limitations in reports.
- 115 passing security tests.

**Mitigation:**
1. Expand controlled security fixtures.
2. Add obfuscated and indirect behaviour test cases.
3. Improve language-specific parsing where justified.
4. Evaluate false negatives using a larger test corpus.
5. Keep scanner limitations visible in all reports.
6. Avoid describing the analyser as a malware detector or security guarantee.

**Accountable owner:** Security Engineering

**Follow-up:** Sprint 01 — establish a larger validation corpus and improve detection coverage.

**Residual risk:** High. Static pattern matching cannot guarantee complete detection.

### R-004 — False-positive security findings

**Category:** Detection accuracy

**Description:** Legitimate code or documentation may contain patterns that resemble dangerous behaviour.

**Potential impact:**
- Safe Skills are incorrectly flagged.
- Users reject useful Skills.
- Security warnings lose credibility.
- Manual review becomes unnecessarily expensive.

**Existing controls:**
- Contextual confidence.
- Rule-specific detection.
- Severity and confidence represented separately.
- Benign fixture tests.

**Mitigation:**
1. Add benign examples for every detection category.
2. Refine rules using observed false positives.
3. Show the evidence supporting each finding.
4. Avoid automatic rejection based only on a pattern match.
5. Preserve the distinction between suspicious indicators and confirmed malicious behaviour.

**Accountable owner:** Security Engineering

**Follow-up:** Sprint 01 — establish false-positive review and regression procedures.

**Residual risk:** Medium.

### R-005 — Sensitive information exposure in reports

**Category:** Data exposure
**Source:** TH-02

**Description:** Downloaded Skills may contain credentials, tokens, private keys, email addresses or other sensitive values. Evidence excerpts could inadvertently reproduce these values.

**Potential impact:**
- Credential disclosure.
- Accidental exposure in saved reports.
- Increased impact of compromised repositories or logs.

**Existing controls:**
- Common secret-pattern redaction.
- Evidence excerpt limits.
- Sensitive URL parameter redaction.
- Private-key marker handling.

**Mitigation:**
1. Expand secret redaction coverage.
2. Avoid storing complete source files in reports.
3. Review all generated evidence fields.
4. Redact sensitive URL parameters and credential values.
5. Avoid transmitting scanned source content to external services without separate approval.

**Accountable owner:** Security Engineering

**Follow-up:** Sprint 01 — validate redaction across all analyser outputs and reporting paths.

**Residual risk:** Medium. Pattern-based redaction cannot recognise every custom secret format.

### R-006 — Unsafe paths and malicious archive structures

**Category:** Ingestion and archive processing
**Source:** TH-09

**Description:** Repository paths or archive entries may contain traversal patterns, symbolic links, unexpected structures or resource-exhaustion characteristics.

**Potential impact:**
- Files written outside the intended directory.
- Overwriting unintended files.
- Resource exhaustion.
- Incorrect Skill reconstruction.

**Existing controls:**
- Static path checks.
- Symlink skipping in analysers.
- Bounded file reads.
- ZIP structure and integrity verification.
- Unsafe path checks in WP04.

**Mitigation:**
1. Normalise and validate repository paths.
2. Reject traversal outside the selected Skill directory.
3. Reject unsafe ZIP entry names.
4. Enforce archive entry-count and uncompressed-size limits.
5. Inspect compression ratios.
6. Handle symbolic links and platform-specific reparse points explicitly.
7. Test malformed archives and unusual filesystem structures.

**Accountable owner:** Software Engineering

**Follow-up:** Sprint 01 — implement a dedicated safe path and archive validation layer.

**Residual risk:** Medium. Not every filesystem and archive edge case has been tested.

### R-007 — GitHub API limits and incomplete responses

**Category:** External service dependency
**Source:** WP02

**Description:** GitHub API rate limits, response truncation, availability or access restrictions may prevent complete repository inspection.

**Potential impact:**
- Missing Skills or files.
- Incomplete inventories.
- Failed packaging operations.
- Incorrect claims that a repository has been fully inspected.

**Existing controls:**
- Unauthenticated access tested.
- Rate-limit information retrieved.
- Recursive tree truncation checked.
- Invalid inputs rejected.

**Mitigation:**
1. Check API rate limits before large operations.
2. Detect truncated tree responses.
3. Never silently treat incomplete responses as complete.
4. Implement bounded retries for transient failures.
5. Provide clear rate-limit and incomplete-inspection messages.
6. Allow the user to retry after the limit resets.

**Accountable owner:** Software Engineering

**Follow-up:** Sprint 01 — implement GitHub retrieval error handling and completeness checks.

**Residual risk:** Medium.

### R-008 — Large or complex repositories exceed processing limits

**Category:** Performance and reliability

**Description:** Large repositories may exceed practical retrieval, memory, processing or file-generation limits.

**Potential impact:**
- Incomplete discovery.
- Timeouts.
- Failed packaging.
- Excessive processing cost.
- Poor user experience.

**Existing controls:**
- Bounded file reads.
- Representative repository tests.
- Recursive tree inspection.
- File-size safeguards.

**Mitigation:**
1. Introduce repository and file-count limits.
2. Process large inventories in bounded stages.
3. Avoid retrieving irrelevant repository content.
4. Report skipped or unsupported content.
5. Test representative small, medium and large repositories.
6. Provide clear recovery guidance.

**Accountable owner:** Software Engineering

**Follow-up:** Sprint 01 — define processing limits and implement graceful incomplete-result handling.

**Residual risk:** Medium.

### R-009 — Claude account or organisation restrictions

**Category:** Platform dependency
**Source:** WP01

**Description:** Account capabilities, administrator policies or network restrictions may prevent SkillPort from accessing required functionality.

**Potential impact:**
- GitHub retrieval unavailable.
- File creation or download unavailable.
- Skill installation blocked.
- Different behaviour across accounts.

**Existing controls:**
- Free personal account inspected.
- Skills management and code execution settings accessible.
- Organisation restrictions documented.

**Mitigation:**
1. Detect unavailable capabilities where possible.
2. Explain required settings.
3. Provide organisation administrator guidance.
4. Avoid assuming plan tier guarantees capability.
5. Provide a clear failure path when required functionality is unavailable.

**Accountable owner:** Product and Architecture

**Follow-up:** Sprint 01 — implement capability checks and user-facing prerequisite guidance.

**Residual risk:** Medium. Organisation-managed configurations remain untested.

### R-010 — Incorrect Skill package structure

**Category:** Packaging compatibility
**Source:** WP04 and WP05

**Description:** A generated ZIP may have incorrect directory nesting, missing `SKILL.md`, invalid metadata or unsuitable path separators.

**Potential impact:**
- Claude rejects the package.
- Skill installation fails.
- Supporting resources are omitted.
- Users receive unusable archives.

**Existing controls:**
- ZIP hierarchy verification.
- Git blob integrity comparison.
- Harmless installation fixture.
- Web and Desktop upload tests.
- Web invalid-package rejection and recovery test.

**Mitigation:**
1. Validate `SKILL.md` and metadata before packaging.
2. Enforce one correctly named top-level Skill directory.
3. Normalise ZIP paths to forward slashes.
4. Verify all expected files are present.
5. Reopen and inspect the completed archive.
6. Maintain the installation fixture as a regression test.

**Accountable owner:** Software Engineering

**Follow-up:** Sprint 01 — implement repeatable package validation and automated regression checks.

**Residual risk:** Low for the tested package structure; broader Skill compatibility remains unverified.

### R-011 — External network and dependency requirements

**Category:** Network and supply chain
**Source:** WP06

**Description:** A Skill may rely on external network access, unpinned dependencies, custom package registries or installation hooks.

**Potential impact:**
- Skill behaviour differs across accounts.
- Dependencies are unavailable.
- Supply-chain exposure.
- Users incorrectly assume external requirements are satisfied.

**Existing controls:**
- Static network and dependency analyser.
- Dependency manifest inventory.
- No dependency installation.
- No automatic requests to discovered URLs.

**Mitigation:**
1. Inventory dependencies and network references.
2. Flag unpinned and direct-source dependencies.
3. Identify installation hooks.
4. Clearly distinguish static findings from verified behaviour.
5. Never install or resolve dependencies automatically.
6. Explain external requirements before installation.

**Accountable owner:** Security Engineering

**Follow-up:** Sprint 01 — integrate dependency and network findings into the user-facing assessment.

**Residual risk:** Medium.

### R-012 — Claude platform changes

**Category:** External platform change

**Description:** Claude may change Skill requirements, upload interfaces, capability restrictions or installation behaviour.

**Potential impact:**
- Installation guidance becomes outdated.
- Previously valid packages are rejected.
- Required capabilities become unavailable.

**Existing controls:**
- Platform requirements documented.
- Practical Web and Desktop tests completed.
- Capability-based design recommendation.

**Mitigation:**
1. Keep platform requirements documented separately from general Agent Skills specifications.
2. Avoid hardcoding assumptions unnecessarily.
3. Maintain a repeatable installation test.
4. Review official documentation when platform behaviour changes.
5. Revalidate the workflow before major releases.

**Accountable owner:** Product and Architecture

**Follow-up:** Sprint 01 — establish platform compatibility checks and documentation maintenance.

**Residual risk:** Medium.

### R-013 — ZIP upload limits and cross-device behaviour

**Category:** Platform compatibility

**Description:** Maximum ZIP upload size and synchronisation behaviour between Claude Web and Desktop have not been established.

**Potential impact:**
- Larger Skills cannot be uploaded.
- Installed Skills may not appear consistently across devices.
- Users may misunderstand installation scope.

**Existing controls:**
- Independent Web and Desktop installation tests.
- Separate upload and activation instructions.

**Mitigation:**
1. Investigate upload-size boundaries.
2. Test synchronisation separately.
3. Document any platform-specific differences.
4. Avoid promising cross-device availability without evidence.

**Accountable owner:** Product and Architecture

**Follow-up:** Sprint 01 — perform targeted platform compatibility experiments.

**Residual risk:** Medium.

### R-014 — Incomplete validation creates unjustified confidence

**Category:** Quality assurance and governance

**Description:** A limited test corpus and representative experiments may create an impression that SkillPort supports every Skill structure or detects all security threats.

**Potential impact:**
- Unsupported product claims.
- Unsafe recommendations.
- Incorrect release decisions.
- Poorly understood residual exposure.

**Existing controls:**
- 115 passing tests.
- Documented experimental scope.
- Explicit limitations in evidence reports.
- Separate feasibility and production-readiness conclusions.

**Mitigation:**
1. Preserve evidence classifications.
2. Distinguish tested, documented and unverified behaviour.
3. Expand test coverage incrementally.
4. Track unresolved risks across sprints.
5. Require evidence before changing feasibility claims.
6. Review the risk register at each sprint boundary.

**Accountable owner:** Project and Quality Assurance

**Follow-up:** Sprint 01 — define acceptance tests and evidence requirements for each implementation increment.

**Residual risk:** High until broader validation is completed.

---

## 5. Risk ownership

Owners are accountable project roles, not claims that a dedicated team member has already been assigned.

| Role | Responsibility |
|---|---|
| Project and Quality Assurance | Risk governance, evidence review and sprint acceptance |
| Product and Architecture | Scope, platform compatibility and architecture decisions |
| Software Engineering | GitHub retrieval, file processing, packaging and integration |
| Security Engineering | Static analysis, security controls, redaction and threat coverage |

For an individual project, these roles may be performed by the same developer. The responsibilities should nevertheless remain distinct.

## 6. Highest-priority residual risks

The following risks should receive particular attention before a production release:

1. **R-001 — Malicious or manipulated Skill instructions**
2. **R-003 — Static analysis detection limitations**
3. **R-006 — Unsafe paths and archive processing**
4. **R-014 — Incomplete validation and unjustified confidence**

These risks directly affect user safety, package integrity and the credibility of SkillPort's security assessment.

## 7. Risk acceptance principles

The following conditions apply:

- Critical security findings must not be silently ignored.
- No downloaded script may execute during the normal workflow.
- Incomplete scans must not be reported as clean scans.
- A security score must not be presented as a guarantee of safety.
- Users must be informed when a required Claude capability is unavailable.
- Installation must remain user-controlled.
- Unresolved high residual risks must be visible during release decisions.

## 8. Review schedule

| Review point | Required activity |
|---|---|
| Sprint 01 planning | Confirm owners and prioritise mitigations |
| Sprint 01 implementation | Update risks when controls are implemented |
| Sprint 01 review | Reassess likelihood, impact and residual exposure |
| Pre-release review | Reassess all high and critical residual risks |

## 9. Conclusion

Sprint 00 identified and documented the main architectural, security, platform, processing and compatibility risks associated with SkillPort.

The implemented controls reduce several risks, particularly around static inspection, bounded file processing, ZIP verification and user-controlled installation.

However, the security analysers remain heuristic, and broader compatibility and scale testing is still required.

The risk register must remain an active project control rather than a document completed once at the end of Sprint 00.

**Document status:** Approved
