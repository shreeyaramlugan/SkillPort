# SkillPort — Sprint 01 Backlog

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 01 — Core Skill Workflow and Safe GitHub Retrieval
**Status:** Approved — 4 December 2026
**Architecture:** Standalone Claude Skill
**Weekly capacity:** 30 hours
**Planning approach:** Hybrid
**Sprint objective:** Implement the first usable SkillPort workflow for discovering public GitHub Agent Skills, inspecting their contents, performing static security assessment and generating validated ZIP packages for user-controlled installation in Claude Web and Desktop.

---

## 1. Sprint objective

Deliver a working standalone Claude Skill that guides a user through:

1. Providing a public GitHub repository URL.
2. Validating the repository reference.
3. Discovering available Agent Skills.
4. Presenting a structured Skill inventory.
5. Allowing the user to select a Skill.
6. Retrieving its required files and supporting resources.
7. Validating the Skill structure and metadata.
8. Performing static security analysis.
9. Packaging the selected Skill into a ZIP archive.
10. Validating the ZIP structure, integrity and size.
11. Providing the package for manual download and installation.
12. Explaining the installation and activation steps for Claude Web and Desktop.

The workflow must not execute downloaded repository code or automatically install a Skill into Claude.

## 2. Sprint boundaries

### In scope

- Standalone Skill instructions and workflow design.
- Trusted helper scripts included within the Skill, where supported by Claude's code-execution environment.
- Public GitHub repository URL validation.
- GitHub API retrieval and recursive Skill discovery.
- Skill metadata and directory validation.
- Supporting-file retrieval.
- Static security assessment integration.
- Safe ZIP packaging and verification.
- 50 MB ZIP size validation.
- User-facing findings and packaging reports.
- Manual Claude Web and Desktop installation guidance.
- Automated tests and controlled test fixtures.

### Out of scope

- Private GitHub repositories.
- GitHub authentication and private access tokens.
- Claude Code.
- A separate application, server or backend.
- Automatic installation or activation in Claude.
- Downloaded script execution.
- Dependency installation or resolution.
- Automatic removal or modification of source Skill files.
- Production-grade malware detection claims.

## 3. Work packages

### WP01 — Standalone Skill foundation

**Priority:** Critical

Tasks:

- Establish the SkillPort root directory and mandatory `SKILL.md`.
- Define portable Skill metadata.
- Write the Skill's purpose, scope and operating instructions.
- Define the user interaction sequence.
- Establish clear failure and recovery behaviour.
- Define the trusted helper-script boundary.
- Document code-execution and file-creation prerequisites.
- Ensure the Skill can explain its own limitations.

Deliverables:

- `skill/github-to-claude-installer/SKILL.md`
- Supporting instruction files, where necessary.
- Skill metadata validation tests.

Acceptance criteria:

- The Skill has valid metadata.
- Its name and directory name match.
- Its instructions describe the complete intended workflow.
- The Skill does not claim to install or activate Skills automatically.
- Its security restrictions are explicit.

### WP02 — GitHub repository input and retrieval

**Priority:** Critical

Tasks:

- Parse public GitHub repository URLs.
- Validate owner, repository, branch and optional subdirectory.
- Reject unsupported hosts and malformed references.
- Retrieve repository metadata.
- Retrieve recursive repository trees.
- Handle default branches and explicitly supplied branches.
- Retrieve required file contents.
- Handle missing repositories, missing branches, API errors and rate limits.
- Avoid authentication and private-repository access in this sprint.

Acceptance criteria:

- Valid public repository references are accepted.
- Invalid or unsupported references are rejected safely.
- Repository and branch information are handled explicitly.
- API failures produce useful messages.
- No retrieved code is executed.
- No unrelated repository content is downloaded unnecessarily.

### WP03 — Skill discovery and inventory

**Priority:** Critical

Tasks:

- Discover `SKILL.md` files recursively.
- Associate each Skill with its parent directory.
- Identify supporting files and resource directories.
- Distinguish Skill instructions from scripts, references, assets and templates.
- Build a structured inventory.
- Present discovered Skills for user selection.
- Handle repositories with no discoverable Skills.
- Handle incomplete or truncated repository-tree responses.

Acceptance criteria:

- Nested Skills are discoverable.
- Supporting files are associated with the correct Skill.
- The inventory distinguishes confirmed Skills from unverified candidates.
- Missing or invalid metadata is reported.
- Incomplete discovery is not presented as a complete inventory.

### WP04 — Skill structure and metadata validation

**Priority:** High

Tasks:

- Validate the presence of `SKILL.md`.
- Validate YAML frontmatter.
- Validate mandatory `name` and `description` fields.
- Validate name length and permitted characters.
- Validate directory-name matching.
- Validate description length.
- Identify duplicate and unsafe paths.
- Check references to supporting files.
- Identify missing referenced resources.
- Produce structured validation results.

Acceptance criteria:

- Valid Skills pass structural validation.
- Invalid metadata produces actionable findings.
- Missing supporting resources are reported.
- Unsafe paths are rejected.
- Validation does not modify the original source content.

### WP05 — Integrated static security assessment

**Priority:** Critical

Tasks:

- Integrate the instruction analyser.
- Integrate the script analyser.
- Integrate the resource analyser.
- Integrate the shared assessment and correlation pipeline.
- Scan retrieved files without executing them.
- Preserve severity, confidence, evidence and recommendations.
- Report skipped and unsupported files.
- Report incomplete scans.
- Distinguish no findings from inconclusive results.
- Ensure findings do not automatically trigger deletion or installation decisions.

Acceptance criteria:

- All applicable analysers are invoked through the integrated workflow.
- High and critical findings remain visible.
- Evidence excerpts are bounded and redacted.
- Incomplete analysis is explicitly reported.
- No downloaded code, dependencies or remote endpoints are activated or contacted.
- A clean result is never described as proof of safety.

### WP06 — Safe packaging and ZIP validation

**Priority:** Critical

Tasks:

- Reconstruct the selected Skill in a controlled temporary directory.
- Preserve the Skill's directory structure.
- Include required supporting resources.
- Exclude unrelated repository content.
- Reject path traversal and unsafe archive paths.
- Prevent symbolic-link and filesystem edge cases from escaping the intended package boundary.
- Generate a ZIP archive.
- Verify ZIP integrity.
- Verify the expected top-level Skill folder.
- Verify required files and entry paths.
- Compare source and packaged file inventories.
- Calculate a SHA-256 package hash.
- Enforce the confirmed 50 MB Claude upload limit.

Acceptance criteria:

- The ZIP contains exactly the selected Skill and its required resources.
- The archive has the correct top-level folder structure.
- No unsafe paths are accepted.
- ZIP integrity checks pass.
- Package inventory matches the intended source inventory.
- SHA-256 is recorded.
- Packages larger than 50 MB are rejected with an actionable explanation.
- Original source files remain unchanged.

### WP07 — User-facing reports and installation guidance

**Priority:** High

Tasks:

- Present the discovered Skill inventory.
- Present validation results.
- Present security findings and limitations.
- Present package contents and size.
- Provide the generated ZIP as a downloadable file.
- Explain manual upload and activation in Claude Web.
- Explain manual upload and activation in Claude Desktop.
- Explain how to disable or remove an installed Skill.
- Provide recovery guidance for invalid or rejected packages.

Acceptance criteria:

- The user can understand what is being packaged.
- Security findings are not hidden behind a success message.
- The package is only presented after validation.
- Installation remains a deliberate user action.
- Web and Desktop guidance is clearly distinguished where necessary.

### WP08 — End-to-end testing and regression validation

**Priority:** Critical

Tasks:

- Create controlled public-repository test fixtures.
- Test valid and invalid repository references.
- Test nested Skill discovery.
- Test multiple Skills in one repository.
- Test missing and invalid metadata.
- Test supporting-file retrieval.
- Test unsafe path rejection.
- Test static security findings.
- Test incomplete security coverage.
- Test valid ZIP creation.
- Test corrupted and malformed ZIP handling.
- Test the 50 MB size boundary.
- Test package integrity.
- Test user-facing failure and recovery messages.
- Re-run existing security tests.

Acceptance criteria:

- Core workflow tests pass.
- Existing security tests remain green.
- No downloaded code is executed.
- No unintended source modifications occur.
- Size-boundary behaviour is tested.
- End-to-end packaging produces a valid, correctly structured ZIP.

## 4. Suggested implementation order

1. WP01 — Standalone Skill foundation.
2. WP02 — GitHub repository input and retrieval.
3. WP03 — Skill discovery and inventory.
4. WP04 — Skill structure and metadata validation.
5. WP05 — Integrated static security assessment.
6. WP06 — Safe packaging and ZIP validation.
7. WP07 — User-facing reports and installation guidance.
8. WP08 — End-to-end testing and regression validation.

Dependencies:

- WP02 enables WP03.
- WP03 enables WP04 and WP05.
- WP04 and WP05 must complete before packaging approval.
- WP06 enables final package validation.
- WP07 presents the completed workflow to the user.
- WP08 validates the integrated implementation.

## 5. Sprint exit criteria

Sprint 01 may be considered complete when:

- [ ] The standalone Skill structure is valid.
- [ ] Public GitHub repository input works.
- [ ] Recursive Skill discovery works.
- [ ] Supporting files are correctly associated.
- [ ] Skill metadata and structure are validated.
- [ ] Static security analysers are integrated.
- [ ] Incomplete security scans are reported.
- [ ] Safe ZIP packaging works.
- [ ] ZIP structure and integrity are verified.
- [ ] The 50 MB Claude ZIP limit is enforced.
- [ ] User-facing reports are available.
- [ ] Claude Web and Desktop installation guidance is included.
- [ ] End-to-end tests pass.
- [ ] Existing security regression tests pass.
- [ ] No downloaded code is executed.
- [ ] Documentation and evidence are reviewed.
- [ ] Sprint review and acceptance are completed.

## 6. Sprint risks and controls

| Risk | Control |
|---|---|
| Claude execution environment cannot support a required operation | Validate capabilities early; do not introduce a separate application as a workaround |
| GitHub API rate limits | Handle rate-limit responses and avoid unnecessary retrieval |
| Large repositories exceed practical processing limits | Bound retrieval and report incomplete discovery |
| Malicious paths or archive entries | Validate paths before writing or packaging |
| Security analyser misses malicious behaviour | Preserve limitations and never claim a clean scan guarantees safety |
| Package exceeds Claude's limit | Enforce the 50 MB ceiling before download |
| Claude platform behaviour changes | Keep platform-specific assumptions documented and reviewable |
| Organisation restrictions prevent execution or upload | Explain the restriction and require administrator action where appropriate |

## 7. Sprint outcome

**Target outcome:** First working SkillPort prototype operating entirely as a standalone Claude Skill.

**Release classification:** Research prototype / MVP foundation.

Sprint 01 must demonstrate the complete discovery-to-package workflow without crossing the approved architecture or security boundaries.
