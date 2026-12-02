# WP03 — Repository Inspection Experiment

## S00-03-01: Repository Directory Enumeration

**Status:** PASS

### Objective
Verify that SkillPort can enumerate directories recursively across public GitHub repositories using the GitHub REST API.

### Repositories tested

| Repository | Default branch | Tree entries | Directories | Truncated |
|---|---|---:|---:|---|
| anthropics/skills | main | 560 | 97 | False |
| agentskills/agentskills | main | 201 | 59 | False |

### Execution results

- Both repositories returned successfully.
- Default branches were identified.
- Recursive Git Trees API requests completed.
- 156 directories were discovered across both repositories.
- Neither response reported tree truncation.

### Observations

1. The Anthropic repository contains Skill directories and nested supporting-resource directories.
2. Supporting directories include scripts, references, examples, templates and assets.
3. The Agent Skills specification repository contains documentation, implementation source code, tests and other resources.
4. A repository directory cannot be classified as an installable Skill based on its name alone.
5. Skill identification must consider the presence and validity of `SKILL.md`.

### Architectural implications

- Use recursive repository-tree retrieval for discovery.
- Preserve relative directory paths.
- Distinguish Skill directories from nested resource directories.
- Do not assume every repository containing a directory called `skills` contains installable Skills.
- Inspect `SKILL.md` before classifying a directory as a candidate Skill.
- Check the Git Trees API truncation flag before treating an inventory as complete.

### Acceptance criteria

- [x] Both repositories inspected successfully.
- [x] Directory paths retrieved.
- [x] Directory counts recorded.
- [x] Neither tree response truncated.
- [x] Results reviewed.

**Final result: PASS**

### Evidence limitation

This task verifies directory enumeration only. It does not yet establish whether individual directories contain valid Agent Skills. That is addressed in subsequent WP03 tasks.

### S00-03-02 — Recursively Identify SKILL.md Files and Skill Directories

**Status:** PASS

**Objective:** Verify whether SkillPort can recursively locate files named `SKILL.md` across public GitHub repositories and identify their corresponding parent directories.

**Test repositories:**
- `anthropics/skills`
- `agentskills/agentskills`

**Branch tested:** `main`

**Method:**
1. Retrieved repository metadata to identify the default branch.
2. Retrieved the branch commit and associated Git tree SHA.
3. Requested the recursive Git tree using the Git Trees API.
4. Searched all tree entries for files with the exact basename `SKILL.md`.
5. Recorded each matching file's repository path, parent directory and file size.
6. Checked the recursive tree's `truncated` property.

**Results:**

**Repository 1: `anthropics/skills`**

- Recursive tree retrieval: Successful
- Total tree entries: 560
- Directories: 97
- Files: 463
- `SKILL.md` files discovered: 20
- Tree truncated: False

| # | Discovered `SKILL.md` path | Size (bytes) |
|---:|---|---:|
| 1 | `skills/academy-guide/SKILL.md` | 7,755 |
| 2 | `skills/algorithmic-art/SKILL.md` | 19,769 |
| 3 | `skills/brand-guidelines/SKILL.md` | 2,235 |
| 4 | `skills/canvas-design/SKILL.md` | 11,939 |
| 5 | `skills/claude-api/SKILL.md` | 112,918 |
| 6 | `skills/discernment-nudge/SKILL.md` | 10,592 |
| 7 | `skills/doc-coauthoring/SKILL.md` | 15,815 |
| 8 | `skills/docx/SKILL.md` | 7,488 |
| 9 | `skills/frontend-design/SKILL.md` | 9,390 |
| 10 | `skills/internal-comms/SKILL.md` | 1,511 |
| 11 | `skills/mcp-builder/SKILL.md` | 11,129 |
| 12 | `skills/pdf/SKILL.md` | 8,058 |
| 13 | `skills/pptx/SKILL.md` | 28,365 |
| 14 | `skills/skill-creator/SKILL.md` | 33,168 |
| 15 | `skills/slack-gif-creator/SKILL.md` | 7,841 |
| 16 | `skills/theme-factory/SKILL.md` | 3,124 |
| 17 | `skills/web-artifacts-builder/SKILL.md` | 3,087 |
| 18 | `skills/webapp-testing/SKILL.md` | 3,913 |
| 19 | `skills/xlsx/SKILL.md` | 9,770 |
| 20 | `template/SKILL.md` | 140 |

**Repository 2: `agentskills/agentskills`**

- Recursive tree retrieval: Successful
- Total tree entries: 201
- Directories: 59
- Files: 142
- `SKILL.md` files discovered: 0
- Tree truncated: False

This repository contains Agent Skills specifications and documentation rather than Skill directories containing `SKILL.md` files.

**Consolidated results:**

| Measurement | Result |
|---|---:|
| Repositories tested | 2 |
| Recursive tree retrievals successful | 2 |
| Total candidate `SKILL.md` files found | 20 |
| Candidates under `skills/` | 19 |
| Candidates under `template/` | 1 |
| Candidates in `agentskills/agentskills` | 0 |
| Truncated trees | 0 |

**Acceptance results:**
- Recursive Git tree retrieval succeeded for both repositories.
- Exact `SKILL.md` filenames were identified.
- All 20 matching files were located and their parent directories identified.
- Nested Skill directories were successfully discovered.
- Both recursive trees reported `truncated: False`.
- A repository containing no `SKILL.md` files was correctly recognised as having zero candidates.

**Issues and observations:**
- A file named `SKILL.md` is a discovery candidate, not automatic proof of a valid Skill.
- Nineteen candidates were located under `skills/`, while one was located under `template/`.
- The discovery implementation must not assume that all Skills are stored in a directory named `skills/`.
- Root-level `SKILL.md` handling requires separate consideration because parent-directory extraction must account for files without a nested directory path.
- The zero-result repository demonstrates that SkillPort must handle repositories containing specifications, documentation and other resources without falsely identifying them as Skills.

**Architectural decision:**

SkillPort must:
1. Search recursively for files whose basename is exactly `SKILL.md`.
2. Identify the parent directory of each match as a candidate Skill root.
3. Support candidate Skills located at different repository depths.
4. Handle root-level `SKILL.md` as a special case.
5. Treat discovery and validation as separate stages.
6. Report zero candidates without treating the repository retrieval as a failure.
7. Check the Git tree's `truncated` property before treating discovery results as complete.

**Evidence outcome:** PASS — 20 candidate Skill instruction files discovered across two public GitHub repositories, with both recursive trees complete according to the API's truncation indicator.

## S00-03-03: Distinguish Skills from Supporting Repository Content

**Status:** PASS

### Objective

Test whether SkillPort can distinguish potential Agent Skill directories from examples, tests, documentation, scripts, templates and reference implementations.

### Repositories tested

- `anthropics/skills`
- `agentskills/agentskills`

### Initial classification issue

The initial classification experiment incorrectly classified:

`skills/docx/scripts/templates`

as Scripts / Supporting Material because the classifier prioritised the parent path containing `scripts` over the final directory name.

### Refinement

The classification logic was revised to prioritise specific directory names, including:

- examples
- tests
- templates
- references

Repository-level categories such as documentation and reference implementation were then applied before general scripts classification.

### Final classification results

| Classification | Directory count |
|---|---:|
| Potential Skill Directory | 19 |
| Documentation | 53 |
| Scripts / Supporting Material | 35 |
| Templates / Supporting Material | 2 |
| Examples / Supporting Material | 2 |
| References / Supporting Material | 1 |
| Skill Template | 1 |
| Tests | 1 |
| Other / Unclassified | 39 |
| **Total** | **156** |

### Verified observations

1. All 156 directories were classified.
2. All 19 potential Skill directories remained correctly identified.
3. The specification repository was distinguished from the actual Skill repository.
4. Both template directories were correctly classified.
5. The refined classification no longer misclassifies `skills/docx/scripts/templates` as a scripts directory.

### Architectural implications

- Directory classification must consider both path structure and directory role.
- Specific resource directory names should take priority over broad parent-path matches.
- Repository classification and Skill classification must be separate.
- A directory containing `SKILL.md` is a candidate, not automatically a valid installable Skill.
- Final eligibility must be established by inspecting the Skill's metadata and contents.

### Acceptance criteria

- [x] Repository directories classified.
- [x] Potential Skill directories identified.
- [x] Documentation and implementation directories distinguished.
- [x] Examples, tests, scripts and templates classified.
- [x] Classification-order issue corrected.
- [x] All 156 directories accounted for.

**Final result: PASS**

### Evidence limitation

This experiment uses directory names and repository paths for preliminary classification. It does not establish whether any Skill is valid, safe or compatible with Claude. Those require separate validation and inspection procedures.

### S00-03-04 — Associate Supporting Files with Parent Skills

**Status:** PASS

**Objective:** Determine whether SkillPort can associate supporting resources with their parent Skill directories, classify resource types and preserve relative file paths.

**Test repository:** `anthropics/skills`

**Branch:** `main`

**Method:**
- Retrieved the repository's recursive Git tree through the GitHub REST API.
- Selected three candidate Skill directories: `skills/algorithmic-art`, `skills/mcp-builder` and `skills/webapp-testing`.
- Filtered blob entries using each Skill directory's path prefix.
- Recorded file paths, relative paths, sizes and Git blob SHAs.
- Applied refined path and extension-based classification rules.
- Verified that the refined inventory retained all discovered files.

**Results:**

| Skill | Total files | Supporting files |
|---|---:|---:|
| algorithmic-art | 4 | 3 |
| mcp-builder | 11 | 10 |
| webapp-testing | 6 | 5 |
| **Total** | **21** | **18** |

**Refined resource classification:**

| Category | Count |
|---|---:|
| Main Skill instructions | 3 |
| References | 5 |
| Templates | 2 |
| Scripts | 3 |
| Examples | 3 |
| Example / Data | 1 |
| Licences | 3 |
| Dependency manifests | 1 |
| **Total** | **21** |

**Acceptance results:**
- Three Skill directories inspected successfully.
- All 21 files associated with their correct parent Skill.
- Main `SKILL.md` files identified separately.
- Nested relative paths preserved.
- Reference directories recognised in both singular and plural forms.
- Scripts distinguished from supporting data and dependency manifests.
- No unrelated sibling Skill files included.
- Recursive Git tree reported `truncated: False`.
- Refined classification retained all 21 original inventory entries.

**Issues and observations:**
- The initial classifier did not recognise singular `reference/` directories. The refined classifier supports both `reference/` and `references/`.
- Files located in `scripts/` are not necessarily executable scripts. Extension and resource purpose should inform classification.
- Directory and extension heuristics are preliminary classifications, not proof of file safety or execution requirements.
- Packaging must preserve all relevant files and their relative hierarchy regardless of classification.
- This test verified Git tree inventory and metadata, not actual content retrieval or ZIP packaging.

**Architectural decision:**

SkillPort must:
1. Identify the parent Skill directory using the location of `SKILL.md`.
2. Associate all descendant files with that Skill using a directory-prefix boundary.
3. Preserve each file's relative path.
4. Maintain a complete resource inventory, including unfamiliar file types.
5. Classify resources for inspection and reporting without using classification to exclude files automatically.
6. Keep static inspection separate from code execution.

**Evidence outcome:** PASS — 21 files successfully inventoried across three Skill directories.
### S00-03-05 — Produce and Verify a Structured Skill Inventory

**Status:** PASS

**Objective:** Verify whether SkillPort can combine recursive Skill discovery, parent-directory identification and supporting-file association into a structured inventory.

**Test repository:** `anthropics/skills`

**Branch:** `main`

**Method:**
1. Reused the recursive Git tree retrieved during S00-03-02.
2. Identified all blob entries with the exact filename `SKILL.md`.
3. Extracted each candidate's parent directory and Skill name.
4. Associated all descendant files with the corresponding candidate Skill directory.
5. Retrieved the main instruction file's size and Git blob SHA.
6. Reused refined resource classifications where available.
7. Constructed structured PowerShell objects containing repository, branch, Skill name, Skill path, main file metadata, supporting-file count, supporting-file paths, resource categories and inventory status.
8. Performed validation checks for missing metadata, duplicate paths and missing supporting-file arrays.

**Results:**

- Repository: `anthropics/skills`
- Branch: `main`
- Candidate Skills inventoried: 20
- Supporting files inventoried: 389
- Total files represented, including main instruction files: 409
- Missing SKILL.md metadata: 0
- Duplicate Skill paths: 0
- Missing supporting-file arrays: 0
- Recursive tree truncated: False

**Candidate inventory:**

| Skill | Supporting files |
|---|---:|
| academy-guide | 1 |
| algorithmic-art | 3 |
| brand-guidelines | 1 |
| canvas-design | 82 |
| claude-api | 110 |
| discernment-nudge | 1 |
| doc-coauthoring | 0 |
| docx | 60 |
| frontend-design | 1 |
| internal-comms | 5 |
| mcp-builder | 10 |
| pdf | 11 |
| pptx | 57 |
| skill-creator | 17 |
| slack-gif-creator | 6 |
| theme-factory | 12 |
| web-artifacts-builder | 4 |
| webapp-testing | 5 |
| xlsx | 52 |
| template | 0 |
| **Total** | **389** |

**Inventory fields produced:**
- Repository
- Branch
- SkillName
- SkillPath
- SkillFile
- SkillFileSize
- SkillFileSHA
- SupportingFileCount
- SupportingFiles
- ResourceCategories
- InventoryStatus

**Acceptance results:**
- All 20 discovered candidates appeared in the structured inventory.
- Every candidate had a corresponding SKILL.md path, file size and Git blob SHA.
- Supporting files were associated with their respective Skill directories.
- Nested relative paths were preserved.
- No duplicate Skill paths were identified.
- Candidates with zero supporting files were represented successfully.
- All candidates had supporting-file arrays.
- The recursive tree reported `truncated: False`.

**Issues and observations:**
- Supporting-file counts vary significantly. Some Skills contain extensive resources, language-specific documentation, fonts, schemas and nested scripts.
- Resource categories were populated only for the three representative Skills previously inspected. Other candidates retain their supporting-file paths but have no refined category list yet.
- The `template` directory is a discovery candidate and has not been confirmed as a valid installable Skill.
- The inventory was constructed in memory as PowerShell objects. Persistent JSON export was not tested.
- The experiment used Git tree metadata; it did not download every file's content or verify ZIP packaging.

**Architectural decisions:**

SkillPort must:
1. Maintain a structured inventory for every discovered candidate Skill.
2. Record repository, branch, Skill path and main instruction file metadata.
3. Associate supporting files using directory-boundary-aware path matching.
4. Preserve complete relative paths and nested hierarchy.
5. Support Skills with zero, few or many supporting files.
6. Keep candidate discovery separate from Skill validation and installation eligibility.
7. Allow resource classifications to be expanded without excluding files.
8. Support serialization of the inventory for subsequent inspection and packaging workflows.

**Evidence outcome:** PASS — 20 candidate Skills and 389 supporting files successfully represented in a structured inventory.