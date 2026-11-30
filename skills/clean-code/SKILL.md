---
name: clean-code
description: Working checks for names, functions, layout, errors, boundaries, modules, tests, concurrency, refactoring, and design smells, with on-demand references for each. Use when writing, changing, reviewing, or refactoring code, or when the user mentions clean code, craftsmanship, naming, function size, duplication, code smells, or estimates and pushback on a coding task.
---

# Clean Code

Use this when writing, changing, or reviewing code. Match the file you are editing. Project conventions and [references/domain-language.md](references/domain-language.md) win on conflict; name the conflict when it changes the result. This is an original working guide adapted from Robert C. Martin's *Clean Code* and *The Clean Coder*, not a copy of either book.

## How to apply

1. Read the surrounding code and name the local pattern you will follow.
2. Use only the sections below that match the change. A bugfix in an existing function uses Functions, Errors, and Tests. A new type also uses Modules and Names.
3. Load a reference file only when the change needs more than the bullets here. Pick from the table; one or two files is normal. Never load the whole folder.
4. Skip references for a typo, a one-line fix whose structure is already clear, or a change that only extends an existing local pattern.
5. Stop when the change is clear. Fix a local clarity problem in code you are already changing. Leave unrelated violations unless the user asked for a cleanup.

## References

| Load | When |
| --- | --- |
| [names.md](references/names.md) | Naming or renaming anything, a name that needs a comment, a rename that may touch a public contract |
| [functions.md](references/functions.md) | Writing or splitting a function, argument lists, flag arguments, side effects, command and query, early returns |
| [comments-and-formatting.md](references/comments-and-formatting.md) | Adding, keeping, or deleting comments; ordering and spacing a file |
| [objects-and-boundaries.md](references/objects-and-boundaries.md) | Data carrier or behavior type, call chains through several objects, wrapping a third-party API, learning tests |
| [errors.md](references/errors.md) | Failure paths, exceptions or result types, null and absence, wrapping external errors |
| [tests.md](references/tests.md) | Writing or fixing tests, test-first, pinning a bug, turning a vague requirement into acceptance examples, picking a test layer |
| [classes-and-systems.md](references/classes-and-systems.md) | Adding or splitting a class or module, wiring dependencies, cross-cutting concerns, judging whether a design is simple enough |
| [concurrency.md](references/concurrency.md) | Threads, async/await, shared mutable state, locks, queues, shutdown, flaky tests that pass on rerun |
| [refactoring.md](references/refactoring.md) | Restructuring code, a design that stopped absorbing new cases, legacy or untested code, how much cleanup a feature change gets |
| [heuristics.md](references/heuristics.md) | Reviewing a diff, naming a finding, the smell catalog with shared codes (C, E, F, G, N, T) |
| [professional-practice.md](references/professional-practice.md) | Estimating, pushing back on a risky request, reporting done or blocked, debugging discipline, working under pressure |
| [domain-language.md](references/domain-language.md) | A term in the request or code that may not match the project's vocabulary |

## Simple design

In order: the change works and the relevant checks pass; duplicated knowledge of one concept is collapsed; names and structure say what the reader needs; an extra type or function exists only because it removes a real confusion, duplication, or reason to change.

## Names

- Types and variables are nouns. Functions are verbs. Predicates read as questions (`isOpen`, `hasAccess`).
- One word per concept in the module. A second word is a second concept; challenge it as domain-language says.
- Let scope carry context. `User.email` stays `email`. Short names fit tiny scopes; a wide or public name carries the context callers lack.
- Put side effects in the name, or split them. `createOrder` that also charges is two functions, or `createOrderAndCharge`.
- Replace a bare literal whose meaning is not obvious with a named constant. Drop type prefixes unless the project requires them.

## Functions

- A function does one thing, and its name is that thing. If you can extract a function whose name is not a restatement of the parent, the parent still does more than one thing.
- Statements sit at one level of abstraction. Indexes, parsing, and bit work live in a named helper.
- Prefer zero to two arguments. Three needs a one-sentence reason. Four or more become a parameter object or a split. A boolean or mode argument is two functions.
- Return the result instead of writing to an argument. A function either answers a question or changes state.
- Put a non-trivial failure path in its own function. Keep a boundary condition (`index == last`) in one named place.
- Order the file downward: caller above callee, public entry above details.

## Comments and layout

- Comment only what code cannot carry: why a non-obvious decision was made, a consequence the caller will miss, a hazard, a public API contract, a required legal header. Delete comments that restate code, narrate history, mark braces, or hold dead code. Update a comment you touch.
- Follow the formatter. Separate concepts with a blank line. Declare a name near its first use. A difference between two similar blocks must be one you can name.

## Data, objects, and boundaries

- A behavior type hides data and exposes operations. A data carrier exposes fields and has no behavior. Pick one per type.
- A chain such as `order.customer.address.city` means the caller knows a structure it does not own. Ask the owner for the answer.
- Translate third-party types, raw payloads, and external errors at the edge. Pin subtle third-party behavior with a small boundary test.

## Errors

- Use the project's failure style (exceptions, result types, or error codes) and stick to it in one function. Add the operation, the identity, and what the caller should understand.
- Return an empty collection for "no items". Use the project's absence type for a missing value. A null that secretly means "use the default" is a second function.

## Modules and classes

- One reason to change. When methods cluster around different fields or callers, split along that cluster.
- The public surface is what callers need. A method that ignores its instance's data moves to the type whose data it uses.
- A switch that grows with each new variant belongs where objects are created, or becomes separate types. A one-time mapping of an external code at a boundary can stay.
- A parent type does not mention its children. Operator-facing configuration lives in one high-level place. A required call order is structural, not remembered.

## Tests

Treat tests as production code. Fast, independent, repeatable, self-validating, written with the change. One concept per test, shaped as situation, action, expected result. Cover the boundaries you touched; a bug fix adds the case that failed. Never weaken, skip, or delete a test to get green; a skipped test names its open question.

## Concurrency

Leave the threading and async model alone unless the task is about concurrency or touches shared mutable state. When it does, load [concurrency.md](references/concurrency.md).

## Finish

For the code you changed: names match domain language and real side effects; each new function has one job and one level of abstraction; error and test style match the file; you added no public method, flag, or abstraction for later; a relevant check covers the behavior and the boundary you touched; your report says plainly what is done, what is not, and what was not verified. If a check conflicts with a smaller, clearer local pattern, follow the local pattern.
