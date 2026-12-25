# Process Handover (IPC Message)

> Processes **do not share memory**. This text is the only legitimate way to pass values, so it must be **serializable and self-contained**. The receiver starts from zero context and must be able to continue by reading only this and the files it points to.
>
> Once it is pasted into the new task, the old Process ends. **Never keep two Processes alive doing the same work.**
>
> This is a **planned** handover: the old Process is still alive and able to write it. After an unexpected interruption (usage limit, disconnect, crash) nobody had time to write it. Use the checkpoint the hook left automatically instead: `se-resume`.

---

```text
Please continue the following work in a new, independent task:

<skill or command to load>

Project root: <actual absolute path>
Branch: <branch>
Current SHA: <sha>

Spec: <actual path>
Processes (in suggested order): <all actual paths>
Shared language: <path to CONTEXT.md, if there is one>

Done:
- <Process number> - <result in one sentence> - <main verification and exit code>

Not done:
- <Process number> - <Depends on, or the reason>

Current working tree:
<actual output of git status --short or git diff --stat>

Write locks held: <write "None" if there are none>

Open findings / blockers:
- <what they are, with evidence grades. Write "None" if there are none>

Stated assumptions:
- <what was assumed this round in order to continue, and what must be redone if it is wrong>

Next step: <the next action, specific enough to carry out directly>

Read the files above and the current working tree first, then continue from the original spec.
Keep existing changes and do not redo finished work.
```

---

## Check before sending

- [ ] Every path is an **actual absolute path**, with no placeholders
- [ ] The SHA was looked up just now, not remembered
- [ ] The next step is specific enough to start without asking
- [ ] Open findings carry evidence grades
- [ ] Every stated assumption is listed (otherwise the next Process will take it as fact)
- [ ] Purely temporary notes went to the OS temp directory and **not into the repo**
