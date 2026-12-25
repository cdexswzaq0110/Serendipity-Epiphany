# Core Rules

Only rules that every task must follow and that hold across technology stacks. Methods, formats, checklists and domain knowledge belong in skills and are not repeated here.

**Other files cite this one as "core rule N", so the numbering must stay stable.**

## 1. Sources first, assumptions in the open

- Read the sources the user named, existing code, tests and project documents before proposing or changing anything.
- Do not let AI inference override an approved requirement or decision. When sources conflict, point it out and confirm which one is authoritative.
- Mark anything the evidence cannot confirm with a grade from [`evidence-grades.md`](evidence-grades.md). Never write it as established fact.

## 2. Keep things traceable

- Link requirements, acceptance, design, implementation, tests and evidence with stable IDs. Do not guess from titles or display groups.
- When importing from outside, keep the source file, location and original ID. Derived documents may not erase their source.
- Distinguish the status of a requirement or document, the state of the code, and the verification evidence. A plan is not completion.

## 3. Protect the user's work and sensitive information

- Keep existing changes. Do not overwrite, delete or revert work that is not part of the current task.
- An action that is destructive, irreversible or affects external systems is a **critical section**: confirm the exact scope and permission first, create a backup tag first, and allow only one holder at a time.
- Do not commit secrets, credentials, personal data or sensitive operational data. If you find a possible exposure, stop it spreading and report it clearly.
- **A partial result never overwrites a complete one.** If a run is incomplete because it was interrupted or failed, do not use it to replace existing complete output. Explain the failure, fix it and run again.

## 4. Claim completion with evidence

- Run the verification closest to real behaviour, in proportion to the risk of the change. **Never describe a check that was not run as passed.**
- Report the commands actually run, their results, what is unverified and the remaining risk.
- If acceptance criteria, tests and evidence do not line up, the status stays incomplete or blocked.
- Record dispatches truthfully: the actual agent, model and reasoning effort. If you cannot get a value, write `unknown`. An expected value is not evidence of execution.

## 5. Smallest necessary change

- Before writing code, climb the minimal implementation ladder (`skills/se-minimal-implementation`): not needed > already exists > standard library > platform feature > installed dependency > one line > smallest thing that works.
- Prefer the project's existing architecture, conventions and tools. Avoid refactoring or new dependencies unrelated to the goal.
- Match document depth to risk and delivery stage. Do not invent content to fill a template.
- Dispatch a Thread or Process only when you need isolated permissions, a separate context, parallel exploration or a second opinion (`dispatch.md`).

## 6. Leave a findable lesson each round

At the end of a round, decide whether there is something **the next round will need and that you only learned by running into it**. If so, write it in `docs/lessons/` (`skills/se-epiphany`).

Not writing one should also be a decision, not an oversight. This is the reason this setup exists, not an extra.
