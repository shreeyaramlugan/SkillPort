# ADR-001 — Standalone Claude Skill Architecture

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Decision ID:** ADR-001
**Decision date:** 4 December 2026
**Status:** Accepted
**Decision owner:** Project Owner
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation

---

## 1. Context

SkillPort is intended to help users discover Agent Skills in public GitHub repositories, inspect their contents, validate their structure, assess potential security risks, package selected Skills and prepare them for installation into Claude Web and Claude Desktop.

The project requires an architecture that is reusable, portable and usable through Claude's normal Skills functionality.

The architecture must also preserve strict security boundaries. Downloaded repository content must be treated as untrusted input and must never be executed as part of discovery, inspection, validation or packaging.

Sprint 00 investigated whether this workflow could be supported by a standalone Claude Skill.

## 2. Decision

**SkillPort will be implemented as one standalone Claude Skill.**

The Skill itself will contain the instructions and any trusted supporting helper scripts required to perform its workflow, subject to Claude's supported execution and file-creation capabilities.

The architecture will not depend on Claude Code, a separate desktop application, a hosted backend or an independently deployed helper service.

The Skill will guide the user through the complete GitHub-to-Claude preparation workflow and provide a validated ZIP package for manual installation.

## 3. Architecture scope

The standalone Skill is responsible for:

1. Accepting public GitHub repository references.
2. Validating repository URLs and supported inputs.
3. Retrieving public repository metadata and file content.
4. Discovering Agent Skills recursively.
5. Identifying and associating supporting resources.
6. Validating Skill metadata and directory structure.
7. Performing static security analysis.
8. Reconstructing the selected Skill in a controlled working area.
9. Generating and verifying a ZIP package.
10. Presenting findings, package details and installation guidance.
11. Leaving installation and activation under the user's control.

The intended installation targets are Claude Web and Claude Desktop.

## 4. Architecture boundaries

The following are explicitly outside the approved architecture:

- Claude Code as a required runtime or dependency.
- A separate helper application.
- A separately hosted backend or API service.
- Private GitHub repository access.
- Automatic installation or activation inside Claude.
- Automatic modification of Claude's settings or installed Skills.
- Dependency installation or resolution.
- Execution of downloaded repository scripts.
- Contacting external endpoints discovered inside downloaded Skill content.

These exclusions are architectural constraints, not merely deferred implementation preferences.

## 5. Security principles

The implementation must follow these principles:

### 5.1 Treat repository content as untrusted

GitHub repository files, Skill instructions, scripts, manifests, references and assets must be treated as untrusted input.

### 5.2 Static inspection only

Downloaded code must not be executed, imported, installed or activated during discovery, inspection, validation or packaging.

### 5.3 No automatic external activity

SkillPort must not contact URLs discovered inside downloaded Skill content or perform dependency resolution.

GitHub retrieval is limited to the explicitly requested public repository operations.

### 5.4 Safe file and archive handling

File sizes, paths, archive entries and processing operations must be bounded and validated. Unsafe paths and malformed inputs must be rejected.

### 5.5 Transparent security reporting

Findings must preserve severity, confidence, evidence and limitations. An absence of findings must never be represented as proof that a Skill is safe.

### 5.6 User-controlled installation

SkillPort may prepare and validate a package, but the user must decide whether to upload, enable, disable or remove it in Claude.

A security result must not automatically authorise installation.

## 6. Alternatives considered

| Alternative | Decision | Reason |
|---|---|---|
| Standalone Claude Skill | Accepted | Meets the intended reusable, portable workflow and was supported by Sprint 00 feasibility experiments |
| Claude Code implementation | Rejected | Outside the required product experience and introduces an unwanted dependency |
| Separate helper application | Rejected | Violates the skill-only architecture requirement |
| Hosted backend or service | Rejected | Adds infrastructure and deployment dependencies outside the approved scope |

## 7. Consequences

### Positive consequences

- One reusable Skill is the primary product deliverable.
- Users can invoke SkillPort through regular Claude Skills functionality.
- No separate application needs to be installed.
- The architecture remains aligned with the project's original scope.
- The workflow can be developed and tested against Claude Web and Desktop.

### Trade-offs and limitations

- Execution depends on Claude's supported code-execution and file-creation capabilities.
- Account and organisation policies may restrict functionality.
- GitHub API rate limits and repository size constraints affect retrieval.
- Large Skills may exceed Claude's ZIP upload limit.
- Static analysis cannot guarantee the absence of malicious behaviour.
- Platform behaviour and capabilities may change over time.

## 8. Implementation conditions

Implementation must:

1. Remain within the standalone Skill architecture.
2. Check required Claude capabilities before attempting operations that depend on them.
3. Support public repositories only.
4. Apply bounded retrieval and file-processing controls.
5. Validate Skill structure and metadata before packaging.
6. Integrate the static security assessment pipeline.
7. Enforce the confirmed 50 MB Claude ZIP upload ceiling.
8. Preserve source Skill files.
9. Generate and verify packages before presenting them.
10. Require user-controlled installation and activation.
11. Explain unsupported capabilities and incomplete analysis.
12. Avoid bypassing account, organisation or platform restrictions.

## 9. Review triggers

This decision must be reviewed if:

- Claude no longer supports a required standalone Skill capability.
- Claude changes its Skill upload or execution model materially.
- The project owner proposes a separate application or backend.
- Private repository support is proposed.
- A change would weaken the no-execution or user-controlled-installation boundaries.

Any architectural change must be recorded through a new or superseding Architecture Decision Record.

## 10. Decision evidence

This decision is supported by Sprint 00 evidence covering:

- Claude Skills requirements and account capabilities.
- Public GitHub access and recursive repository inspection.
- Representative Skill reconstruction and ZIP integrity verification.
- Claude Web and Desktop installation and invocation tests.
- Static instruction, script and resource security analysis.
- Integrated security assessment and regression testing.

The decision does not claim that every possible repository, account configuration or Claude environment has been tested.

## 11. Approval

**Decision:** ACCEPTED

**Approved by:** Project Owner

**Approval date:** 4 December 2026

**Result:** SkillPort will proceed as a standalone Claude Skill, without Claude Code or a separate helper application.
