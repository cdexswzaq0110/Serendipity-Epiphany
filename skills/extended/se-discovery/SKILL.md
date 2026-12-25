---
name: se-discovery
description: Handles work too big for one session where even the right questions are unclear. Names the destination, scans broadly, splits the unknowns into decision nodes, resolves one at a time and updates a map until the route is clear, then hands over to design. Produces only decisions, never deliverables. Use when work is too large and vague, when nobody can say what "done" looks like, or when planning keeps going in circles.
metadata:
  tier: extended
---

# Discovery

**This is the heaviest workflow. For a feature you can get your hands around, use `se-design`.**

There is one test: **can you say what it looks like when it is done?** If you can, do not use this.

**It produces decisions, not deliverables.** No code and no specs are written here.

## The map

A Markdown file that lives in the repo (`docs/maps/<topic>.md`), **not in the context**.

```markdown
# Map: <topic>

## Destination
<One sentence: how the world is different once this is done. It may be vague, but it must point in a direction.>

## Known
| Fact | Evidence grade | Source |
|---|---|---|

## Decision nodes

| # | Question | Type | Status | Blocks | Answer |
|---|---|---|---|---|---|
| D1 | | fact / trade-off / feasibility / scope | open / answered / dropped | D3, D4 | |

## Frontier
Nodes that can be resolved now: <list>
```

### Four types of node

| Type | Asks | How to resolve |
|---|---|---|
| **Fact** | How is the world? | Look it up in code, docs or the web, or send a read-only agent |
| **Trade-off** | Which do we choose? | Lay out the options and their costs, and **give it to a person** |
| **Feasibility** | Can it be done? | `se-feasibility`, or a throwaway prototype |
| **Scope** | Is this in or out? | Give it to a person |

## Flow

```
▸ Session 1     Name the destination → scan broadly → create nodes → link dependencies → look up fact nodes in parallel → stop
▸ Session 2..N  One session resolves one node → write the answer → update the map → recalculate the frontier
▸ The frontier is stable and the destination can be stated → hand over to se-design
```

### Session 1: Do not finish everything

Name the destination, scan once, cut the fog into nodes, start the fact lookups that can run in parallel, then **stop**.

Do not start resolving nodes in the same session. The state of that work must live in the map.

### Sessions 2 to N: One at a time

**One session resolves one node.**

Write the answer back into the map, recalculate the frontier and end the session. Start a new one for the next node.

## The two easiest mistakes

### 1. Cutting the fog into task-sized pieces too early

The test is "**can the question be stated precisely now?**", not "can it be answered?".

A question you can state precisely but cannot answer is a good node.
A question you cannot state precisely stays fog however finely you cut it. It needs an upstream node resolved first.

### 2. Resolving several nodes in one session

**State lives in the map, not in the context.** If one session resolves three nodes, the details of the first two contaminate the third, and the next session reading the map cannot see that reasoning.

## Signs you have reached the edge

**The urge to start building means you have reached the edge of the map and should hand over.** It is not permission to speed up.

Other signs:

| Sign | Meaning |
|---|---|
| The frontier has not shrunk for two rounds | The nodes are cut wrongly, or an upstream node has gone unnoticed |
| Resolving a node unlocked nothing | It was never on the critical path. Drop it |
| There are more than 30 nodes | The destination is too big. Split it into two maps |
| You want to write code | Hand over to `se-design` |

## Handover

When the frontier is stable and the destination can be stated in one observable sentence, hand over to `se-design`.

Take with you: that sentence, the **answers** (not the process) of resolved nodes, and any open nodes judged not to block the way.

**Leave the map in the repo.** Do not delete it. It is the evidence for why this work looks the way it does, and source material for `se-epiphany`.

## Done when

- The map exists in `docs/maps/`, and every node has a type, a status and, if answered, an answer.
- Answers to fact nodes carry an evidence grade and source.
- Trade-off and scope nodes were answered by **a person**, not guessed by an AI.
- At handover, "what it looks like when done" can be said in one observable sentence.
