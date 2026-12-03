# SkillPort — Security Threat Model and Assessment Requirements

**Project:** SkillPort  
**Sprint:** Sprint 00  
**Work package:** WP06 — Security Assessment  
**Task:** S00-06-01 — Threat Modelling and Security Requirements  
**Assessment depth:** Research-grade  
**Implementation scope:** Framework and working prototype  
**Status:** Initial specification

---

## 1. Purpose

This document defines the security threat model for SkillPort.

SkillPort retrieves public GitHub Agent Skills, inspects their contents, validates their structure, assesses potential security risks and prepares packages for user-controlled installation in Claude.

Skills are untrusted third-party content. Their instructions, scripts, dependencies and supporting resources may contain malicious or unsafe behaviour.

The objective is to establish a systematic approach to identifying and communicating those risks before a Skill is packaged for installation.

The assessment will use static analysis. Downloaded Skill code must never be executed as part of discovery, inspection, validation or packaging.

## 2. Security objectives

SkillPort must:

1. Treat every external repository and Skill as untrusted.
2. Identify potentially malicious or unsafe instructions.
3. Detect suspicious script and command behaviour.
4. Identify potentially sensitive data access and exfiltration.
5. Inspect external network references and dependencies.
6. Identify obfuscated or concealed content.
7. Examine supporting files, not only SKILL.md.
8. Preserve evidence supporting every security finding.
9. Distinguish observed evidence from inferred risk.
10. Communicate findings in a way users can understand.
11. Avoid executing untrusted code.
12. Avoid making unsupported claims that a Skill is safe.

## 3. Assets requiring protection

| Asset | Description | Security concern |
|---|---|---|
| User's local files | Files accessible through the environment in which a Skill operates | Unauthorised access or modification |
| Credentials | API keys, access tokens and passwords | Credential theft |
| Personal information | User documents and private information | Privacy violations |
| GitHub access | Repository and API access | Abuse of access or malicious repository content |
| SkillPort source code | Scanner, packaging and validation implementation | Manipulation or compromise |
| Generated ZIP packages | Prepared installation artifacts | Malicious or altered package contents |
| Security reports | Findings and assessment evidence | Misleading or incomplete risk information |
| User trust | Confidence in SkillPort recommendations | False assurance |

## 4. Trust boundaries

SkillPort must recognise the following trust boundaries:

### 4.1 External repository boundary

All repository content retrieved from GitHub is untrusted.

Public visibility does not establish that a repository or its contents are safe.

### 4.2 File-content boundary

All files within a Skill must be treated as potentially hostile, including:

- SKILL.md
- Markdown references
- Python and JavaScript scripts
- Shell scripts
- Dependency manifests
- JSON, YAML and XML files
- Templates and examples
- Other supporting resources

### 4.3 Static analysis boundary

The inspection engine may read and parse content but must not execute downloaded code.

Parsing must be designed to avoid unsafe evaluation, uncontrolled resource consumption and unintended file access.

### 4.4 Packaging boundary

Only files belonging to the selected Skill may enter the generated package.

The packaging process must not include unrelated repository content or silently modify source files.

### 4.5 User installation boundary

SkillPort prepares a package. The user controls whether and where it is installed.

SkillPort must not claim that uploading a package constitutes a security approval.

## 5. Threat actors

| Actor | Description | Potential objective |
|---|---|---|
| Malicious Skill author | Publishes deliberately harmful Skill content | Compromise users or extract information |
| Compromised repository contributor | Introduces malicious changes into an existing Skill | Supply-chain compromise |
| Malicious dependency publisher | Publishes unsafe packages or dependency references | Execute unwanted behaviour |
| Indirect prompt-injection author | Places instructions inside documents, references or external resources | Manipulate an AI assistant |
| Malicious external service | Hosts deceptive or harmful remote content | Data collection or remote execution |
| Accidental author | Publishes unsafe instructions unintentionally | Cause unintended behaviour |

## 6. Threat categories and assessment requirements

### TH-01 — Prompt injection and instruction manipulation

Potential threats:

- Instructions attempting to override higher-priority instructions.
- Attempts to manipulate an assistant into ignoring safeguards.
- Instructions to conceal actions from the user.
- Instructions to disclose confidential information.
- Instructions embedded in supporting documentation.
- Instructions attempting to manipulate tool usage.
- Hidden or encoded instruction payloads.

Assessment requirements:

- Inspect all instruction-bearing files.
- Identify suspicious instruction patterns and contextual combinations.
- Record the location of each finding.
- Distinguish ordinary instruction text from potentially manipulative instructions.
- Assess the capabilities required for the requested behaviour.

### TH-02 — Sensitive information access and exfiltration

Potential threats:

- Requests to locate credentials or tokens.
- Attempts to read private local files.
- Unauthorised collection of personal information.
- Transmission of sensitive content to external services.
- Attempts to conceal data collection or transmission.

Assessment requirements:

- Identify references to sensitive files and credentials.
- Detect suspicious combinations of file access and outbound communication.
- Identify potential secret values in repository content.
- Redact detected secret values in reports.
- Never reproduce actual credentials in findings.

### TH-03 — Dangerous scripts and command execution

Potential threats:

- Shell or command interpreter execution.
- Dynamic code evaluation.
- Destructive file operations.
- Unauthorised process creation.
- Privilege escalation attempts.
- Remote code retrieval and execution.
- Unexpected persistence mechanisms.

Assessment requirements:

- Inventory executable and script files.
- Identify potentially dangerous functions and operations.
- Use static parsing where supported.
- Correlate suspicious operations with surrounding code.
- Record unsupported or opaque script formats.
- Never execute the inspected scripts.

### TH-04 — Network activity and remote content

Potential threats:

- Unexplained outbound network connections.
- Remote script retrieval.
- Suspicious download-and-execute behaviour.
- Data transmission to unrelated endpoints.
- Unexpected external service dependencies.
- Concealed URL references.

Assessment requirements:

- Extract and classify URLs.
- Identify network-related code and commands.
- Detect combinations of outbound communication and sensitive data access.
- Distinguish documentation links from operational network behaviour.
- Do not contact suspicious endpoints during assessment.

### TH-05 — Supply-chain and dependency risks

Potential threats:

- Unpinned dependencies.
- Suspicious package sources.
- Unexpected installation commands.
- Dependency confusion indicators.
- Unnecessary privileged installation.
- Remote installation scripts.
- Unexplained dependencies.

Assessment requirements:

- Identify dependency manifests.
- Extract package names, versions and sources where available.
- Identify installation instructions.
- Flag unpinned or remote dependencies for review.
- Avoid installing or resolving dependencies.
- Distinguish a potential risk from a verified vulnerable dependency.

### TH-06 — Obfuscation and concealment

Potential threats:

- Base64 or other encoded content.
- Dynamic string construction.
- Hidden Unicode characters.
- Unusual control characters.
- Concealed commands.
- Excessively compressed or unreadable scripts.
- Instructions to hide behaviour.

Assessment requirements:

- Inspect suspicious encoded content without executing it.
- Identify invisible and unusual Unicode characters.
- Detect suspicious dynamic execution patterns.
- Record the original file location and relevant evidence.
- Avoid automatically treating all encoding as malicious.

### TH-07 — Capability misuse and excessive agency

Potential threats:

- Unnecessary file-system access.
- Unnecessary network access.
- Unrestricted command execution.
- Tool invocation beyond the Skill's stated purpose.
- Unnecessary external communication.
- Instructions requesting irreversible actions without confirmation.

Assessment requirements:

- Identify declared or requested capabilities.
- Compare requested capabilities against the Skill's stated purpose.
- Highlight potentially excessive permissions.
- Identify combinations of untrusted input, sensitive data access and external communication.
- Explain potential consequences to the user.

### TH-08 — Malicious supporting resources

Potential threats:

- Hidden instructions in reference files.
- Malicious examples and templates.
- Unsafe scripts in nested directories.
- Dependency instructions hidden outside SKILL.md.
- Misleading file extensions.
- Supporting files unrelated to the Skill's stated purpose.

Assessment requirements:

- Inspect the complete selected Skill directory.
- Classify every file.
- Identify unexpected executable or instruction-bearing content.
- Associate findings with the correct Skill and file path.
- Avoid assuming that a harmless SKILL.md makes the entire directory safe.

### TH-09 — SkillPort ingestion and processing risks

Potential threats:

- Malformed repository responses.
- Path traversal attempts.
- Malicious filenames.
- Unexpected symbolic links or file types.
- Excessively large files.
- Archive or decompression abuse.
- Resource exhaustion during parsing.
- Malformed structured documents.

Assessment requirements:

- Validate repository paths and file metadata.
- Reject unsafe output paths.
- Apply file-size and processing limits.
- Avoid unsafe archive extraction.
- Handle parsing errors without crashing.
- Ensure untrusted content cannot modify SkillPort files or configuration.

## 7. Risk classification

Security findings will use five severity levels.

| Severity | Level | Meaning |
|---|---:|---|
| Informational | 0 | Context or behaviour worth disclosing |
| Low | 1 | Limited concern with low potential impact |
| Medium | 2 | Potentially unsafe behaviour requiring review |
| High | 3 | Significant security concern |
| Critical | 4 | Strong evidence of severe malicious or destructive behaviour |

Severity and confidence must be evaluated separately.

### Confidence levels

| Confidence | Meaning |
|---|---|
| Low | Weak or ambiguous evidence |
| Medium | Relevant evidence exists but context is incomplete |
| High | Strong, specific evidence supports the finding |

A critical severity finding must not automatically receive high confidence. A potentially severe pattern may still require further investigation.

## 8. Required finding structure

Every finding must contain:

| Field | Requirement |
|---|---|
| Finding ID | Unique identifier |
| Category | Threat category |
| Severity | Informational, Low, Medium, High or Critical |
| Confidence | Low, Medium or High |
| File path | Exact affected file |
| Location | Line number, byte range or content location |
| Evidence | Relevant excerpt or safe redacted representation |
| Explanation | Why the behaviour is concerning |
| Potential impact | What could happen |
| Recommendation | What the user should do |
| Detection method | Pattern, parser, heuristic or correlation rule |
| Limitations | What cannot be established from the evidence |

## 9. Assessment methodology

The proposed assessment pipeline is:

1. Inventory the selected Skill directory.
2. Classify files by type and purpose.
3. Identify instruction-bearing resources.
4. Inspect text and structured content.
5. Parse supported scripts statically.
6. Extract URLs and dependency declarations.
7. Identify potentially sensitive information.
8. Inspect suspicious encoded or concealed content.
9. Correlate related findings.
10. Assign severity and confidence.
11. Generate the security report.
12. Preserve evidence for evaluation.

The assessment must not execute downloaded scripts, install dependencies, run commands from the Skill or contact suspicious endpoints.

## 10. Detection methodology

The prototype will investigate a combination of:

- Pattern-based detection.
- File and content classification.
- Language-aware static parsing.
- Dependency manifest analysis.
- URL and endpoint extraction.
- Secret-pattern detection.
- Unicode and encoding inspection.
- Contextual heuristics.
- Cross-finding correlation.

A single keyword match must not be treated as conclusive proof of malicious intent.

Where possible, multiple indicators should be correlated before assigning a high-risk classification.

## 11. False-positive and false-negative considerations

The scanner must be evaluated for both:

**False positives:** Benign content incorrectly identified as suspicious.

**False negatives:** Suspicious content that the scanner fails to identify.

The test corpus must contain benign examples alongside deliberately suspicious fixtures.

The assessment must record:

- Expected findings.
- Actual findings.
- Missed findings.
- Incorrect findings.
- Severity accuracy.
- Confidence accuracy.
- Detection limitations.

The prototype must not claim complete coverage.

## 12. Security constraints

The following constraints are mandatory:

1. No downloaded Skill code execution.
2. No dependency installation.
3. No execution of shell commands found in Skills.
4. No requests to suspicious external endpoints.
5. No modification of source Skill files.
6. No automatic deletion of suspicious content.
7. No disclosure of detected credentials in reports.
8. No unbounded file parsing or decompression.
9. No assumption that a clean report guarantees safety.
10. No automatic installation of a Skill based solely on its assessment result.

## 13. Research references

The framework is informed by:

- OWASP Top 10 for Agentic Applications 2026.
- OWASP Top 10 for LLM Applications.
- MITRE ATLAS.
- Relevant secure software supply-chain and static-analysis practices.

These references provide threat categories and assessment guidance. SkillPort's implementation must adapt them to the specific risks of third-party Agent Skills and their installation workflow.

## 14. Acceptance criteria

S00-06-01 is complete when:

- [x] Security objectives are documented.
- [x] Protected assets are identified.
- [x] Trust boundaries are documented.
- [x] Threat actors are identified.
- [x] All nine threat categories are defined.
- [x] Severity classifications are defined.
- [x] Confidence classifications are defined.
- [x] A standard finding structure is specified.
- [x] Static assessment methodology is documented.
- [x] Execution restrictions are documented.
- [x] False-positive and false-negative evaluation requirements are defined.
- [x] Research references are recorded.

## 15. Expected output

The approved threat model will guide the remaining WP06 tasks.

It will be used to design the controlled test corpus, implement the analysis modules, develop the risk engine and evaluate the security assessment prototype.

**S00-06-01 status:** Accepted.