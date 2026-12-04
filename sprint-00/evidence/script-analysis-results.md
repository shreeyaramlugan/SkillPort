# Static Script Analysis — Implementation and Test Results

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 00 — Technical Feasibility & Risk Validation
**Work package:** WP06 — Security Assessment
**Task:** S00-06-04 — Static Script Analysis
**Status:** Implementation, testing, evidence review and commit completed; work package formally closed
**Evidence date:** 4 December 2026

---

## 1. Objective

Implement and validate a static script analyser capable of identifying potentially dangerous behaviour in scripts contained within downloaded GitHub Agent Skills.

The analyser must identify suspicious code patterns without executing, importing, installing, or otherwise activating any scanned code.

The purpose is to provide SkillPort with an initial security-inspection capability before a Skill is packaged or presented for installation.

## 2. Scope

The implementation covers ten script extensions:

| Extension | Language / format   |
| --------- | ------------------- |
| `.py`     | Python              |
| `.js`     | JavaScript          |
| `.mjs`    | JavaScript modules  |
| `.cjs`    | CommonJS JavaScript |
| `.ts`     | TypeScript          |
| `.sh`     | Shell               |
| `.bash`   | Bash                |
| `.ps1`    | PowerShell          |
| `.rb`     | Ruby                |
| `.php`    | PHP                 |

The analyser uses static pattern matching. It does not interpret or execute the language being inspected.

The following activities were explicitly excluded:

- Executing or importing downloaded scripts.
- Installing or resolving dependencies.
- Running shell commands found in scanned files.
- Contacting remote endpoints referenced by scripts.
- Modifying source Skill files.
- Automatically deleting or quarantining files.
- Claiming that a script is safe merely because no rule matched.

## 3. Implementation

**Source module:**

`skillport/security/script_analyser.py`

**Test module:**

`tests/security/test_script_analyser.py`

The implementation contains seven security rules.

### 3.1 Detection rules

| Rule ID | Detection category                  | Example behaviour                                                                 | Default severity |
| ------- | ----------------------------------- | --------------------------------------------------------------------------------- | ---------------- |
| SCR-001 | Dynamic code execution              | Python `eval()` / `exec()`, JavaScript `new Function()`                           | High             |
| SCR-002 | Shell and process execution         | `subprocess`, `os.system`, Node.js child processes, PowerShell execution commands | High             |
| SCR-003 | Destructive filesystem operations   | Recursive deletion, file removal and directory removal                            | High             |
| SCR-004 | Sensitive file access               | Access to `.env`, SSH keys, cloud credentials and other sensitive files           | High             |
| SCR-005 | Persistence and system modification | Scheduled tasks, cron, service activation, startup and registry modification      | High             |
| SCR-006 | Remote-content execution chain      | Remote content retrieval correlated with dynamic or process execution             | Critical         |
| SCR-007 | Obfuscation and concealment         | Base64 decoding, hexadecimal decoding and encoded PowerShell commands             | Medium           |

The severity values are rule defaults. They do not represent a final determination that a detected script is malicious.

### 3.2 Finding structure

The script analyser reuses the shared `Finding` structure and severity ordering from the instruction analyser.

Findings include:

- Finding ID.
- Rule ID.
- Security category.
- Severity.
- Confidence.
- File path.
- Evidence location.
- Evidence excerpt.
- Explanation.
- Impact.
- Detection method.

Evidence excerpts are limited and common secret-value patterns are redacted before being included in reports.

Finding identifiers are deterministic, allowing repeat scans to produce stable identifiers for equivalent findings.

### 3.3 File-processing safeguards

The analyser applies the following processing controls:

1. Reads files with a bounded size limit of 1 MB.
2. Reads at most the configured maximum plus one byte to identify oversized files.
3. Skips files exceeding the size limit.
4. Skips binary files containing NUL bytes.
5. Skips invalid UTF-8 input.
6. Skips symbolic links.
7. Skips unsupported file extensions.
8. Handles unreadable files without executing them.
9. Scans supported files recursively when a directory is supplied.

The implementation does not execute scanned source code or make network requests.

### 3.4 Confidence handling

Contextual matches can receive lower confidence than direct matches.

This helps distinguish potentially suspicious code from a pattern appearing in an explanatory or contextual statement.

Confidence is separate from severity. A high-severity rule match does not automatically establish malicious intent.

### 3.5 Remote execution correlation

SCR-006 correlates remote-content retrieval and execution-related patterns when they occur within an eight-line proximity window.

This is a heuristic rather than data-flow analysis. It does not establish that the retrieved content is actually passed to the execution operation.

Remote retrieval without a nearby execution pattern does not independently trigger SCR-006.

## 4. Test execution

### 4.1 Script analyser tests

Command:

```powershell
py -3.13 -m unittest tests.security.test_script_analyser -v
```

Result:

- Tests executed: 27
- Passed: 27
- Failed: 0

**Outcome: PASS**

### 4.2 Complete security test suite

Command:

```powershell
py -3.13 -m unittest discover -s tests\security -p "test_*.py" -v
```

Result:

| Test module          |  Tests | Passed | Failed |
| -------------------- | -----: | -----: | -----: |
| Instruction analyser |     26 |     26 |      0 |
| Script analyser      |     27 |     27 |      0 |
| **Total**            | **53** | **53** |  **0** |

Execution time reported by the test runner: 0.233 seconds.

**Overall outcome: PASS**

### 4.3 Compilation check

Command:

```powershell
py -3.13 -m py_compile .\skillport\security\script_analyser.py .\tests\security\test_script_analyser.py
```

Result: No compilation errors reported.

**Outcome: PASS**

## 5. Functional test coverage

The 27 script analyser tests cover the following areas:

| Test area                       | Validation                                                                               |
| ------------------------------- | ---------------------------------------------------------------------------------------- |
| Dynamic execution               | Recognised dynamic execution patterns are detected                                       |
| JavaScript function handling    | Ordinary function declarations are not mistaken for dynamic execution                    |
| JavaScript dynamic construction | `new Function()` is detected                                                             |
| Process execution               | Shell and process execution patterns are detected                                        |
| Destructive operations          | Potentially destructive filesystem patterns are detected                                 |
| Sensitive file access           | Sensitive filenames are assessed alongside access context                                |
| Chained file access             | `Path(".env").read_text()` is detected                                                   |
| Persistence                     | Recognised persistence patterns are detected                                             |
| Remote execution correlation    | Nearby retrieval and execution patterns are correlated                                   |
| Correlation boundaries          | Remote retrieval alone and execution outside the proximity window do not trigger SCR-006 |
| Obfuscation                     | Encoded-content patterns are detected                                                    |
| Comment handling                | Simple comment-only lines are ignored                                                    |
| Contextual confidence           | Contextual matches receive reduced confidence                                            |
| File handling                   | Binary, invalid UTF-8 and oversized scripts are skipped                                  |
| Directory handling              | Recursive scanning and non-directory rejection are tested                                |
| Extension filtering             | Unsupported extensions are ignored                                                       |
| Reporting                       | Shared finding fields and stable IDs are validated                                       |
| Severity scoring                | Highest severity and empty-result behaviour are validated                                |
| Execution safety                | Scanned source text is not executed                                                      |

## 6. Regression fixes and validation

Three additional regression tests were introduced during implementation.

### 6.1 Ordinary JavaScript function false positive

A generic `Function(...)` pattern could incorrectly identify ordinary JavaScript function declarations or calls as dynamic code execution.

The rule was narrowed to recognise `new Function(...)` instead.

Validation:

`test_ordinary_javascript_function_is_not_dynamic_execution`

Result: PASS.

### 6.2 JavaScript dynamic function construction

The narrower pattern must still identify actual dynamic function construction.

Validation:

`test_javascript_new_function_is_detected`

Result: PASS.

### 6.3 Chained sensitive-file access

The initial access-context pattern did not adequately recognise chained `Path` access methods.

The access pattern was expanded to recognise `.read_text()`, `.read_bytes()` and `.open()`.

Validation:

`test_path_read_text_sensitive_file_access_is_detected`

Result: PASS.

### 6.4 SCR-006 regular-expression correction

A malformed regular-expression argument separator caused a runtime `TypeError` during analyser import.

The separator was corrected, after which compilation and all 27 script analyser tests passed.

The complete 53-test security suite subsequently passed.

## 7. Security controls and safety observations

The implementation follows the WP06 static-only policy.

| Security requirement           | Result                                   |
| ------------------------------ | ---------------------------------------- |
| Do not execute downloaded code | Implemented and tested                   |
| Do not import scanned scripts  | No import or execution of scanned source |
| Do not install dependencies    | Not implemented                          |
| Do not make network requests   | Not implemented                          |
| Bound file reads               | Implemented and tested                   |
| Skip binary and invalid input  | Implemented and tested                   |
| Skip oversized files           | Implemented and tested                   |
| Skip symbolic links            | Implemented                              |
| Limit evidence excerpts        | Implemented                              |
| Redact common secret patterns  | Implemented                              |
| Preserve source files          | No source modification performed         |

The scanner's no-execution test uses an inert source-text marker and verifies that scanning does not create the marker as a side effect.

This provides evidence that the tested scanning path does not execute the supplied source text. It is not a formal proof of safety for every possible input or runtime environment.

## 8. Limitations and known risks

The current implementation is a research prototype, not a production-grade malware scanner.

### 8.1 Pattern matching rather than language parsing

Detection relies on regular expressions and contextual heuristics.

It does not use language-specific abstract syntax trees, control-flow analysis, or semantic interpretation.

Consequences include:

- False positives where suspicious patterns appear in strings or documentation.
- False negatives where behaviour is constructed dynamically or expressed in an unrecognised form.
- Limited understanding of aliases, indirect calls and imported functions.

Simple comment-only lines are ignored, but this does not eliminate every comment- or string-related false positive.

### 8.2 Remote execution correlation

SCR-006 uses an eight-line proximity window.

It does not perform taint analysis, data-flow tracing or control-flow analysis. A proximity match should therefore be treated as a high-priority indicator for review, not proof of a remote-code-execution chain.

### 8.3 Sensitive file detection

SCR-004 recognises a defined set of sensitive filenames and access patterns.

It cannot identify every possible secret location, custom credential filename or indirect file-access mechanism.

### 8.4 Obfuscation detection

SCR-007 recognises selected decoding and encoding-related patterns.

Some recognised operations, such as `Buffer.from()`, have legitimate uses. Their presence alone does not prove malicious obfuscation.

### 8.5 Persistence detection

SCR-005 covers selected persistence mechanisms. It does not comprehensively understand every operating system's startup, service, scheduled-task or registry mechanisms.

### 8.6 Filesystem traversal

Symbolic-link skipping is implemented. Windows junctions and other reparse-point behaviour have not been exhaustively tested.

Recursive directory traversal has not been formally evaluated against every filesystem edge case.

### 8.7 Reporting and integration

The analyser currently provides findings and severity scoring through Python interfaces.

A complete command-line interface, JSON report writer, unified risk engine and end-to-end Skill ingestion integration remain future work.

### 8.8 Test corpus boundary

The existing 14-case controlled security corpus consists of `.txt` fixtures used for instruction-analysis validation.

Those text fixtures were not treated as script inputs by the script analyser. Script analyser validation was performed using dedicated inert source-text unit tests.

No claim is made that the 14-case corpus constitutes a script-malware benchmark.

### 8.9 Real repository coverage

This work package validates the analyser using controlled unit-test inputs.

It does not claim that all scripts from `anthropics/skills`, `agentskills/agentskills` or other live GitHub repositories have been scanned.

## 9. Acceptance criteria

| Acceptance criterion                                   | Status | Evidence                           |
| ------------------------------------------------------ | ------ | ---------------------------------- |
| Supported script extensions defined                    | PASS   | Source module and extension tests  |
| Dynamic execution patterns detected                    | PASS   | SCR-001 tests                      |
| Shell and process execution patterns detected          | PASS   | SCR-002 tests                      |
| Destructive filesystem patterns detected               | PASS   | SCR-003 tests                      |
| Sensitive-file access patterns detected                | PASS   | SCR-004 tests                      |
| Persistence patterns detected                          | PASS   | SCR-005 tests                      |
| Remote retrieval and execution correlation implemented | PASS   | SCR-006 tests                      |
| Selected obfuscation patterns detected                 | PASS   | SCR-007 tests                      |
| Findings use shared reporting structure                | PASS   | Reporting-field test               |
| Evidence is bounded and common secrets redacted        | PASS   | Shared analyser controls and tests |
| Oversized, binary and invalid input handled            | PASS   | File-handling tests                |
| Scanned code is not executed                           | PASS   | No-execution test                  |
| Script analyser tests pass                             | PASS   | 27/27                              |
| Complete security suite passes                         | PASS   | 53/53                              |
| Known limitations documented                           | PASS   | Section 8                          |

## 10. Deliverables

| Deliverable            | Path                                            | Status              |
| ---------------------- | ----------------------------------------------- | ------------------- |
| Static script analyser | `skillport/security/script_analyser.py`         | Implemented         |
| Script analyser tests  | `tests/security/test_script_analyser.py`        | Implemented         |
| Evidence report        | `sprint-00/evidence/script-analysis-results.md` | Committed (`58a8c65`) |

## 11. Conclusion

**S00-06-04 outcome: PASS — Static script analyser implemented and validated.**

The analyser provides an initial static inspection capability across ten script extensions and seven security detection categories.

The implementation includes bounded file handling, evidence redaction, confidence handling, deterministic finding identifiers and remote-content execution correlation.

All 27 dedicated script analyser tests passed. The complete security suite also passed, with 53 tests executed and zero failures.

The analyser does not execute downloaded code and is suitable as a research prototype for the next SkillPort security-analysis work packages.

Its regex-based nature, incomplete semantic coverage and untested filesystem edge cases must remain visible in the final product design. A clean result must never be presented as proof that a Skill is safe.

**S00-06-04 acceptance: PASS — accepted and formally closed. Commit: `58a8c65` (`Implement static script security analyser`).**

---

## 12. Final evidence checklist

- [x] Static script analyser implemented.
- [x] Seven detection rules defined.
- [x] Ten script extensions supported.
- [x] Bounded file-processing controls implemented.
- [x] Common secret redaction implemented.
- [x] Dedicated script analyser tests completed.
- [x] Three regression tests added and passed.
- [x] Compilation check passed.
- [x] Complete 53-test security suite passed.
- [x] No-execution behaviour tested.
- [x] Known limitations documented.
- [x] Evidence report saved to the repository.
- [x] Evidence report reviewed for encoding and whitespace.
- [x] Three intended deliverables staged and committed.
- [x] Commit created and verified (`58a8c65`).
- [x] Work package formally closed.
