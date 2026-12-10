# EC602 Final Project Report

**Thread-to-Skill: Skill Sharing and Workspace Analytics**  
EC602 Design by Software, Fall 2026, Track 1  
**Yiyang Hong and Zhenyu Shi**

**Repository:** [levitatting/EC602, ec602-final-23-33](https://github.com/levitatting/EC602/tree/ec602-final-23-33)  
**Implementation reviewed:** [8f15f9b](https://github.com/levitatting/EC602/commit/8f15f9b7ccc7c9fb32e9e6f255d344f26628bfcc)  
**Demonstration:** [Recorded Project Demonstration (Google Drive)](https://drive.google.com/file/d/1pTd_OEcG0lqNBTT4nOgEkCsX-JT2J2Cx/view?usp=sharing)

**Presentation:** [Final Project Slides (Google Drive)](https://docs.google.com/presentation/d/1RjRpfeK5qeeMoDe84XHdfrHTFLHqh0qP/edit?usp=sharing&ouid=113619147820945523891&rtpof=true&sd=true)

## 1. Project scope

We extended Thread-to-Skill, a Python CLI that converts conversation threads into reusable agent skills. Our combined implementation addresses [Issue #23](https://github.com/fuleinist/thread-to-skill/issues/23), publishing and importing skills, and [Issue #33](https://github.com/fuleinist/thread-to-skill/issues/33), workspace statistics. The goal was to make skills easier to share and make their origins and processing activity visible. Both contributions run through one CLI and use the existing storage and validation components.

## 2. Completed work

### Issue #23: Publishing and importing

The `t2s publish` command prepares `SKILL.md`, `metadata.json`, and `README.md`. GitHub publication defaults to private; public publication and inclusion of source references require explicit options. ClawHub publication requires public visibility. Bundle checks detect some sensitive content, and `--dry-run` previews the target, visibility, and files without remote execution.

The `t2s import` command retrieves a compatible bundle, validates required files and metadata, sanitizes metadata, saves the skill, and registers it in SQLite. Duplicate slugs are rejected. Imported skills count toward the workspace skill total, but have no indexed local source threads for attribution and create no ingestion or distillation events.

### Issue #33: Workspace statistics

The `t2s stats` command supports `--by-source`, `--by-channel`, and `--timeline` in text and JSON. Channels are identified by `(source, channel)`, keeping Slack `general` separate from Discord `general`; JSON represents channel rows with explicit identity fields. Each skill is credited once per distinct referenced group, so grouped skill counts need not sum to the workspace total.

The timeline covers the current and previous eleven local ISO weeks, including zero-activity weeks. Successful re-ingestions and new or merged skill saves count as separate events. Current thread and skill totals still describe unique stored objects. The implementation also preserves the original base JSON fields and provides guidance for empty workspaces.

## 3. Design decisions

### Decision 1: Prepare a publication plan before remote execution

Combining bundle construction and upload would make preparation and remote side effects harder to inspect independently. We use `prepare_publish` to build a local plan and invoke external tools only when `dry_run` is false. Private GitHub defaults and explicit public/reference options support review before sharing. This makes preparation testable without credentials. [Publishing implementation](https://github.com/levitatting/EC602/blob/8f15f9b7ccc7c9fb32e9e6f255d344f26628bfcc/src/thread_to_skill/cli.py)

### Decision 2: Count operations using events

We could have grouped threads by their existing latest-ingestion timestamp, but re-ingestion overwrites that timestamp and removes earlier activity from the timeline. We chose an event record for each successful thread ingestion. The thread index update and event insertion share one SQLite transaction, so these two database writes succeed or fail together. Existing distillation events count successful new skill and merge saves. This preserves repeated activity without duplicating current objects. It adds event records and cannot recover legacy ingestion history that was never recorded. [Thread and event transaction](https://github.com/levitatting/EC602/blob/8f15f9b7ccc7c9fb32e9e6f255d344f26628bfcc/src/thread_to_skill/store.py)

## 4. Verification and reproducibility

The combined suite passed **90 tests**: 38 original tests, 34 publishing/importing tests, and 18 statistics tests. The documented local verification used arm64 macOS and CPython 3.14.10. Tests cover bundle and import validation, visibility, duplicates, source/channel attribution, repeated operations, partial failures, SQLite rollback, and ISO-week boundaries. The automated suite mocks external platform commands. [Verification record](FINALIZATION_REPORT.md)

**Live GitHub verification.** A separate run used `t2s publish` to upload a synthetic skill bundle to a new private GitHub repository and `t2s import` to download it into a fresh workspace. The bundle contained `SKILL.md`, `metadata.json`, and `README.md`. A `cmp` check confirmed that the imported `SKILL.md` matched a separate download from the GitHub API byte for byte. `t2s validate` checked one skill and reported zero errors. [Live test commands](README.md#optional-live-github-upload-and-download)

Separate presentation checks run two unchanged feature acceptance tests against original baseline `f016d9d` and the final implementation: both fail on the original and pass on the final. A third test reproduces the timeline bug in intermediate version `3a2f0c4`. These three checks are **additional to the 90 project tests**.

| Scenario | Verified result |
| --- | --- |
| Private preview and local import | Expected bundle and visibility; valid local import; duplicate rejected. GitHub download is simulated. |
| Slack/Discord plus repeat ingestion and merge | 2 current threads, 2 skills, 3 ingestion events, 3 skill saves; both skills validate with zero errors. |
| Same thread ingested in two different weeks | Intermediate counts: 0, 1. Final counts: 1, 1. Both versions retain one current thread. |

From the final branch's repository root:

```bash
uv sync
uv run python -m unittest discover -s tests -v
bash presentation_demo/run_demo.sh check --after "$PWD"
```

## 5. AI assistance and a corrected error

Both members used Codex for project preparation and code development. We checked the proposed behavior against the course proposal, reviewed the changed code, and used targeted tests, the complete suite, and offline examples to validate it. ChatGPT also assisted with project review, demonstration planning, and report preparation.

One early AI-assisted implementation counted each thread using only its latest ingestion timestamp. Comparing it with the proposal exposed the mismatch: repeated successful ingestions were supposed to remain counted. A regression ingested the same thread in two separate weeks; the earlier week incorrectly showed zero. We rejected that counting approach and recorded ingestion events instead. The regression and the then-current 56-test project suite passed after correction; the combined project subsequently passed 90 tests. [AI assistance record](https://github.com/levitatting/EC602/blob/8f15f9b7ccc7c9fb32e9e6f255d344f26628bfcc/AI_LOG.md)

## 6. Member contributions

Both team members contributed equally to the project, with a 50/50 distribution of overall effort. We collaborated on the design, implementation, testing, documentation, and integration of Issues #23 and #33.

**Zhenyu Shi (50%)**: Focused on the publishing and importing CLI, skill bundle handling, privacy safeguards, and associated tests. Also contributed to workspace statistics, project documentation, and the final presentation.

**Yiyang Hong (50%)**: Focused on workspace statistics, event-based timeline counting, empty-workspace handling, and regression tests. Also contributed to final integration, verification, and the code demonstration.

Both members participated in the final project review and recorded demonstration.

## 7. Remaining work

Live skill publishing and downloading through ClawHub remain unverified. Imports require compatible metadata, and sensitive-content checks are not exhaustive.

Imported Markdown is preserved, but the structured procedure data and triggers needed for later merges are not fully retained. A subsequent distillation merge can therefore lose original steps; preserving this information remains unfinished. Earlier ingestion history also cannot be reconstructed from a single surviving timestamp, so the program does not invent legacy events.
