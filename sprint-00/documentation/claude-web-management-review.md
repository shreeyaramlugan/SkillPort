# Claude Web Skills Management Review

**Project:** SkillPort — GitHub-to-Claude Skills Installer  
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation  
**Task:** S00-01-04 — Investigate Claude Web Skill Management  
**Status:** Completed — Documentation and UI inspection  
**Inspection date:** 2 December 2026

## 1. Objective

Investigate Claude Web's custom Skills management interface and establish whether users can access, create, upload, manage and enable custom Skills through the web application.

## 2. Official documentation reviewed

- [Use Skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
- [How to create custom Skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)

The documentation describes a workflow for creating custom Skills, uploading ZIP archives, enabling or disabling Skills, and managing uploaded Skills.

## 3. Practical interface inspection

The Claude Web interface was inspected directly.

| Check | Expected result | Observed result |
|---|---|---|
| Access Customize → Skills | Skills management accessible | Yes |
| View Skills list | Skills list visible | Yes |
| Access Create skill | Creation option visible | Yes |
| Access Upload a skill | ZIP upload option visible | Yes |
| Access Code execution and file creation setting | Setting accessible | Yes |
| Enable/disable individual Skills | Management controls visible | Yes |

**Result:** 6/6 interface checks passed.

## 4. Documented platform capabilities

Based on the official documentation:

- Users can create custom Skills through Claude Web.
- Users can upload Skills packaged as ZIP archives.
- Uploaded Skills can be enabled or disabled.
- Users can manage their custom Skills through the Skills interface.
- Code execution and file creation must be enabled for Skills functionality.
- Team and Enterprise environments may have additional administrator and organisation-level restrictions.

## 5. Evidence limitations

The following have not been tested in this task and remain part of later validation work:

- Uploading an actual Skill ZIP.
- Whether an invalid ZIP is rejected with a useful error.
- Whether a valid Skill is activated successfully after upload.
- Whether Claude can invoke the uploaded Skill correctly.
- Whether supporting files remain accessible after upload.
- Whether Skills uploaded through Web synchronise with Desktop.
- Organisation-level restrictions under Team or Enterprise accounts.

These must not be treated as confirmed results.

## 6. Implications for SkillPort

Claude Web exposes the core management interface required for the intended installation workflow.

SkillPort can therefore investigate a workflow that prepares a validated Skill directory, packages it into a ZIP archive, and guides the user through uploading and enabling it in Claude Web.

The upload and activation process must remain a user-controlled step until practical testing establishes the exact behaviour and any platform limitations.

## 7. Conclusion

**S00-01-04 outcome: PASS**

All six practical interface checks passed. Official documentation and direct interface observations support proceeding with the planned Claude Web installation workflow.

This result confirms interface availability, not successful ZIP installation or Skill execution. Those remain untested and are reserved for the relevant validation tasks.

## 8. Acceptance checklist

- [x] Official Claude Web Skills documentation reviewed.
- [x] Skills management interface accessed.
- [x] Skills list visibility confirmed