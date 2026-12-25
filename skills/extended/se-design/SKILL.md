---
name: se-design
description: Goes from a vague requirement to vertical slices ready to assign, without interruption, by exploring the intent, confirming the seams and cutting the slices. Also provides a vocabulary for deep modules (module, interface, depth, seam, adapter, leverage, locality) and rules for choosing seams. Use when a requirement is still vague and needs exploring, when planning how to build a feature, when deciding where the test seams go, or when judging whether an abstraction deserves to exist.
metadata:
  tier: extended
---

# Design: From Exploration to Slices

**Do not interrupt this path.** Explore, set the seams, slice: each step is the premise of the next. If the context is compacted halfway, every later slice rests on summarized reasoning. When you approach about 120k tokens, write the state into a plan file and start a new session.

---

## Phase 1: Explore the intent

The question is not "what feature do they want?" but "**what does it look like when it is done?**".

1. **Read first, ask later.** Existing code, tests, `CONTEXT.md`, related ADRs. Look up any fact you can find yourself.
2. If it cannot be stated clearly, use the decision tree mode of `se-clarify`.
3. If it is unclear whether it is worth doing, use `se-feasibility`.
4. If it is so large that you do not even know what to ask, stop and hand over to `se-discovery`.

**Phase 1 produces one sentence:** what change the user can observe once it is done. If you cannot write that sentence, do not continue.

---

## Phase 2: Set the seams

**This step is skipped most often, and it decides how smoothly everything after it goes.**

### Vocabulary (be precise; a different word brings the ambiguity back)

| Term | Meaning | Avoid |
|---|---|---|
| **Module** | Anything with an interface and an implementation. Deliberately not tied to scale: a function, class, package or cross-layer slice all count | unit, component, service |
| **Interface** | **Everything** a caller must know to use it correctly: type signatures, but also invariants, ordering constraints, error modes, required configuration and performance characteristics | API, signature (too narrow; they reach only the type level) |
| **Depth** | Leverage at the interface: how much behaviour a caller or test can drive per unit of interface learned | |
| **Seam** | A place where behaviour can change without editing that place; **where** a module's interface sits. Where to put it is a separate decision from what goes behind it | boundary (clashes with DDD's bounded context) |
| **Adapter** | A concrete thing that satisfies an interface at a seam. The word describes its **role** (which slot it fills), not its content | |
| **Leverage** | What depth gives callers: more capability per unit of interface learned | |
| **Locality** | What depth gives maintainers: changes, bugs, knowledge and verification gathered in one place | |

**Deep** means a small interface over a large implementation. **Shallow** means the interface is nearly as complex as the implementation. Shallow is what you avoid.

### Three principles

**Depth is a property of the interface, not the implementation.** A deep module may be built from many small replaceable parts. They are just not part of its interface.

**The deletion test.** Imagine deleting this module. If the complexity disappears, it was a pass-through. If the complexity reappears in N callers, it is earning its place.

**One adapter is a fake seam. Two make a real one.** If nothing actually varies across it, do not open one. A seam with a single implementation is speculative generality dressed as architecture.

### Choosing a seam (four rules, in order)

1. **Reuse an existing seam** before opening a new one. A new seam is new interface surface to learn, maintain and keep honest.
2. **Use the highest seam at which the behaviour can be observed.** Testing at the outermost interface where the result is still visible gives each test the most leverage and survives refactoring best.
3. **Fewer is better, and one is ideal.** Every seam is a place to observe and also a place to drift.
4. If you really need a new seam, **put it as high as you can** and say what varies across it.

### Design for testability

- **Accept dependencies; do not create them.** `processOrder(order, gateway)` can be tested. An internal `new StripeGateway()` cannot.
- **Return results instead of causing side effects.** `calculateDiscount(cart): Discount` can be tested. `applyDiscount(cart): void` cannot.
- **Keep the surface small.** Fewer methods mean fewer tests. Fewer parameters mean simpler setup.

### **Confirm the seams with a person before writing the first test**

Testing effort lands on the critical path only when the seams were agreed first. **Unconfirmed seams produce tests nobody wants.**

---

## Phase 3: Slice

**Cut vertically, through every layer.** Do not cut horizontally (all the schema first, then the API), because no horizontal layer can be verified on its own.

Four criteria, shared with `se-scheduling`:

1. **Complete:** a result observable end to end.
2. **Independently verifiable:** it has reproducible acceptance criteria.
3. **Fits in a fresh session:** it can be finished starting from zero context.
4. **Seams settled:** confirmed in Phase 2.

### Changes with a large blast radius

Changing a shared type, public interface or schema? **Do not force it into one slice:**

```
expand (old and new coexist; add, do not remove) → migrate (move callers in batches) → contract (remove the old)
```

Each stage is a slice that can be verified and rolled back alone.

### Prefactoring goes first

If something must be tidied before the change is easy, make it a separate first slice. **Do not mix it into a feature slice,** or reviewers cannot tell which changes are the feature and which are tidying.

---

## Handover

After Phase 3, hand over to `se-scheduling` to build the ready queue and write locks, then start a new session for each slice.

**The planning session does not implement.** This is a context boundary, not a ritual.

## Done when

- "What it looks like when done" has one observable description.
- The seams are chosen and **confirmed by a person**, and the reasons trace back to the four rules.
- Every slice passes the four criteria, and `Depends on` contains only real dependencies.
- Changes with a large blast radius are split into expand, migrate and contract.
- This session did not start implementing.
