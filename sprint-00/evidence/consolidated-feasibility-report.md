# SkillPort — Sprint 00 Consolidated Feasibility Report

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation
**Work package:** WP07 — Sprint Review and Formal Closure
**Document:** Consolidated Feasibility Report
**Evidence period:** 2–4 December 2026
**Status:** Approved

---

## 1. Executive summary

Sprint 00 investigated whether SkillPort could be implemented as a standalone Claude Skill capable of discovering, inspecting, validating and packaging Agent Skills from public GitHub repositories for user-controlled installation into Claude Web and Claude Desktop.

The investigation covered platform requirements, account restrictions, GitHub access, repository inspection, Skill packaging, Claude installation and activation, and static security assessment.

The experiments demonstrated that:

- Public GitHub repositories can be accessed without authentication for the tested operations.
- Agent Skills and their supporting files can be discovered recursively.
- A representative Skill can be reconstructed and packaged into a correctly structured ZIP archive.
- The generated archive can be checked against original GitHub file metadata.
- A harmless test Skill can be uploaded, installed and invoked in Claude Web and Claude Desktop.
- Claude Web rejects the tested invalid package and accepts a corrected package.
- A static security assessment pipeline can inspect instruction files, scripts, supporting resources and dependency manifests without executing downloaded code.

The integrated security test suite completed with 115 tests passed and zero failures.

**Overall feasibility conclusion:** The proposed standalone Skill architecture is technically feasible for the tested workflow and configurations. Important limitations remain around static-analysis coverage, platform variability, large-repository handling and untested account or organisation configurations.

This report does not constitute a production-readiness certification or the formal Sprint 00 gate decision.

## 2. Project objective

The objective of Sprint 00 was to validate the feasibility of a standalone Claude Skill that can:

1. Accept public GitHub repository locations.
2. Discover Agent Skills recursively.
3. identify mandatory `SKILL.md` files.
4. Associate relevant supporting resources with each Skill.
5. Retrieve the required files.
6. Validate metadata and directory structure.
7. Inspect downloaded content using strict static security controls.
8. Reconstruct the selected Skill's directory structure.
9. Generate and verify a correctly structured ZIP archive.
10. Prepare the archive for user-controlled installation in Claude Web and Desktop.

The project explicitly excluded Claude Code, private repository support, a separate helper application, dependency installation and automatic modification of Claude.

## 3. Approved architectural direction

ADR-001 records the selected architecture:

**Standalone Claude Skill.**

The architecture must operate within Claude's available capabilities and preserve the following boundaries:

- No Claude Code dependency.
- No separate SkillPort helper application.
- No independent backend service as a prerequisite.
- Public GitHub repositories only for the initial scope.
- Static inspection of downloaded content.
- No execution of downloaded scripts.
- No automatic dependency installation.
- No automatic contact with arbitrary URLs discovered in repository content.
- No automatic installation or activation of Skills.

Installation remains under the user's control.

## 4. Work package results

### 4.1 WP01 — Platform and requirements research

**Outcome: PASS — Research completed.**

Research covered:

- Claude custom Skill requirements.
- Claude Desktop management.
- Claude Web management.
- Account plan and organisation restrictions.
- Code execution, file creation and download requirements.
- Security threat modelling.

Key findings:

- An Agent Skill uses a directory structure containing a mandatory `SKILL.md` and optional supporting resources.
- Required metadata includes `name` and `description`.
- The Skill directory name must match the Skill name.
- Claude supports custom Skills across the researched Free, Pro, Max, Ultra, Team and Enterprise plans, subject to capability and organisation restrictions.
- Code execution and file creation must be available for workflows that depend on those capabilities.
- Organisation policies can restrict functionality independently of subscription tier.
- Network availability must be treated as a separate capability.

The user's practical Claude account inspection identified a Free personal account with the relevant Skills management and code execution settings accessible.

**Limitations:**

- Enterprise custom-role restrictions were not practically tested.
- Organisation network restrictions were not practically tested.
- Maximum custom Skill ZIP upload size was not established.
- Platform requirements may change over time.

**Evidence:**

- `sprint-00/documentation/claude-skills-upload-review.md`
- `sprint-00/documentation/claude-desktop-management-review.md`
- `sprint-00/documentation/claude-web-management-review.md`
- `sprint-00/documentation/claude-plan-and-organisation-restrictions.md`
- `sprint-00/documentation/code-execution-and-download-requirements.md`
- `sprint-00/documentation/security-threat-model.md`

### 4.2 WP02 — GitHub access experimentation

**Outcome: PASS — All eight tasks passed.**

Repositories tested:

- `anthropics/skills`
- `agentskills/agentskills`

Results:

| Measure | anthropics/skills | agentskills/agentskills |
|---|---:|---:|
| Public repository | Yes | Yes |
| Default branch | main | main |
| Recursive tree entries | 560 | 201 |
| Directories | 97 | 59 |
| Files | 463 | 142 |
| `SKILL.md` files | 20 | 0 |
| Tree truncated | No | No |

Additional validation demonstrated:

- Unauthenticated repository access.
- Retrieval of the default branch and a non-default branch.
- Retrieval of nested paths.
- Base64 content decoding.
- File-size comparison against repository metadata.
- Rejection of malformed inputs and invalid repository, branch and file paths.
- Retrieval of GitHub rate-limit information.

The tested unauthenticated API allowance was 60 requests per hour. The experiment did not exhaust the limit or test every maximum response boundary.

**Evidence:**

`sprint-00/evidence/github-access-results.md`

### 4.3 WP03 — Repository inspection experimentation

**Outcome: PASS — All five tasks passed.**

The experiment validated recursive repository inspection and Skill candidate identification.

Results:

| Measure | Result |
|---|---:|
| Total tree entries | 761 |
| Directories | 156 |
| Files | 605 |
| Candidate `SKILL.md` files | 20 |
| Supporting files associated with candidates | 389 |
| Total candidate and supporting entries | 409 |

Three representative Skills were inspected:

| Skill | Files |
|---|---:|
| `algorithmic-art` | 4 |
| `mcp-builder` | 11 |
| `webapp-testing` | 6 |

The inventory identified 20 candidate Skills and associated their supporting resources.

**Limitations:**

- The inventory was held in memory.
- No persistent JSON inventory export was implemented.
- Detailed resource classification was refined using three representative Skills.
- A root-level `SKILL.md` scenario was not tested.

**Evidence:**

`sprint-00/evidence/repository-inspection-results.md`

### 4.4 WP04 — Skill packaging experimentation

**Outcome: PASS — All seven tasks passed.**

The selected test subject was `mcp-builder` from `anthropics/skills`.

Results:

| Measure | Result |
|---|---:|
| Expected source files | 11 |
| Retrieved files | 11 |
| Downloaded bytes | 159,159 |
| Missing files | 0 |
| Unexpected files | 0 |
| ZIP archive entries | 11 |
| ZIP archive size | 55,120 bytes |
| Git SHA-1 mismatches | 0 |
| Unsafe paths | 0 |

The archive contained a single top-level Skill directory:

`mcp-builder/`

All archive entries were opened and read successfully. Recalculated Git blob SHA-1 values matched the original repository metadata.

The archive SHA-256 was:

`C5D3C7AA398C4ABBEC69952AC124859B6809844A9F4FD53F7CB3E8BCD5F72811`

The archive was generated using a local .NET ZIP implementation. This demonstrated the packaging and verification process, but did not establish ZIP generation inside Claude's own code-execution environment.

**Limitations:**

- Only one representative Skill was packaged.
- Large and unusually complex Skill structures were not tested.
- Universal compatibility with all Agent Skills was not established.
- The packaged Skill's scripts were not executed.
- Claude Web and Desktop installation testing was performed separately in WP05.

**Evidence:**

`sprint-00/evidence/skill-packaging-results.md`

### 4.5 WP05 — Claude installation and activation experimentation

**Outcome: PASS — All six tasks passed.**

A harmless test Skill was prepared with a controlled invocation phrase:

`SKILLPORT_INSTALLATION_CONFIRMED`

The test demonstrated successful:

| Operation | Claude Web | Claude Desktop |
|---|---|---|
| ZIP upload | Pass | Pass |
| Skill installation | Pass | Pass |
| Skill invocation | Pass | Pass |
| Skill disabling | Pass | Pass |
| Skill deletion | Pass | Pass |

The invocation returned the expected verification phrase.

Claude Web also demonstrated that a disabled Skill could not be invoked.

A deliberately invalid ZIP containing only `README.txt` was rejected by Claude Web. A corrected archive containing the required Skill directory and `SKILL.md` was subsequently accepted and invoked successfully.

The experiment also identified the importance of:

- Valid YAML frontmatter.
- UTF-8 encoding without a BOM.
- Correct top-level Skill directory structure.
- Forward-slash ZIP entry paths.

**Limitations:**

- Equivalent Desktop invocation blocking while disabled was not separately documented.
- Invalid-package rejection was demonstrated in Claude Web, not independently in Desktop.
- Maximum upload size remains untested.
- Cross-device synchronisation remains untested.
- Compatibility with all supporting resource types and Skills requiring external dependencies or executable scripts has not been established.

**Evidence:**

`sprint-00/evidence/claude-installation-results.md`

### 4.6 WP06 — Security assessment

**Outcome: PASS — Security assessment implementation and testing completed.**

The security work established an initial static assessment capability.

The threat model defines nine security categories:

1. Prompt injection and instruction manipulation.
2. Sensitive information access and exfiltration.
3. Dangerous scripts and command execution.
4. Network activity and remote content.
5. Supply-chain and dependency risks.
6. Obfuscation and concealment.
7. Capability misuse and excessive agency.
8. Malicious supporting resources.
9. SkillPort ingestion and processing risks.

Three static analysers were implemented:

| Component | Purpose |
|---|---|
| Instruction analyser | Detects suspicious instructions and prompt-injection patterns |
| Script analyser | Detects potentially dangerous script behaviour |
| Resource analyser | Inspects network references, dependencies and data-exposure indicators |

An integrated assessment pipeline was also implemented to correlate findings, assess risk, report coverage and generate JSON and Markdown outputs.

The integrated pipeline includes:

- Shared finding structures.
- Severity and confidence handling.
- Finding correlation.
- Exact duplicate removal.
- Coverage and inconclusive-result handling.
- Evidence redaction.
- JSON and Markdown reporting.
- Static-only execution controls.

#### Security test results

| Test module | Tests | Passed | Failed |
|---|---:|---:|---:|
| Instruction analyser | 26 | 26 | 0 |
| Script analyser | 27 | 27 | 0 |
| Resource analyser | 34 | 34 | 0 |
| Integrated assessment | 28 | 28 | 0 |
| **Total** | **115** | **115** | **0** |

Compilation checks also passed.

The test suite covered detection behaviour, benign inputs, file-processing safeguards, report generation, redaction, correlation, source immutability and static-only behaviour.

**Security limitations:**

- Detection relies substantially on regular expressions and heuristics.
- Static analysis cannot establish the complete behaviour of arbitrary code.
- False positives and false negatives remain possible.
- Remote execution correlation does not prove data flow.
- Some filesystem edge cases remain untested.
- No live repository-wide security scan was performed.
- The controlled security corpus is small and is not a representative malware benchmark.
- The system is a research prototype, not a production-grade malware scanner.

**Evidence:**

- `sprint-00/documentation/security-threat-model.md`
- `sprint-00/evidence/security-test-corpus-results.md`
- `sprint-00/evidence/instruction-analysis-results.md`
- `sprint-00/evidence/script-analysis-results.md`
- `sprint-00/evidence/network-dependency-data-analysis-results.md`
- `sprint-00/evidence/integrated-security-assessment-results.md`

## 5. Cross-work-package feasibility assessment

| Capability | Evidence | Feasibility assessment |
|---|---|---|
| Public GitHub access | WP02 | Demonstrated |
| Recursive repository inspection | WP02/WP03 | Demonstrated |
| Skill discovery | WP03 | Demonstrated |
| Supporting-resource association | WP03 | Demonstrated for representative Skills |
| Metadata and structure validation | WP05 and WP04 | Demonstrated for tested packages |
| File retrieval | WP02/WP04 | Demonstrated |
| Directory reconstruction | WP04 | Demonstrated |
| ZIP generation | WP04 | Demonstrated locally |
| ZIP integrity verification | WP04 | Demonstrated |
| Claude Web installation | WP05 | Demonstrated |
| Claude Desktop installation | WP05 | Demonstrated |
| Skill invocation | WP05 | Demonstrated |
| Static security analysis | WP06 | Implemented and tested |
| Integrated security reporting | WP06 | Implemented and tested |
| Automatic installation | Out of scope | Not implemented |
| Production readiness | Not assessed | Not established |

## 6. Security and operational constraints

The following constraints are mandatory design requirements for subsequent implementation.

### 6.1 Untrusted repository content

GitHub repository contents must be treated as untrusted input, even when retrieved from public or well-known repositories.

### 6.2 No execution

Downloaded scripts must not be executed or imported during discovery, inspection, validation or packaging.

### 6.3 Bounded processing

File reads, repository responses, archive operations and report generation must use appropriate bounds and validation.

### 6.4 No automatic external access

URLs found in Skills must not be contacted automatically. Dependency installation, DNS resolution and remote execution are outside the static analysis workflow.

### 6.5 User-controlled installation

SkillPort prepares packages and instructions. Users remain responsible for uploading, enabling and invoking Skills in Claude.

### 6.6 Honest security reporting

A clean result must not be described as proof that a Skill is safe. Reports must disclose scan coverage, limitations, confidence and unresolved findings.

## 7. Outstanding limitations

The following areas remain unverified or incomplete:

| Area | Current position |
|---|---|
| Large repository processing | Not validated at scale |
| Broad range of Skill structures | Only representative examples tested |
| Maximum ZIP upload size | Unknown |
| Claude code-execution ZIP generation | Not established by WP04 |
| Cross-device synchronisation | Not tested |
| Desktop invalid-package rejection | Not independently tested |
| Desktop disabled invocation blocking | Not independently documented |
| Enterprise custom-role restrictions | Not tested |
| Organisation network restrictions | Not tested |
| Live repository-wide security assessment | Not performed |
| Production malware detection capability | Not established |
| End-to-end product implementation | Not completed |

These limitations must be represented in the risk register and considered when defining Sprint 01.

## 8. Deliverable and evidence inventory

The Sprint 00 repository contains the following principal evidence groups:

**Documentation**
- Claude Skills requirements and platform reviews.
- Plan and organisation restrictions.
- Code execution and download requirements.
- Security threat model.

**Experimental evidence**
- GitHub access results.
- Repository inspection results.
- Skill packaging results.
- Claude installation and activation results.

**Security implementation**
- Instruction analyser.
- Script analyser.
- Resource analyser.
- Integrated assessment pipeline.
- Corresponding unit tests and evidence reports.
- Controlled security test corpus and manifest.

**Repository hygiene**
- `.gitignore`
- Python package initialisers.
- Harmless repeatable installation test Skill.

The final Git commit and repository inventory must be checked during formal closure.

## 9. Feasibility conclusion

Sprint 00 demonstrated that the essential workflow for SkillPort can be supported by a standalone Claude Skill within the tested platform capabilities.

The strongest evidence is the combination of:

- Public GitHub access and repository inspection.
- Successful reconstruction and integrity verification of a representative Skill package.
- Successful installation and invocation in both Claude Web and Claude Desktop.
- Implementation and testing of a static security assessment pipeline.

The results support the selected architecture and justify planning the next implementation phase.

However, the experiments do not establish universal compatibility, production security assurance or unrestricted access to every GitHub repository and Claude capability.

**Consolidated feasibility outcome: TECHNICALLY FEASIBLE FOR THE TESTED SCOPE, SUBJECT TO DOCUMENTED LIMITATIONS.**

This is a technical feasibility conclusion only. The separate formal Sprint 00 gate decision is recorded in sprint-00-gate-decision.md. It does not constitute production-readiness certification.

---

## 10. Review and approval

| Review item | Status |
|---|---|
| WP01 evidence incorporated | Complete |
| WP02 evidence incorporated | Complete |
| WP03 evidence incorporated | Complete |
| WP04 evidence incorporated | Complete |
| WP05 evidence incorporated | Complete |
| WP06 evidence incorporated | Complete |
| Limitations documented | Complete |
| Repository inventory cross-check | Complete |
| Final report approval | Approved |
