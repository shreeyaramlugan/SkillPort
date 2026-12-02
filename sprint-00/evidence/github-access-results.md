# Sprint 00 — WP02: GitHub Access Experiment Results

**Project:** SkillPort  
**Work Package:** WP02 — GitHub Access Experiment  
**Status:** PASS — 8/8 tasks completed  
**Test date:** 2 December 2026  
**Access method:** Unauthenticated GitHub REST API  
**Environment:** Windows PowerShell 5.1

---

## 1. Objective

Verify whether SkillPort can retrieve public GitHub repositories, identify branches, discover nested Skill directories, retrieve `SKILL.md` and supporting files, handle invalid inputs, and operate within GitHub API constraints.

## 2. Test repositories

| Repository | Purpose | Default branch |
|---|---|---|
| anthropics/skills | Official Agent Skills examples | main |
| agentskills/agentskills | Agent Skills specification and documentation | main |

Both repositories were confirmed public and accessible without authentication.

## 3. Experiment results

### S00-02-01 — Repository metadata retrieval

**Result: PASS**

Successfully retrieved metadata for both repositories using the GitHub REST API.

| Repository | Public | Default branch | Size (KB) | Stars observed |
|---|---|---|---:|---:|
| anthropics/skills | Yes | main | 5,726 | 203,493 |
| agentskills/agentskills | Yes | main | 765 | 27,820 |

The metadata requests succeeded without a personal access token.

### S00-02-02 — Default branch verification

**Result: PASS**

- anthropics/skills: main branch verified.
- agentskills/agentskills: main branch verified.
- Both default branches were confirmed to exist.
- Branch listing returned 16 and 9 branches respectively in the original experiment.

**Limitation:** The original branch-listing request did not establish that every branch was returned if pagination was required.

### S00-02-03 — Recursive repository tree discovery

**Result: PASS**

| Repository | Tree entries | Directories | Files | SKILL.md files | Truncated |
|---|---:|---:|---:|---:|---|
| anthropics/skills | 560 | 97 | 463 | 20 | No |
| agentskills/agentskills | 201 | 59 | 142 | 0 | No |

The recursive Git Trees API successfully returned the repository structures.

The Anthropic repository contained 20 discovered `SKILL.md` files, including nested Skill directories and the template directory.

The specification repository contained no `SKILL.md` files.

### S00-02-04 — SKILL.md retrieval

**Result: PASS**

Three nested files were retrieved from anthropics/skills through the GitHub Contents API.

| File | Size (bytes) | Retrieved |
|---|---:|---|
| skills/algorithmic-art/SKILL.md | 19,769 | Yes |
| skills/pdf/SKILL.md | 8,058 | Yes |
| template/SKILL.md | 140 | Yes |

The API returned Base64-encoded content. PowerShell successfully decoded the contents as UTF-8.

The first line of all three retrieved files was `---`, consistent with YAML frontmatter.

Neither test repository contained a root-level `SKILL.md`.

### S00-02-05 — Supporting-file retrieval

**Result: PASS**

Three supporting files were discovered in `skills/algorithmic-art/`.

| File | Expected bytes | Retrieved bytes | Match |
|---|---:|---:|---|
| LICENSE.txt | 11,345 | 11,345 | Yes |
| templates/generator_template.js | 7,826 | 7,826 | Yes |
| templates/viewer.html | 20,844 | 20,844 | Yes |

All files were successfully retrieved using the Contents API and decoded from Base64.

The retrieved byte counts matched GitHub's recursive tree metadata.

This confirms that supporting files and nested directory structures can be discovered and retrieved.

### S00-02-06 — Branch and subdirectory access

**Result: PASS**

A non-default branch was selected and tested:

`andibrae/create-top-level-namespace`

- Non-default branch contents retrieved successfully.
- Seven root entries returned.

The nested directory:

`skills/algorithmic-art/templates`

was also retrieved successfully.

Two files were returned:

- generator_template.js
- viewer.html

This confirms that retrieval can target a specified branch and nested directory.

### S00-02-07 — Invalid-input handling

**Result: PASS**

Four invalid-input scenarios were tested.

| Scenario | Expected response | Actual response | Result |
|---|---|---|---|
| Non-existent repository | HTTP 404 | HTTP 404 | PASS |
| Non-existent branch | HTTP 404 | HTTP 404 | PASS |
| Non-existent file | HTTP 404 | HTTP 404 | PASS |
| Malformed URL | Rejected | Rejected | PASS |

The malformed URL was rejected before a valid HTTP response was received.

Implementation should distinguish malformed URLs, missing repositories, missing branches, missing paths, and network/API failures.

A 404 should not always be interpreted as proof that a repository does not exist, because GitHub can also return 404 for inaccessible resources.

### S00-02-08 — API rate limits and repository-size constraints

**Result: PASS**

The unauthenticated GitHub API rate-limit endpoint returned:

| Measurement | Observed value |
|---|---:|
| Hourly limit | 60 |
| Requests used | 27 |
| Requests remaining | 33 |
| Reset | 2 December 2026, 14:15:21 UTC |

Repository and recursive tree measurements:

| Measurement | anthropics/skills | agentskills/agentskills |
|---|---:|---:|
| Repository size | 5,726 KB | 765 KB |
| Approximate size in MB | 5.59 | 0.75 |
| Tree entries | 560 | 201 |
| Tree truncated | False | False |
| Tree response bytes | 143,869 | 49,932 |

Both recursive tree responses were complete according to GitHub's `truncated` field.

**Documented constraints to accommodate:**

- Unauthenticated REST API: generally 60 requests per hour.
- Authenticated REST API: generally 5,000 requests per hour.
- Recursive Git Trees API: maximum 100,000 entries and 7 MB response.
- Contents API directory listing: maximum 1,000 files per directory.
- Contents API files up to 1 MB: standard endpoint support.
- Files between 1 MB and 100 MB: require appropriate raw or object media types.
- Files above 100 MB: unsupported by the Contents API.

These are platform constraints for implementation planning. The experiment did not attempt to exhaust rate limits or reach maximum file and repository sizes.

---

## 4. Consolidated acceptance results

| Task ID | Acceptance area | Status |
|---|---|---|
| S00-02-01 | Repository metadata retrieval | PASS |
| S00-02-02 | Default branch verification | PASS |
| S00-02-03 | Recursive tree discovery | PASS |
| S00-02-04 | SKILL.md retrieval | PASS |
| S00-02-05 | Supporting-file retrieval | PASS |
| S00-02-06 | Branch and subdirectory access | PASS |
| S00-02-07 | Invalid-input handling | PASS |
| S00-02-08 | Rate limits and size constraints | PASS |

**Overall: 8/8 tasks passed.**

## 5. Technical findings and architecture implications

The experiment confirms that SkillPort can use GitHub's public REST API as its repository retrieval mechanism.

The implementation should:

1. Accept and validate public GitHub repository URLs.
2. Resolve the repository owner and name.
3. Retrieve repository metadata and identify the default branch.
4. Allow the user to select a branch.
5. Retrieve the selected branch's recursive Git tree.
6. Identify Skill directories containing `SKILL.md`.
7. Retrieve `SKILL.md` and all relevant supporting files.
8. Preserve the original relative directory structure.
9. Handle API errors, missing files, pagination, rate limits and large files.
10. Verify downloaded content against Git tree metadata where practical.
11. Cache appropriate repository information to reduce API calls.
12. Treat retrieved repository content as untrusted.

Repository scripts must not be executed during discovery, inspection or packaging. Static inspection is required.

## 6. Limitations and outstanding verification

The following were not proven by this experiment:

- Retrieval of private repositories.
- Maximum repository size.
- Maximum supported file size through every GitHub API endpoint.
- Behaviour at the 100,000-entry or 7 MB recursive-tree boundaries.
- Rate-limit exhaustion and recovery.
- Exhaustive branch pagination for repositories with more than one page of branches.
- Actual ZIP packaging and downloadable archive integrity.

These should be addressed in their relevant subsequent work packages rather than assumed to have passed.

## 7. WP02 exit decision

**Decision: ACCEPTED — WP02 COMPLETE**

All eight planned GitHub access experiments passed using actual PowerShell execution against public GitHub repositories.

The evidence supports proceeding to the next Sprint 00 work package, subject to the limitations and outstanding tests recorded above.

**Evidence source:** Direct PowerShell output from the Sprint 00 GitHub access experiments, 2 December 2026.