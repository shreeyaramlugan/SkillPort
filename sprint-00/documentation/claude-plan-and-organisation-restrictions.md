# Claude Plan and Organisation Restrictions Review

**Project:** SkillPort — GitHub-to-Claude Skills Installer  
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation  
**Task:** S00-01-05 — Identify Account, Plan and Organisation Restrictions  
**Status:** Research completed; Free account identified  
**Inspection date:** 2 December 2026

## 1. Objective

Identify Claude subscription, account, capability and organisation-level restrictions that could affect custom Skill creation, upload, management and execution.

## 2. Test account

| Attribute | Confirmed value |
|---|---|
| Claude subscription | Free |
| Account type | Personal account |
| Skills management interface | Accessible |
| Create Skill option | Visible |
| ZIP upload option | Visible |
| Code execution and file creation setting | Accessible |
| Organisation-managed account | No |

The interface observations are based on the practical Claude Web inspection recorded in S00-01-04.

## 3. Subscription compatibility

Official Claude documentation identifies custom Skills as available across Free, Pro, Max, Ultra, Team and Enterprise plans.

Availability of the Skills feature does not guarantee that every account can use every related capability. Code execution settings and organisation-level policies can affect functionality.

## 4. Relevant restrictions

### 4.1 Code execution and file creation

Skills require code execution and file creation to be enabled.

For individual accounts, this capability is managed through Settings → Capabilities.

For organisation-managed accounts, availability may be controlled by organisation administrators.

### 4.2 Team and Enterprise policies

Organisation administrators may control whether members can create and upload personal Skills.

Enterprise accounts may also use custom roles with specific permissions governing Skill creation.

### 4.3 Organisation-provisioned Skills

Team and Enterprise administrators can manage or provision Skills for their organisation. These arrangements are distinct from an individual user uploading a personal Skill.

### 4.4 Network access restrictions

Organisation-level network restrictions may affect Skills that require external network access.

SkillPort must not assume that a Skill can access GitHub or other external resources simply because the user can access Claude.

### 4.5 Subscription and feature changes

Plan availability and platform restrictions can change. SkillPort should avoid hardcoding assumptions about subscription entitlements and should direct users to current Claude documentation when a capability is unavailable.

## 5. SkillPort design implications

SkillPort should:

1. Support a Free-account-first installation workflow.
2. Avoid requiring a paid Claude subscription as a default prerequisite.
3. Explain that code execution and file creation must be enabled.
4. Identify when a required capability is unavailable.
5. Provide guidance for organisation-managed accounts.
6. Explain when administrator intervention may be necessary.
7. Avoid promising that all Skills work identically across plans.
8. Treat external network access as a separate capability from Skill availability.
9. Avoid attempting to bypass account or organisation restrictions.

## 6. Evidence classification

| Finding | Evidence type | Status |
|---|---|---|
| Free account identified | User-confirmed | Confirmed |
| Skills interface accessible | Practical UI observation | Confirmed |
| Create and upload options visible | Practical UI observation | Confirmed |
| Code execution setting accessible | Practical UI observation | Confirmed |
| Custom Skills supported on Free | Official documentation | Documented |
| Team and Enterprise restrictions | Official documentation | Documented |
| Organisation policy behaviour | Not tested | Unverified |
| Enterprise custom-role behaviour | Not tested | Unverified |
| Network restrictions under organisation policies | Not tested | Unverified |

## 7. Conclusion

**S00-01-05 outcome: PASS — Research and account identification.**

The Free account provides a suitable baseline for SkillPort feasibility testing. The necessary Skills management and code execution settings are accessible.

Team and Enterprise restrictions have been documented as design considerations but have not been practically tested.

SkillPort should therefore use a capability-based approach rather than assuming that subscription tier alone determines whether installation is possible.

## 8. Acceptance checklist

- [x] Claude account plan identified.
- [x] Account type identified.
- [x] Skills availability reviewed.
- [x] Code execution requirements reviewed.
- [x] Team and Enterprise restrictions researched.
- [x] Organisation provisioning considerations documented.
- [x] Network access restrictions considered.
- [x] Findings classified by evidence type.
- [x] Document saved and committed to GitHub.