# Verification Surfaces

Phase 4 says "verification must touch the deliverable itself", and Phase 6 says "if there is an interface to operate, actually open it". This page answers **what that looks like for each kind of deliverable**.

## Reference table

| Deliverable | Touching it | Not touching it |
|---|---|---|
| Web interface | Open a browser and walk through the main flow; use Playwright to automate | Reading component source, running render tests |
| Mobile | Really run it in a simulator or on a device; use a UI driver such as Maestro to automate | Running only unit tests, seeing only that the build succeeded |
| HTTP API | Really send a request and read the status code and body | Reading handler source, running only tests that mock the transport |
| CLI | Really run it and read stdout, stderr and the **exit code** | Reading the argparse definition |
| Database change | Really run the migration, then run the rollback | Reading the migration file and saying "looks right" |
| Scheduled or background job | Trigger it once and read the side effects it wrote | Confirming the function is registered |
| Library or pure logic | Run the tests, and confirm **a test goes red for this behaviour** | Tests that still pass with the implementation removed (see "Test That Cannot Fail" in `se-quality-review`) |

**A unit test is evidence, not acceptance.** It proves a piece of logic holds. It does not prove the user gets the result. You need both: acceptance first, then the tests.

## Keeping evidence

The result of acceptance must be **re-checkable by a second person**, so leave something others can understand without rerunning it:

| Deliverable | Keep |
|---|---|
| Something visible | Screenshots, including key states and not only the last happy-path screen |
| A process | A trace or recording, or step-by-step commands and output |
| Commands only | The full command, its output and its exit code |

Write it in the dispatch record or the execution log of PROCESS_SPEC, with a grade from `rules/evidence-grades.md`:

- **Actually run, output pasted here:** `[confirmed]`
- **This interface should work in theory:** `[unverified]`, and it **may not count toward PASS**

## When you cannot

The environment will not start, credentials are missing, there is no device: **say you cannot, and do not claim a pass** (Phase 6 already requires this).

Report what the actual blocker is, the strongest evidence you have now, and that **this Process is `BLOCKED`, not `PASS`**. Trading a weaker check for a green light turns a gate into decoration.
