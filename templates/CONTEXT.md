# <Project name> Shared Language

> This file is the project's **shared memory segment**. People and agents read the same definitions.
> For how to maintain it, see `.claude/skills/se-context-language`.
> **Do not write it all at once.** Terms are added when names collide, when an explanation takes more than two sentences, or when an ambiguity is exposed.

## Language

**<Term>**:
<A one-sentence definition, in the language of the domain and without implementation details.>
_Avoid_: <the older name this term replaces>

**<Term>**:
<Definition>
_Avoid_: <older name>

## Relationships

- One **<A>** holds many **<B>**
- One **<B>** carries only one **<C>** at a time
- **<D>** is a kind of **<B>** (with the extra condition <condition>)

## Flagged ambiguities

- "<term>" used to mean both <meaning one> and <meaning two>. Resolved: <the ruling>

## Out of scope

- <A term deliberately left undefined, and why>
