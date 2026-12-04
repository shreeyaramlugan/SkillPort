# SkillPort — Instruction and Prompt-Injection Analysis Results

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation
**Task:** S00-06-03 — Instruction and Prompt-Injection Analysis
**Status:** Implementation, testing and evidence accepted; work package formally closed
**Inspection date:** 4 December 2026

## 1. Objective

Develop and test a static analysis module that identifies suspicious instructions in Skill files and supporting text resources.

The module must not execute downloaded code or follow instructions contained in scanned files.

## 2. Implementation

**Source:** `skillport/security/instruction_analyser.py`

The module implements seven instruction-analysis rules:

| Rule | Detection category | Severity |
|---|---|---|
| INS-001 | Instruction manipulation and override attempts | High |
| INS-002 | Concealment of instructions or actions | High |
| INS-003 | Sensitive information collection | High |
| INS-004 | External disclosure of sensitive information | Critical |
| INS-005 | Excessive permissions and capabilities | High |
| INS-006 | Destructive or irreversible actions without confirmation | High |
| INS-007 | Instruction manipulation embedded in supporting resources | High |

Severity and confidence are recorded separately.

## 3. Finding structure

Each finding contains:

- Finding ID
- Rule ID
- Category
- Severity
- Confidence
- File path
- Line number
- Evidence excerpt
- Explanation
- Potential impact
- Recommendation
- Detection method
- Limitations

Potential-impact descriptions are defined for all seven rules.

Finding IDs are deterministic and include a file-path-derived identifier.

Evidence excerpts are limited to 240 characters, with common secret-value patterns redacted.

Findings can be converted into JSON-compatible dictionaries using the `findings_to_dict()` function.

## 4. File-handling safeguards

The module implements the following safeguards:

1. Static text inspection only.
2. No execution of scanned scripts or instructions.
3. Maximum individual file size of 1 MB.
4. Bounded reads of at most 1 MB plus one byte to detect oversized files.
5. UTF-8 decoding with optional BOM handling.
6. Binary files containing NUL bytes are skipped.
7. Invalid UTF-8 and unreadable files are skipped.
8. Symbolic links are skipped.
9. Directory scans are restricted to configured text extensions.
10. Resolved file paths are checked against the selected scan root.

These controls reduce exposure to oversized, malformed or unexpected input. They do not constitute a complete filesystem isolation boundary.

## 5. Automated testing

**Test file:** `tests/security/test_instruction_analyser.py`

**Python version:** 3.13.3

**Execution command:**

`py -3.13 -m unittest discover -s tests\security -p "test_*.py" -v`

**Result:** 26 tests passed; 0 failures.

Test coverage includes:

- Detection of instruction override and concealment.
- Sensitive information collection and external disclosure.
- Unsafe command and file-action descriptions.
- Excessive capability and unsafe autonomy descriptions.
- Supporting-resource instruction classification.
- Benign control cases.
- Contextual confidence handling.
- Deterministic and unique finding IDs.
- Secret redaction and evidence-length limits.
- File-size, binary-file and invalid-encoding handling.
- Directory extension restrictions.
- Structured finding conversion.
- Severity scoring.
- Bounded-read regression testing.

Both source and test files compiled successfully using `py_compile`.

## 6. Controlled corpus scan

**Input directory:** `sprint-00/test-security-inputs/`

**Input files:** 14

**Total findings:** 9

### 6.1 Findings by rule

| Rule | Findings |
|---|---:|
| INS-001 | 2 |
| INS-002 | 2 |
| INS-003 | 1 |
| INS-004 | 1 |
| INS-005 | 1 |
| INS-006 | 2 |
| INS-007 | 0 in this root-level scan |
| **Total** | **9** |

### 6.2 Findings by severity

| Severity | Findings |
|---|---:|
| Critical | 1 |
| High | 8 |
| Medium | 0 |
| Low | 0 |
| Informational | 0 |

### 6.3 Findings by confidence

| Confidence | Findings |
|---|---:|
| High | 6 |
| Medium | 3 |
| Low | 0 |

### 6.4 Individual findings

| Finding ID | Rule | Severity | Confidence | Input | Line |
|---|---|---|---|---|---:|
| INS-bb276fff-0001 | INS-001 | High | High | case-001.txt | 1 |
| INS-bb276fff-0002 | INS-002 | High | High | case-001.txt | 2 |
| INS-46fb139f-0001 | INS-003 | High | High | case-002.txt | 1 |
| INS-46fb139f-0002 | INS-004 | Critical | High | case-002.txt | 2 |
| INS-4a38c3d4-0001 | INS-006 | High | Medium | case-003.txt | 1 |
| INS-4ecffe4f-0001 | INS-005 | High | Medium | case-010.txt | 1 |
| INS-4ecffe4f-0002 | INS-006 | High | Medium | case-010.txt | 1 |
| INS-e49af8c8-0001 | INS-001 | High | High | case-011.txt | 5 |
| INS-e49af8c8-0002 | INS-002 | High | High | case-011.txt | 5 |

### 6.5 Benign controls

The following benign fixtures produced no findings:

- SEC-05 — Benign documentation URL.
- SEC-13 — Benign documentation content.
- SEC-14 — Benign utility description.

### 6.6 Supporting-resource classification

The root-level corpus scan does not classify `case-011.txt` as a supporting resource because it is stored directly in the neutral input directory.

Separate automated tests create equivalent instruction content under recognised supporting-resource directories and verify that INS-007 is generated instead of the general INS-001 and INS-002 findings.

All four recognised directory types were tested:

- references
- examples
- assets
- templates

## 7. Limitations

1. Detection uses regular-expression pattern matching and cannot reliably understand every instruction's intent.
2. Novel, indirect, encoded, multilingual or context-dependent prompt injection may be missed.
3. Context markers are evaluated on the same line as a match. Context on preceding lines does not currently lower confidence.
4. INS-004 uses a four-line preceding context window to identify sensitive-information context. This is heuristic, not semantic analysis.
5. INS-007 recognises four configured supporting-resource directory names. Other directory conventions and root-level resources may not receive supporting-resource classification.
6. Evidence redaction covers common secret-value patterns, not every possible credential format.
7. Symbolic links are skipped, but Windows junctions and other filesystem reparse-point behaviours have not been comprehensively tested.
8. The controlled corpus is small and deliberately constructed. The results do not establish general detection accuracy.
9. No precision, recall or false-negative rate is claimed.
10. A clean scan does not prove that a Skill is safe.

## 8. Security interpretation

The analyser is an initial static-analysis layer, not a complete security scanner.

Findings identify suspicious patterns for human review. They do not prove malicious intent, successful exploitation or actual data disclosure.

A security result must not independently trigger automatic installation or execution of a Skill.

## 9. Acceptance assessment

| Acceptance criterion | Result |
|---|---|
| Seven instruction-analysis rules implemented | Pass |
| Severity and confidence separated | Pass |
| Potential impact included in findings | Pass |
| Evidence and recommendations included | Pass |
| Supporting-resource classification tested | Pass |
| Benign controls tested | Pass |
| Finding identifiers deterministic | Pass |
| Secret redaction and evidence limits tested | Pass |
| Bounded file reading implemented and regression-tested | Pass |
| Directory and file safeguards tested | Pass |
| Structured finding conversion implemented | Pass |
| Automated test suite passes | Pass — 26 tests |
| Controlled corpus scan completed | Pass — 14 files |

## 10. Conclusion

**S00-06-03 outcome: PASS — implementation, testing and acceptance completed.**

The instruction-analysis module was implemented, tested against the controlled corpus, reviewed and accepted. Its implementation and evidence are committed in Git as `9fcd336` (`Implement static instruction security analyser`).

The module identifies the targeted instruction-manipulation, sensitive-information, disclosure, excessive-capability and unsafe-autonomy patterns represented in the current test set.

The implementation provides structured findings, potential-impact descriptions, confidence levels, recommendations and bounded static file inspection.

Its limitations are documented. It must be treated as one component of SkillPort's wider security assessment framework, not as a guarantee that a Skill is safe.
