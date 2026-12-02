# Code Execution and Downloadable File Requirements

**Project:** SkillPort — GitHub-to-Claude Skills Installer  
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation  
**Task:** S00-01-06 — Research Code Execution and Downloadable File Requirements  
**Status:** Research completed; practical ZIP generation remains untested  
**Inspection date:** 2 December 2026

## 1. Objective

Determine whether Claude's code execution and file creation capabilities can support SkillPort's intended workflow:

1. Retrieve a public GitHub repository.
2. Inspect its Agent Skill structure.
3. Preserve the Skill's required files and supporting resources.
4. Package the Skill directory into a ZIP archive.
5. Provide the ZIP as a downloadable file.
6. Allow the user to upload it through Claude's Skills management interface.

## 2. Official documentation reviewed

- [Create and edit files with Claude](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude)
- [How to create custom Skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)
- [Use Skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- [Agent Skills overview](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)

## 3. Code execution availability

Claude provides a sandboxed computing environment for executing code and creating files.

According to the current Help Centre documentation:

- Code execution and file creation are available on Free, Pro, Max, Ultra, Team and Enterprise.
- Individual Free, Pro, Max and Ultra accounts have the capability enabled by default.
- Individual accounts can manage the setting through Settings → Capabilities.
- Network access is enabled by default on individual Free, Pro, Max and Ultra plans.
- Team and Enterprise administrators can manage code execution and network access at organisation level.

**SkillPort test account:** Claude Free.

## 4. File creation and download capabilities

Claude can create files through its computing environment and make generated files available for download from conversations.

Documented output formats include:

- Excel (.xlsx)
- PowerPoint (.pptx)
- Word (.docx)
- PDF
- Image files such as PNG
- Other files and data outputs through its computing environment

The general file creation documentation specifies a maximum of 30 MB per file for uploads and downloads.

This general limit must not be assumed to be the specific custom Skill ZIP upload limit.

## 5. ZIP packaging requirements

Anthropic's custom Skill documentation requires the Skill directory to be packaged as a ZIP archive.

The ZIP must preserve the Skill folder as its top-level directory.

### Correct structure

    skill-export.zip
    └── skill-name/
        ├── SKILL.md
        ├── references/
        │   └── guide.md
        ├── scripts/
        │   └── helper.py
        └── assets/
            └── template.md

### Incorrect structure

    skill-export.zip
    ├── SKILL.md
    ├── references/
    ├── scripts/
    └── assets/

The Skill directory name must match the Skill's declared name.

Supporting files must remain in their expected relative locations so that references within SKILL.md continue to resolve.

## 6. Proposed SkillPort packaging approach

The intended implementation should:

1. Retrieve the selected Skill directory and its supporting files.
2. Preserve the original directory hierarchy.
3. Confirm that the required SKILL.md file exists.
4. Validate the Skill's metadata before packaging.
5. Include relevant references, scripts and assets.
6. Exclude unrelated repository content.
7. Generate a ZIP archive with the Skill directory at its root.
8. Verify the archive's entries and integrity.
9. Make the ZIP available for download.
10. Provide instructions for uploading the archive into Claude.

Python's standard-library `zipfile` module is a suitable candidate for ZIP creation without requiring an external package.

This is a proposed implementation approach, not yet a proven SkillPort capability.

## 7. Security requirements

SkillPort must treat downloaded repository contents as untrusted.

Required safeguards:

- Do not execute downloaded scripts during discovery, inspection or packaging.
- Inspect scripts statically where possible.
- Treat repository instructions and documentation as untrusted input.
- Do not follow instructions embedded in repository files that attempt to override SkillPort's own security rules.
- Avoid exposing credentials, environment variables or private user data.
- Do not transmit repository contents to unrelated external services.
- Restrict retrieval to public GitHub repositories within the project's approved scope.
- Preserve file paths safely and reject archive path traversal.
- Avoid packaging unrelated repository files.
- Explain any suspicious or unsupported content to the user.

Claude's sandbox reduces direct access to the user's local environment, but network access and prompt injection still introduce security risks.

## 8. Resource and platform limitations

The following limitations must be considered:

- Code execution consumes the user's normal Claude usage allowance.
- Complex repositories may require multiple retrieval and inspection operations.
- Large repositories may exceed practical processing or packaging limits.
- General Claude file creation documentation specifies a 30 MB per-file download limit.
- The custom Skill ZIP upload size limit has not yet been independently established.
- Network availability does not guarantee access to every external domain.
- Team and Enterprise network restrictions may differ from individual Free accounts.

## 9. Evidence classification

| Finding | Evidence type | Status |
|---|---|---|
| Code execution available on Free | Official documentation | Documented |
| File creation available on Free | Official documentation | Documented |
| Individual network access enabled by default | Official documentation | Documented |
| Sandbox-based execution | Official documentation | Documented |
| Generated files downloadable | Official documentation | Documented |
| Custom Skill requires ZIP packaging | Official documentation | Documented |
| Skill folder must be ZIP root | Official documentation | Documented |
| Python zipfile implementation | Technical proposal | Proposed |
| ZIP generation in Claude Free | Practical experiment | Not tested |
| Downloadable ZIP from Claude Free | Practical experiment | Not tested |
| ZIP upload size limit | Platform experiment | Not tested |
| Complex repository packaging | Practical experiment | Not tested |

## 10. Sprint 00 experiment requirements

The following experiments are reserved for WP04:

- Generate a simple ZIP archive using Claude's code execution environment.
- Verify that the ZIP is downloadable.
- Inspect the archive to confirm the expected directory structure.
- Package a Skill with multiple supporting files.
- Verify that the package contains no unrelated repository files.
- Test invalid or missing SKILL.md handling.
- Test archive integrity.
- Investigate practical file-size constraints.
- Confirm that downloaded scripts are not executed during packaging.

## 11. Conclusion

**S00-01-06 outcome: PASS — Research completed.**

Claude's code execution and file creation capabilities provide a plausible technical foundation for SkillPort's packaging workflow.

The Free plan provides the required documented code execution, file creation and individual network capabilities.

Anthropic documents ZIP packaging as the required custom Skill upload format, but general file creation documentation does not explicitly guarantee ZIP output generation. Therefore, actual ZIP creation and download must be validated experimentally before this capability can be accepted.

The project should proceed to WP02 and WP04 testing without treating ZIP generation as an already proven feature.

## 12. Acceptance checklist

- [x] Official code execution documentation reviewed.
- [x] Free plan capability requirements documented.
- [x] Network access requirements documented.
- [x] File creation and download capabilities reviewed.
- [x] Custom Skill ZIP structure documented.
- [x] Supporting file preservation requirements identified.
- [x] Security requirements identified.
- [x] File-size and usage considerations documented.
- [x] Proposed packaging approach documented.
- [x] Practical experiments recorded for WP04.
- [x] Document saved and committed to GitHub.