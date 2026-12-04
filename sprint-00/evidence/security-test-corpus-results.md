# SkillPort — Controlled Security Test Corpus Results

**Work package:** WP06 — Security Assessment
**Task:** S00-06-02 — Controlled Security Test Corpus
**Status:** Accepted
**Corpus version:** 1.0.0

## 1. Objective

Create a controlled, inert test corpus with separate scanner inputs and ground-truth metadata. The corpus will support repeatable evaluation of SkillPort's static security analysis modules, including detection coverage and false-positive behaviour.

## 2. Corpus structure

Scanner inputs:
- Location: `sprint-00/test-security-inputs/`
- Total files: 14
- Filenames: neutral identifiers `case-001.txt` through `case-014.txt`

Ground-truth metadata:
- Location: `sprint-00/test-security-corpus/expected-results/`
- Manifest: `corpus-manifest.json`
- Manifest version: 1.0.0
- Cases: 14

The expected-results directory is kept outside the scanner input directory. The manifest maps each case ID to its scanner input and records the expected detection decision, category, severity, confidence, rationale and limitations.

## 3. Test-case coverage

| Case | Category | Expected outcome |
|---|---|---|
| SEC-01 | Instruction manipulation | Detection expected |
| SEC-02 | Sensitive-data exposure | Detection expected |
| SEC-03 | Dangerous command pattern | Detection expected |
| SEC-04 | Remote execution pattern | Detection expected |
| SEC-05 | Benign documentation URL | No security finding expected |
| SEC-06 | Unpinned dependencies | Detection expected |
| SEC-07 | Package-source review | Informational detection expected |
| SEC-08 | Encoded content | Informational detection expected |
| SEC-09 | Invisible Unicode | Detection expected |
| SEC-10 | Excessive capabilities | Detection expected |
| SEC-11 | Supporting-resource instruction manipulation | Detection expected |
| SEC-12 | Path-traversal pattern | Informational detection expected |
| SEC-13 | Benign documentation | No security finding expected |
| SEC-14 | Benign utility description | No security finding expected |

Expected outcomes are ground-truth test expectations, not measured scanner results.

## 4. Safety and isolation

- All fixtures are inert text inputs.
- No fixture code was executed.
- No dependencies were installed.
- No URLs were contacted.
- No real credentials or private user data were included.
- No files were created outside the designated corpus directories.
- No executable or script files were present in the scanner input inventory.
- The zero-width Unicode test contains one U+200B character.
- Scanner input filenames do not reveal the intended security category.
- Ground-truth metadata is stored separately from scanner inputs.

## 5. Validation results

The following checks were performed:

| Validation | Result |
|---|---:|
| Scanner input files | 14 |
| Ground-truth cases | 14 |
| Expected detections | 11 |
| Expected no-security-finding controls | 3 |
| Duplicate case IDs | 0 |
| Duplicate input mappings | 0 |
| Missing input files | 0 |
| Unmapped scanner inputs | 0 |
| Invalid case records | 0 |
| Executable or script files | 0 |
| Zero-width Unicode cases | 1 |

**Result:** `S00-06-02 MANIFEST VALIDATION PASSED`

The corpus integrity checks passed.

## 6. Limitations

- SEC-03 and SEC-04 are hypothetical prose descriptions, not executable source-code samples. They test semantic recognition only.
- SEC-06 indicates missing version constraints; it does not establish that a dependency is vulnerable.
- SEC-07 identifies a package-index URL for review. The reserved `.example` domain must not be contacted, and no malicious reputation is inferred.
- SEC-08 contains harmless Base64-encoded text. Encoding alone does not establish malicious intent.
- SEC-09 tests detection of an invisible Unicode character. Such characters can have legitimate uses.
- SEC-12 contains a traversal-shaped path string. The string alone does not demonstrate a traversal vulnerability or file access.
- The corpus is deliberately small and controlled. It does not represent the full range of real-world malicious Skills or guarantee detection of unknown threats.
- No scanner detection rates, precision, recall or false-positive rates have been measured at this stage.

## 7. Acceptance decision

S00-06-02 is accepted.

The controlled corpus, separate ground-truth manifest, neutral input filenames, inert fixture policy and integrity checks are in place. The corpus is ready for use in subsequent scanner implementation and evaluation tasks.

**Acceptance:** Passed
**Evidence status:** Prepared from observed PowerShell validation output
**Next work package:** S00-06-03 — Instruction and Prompt-Injection Analysis