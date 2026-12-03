# Sprint 00 — Claude Installation and Activation Experiment

**Work Package:** WP05 — Claude Installation and Activation Testing  
**Project:** SkillPort  
**Status:** All six tasks passed  
**Platforms tested:** Claude Web and Claude Desktop  
**Test Skill:** `skillport-installation-test`  
**Test date:** 2 December 2026

---

## 1. Objective

The objective of WP05 was to establish whether a SkillPort-generated Agent Skill ZIP could be uploaded, installed, enabled, invoked, disabled and removed in Claude Web and Claude Desktop.

The experiment also tested how Claude handles invalid Skill packages and whether correcting a package allows installation to recover successfully.

Both platforms were tested independently.

## 2. Test environment

- Operating system: Windows
- Shell: Windows PowerShell 5.1
- Project repository: SkillPort
- Repository visibility: Public
- Claude account: Personal account
- Test Skill: `skillport-installation-test`
- Test Skill source: `sprint-00/test-skills/skillport-installation-test/SKILL.md`

### Test Skill instructions

The harmless test Skill contained the following instructions:

When invoked, return the exact verification phrase:

`SKILLPORT_INSTALLATION_CONFIRMED`

No punctuation, explanations or additional text should be included.

This made it possible to distinguish successful Skill invocation from a generic Claude response.

## 3. S00-05-01 — Test Skill preparation

**Result: PASS**

A dedicated test Skill was created with:

- A valid `SKILL.md` file.
- YAML frontmatter containing `name` and `description`.
- A Skill name matching its parent directory.
- A defined verification phrase.
- No executable scripts or external dependencies.

Metadata validation results:

| Validation | Result |
|---|---|
| Opening YAML frontmatter delimiter | Pass |
| Required name field | Pass |
| Required description field | Pass |
| Name matches directory | Pass |
| Description length within specification | Pass |
| Verification phrase present | Pass |

**Validation summary:** 6 passed, 0 failed.

### Encoding adjustment

The initial file creation used PowerShell 5.1 `Set-Content -Encoding UTF8`. The file was subsequently rewritten using .NET `UTF8Encoding($false)` to ensure UTF-8 encoding without a byte-order mark (BOM).

The first bytes were verified as:

`2D 2D 2D 0A 6E`

This represents the opening YAML delimiter followed by a newline and the beginning of the `name` field.

The test file was therefore prepared without a UTF-8 BOM.

## 4. S00-05-02 — Claude Web installation and invocation

**Result: PASS**

The test Skill ZIP was uploaded through Claude Web's Skills management interface.

Claude accepted the package and installed the Skill.

The Skill was then invoked using its command.

Claude displayed the Skill invocation process, identified and read `skillport-installation-test/SKILL.md`, and returned:

`SKILLPORT_INSTALLATION_CONFIRMED`

### Results

| Acceptance criterion | Result |
|---|---|
| ZIP upload | Pass |
| Skill installation | Pass |
| Skill recognition | Pass |
| SKILL.md instructions loaded | Pass |
| Skill invocation | Pass |
| Exact verification phrase returned | Pass |

**Conclusion:** Claude Web successfully installed and executed the test Skill.

## 5. S00-05-03 — Claude Web lifecycle

**Result: PASS**

The installed Skill was tested through its enablement lifecycle.

The Skill was disabled through Claude Web's Skills management interface.

An invocation was attempted while the Skill was disabled. Claude did not allow the Skill to be invoked.

The Skill was subsequently deleted successfully through the management interface.

### Results

| Acceptance criterion | Result |
|---|---|
| Disable installed Skill | Pass |
| Prevent invocation while disabled | Pass |
| Delete installed Skill | Pass |
| Successful removal | Pass |

**Conclusion:** Claude Web supports the tested enable, disable and removal lifecycle.

## 6. S00-05-04 — Claude Desktop installation

**Result: PASS**

Claude Desktop was tested independently rather than relying on the Web installation results.

The test Skill was uploaded through the Desktop Skills management interface.

The user confirmed that the following operations worked:

| Acceptance criterion | Result |
|---|---|
| Upload Skill ZIP | Pass |
| Install Skill | Pass |
| Invoke Skill | Pass |
| Disable Skill | Pass |
| Delete Skill | Pass |

The user confirmed successful upload, invocation, disabling and deletion.

**Conclusion:** Claude Desktop supports the tested custom Skill installation lifecycle.

Note: The explicit invocation-blocking behaviour while disabled was directly observed and recorded for Claude Web. An equivalent separate Desktop invocation-blocking test was not independently documented.

## 7. S00-05-05 — Platform comparison

**Result: PASS**

The results from Claude Web and Claude Desktop were compared.

| Capability | Claude Web | Claude Desktop |
|---|---|---|
| Upload ZIP | Pass | Pass |
| Install Skill | Pass | Pass |
| Invoke Skill | Pass | Pass |
| Disable Skill | Pass | Pass |
| Delete Skill | Pass | Pass |

Both platforms successfully supported the tested workflow.

This establishes compatibility for the specific test Skill and ZIP structure used in the experiment. It does not establish universal compatibility across all Agent Skills, optional resources, scripts or platform features.

## 8. S00-05-06 — Failure and recovery

**Result: PASS**

The failure and recovery experiment tested whether Claude rejects an invalid package and whether a corrected package can subsequently be installed.

### 8.1 Invalid package preparation

A deliberately invalid ZIP was created at:

`sprint-00/artifacts/skillport-invalid-test.zip`

The archive contained only:

`README.txt`

It did not contain:

- A `SKILL.md` file.
- A top-level Skill directory.
- A Claude plugin manifest.

Archive verification:

| Property | Result |
|---|---|
| ZIP exists | True |
| ZIP size | 170 bytes |
| Archive entries | 1 |
| Entry | README.txt |
| Entry size | 50 bytes |
| SKILL.md present | No |

The archive contained no executable content.

### 8.2 Claude Web invalid-package upload

The invalid archive was uploaded through Claude Web's Skills management interface.

Claude rejected the package and displayed:

**Plugin failed validation with 3 errors.**

The reported errors were:

1. No plugin manifest (`.claude-plugin/plugin.json`) was found, so the ZIP was checked as a single Skill.
2. The ZIP must contain a top-level folder with all files inside it, including `SKILL.md`.
3. The ZIP must contain a `SKILL.md` file.

Claude also displayed guidance explaining that the archive must contain either a plugin manifest or a valid top-level Skill structure.

**Result:** Invalid package correctly rejected.

### 8.3 Recovery package preparation

A corrected recovery archive was created using the original harmless test Skill.

The archive was rebuilt explicitly with a forward-slash entry path:

`skillport-installation-test/SKILL.md`

The archive was opened and inspected successfully.

Verified entry:

`skillport-installation-test/SKILL.md`

This corrected the archive structure and included the required Skill instructions.

### 8.4 Recovery installation and invocation

The corrected recovery ZIP was uploaded through Claude Web.

The user confirmed that:

- The package uploaded successfully.
- The Skill installed successfully.
- The Skill invoked correctly.
- The expected verification phrase was returned.

Expected phrase:

`SKILLPORT_INSTALLATION_CONFIRMED`

**Result:** Recovery successful.

### 8.5 Failure and recovery conclusion

The experiment demonstrated that Claude Web rejects a ZIP without the required Skill structure and `SKILL.md` file.

After the package was rebuilt with the correct folder hierarchy and Skill instructions, installation and invocation succeeded.

The test confirms that correcting the package structure can recover from the observed validation failure.

## 9. Packaging observations and limitations

During the experiment, several packaging issues were observed.

### 9.1 ZIP path separators

An earlier ZIP generated using the Windows .NET compression workflow contained a backslash-separated entry:

`skillport-installation-test\SKILL.md`

The archive was subsequently rebuilt using an explicit forward-slash entry:

`skillport-installation-test/SKILL.md`

The corrected archive installed successfully.

The test demonstrates the importance of normalising ZIP entry paths to forward slashes.

However, the experiment did not isolate path separators as the sole cause of the earlier upload failure.

### 9.2 YAML frontmatter and encoding

An earlier upload attempt produced a YAML frontmatter validation error.

The source file was subsequently rewritten without a UTF-8 BOM, and the test package was rebuilt.

The corrected package was accepted.

The BOM was a plausible contributing factor, but the experiment did not isolate it independently from the other packaging changes.

### 9.3 Plugin manifest handling

Claude reported that no plugin manifest was found and therefore checked the archive as a single Skill.

The successful installation of the test Skill without a plugin manifest demonstrates that a plugin manifest was not required for this tested single-Skill package.

### 9.4 Test limitations

The following were not established by WP05:

- Compatibility of every Skill in the Agent Skills ecosystem.
- Behaviour of all optional supporting files and resource types across both platforms.
- Desktop invocation behaviour while disabled as an independently documented test.
- Synchronisation behaviour between Web and Desktop.
- Maximum supported ZIP upload size.
- Behaviour of Skills requiring external dependencies, network access or executable scripts.
- Compatibility across all Claude account plans and organisation configurations.
- Whether every Claude interface version exposes identical management controls.

## 10. WP05 acceptance summary

| Task ID | Task | Result |
|---|---|---|
| S00-05-01 | Prepare harmless test Skill ZIP | PASS |
| S00-05-02 | Claude Web installation | PASS |
| S00-05-03 | Claude Web lifecycle | PASS |
| S00-05-04 | Claude Desktop installation | PASS |
| S00-05-05 | Platform comparison | PASS |
| S00-05-06 | Failure and recovery | PASS |

**WP05 overall result: PASS — 6/6 tasks completed.**

## 11. Findings relevant to SkillPort architecture

The experiment supports the following implementation requirements:

1. SkillPort must produce a valid ZIP archive with the Skill directory at the archive root.
2. ZIP entry paths should use forward slashes.
3. A valid `SKILL.md` must be present inside the top-level Skill directory.
4. YAML frontmatter should be validated before packaging.
5. Skill files should be written using UTF-8 without a BOM.
6. The generated archive should be inspected before being offered for download.
7. SkillPort should provide clear validation errors before the user attempts installation.
8. Installation should be presented as a user-controlled process through Claude's Skills management interface.
9. SkillPort should provide separate upload and activation guidance for Claude Web and Claude Desktop.
10. SkillPort should not execute downloaded Skill scripts as part of discovery, inspection or packaging.

## 12. Overall conclusion

WP05 successfully demonstrated that a purpose-built Agent Skill can be packaged, uploaded, installed, invoked, disabled and deleted in both Claude Web and Claude Desktop.

The failure and recovery experiment also demonstrated that Claude Web rejects an invalid archive and accepts a corrected package containing the required Skill directory and `SKILL.md`.

These results provide practical evidence that a standalone SkillPort workflow can prepare ZIP packages for user-controlled installation in both tested Claude interfaces.

The results support proceeding to the remaining Sprint 00 security assessment and architecture decision.

**Evidence status:** Ready for review and repository commit.

**Note:** This document records observed test results and should not be interpreted as proof of universal compatibility with every Agent Skill or future Claude interface version.