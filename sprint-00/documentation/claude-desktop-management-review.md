# Sprint 00 — Claude Desktop Management Review

**Project:** SkillPort  
**Work Package:** S00-WP01  
**Task:** S00-01-03 — Investigate Claude Desktop Skill Management  
**Review Date:** 2 December 2026  
**Status:** Documentation and interface inspection completed

## 1. Objective

Investigate the Skills management interface in the regular Claude Desktop application and establish how users access, manage and enable custom Skills.

## 2. Official Documentation

- https://support.claude.com/en/articles/17740565-manage-plugins-skills-and-connectors-from-one-plugins-page
- https://support.claude.com/en/articles/14328846-browse-skills-connectors-and-plugins-in-one-directory
- https://support.claude.com/en/articles/12512180-use-skills-in-claude

## 3. Desktop Interface Inspection

The Claude Desktop application was opened and inspected on Windows.

### 3.1 Observed Results

| Inspection | Result |
|---|---|
| Plugins visible in sidebar | Yes |
| Skills management section accessible | Yes |
| Installed skills visible | Yes |
| Create and edit files setting accessible | Yes |

### 3.2 Observations

The installed Claude Desktop application exposes the Plugins interface.

The Skills management section is accessible, and existing installed skills can be viewed.

The relevant Create and edit files capability setting is also accessible.

This confirms that the current Desktop account provides access to the expected management interface.

## 4. Account-Level Management

Anthropic documents that supported Skills and Plugins are associated with the user's Claude account rather than being independently installed on every computer.

This supports the proposed account-level installation model.

However, this inspection did not independently test synchronisation across devices.

## 5. Skill Management Behaviour

The documented management functionality includes:

- Viewing installed Skills.
- Enabling Skills.
- Disabling Skills.
- Discovering available Skills.
- Managing installed plugins.

Practical activation of a SkillPort-generated package remains outstanding.

## 6. Account and Organisation Requirements

The Create and edit files capability is accessible in the inspected Desktop environment.

Organisation-level restrictions may still affect users on managed Team and Enterprise accounts.

SkillPort should communicate these prerequisites before installation.

## 7. Architecture Implications

The following requirements are established:

1. Provide Desktop-specific installation instructions.
2. Direct users to the Plugins management interface.
3. Explain how to locate installed Skills.
4. Explain how to enable and disable Skills.
5. Explain account-level availability.
6. Identify the Create and edit files prerequisite.
7. Avoid claiming successful installation until activation is verified.

## 8. Limitations

The following were not tested:

- Uploading a SkillPort-generated ZIP.
- Uploading an invalid ZIP.
- Activating a newly uploaded Skill.
- Testing skill invocation.
- Testing cross-device synchronisation.
- Testing organisation-level restrictions.

These remain part of the practical installation experiments in S00-WP05.

## 9. Conclusion

The regular Claude Desktop application provides access to the Plugins and Skills management interface.

The practical interface inspection confirms that the user can access the Skills section, view installed Skills and access the relevant file creation capability setting.

This supports the proposed Claude Desktop installation workflow.

However, successful ZIP upload and Skill activation have not yet been experimentally demonstrated.

**Task result:** Desktop management interface verified.

**ZIP installation compatibility:** Pending S00-WP05.