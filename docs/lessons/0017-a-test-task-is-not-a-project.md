---
id: L0017
date: 2026-11-30
outcome: useful
tags: [external material, provenance, evidence grades]
anchors:
  - .claude/rules/evidence-grades.md
  - skills/extended/se-agent-eval/SKILL.md
supersedes:
source: user-stated
hits: 0
generalizes_to: Any material written for the user that others will read (slides, a resume, a README, interview notes), because every line must be traced to the user's own repo or records, not inferred from tests in the conversation, old notes or someone else's summary
validated:
---

# A test task is not a project: trace every line written for the user to a source

## When this applies

You prepare interview slides for the user. The conversation has just used a mock interview question (Q&A over a company knowledge base) to test one of their tools, and an old preparation document lists several projects and numbers.

## Lesson

The slides presented that **test question** as the user's main project, and copied two projects and their numbers from the preparation document. No such projects existed in the local repos [confirmed: no matching directory in the user's local repo folder]. In the user's words, translated: "do not make things up".

The mistake was treating two different things as the same kind of evidence:

- **Something that happened in the conversation** (testing a tool with a question) proves only that the tool ran on that question, not that the user built such a project.
- **A document compiled by someone else, or by a past self,** is second-hand. It counts only after checking the first-hand source (a repo's README, a results file, code).

The corrected method: give every line a source (a repo path or results file), remove lines without a first-hand source and ask the user, and always label test results as tests.

## Invalid when

The user explicitly provided the source (pasted the repo, the result or the original text), or the material is a draft only for the user, who will check it. Then not every line has to be traced.
