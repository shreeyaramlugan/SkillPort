# Sprint 00 — Claude Custom Skills Upload Review

**Project:** SkillPort  
**Work Package:** S00-WP01  
**Task:** S00-01-02 — Review Official Claude Custom Skills Upload Documentation  
**Review Date:** 2 December 2026  
**Status:** Documentation review completed

## 1. Objective

Determine how regular Claude users upload, enable, manage and use custom Agent Skills through Claude Web and Claude Desktop.

## 2. Official Sources

1. https://support.claude.com/en/articles/12512180-use-skills-in-claude
2. https://support.claude.com/en/articles/12512198-how-to-create-custom-skills
3. https://support.claude.com/en/articles/17740565-manage-plugins-skills-and-connectors-from-one-plugins-page
4. https://support.claude.com/en/articles/14328846-browse-skills-connectors-and-plugins-in-one-directory

## 3. Findings

### 3.1 Custom Skill upload

Anthropic documents the following installation workflow:

1. Create a valid Agent Skill directory.
2. Package the skill directory into a ZIP archive.
3. Open the Skills management interface.
4. Select the option to create or upload a skill.
5. Choose Upload a skill.
6. Upload the ZIP archive.
7. Locate the uploaded skill.
8. Enable the skill using its toggle.

### 3.2 ZIP requirements

The archive must contain the skill directory as its top-level entry.

Expected structure:

    skill-name.zip/
        skill-name/
            SKILL.md
            references/
            assets/

The archive must not place the skill files directly at the ZIP root.

The directory name must match the skill name.

### 3.3 Account requirements

Anthropic documents Skills availability for Free, Pro, Max, Ultra, Team and Enterprise accounts.

Code execution and file creation must be enabled.

Individual account settings:
Settings > Capabilities.

Organisation settings:
Organisation settings > Plugins & skills > Policy.

Organisation administrators can restrict custom skill creation and uploads.

### 3.4 Claude Web

Claude Web supports uploading custom skills using ZIP archives.

Uploaded skills appear in the user's skills list and can be enabled or disabled.

Documentation confirms this workflow, but practical upload and activation testing remains outstanding.

### 3.5 Claude Desktop

Anthropic documents access to the Skills and Plugins management experience through Claude Desktop.

The unified Plugins interface is available on both Web and Desktop.

Desktop-specific ZIP upload and activation must still be tested independently.

### 3.6 December 2026 interface changes

Anthropic began rolling out a unified Plugins interface on 30 November 2026.

For Free, Pro, Max and Ultra plans, the previous Customize navigation is now called Plugins.

Team and Enterprise rollout is gradual.

SkillPort installation instructions should accommodate both navigation labels.

### 3.7 Upload failure conditions

Documented or identified conditions include:

- ZIP archive exceeding size restrictions.
- Missing SKILL.md.
- Incorrect skill directory structure.
- Directory and skill name mismatch.
- Invalid metadata.
- Disabled code execution.
- Organisation-level upload restrictions.

SkillPort should validate these conditions before presenting an installation-ready archive.

### 3.8 Security considerations

Anthropic advises users to inspect downloaded skills before enabling them.

Particular attention should be given to:
- Executable scripts.
- Third-party dependencies.
- External network requests.
- Prompt injection.
- Potential data exfiltration.

SkillPort must perform its own inspection before packaging.

## 4. Platform Capability Assessment

| Capability | Claude Web | Claude Desktop |
|---|---|---|
| Skills management | Documented | Documented |
| Custom ZIP upload | Documented | Requires practical verification |
| Enable/disable skills | Documented | Management supported |
| Code execution prerequisite | Required | Required |
| Actual activation | Requires experiment | Requires experiment |

## 5. Architectural Implications

The following requirements are established:

1. Generate Claude-compatible ZIP archives.
2. Preserve the original skill directory.
3. Validate required files before packaging.
4. Validate directory and metadata naming.
5. Check supporting-file references.
6. Inform users about account prerequisites.
7. Provide separate Web and Desktop installation instructions.
8. Never claim installation success based solely on ZIP generation.
9. Provide clear error messages for unsupported account configurations.
10. Keep installation user-guided.

## 6. Outstanding Experiments

The following remain unresolved:

- Actual ZIP upload through Claude Web.
- Actual skill activation through Claude Web.
- Actual ZIP upload through Claude Desktop.
- Actual skill activation through Claude Desktop.
- Behaviour when uploading malformed archives.
- Actual file-size and upload restrictions.

## 7. Conclusion

Anthropic's official documentation supports the proposed ZIP-based custom Skill installation workflow.

Claude Web and Claude Desktop both provide Skills management capabilities. However, documentation does not replace independent upload and activation testing.

SkillPort's proposed architecture remains technically plausible, subject to the experiments in S00-WP05.

**Task result:** Documentation review completed.

**Experimental verification:** Pending.