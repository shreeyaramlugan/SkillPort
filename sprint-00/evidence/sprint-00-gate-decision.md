# SkillPort — Sprint 00 Formal Gate Decision

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation
**Decision ID:** S00-GATE-001
**Decision date:** 4 December 2026
**Status:** Approved
**Decision owner:** Project Owner

---

## 1. Formal decision

**Gate outcome: CONDITIONAL GO**

The project owner approved progression to Sprint 01, subject to the conditions and restrictions recorded in this document.

Sprint 00 demonstrated sufficient technical feasibility to proceed with implementation of the standalone Claude Skill architecture.

## 2. Decision basis

The decision is supported by:

- Successful public GitHub access and recursive repository inspection.
- Successful discovery of representative Agent Skills and supporting resources.
- Successful reconstruction and integrity verification of a representative Skill package.
- Successful installation and invocation of the test Skill in Claude Web and Claude Desktop.
- Implementation of instruction, script and resource security analysers.
- Implementation of an integrated security assessment pipeline.
- 115 security tests passed with zero failures.
- Approved ADR-001.
- Approved consolidated feasibility report.
- Approved updated risk register.
- Approved Sprint 00 review and closure record.

## 3. Conditions of approval

Sprint 01 may proceed subject to the following conditions:

1. Downloaded repository code must never be executed during the normal SkillPort workflow.
2. Safe path, file and archive validation must be implemented.
3. Security analysis must be integrated into the end-to-end discovery and packaging workflow.
4. Incomplete inspection and analysis must be reported explicitly.
5. High and critical findings must remain visible to users.
6. Security results must not be presented as guarantees of safety.
7. Installation and activation must remain user-controlled.
8. Account, organisation and platform restrictions must be handled transparently.
9. Residual risks must be carried into Sprint 01 and subsequent release reviews.
10. Skill ZIP packages must not exceed the confirmed 50 MB Claude upload limit.

## 4. Claude ZIP upload constraint

The project owner confirmed a maximum Skill ZIP upload size of **50 MB** for Claude.

SkillPort must:

- Check package size before presenting it for download.
- Reject or clearly flag packages exceeding the 50 MB limit.
- Explain that this is a Claude platform upload constraint, not a GitHub repository discovery limit.
- Avoid silently splitting packages or removing Skill files to force compliance.
- Provide an actionable explanation when a package exceeds the limit.

**Evidence classification:** Project-owner confirmation, recorded 4 December 2026. Independent verification against current official Claude documentation remains outstanding.

## 5. Restrictions

This decision does not authorise:

- Execution of downloaded scripts.
- Automatic dependency installation.
- Automatic installation or activation in Claude.
- Private GitHub repository support.
- Claude Code integration.
- A separate helper application or backend.
- Claims of production-grade security or universal compatibility.

Any change to these boundaries requires a separate review and, where appropriate, a superseding architecture decision.

## 6. Outstanding validation

The following remain future validation activities:

- Large and complex repository processing.
- Broader Skill structure compatibility.
- Cross-device synchronisation.
- Organisation-managed account restrictions.
- Wider security test corpus and detection accuracy.
- Live repository-wide security assessment.
- Independent verification of the 50 MB Claude ZIP upload limit.

## 7. Decision consequences

Conditional Go authorises planning and implementation of Sprint 01 within the approved architecture and conditions.

It does not constitute final product acceptance, production approval or closure of outstanding technical risks.

## 8. Approval record

**Decision:** CONDITIONAL GO

**Decision status:** Approved

**Approved by:** Project Owner

**Approval date:** 4 December 2026
