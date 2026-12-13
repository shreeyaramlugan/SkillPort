# Sprint 01 — WP02: GitHub Repository Input and Retrieval Results

**Project:** SkillPort — GitHub-to-Claude Skills Installer
**Sprint:** Sprint 01 — Core Skill Workflow and Safe GitHub Retrieval
**Work Package:** WP02 — GitHub Repository Input and Retrieval
**Status:** Implementation and live API verification completed; final regression review and commit pending
**Evidence date:** 6 December 2026
**Environment:** Windows PowerShell 5.1, Python 3.13
**Access method:** Unauthenticated GitHub REST API over HTTPS
**Implementation:** Python standard library (`urllib`)

---

## 1. Objective

Implement and validate the GitHub repository input and retrieval capability required by SkillPort.

The client must accept public GitHub repository references, validate their components, retrieve repository metadata and recursive file trees, resolve default and explicitly supplied branches, and retrieve individual files.

The implementation must operate without GitHub authentication, private repository access, downloaded-code execution or unnecessary repository-wide downloads.

This work package establishes the GitHub retrieval foundation for the subsequent Skill discovery and inventory work package.

## 2. Scope

The implementation covers:

- Public GitHub repository URL parsing.
- Owner and repository validation.
- Optional branch validation.
- Optional subdirectory path validation.
- Rejection of unsupported hosts and malformed references.
- Repository metadata retrieval.
- Default branch resolution.
- Explicit branch resolution.
- Recursive Git Trees API retrieval.
- Individual file retrieval through the GitHub Contents API.
- Base64 content decoding.
- File-size and response-size limits.
- HTTP error handling.
- GitHub API rate-limit information.
- Redirect rejection.
- Preservation of incomplete or truncated tree status.

The implementation does not:

- Authenticate to GitHub.
- Access private repositories.
- Execute retrieved files.
- Import retrieved Python modules.
- Install or resolve dependencies.
- Download entire repository archives.
- Contact external endpoints referenced by retrieved source files.
- Modify the original GitHub repository.

## 3. Implementation

### 3.1 Source modules

| Component | Path | Responsibility |
|---|---|---|
| Repository reference parser | `skillport/github/repository.py` | Parse and validate GitHub repository references |
| GitHub API client | `skillport/github/client.py` | Retrieve repository metadata, trees and individual files |
| Package initialiser | `skillport/github/__init__.py` | Establish the GitHub package |
| Repository parser tests | `tests/github/test_repository.py` | Validate URL and path handling |
| API client tests | `tests/github/test_client.py` | Validate HTTP, API, retrieval and error behaviour |
| Test package initialiser | `tests/github/__init__.py` | Establish the GitHub test package |

### 3.2 Repository reference model

The repository parser provides a frozen `GitHubRepositoryRef` dataclass containing:

- `owner`
- `repository`
- `branch`
- `subdirectory`

The branch and subdirectory are optional.

The parser accepts supported HTTPS GitHub repository references and rejects:

- Unsupported hosts.
- Non-HTTPS URLs.
- URL credentials.
- Explicit ports.
- Query strings and fragments.
- Percent-encoded repository path components.
- Malformed owner or repository names.
- Invalid Git branch references.
- Absolute subdirectory paths.
- Path traversal attempts.
- Backslash-based paths.
- Empty, dot and parent-directory path segments.
- Control characters in path values.

A trailing slash and the `.git` suffix are accepted where appropriate.

Branch validation allows legitimate slash-separated branch names while applying Git reference-name restrictions.

Subdirectory validation uses relative POSIX-style paths.

**Important distinction:** The parser validates an optional subdirectory reference. This work package does not implement Skill-level filtering or discovery within that subdirectory; that behaviour belongs to subsequent discovery and retrieval integration.

### 3.3 GitHub API client

The client uses Python's standard-library `urllib` functionality.

No third-party HTTP package was introduced.

The client provides the following operations:

| Method | Purpose |
|---|---|
| `get_repository(ref)` | Retrieve repository metadata |
| `get_tree(ref)` | Resolve the branch and retrieve its recursive repository tree |
| `get_file(ref, path)` | Retrieve an individual file |

The implementation also defines structured data models:

- `GitHubRepositoryMetadata`
- `GitHubTreeEntry`
- `GitHubRepositoryTree`
- `GitHubFile`

API failures are represented by `GitHubAPIError`.

The exception preserves relevant information where available:

- HTTP status code.
- Remaining rate-limit allowance.
- Rate-limit reset information.
- Retry-After information.

### 3.4 API request behaviour

The client uses the fixed GitHub API host:

`https://api.github.com`

Requests include:

- GitHub's JSON media type.
- A SkillPort User-Agent.
- The GitHub API version header `2022-11-28`.

The implementation does not send personal access tokens or other authentication credentials.

The client rejects HTTP redirects rather than automatically following them.

### 3.5 Retrieval limits

The current default client configuration includes:

| Control | Default |
|---|---:|
| Request timeout | 15 seconds |
| Maximum API response size | 8 MiB |
| Maximum individual file size | 1 MiB |
| Authentication | Disabled |
| Redirect following | Disabled |

The response reader reads no more than the configured maximum plus one byte, allowing oversized responses to be identified.

The individual file retrieval path checks decoded content against the reported file size and configured limit.

The implementation uses the Contents API for individual file retrieval rather than downloading complete repository archives.

### 3.6 Recursive tree handling

`get_tree()`:

1. Retrieves repository metadata.
2. Resolves the explicitly supplied branch or repository default branch.
3. Retrieves branch information.
4. Resolves the branch commit SHA.
5. Requests the recursive Git Trees API response.
6. Validates the response structure.
7. Parses the tree entries.
8. Preserves the API's `truncated` indicator.

Malformed tree entries are rejected rather than silently omitted.

The implementation validates required entry fields and rejects invalid or negative file sizes.

A truncated tree is not represented as a complete tree. Downstream consumers must preserve and act on the `truncated` indicator rather than presenting an incomplete inventory as complete.

## 4. Automated testing

### 4.1 Repository parser tests

Command:

```powershell
py -3.13 -m py_compile `
    .\skillport\github\repository.py `
    .\tests\github\test_repository.py

py -3.13 -m unittest tests.github.test_repository -v
```

Result:

- Tests executed: 30
- Passed: 30
- Failed: 0

**Outcome: PASS**

### 4.2 GitHub API client tests

Command:

```powershell
py -3.13 -m py_compile `
    .\skillport\github\client.py `
    .\tests\github\test_client.py

py -3.13 -m unittest tests.github.test_client -v
```

Result:

- Tests executed: 30
- Passed: 30
- Failed: 0

**Outcome: PASS**

### 4.3 Combined GitHub package tests

Command:

```powershell
py -3.13 -m unittest discover -s tests\github -p "test_*.py" -v
```

Result:

| Test module | Tests | Passed | Failed |
|---|---:|---:|---:|
| Repository parser | 30 | 30 | 0 |
| GitHub API client | 30 | 30 | 0 |
| **Total** | **60** | **60** | **0** |

The automated tests use mocked HTTP responses. They do not depend on live GitHub availability.

**Overall outcome: PASS**

## 5. Live GitHub API verification

Live smoke tests were conducted against public GitHub repositories using the implemented client.

These tests were separate from the mocked unit-test suite.

### 5.1 Test repositories

| Repository | Purpose | Expected default branch |
|---|---|---|
| `anthropics/skills` | Public Agent Skills repository | `main` |
| `agentskills/agentskills` | Agent Skills specification repository | `main` |

Both repositories were successfully accessed without authentication.

### 5.2 Default branch and recursive tree retrieval

**Result: PASS**

| Check | `anthropics/skills` | `agentskills/agentskills` |
|---|---|---|
| Default branch | `main` | `main` |
| Resolved commit | `c82f95bc9d46711013adb11f692bcd915f559ce0` | `83021e2be457a9b6679148719c1f6074f0ad975e` |
| Tree entries | 566 | 201 |
| Truncated | No | No |
| Retrieval | Successful | Successful |

Both recursive tree requests returned complete trees according to the GitHub API's `truncated` indicator.

The `anthropics/skills` repository contained 566 entries during this experiment, compared with 560 entries recorded during the Sprint 00 experiment.

This difference is consistent with repository contents changing over time and is not, by itself, evidence of a retrieval defect.

### 5.3 Individual file retrieval

**Result: PASS**

One file was retrieved from each repository.

| Repository | File | Retrieved bytes | Reported bytes | SHA |
|---|---|---:|---:|---|
| `anthropics/skills` | `skills/academy-guide/SKILL.md` | 7,755 | 7,755 | `cefeaeb20cc29a803af0335d7c7155b066d8770f` |
| `agentskills/agentskills` | `README.md` | 3,361 | 3,361 | `247e4a18e908d3bf27092f886f25c2515d84ecbc` |

Both retrieved byte counts matched the sizes reported by GitHub.

The client successfully decoded the Contents API response and returned the file content and associated metadata.

The smoke test did not print, execute or import the retrieved source content.

### 5.4 Explicit nested branch retrieval

**Result: PASS**

The client was tested against the following non-default branch:

`andibrae/create-top-level-namespace`

Repository:

`anthropics/skills`

Result:

| Attribute | Value |
|---|---|
| Requested branch | `andibrae/create-top-level-namespace` |
| Resolved branch | `andibrae/create-top-level-namespace` |
| Commit SHA | `b33496841b955ffc56c84fd4d3ea57c4718f4a4c` |
| Tree entries | 352 |
| Truncated | No |

The client successfully retrieved the tree for the explicitly supplied branch.

This live test confirms that the URL-encoded slash in the nested branch name was accepted by GitHub's API.

**Outcome: PASS**

### 5.5 Missing repository handling

**Result: PASS**

Test reference:

`https://github.com/skillport-test-account/repository-that-does-not-exist`

Observed response:

| Attribute | Result |
|---|---|
| HTTP status | 404 |
| Error | `Not Found` |
| Exception | `GitHubAPIError` |
| Rate-limit remaining | 46 |

The API error was handled without an unhandled exception.

### 5.6 Missing branch handling

**Result: PASS**

Test repository:

`anthropics/skills`

Test branch:

`skillport-test-branch-that-does-not-exist`

Observed response:

| Attribute | Result |
|---|---|
| HTTP status | 404 |
| Error | `Branch not found` |
| Exception | `GitHubAPIError` |
| Rate-limit remaining | 44 |

The client correctly identified the missing branch response and raised the expected API exception.

**Interpretation limitation:** GitHub may use HTTP 404 for resources that are missing or inaccessible. SkillPort must report such resources as unavailable rather than assert that a resource definitely does not exist.

## 6. Rate-limit and API failure handling

The client preserves rate-limit information from GitHub response headers.

The error model supports:

- Remaining request allowance.
- Rate-limit reset information.
- Retry-After information.
- HTTP status information.
- API error messages.

The live missing-resource tests confirmed that rate-limit information was preserved in the raised exceptions.

The unauthenticated request allowance observed during the live tests decreased from 46 to 44 across the two missing-resource requests.

**Not tested:** Actual exhaustion of the unauthenticated request allowance, recovery after the reset period, and all possible rate-limit response variations.

The automated tests validate the client's rate-limit error handling using controlled responses. They do not establish that a live rate-limit exhaustion and recovery cycle has been completed.

## 7. Security controls

The implementation follows the approved SkillPort static-only security boundary.

| Security requirement | Implementation / result |
|---|---|
| HTTPS-only API access | Implemented |
| Fixed GitHub API host | Implemented |
| No GitHub authentication | Implemented |
| No private repository access | Not implemented |
| Redirect rejection | Implemented |
| Bounded API response reads | Implemented |
| Individual file-size limit | Implemented |
| Branch and path validation | Implemented |
| Malformed tree response rejection | Implemented |
| No downloaded-code execution | No execution path implemented |
| No source-code import | No import path implemented |
| No dependency installation | Not implemented |
| No repository archive extraction | Not implemented |
| No source repository modification | Not performed |

The live smoke tests retrieved file contents only. They did not execute or import those contents.

The GitHub client is a retrieval component, not a security scanner. Retrieved files must subsequently pass through SkillPort's approved validation and static security assessment workflow.

## 8. Limitations and known risks

### 8.1 Public repositories only

The client intentionally operates without authentication.

Private repositories and authenticated access are outside the approved Sprint 01 scope.

### 8.2 Recursive tree truncation

The Git Trees API may return a truncated response for sufficiently large repositories.

The client preserves the `truncated` indicator.

It does not currently implement an alternative subtree-recursion strategy to reconstruct a complete tree after truncation.

WP03 must therefore prevent incomplete trees from being presented as complete Skill inventories.

### 8.3 Contents API limits

The current client applies a 1 MiB individual file limit.

This is deliberately conservative and means that some otherwise accessible GitHub files will be skipped or rejected.

Larger-file retrieval strategies have not been implemented or validated.

### 8.4 Response-size limit

The client applies an 8 MiB maximum API response size.

This is an application-level safeguard. It does not imply that every GitHub endpoint or every repository response will fit within that limit.

### 8.5 Rate-limit exhaustion

Rate-limit headers and error handling are implemented and tested with controlled responses.

Actual exhaustion and recovery against GitHub have not been tested.

The client does not authenticate or automatically retry requests using credentials.

### 8.6 Branch-list pagination

The current implementation resolves a supplied branch directly or uses the repository's default branch.

It does not implement exhaustive branch enumeration.

The live nested-branch test confirms direct branch resolution, not complete branch listing.

### 8.7 Subdirectory processing

Subdirectory references are validated by the repository parser.

Filtering a recursive tree to a selected subdirectory and using that selection to drive Skill discovery remain integration responsibilities for subsequent work packages.

### 8.8 API changes

The implementation uses GitHub's documented REST API request structure and version header.

Changes to GitHub API behaviour, endpoint availability or unauthenticated rate-limit policies may require future maintenance.

### 8.9 Live test coverage

The live verification covered:

- Two public repositories.
- Two default branches.
- Two recursive repository trees.
- Two individual file retrievals.
- One nested non-default branch.
- One missing repository.
- One missing branch.

It did not exhaustively test every GitHub error response, very large files, very large repositories, rate-limit exhaustion or all possible branch and path combinations.

## 9. Acceptance criteria

| Acceptance criterion | Status | Evidence |
|---|---|---|
| Valid public repository references are accepted | PASS | Repository parser tests |
| Invalid or unsupported references are rejected safely | PASS | Repository parser tests |
| Owner, repository, branch and subdirectory are validated | PASS | Parser implementation and tests |
| Repository metadata is retrieved | PASS | Live public repository tests |
| Recursive repository trees are retrieved | PASS | Two live repositories |
| Default branches are handled | PASS | Two live repositories |
| Explicit branches are handled | PASS | Live nested-branch test |
| Individual file contents are retrieved | PASS | Two live file retrievals |
| File sizes are checked | PASS | Live size comparisons and client tests |
| API failures produce structured errors | PASS | Live 404 tests and client tests |
| Rate-limit information is preserved | PASS | Live error headers and controlled tests |
| Incomplete tree status is preserved | PASS | Client implementation and tests |
| No authentication is required | PASS | Live unauthenticated requests |
| No retrieved code is executed | PASS | No execution path; controlled implementation tests |
| No unrelated repository archive is downloaded | PASS | Individual API retrieval implementation |
| Repository parser tests pass | PASS | 30/30 |
| API client tests pass | PASS | 30/30 |
| Combined GitHub tests pass | PASS | 60/60 |

The acceptance results above reflect the implementation and test evidence recorded for WP02. Final full-project regression review, evidence review and commit verification remain outstanding.

## 10. Deliverables

| Deliverable | Path | Status |
|---|---|---|
| Repository reference parser | `skillport/github/repository.py` | Implemented |
| GitHub API client | `skillport/github/client.py` | Implemented |
| GitHub package initialiser | `skillport/github/__init__.py` | Created |
| Repository parser tests | `tests/github/test_repository.py` | 30 tests passed |
| API client tests | `tests/github/test_client.py` | 30 tests passed |
| Test package initialiser | `tests/github/__init__.py` | Created |
| WP02 evidence report | `sprint-01/evidence/github-retrieval-results.md` | Prepared for review |

## 11. Conclusion

**S01-WP02 outcome: IMPLEMENTATION AND LIVE API VERIFICATION PASS — final regression review and commit pending.**

The GitHub repository input and retrieval foundation has been implemented using Python's standard library without introducing an external HTTP dependency.

The repository parser validates public GitHub references, branch names and optional subdirectory paths.

The API client retrieves repository metadata, resolves default and explicitly supplied branches, obtains recursive repository trees and retrieves individual file contents.

Automated validation passed with 60 tests:

- Repository parser: 30/30.
- API client: 30/30.
- Combined GitHub package: 60/60.

Live tests successfully accessed `anthropics/skills` and `agentskills/agentskills`, retrieved complete recursive trees and downloaded representative files with matching reported byte counts.

The nested branch `andibrae/create-top-level-namespace` was also resolved successfully.

Missing repository and missing branch responses were handled as structured HTTP 404 errors.

The implementation preserves important security boundaries: no authentication, no private repository access, no redirects, bounded reads, no downloaded-code execution and no dependency installation.

The main outstanding technical consideration is incomplete tree handling. The client preserves GitHub's truncation indicator, and the next discovery work package must ensure incomplete results are never represented as complete inventories.

The implementation and live tests support proceeding toward WP02 closure, subject to the full regression run, code review, evidence verification and commit.

**Work package recommendation: Complete final validation and review, then accept S01-WP02 and proceed to S01-WP03 — Skill Discovery and Inventory.**

---

## 12. Final evidence checklist

- [x] Repository reference model implemented.
- [x] Public GitHub URL parsing implemented.
- [x] Owner and repository validation implemented.
- [x] Branch validation implemented.
- [x] Optional subdirectory validation implemented.
- [x] Unsupported hosts and malformed references rejected.
- [x] GitHub API client implemented.
- [x] Repository metadata retrieval implemented.
- [x] Default branch resolution implemented.
- [x] Explicit branch resolution implemented.
- [x] Recursive tree retrieval implemented.
- [x] Tree truncation status preserved.
- [x] Individual file retrieval implemented.
- [x] Base64 decoding and file-size checks implemented.
- [x] Bounded response handling implemented.
- [x] Redirect rejection implemented.
- [x] Structured API error handling implemented.
- [x] Rate-limit metadata preserved.
- [x] Repository parser tests passed (30/30).
- [x] API client tests passed (30/30).
- [x] Combined GitHub tests passed (60/60).
- [x] Live default-branch tests passed.
- [x] Live recursive tree tests passed.
- [x] Live individual file retrieval tests passed.
- [x] Live nested-branch test passed.
- [x] Live missing-repository test passed.
- [x] Live missing-branch test passed.
- [x] No downloaded source code executed during testing.
- [x] Known limitations documented.
- [ ] Full project regression suite completed.
- [ ] Final implementation and evidence review completed.
- [ ] Evidence report saved and verified in the repository.
- [ ] Intended files staged and reviewed.
- [ ] Commit created and verified.
- [ ] WP02 formally closed.
