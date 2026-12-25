# How to Do the Four Promotion Gates

> Details for mode 3, step 3 of `se-epiphany`. SKILL.md defines the gates; this file covers **how to do them**.

**Gate 2 is the core of the whole setup, and the gate skipped most often.**

Method: leave one out. Remove only that line, keep the rest of the configuration **identical**, and replay the known failure, not a nicely constructed new task. The test is "**does the known failure come back?**". This is much cheaper than measuring a general effect size, and it is exactly the failure evidence `ABLATION.md` asks for.

⚠ **Do not compare bundles** (with rules, without rules, full setup). Changing many variables at once and then writing the result in one rule's evidence column is false attribution.

⚠ **"No difference detected" does not mean "no effect".** It says only that nothing was detected with these tasks, this model version and this sample size. To claim equivalence you must first define an acceptable difference.

The result of gate 3 goes into `generalizes_to` in the frontmatter. For example, the lesson "reading and writing UTF-8 source with PowerShell destroys files" belongs to the class **"encoding round trips in the toolchain"**, not to PowerShell. The class is what becomes a rule.

For gate 4, take the first form of check that works: a hook (if the condition can be written in shell), then a test, then a checklist in a skill. **If none of the three is possible, it is not specific enough to be always-on.**
