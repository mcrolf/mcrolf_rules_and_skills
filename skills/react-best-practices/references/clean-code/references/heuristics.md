# Clean Code Heuristics

Load when reviewing a diff, naming a finding, or deciding what to clean in code you are changing.

Judge the code you are changing. Fix a smell the change introduces or touches. Leave unrelated debt unless the user asked for a cleanup. Project conventions and the project's domain language win over any item here.

Each item reads "smell: what to do". Codes in parentheses are shared review vocabulary.

## Comments

- **Inappropriate information (C1):** authors, dates, ticket numbers, and change logs belong in version control and the tracker. Delete them. Keep a legal header the repository requires.
- **Obsolete comment (C2):** a comment that no longer matches the code misleads. Update it to match, or delete it.
- **Redundant comment (C3):** a comment that repeats the next line or the signature adds nothing. Delete it. Say only what the code cannot.
- **Poorly written comment (C4):** if the comment stays, make it short, correct, and plain. No rambling, no stating the obvious.
- **Commented-out code (C5):** delete it. History stays in version control.
- **Noise marker:** banner comments and closing-brace comments are clutter. Delete them.
- **Non-local information:** a comment describes the code it sits on. Move system-wide notes to the doc the project already uses.
- **Bad public note:** where the project documents public APIs, the note names the contract, the units, and the failure. Delete one that repeats the signature.

## E: Environment

- **Build takes more than one step (E1):** a fresh checkout builds with one documented command. Do not add a manual multi-step sequence for your change; fold it into the existing command.
- **Tests take more than one step (E2):** the whole suite runs with one command. Use that command, and keep it working when you add a test type or fixture.

## Functions

- **Too many arguments (F1):** zero to two is normal. Three needs a reason. Four or more becomes a parameter object or a split.
- **Output arguments (F2):** readers expect inputs. Return the result, or change the object the method belongs to. Keep an out-parameter only where the language or existing API requires one.
- **Flag arguments (F3):** a boolean says the function does two things. Split into two named functions.
- **Dead function (F4):** delete a function with no callers, after checking reflection, exports, and framework entry points the project uses.
- **Command and query mixed:** split the state change from the answer, or name the function so both effects are obvious and match local style.
- **Large failure block:** move a non-trivial error branch into a function that handles the failure. The caller stays the story of the work.

## General

- **Multiple languages in one file (G1):** keep SQL, HTML, shell, and similar in the project's usual home. Minimize the amount of each foreign language you add inline.
- **Obvious behavior missing (G2):** implement what the name promises (case, common abbreviations, the empty input), or change the name. A reader who must reread the body has lost trust.
- **Wrong behavior at boundaries (G3):** check empty, one, off-by-one, just inside, just outside, and absent for the logic you touched. Write a test for each.
- **Overridden safeties (G4):** restore the validation, lint rule, type check, timeout, or test you were tempted to disable. Fix the cause.
- **Duplication (G5):** one rule lives in one place. Collapse copy-paste, repeated switch or if chains on the same condition, and parallel algorithms that differ in a few steps. Leave incidental lookalikes that mean different things.
- **Wrong level of abstraction (G6):** keep general concepts in the general type and details in the specific one. Do not fake a method on a type that cannot support it (a "return 0" lie); move it to a narrower type.
- **Base depends on derivatives (G7):** a general type names no specific variant. Register or construct variants at the edge. A closed set of states bundled together is the exception.
- **Too much information (G8):** small interfaces, few fields, few exports. Unexport or make private what no outside caller uses.
- **Dead code (G9):** delete branches, parameters, variables, and catch blocks that can never run, once you have confirmed it.
- **Vertical separation (G10):** declare a variable next to its first use, and a private helper just below its first caller.
- **Inconsistency (G11):** similar things are done the same way and named alike. Match the file's existing pattern unless you can name why this one differs.
- **Clutter (G12):** remove empty constructors, unused variables and imports, and comments that carry nothing.
- **Artificial coupling (G13):** a general constant, enum, or helper does not live inside a specific type just because that was handy. Move it to where its users can reach it without the host.
- **Feature envy (G14):** a function that mostly reads another type's data moves onto that type. Exception: leave it when moving would couple the data type to a presentation or format concern.
- **Selector arguments (G15):** a parameter that picks a mode, field, or strategy hides several functions in one. Split, or name the strategy.
- **Obscured intent (G16):** run-on expressions, cryptic abbreviations, and magic numbers hide the point. Name the pieces.
- **Misplaced responsibility (G17):** put code where a reader would look for it. Let the function names decide: the one named for totals computes the total.
- **Inappropriate static (G18):** a stateless pure function may be static or module-level. One that needs a collaborator, a clock, or may vary by type takes that dependency the way the project already does.
- **Explanatory variables (G19):** break a dense calculation into named intermediates. It is hard to overdo.
- **Function names should say what they do (G20):** if you must read the body to learn the unit, the mutation, or the return, rename. `addDaysTo` mutates; `daysLater` returns a new value.
- **Understand the algorithm (G21):** passing tests is not understanding. Before you finish, be able to explain why the code is correct. Refactor until the shape makes it obvious.
- **Make logical dependencies physical (G22):** if module A assumes a fact about module B (a page size, a limit), ask B for it instead of repeating the constant.
- **Prefer polymorphism to switch (G23):** one switch per kind of selection, at the creation site, producing objects that replace the other switches. A switch is fine where new operations are likelier than new types.
- **Follow standard conventions (G24):** match the project's formatter, naming, and layout. Do not restyle code you are not changing.
- **Magic numbers (G25):** name a value whose meaning is not self-evident, string and test-data literals included. Leave a number that reads clearly in its formula.
- **Be precise (G26):** check for null, for more than one match, for concurrent update. Use integers or a money type for currency. Declare the narrow type you actually need.
- **Structure over convention (G27):** enforce a design rule with types, abstract methods, or exhaustive matches, not a naming agreement people can forget.
- **Encapsulate conditionals (G28):** name the intent of a compound condition: `shouldExpire(timer)` over `timer.done && !timer.recurring`.
- **Avoid negative conditionals (G29):** write the positive form when it reads shorter. Avoid double negatives.
- **Functions do one thing (G30):** if you can extract a step whose name is not a restatement of the parent, extract it. A loop, a check, and an action are three things.
- **Hidden temporal coupling (G31):** when A must run before B, make B take A's result, so the order cannot be got wrong.
- **Don't be arbitrary (G32):** have a reason for each structural choice, and let the structure show it. Do not nest a public type inside an unrelated host.
- **Encapsulate boundary conditions (G33):** compute `level + 1` once and name it `nextLevel`. Keep +1 and -1 out of scattered expressions.
- **One level of abstraction (G34):** every statement in a function sits one level below its name. Move tag syntax, parsing, and arithmetic under a named helper. Splitting often reveals the next mixed level.
- **Configurable data at high levels (G35):** defaults and tunables are set near the entry point and passed down. Low-level code does not own them.
- **Avoid transitive navigation (G36):** `a.b().c().d()` makes every caller know the map. Ask the collaborator you hold for the answer.
- **Hybrid type:** decide. The type hides data behind operations, or it is a plain data carrier with no behavior.
- **Needless indirection:** delete a wrapper, flag, or interface with one implementation and no variation you were asked to support.
- **Opacity:** if you cannot explain the algorithm in a few sentences, replace it with named steps or a library routine the project accepts.
- **Inherited constants (J2):** do not reach shared constants through a parent type or mixin. Import them from one named module.
- **Raw ints for categories (J3):** use an enum, union, or sum type with its own behavior in place of numeric or string codes.
- **Special case papering over a wrong model:** fix the model when the fix is local. Keep the special case when it is not.
- **Misplaced rule:** the code that knows the rule owns it. Move a condition that inspects another module's internals back to that module.
- **Inconsistent twin:** two similar blocks in one module work the same way. Keep a difference only when you can name it.

## Names

- **Descriptive names (N1):** names carry most of the readability. Take time on them and re-check when meaning drifts. `x`, `q`, and `kk` become what they hold.
- **Right abstraction level (N2):** name the role, not the mechanism. `connect(locator)` over `dial(phoneNumber)` when not every connection dials.
- **Standard nomenclature (N3):** use the pattern name, the platform idiom, and the project's domain terms. Do not invent a second word for an existing concept.
- **Unambiguous names (N4):** when two names cannot be told apart (`doRename` calling `renamePage`), lengthen the vague one until it says the difference.
- **Long names for long scopes (N5):** `i` is fine across five lines. A name used across a file or package carries full context.
- **Avoid encodings (N6):** drop type and scope prefixes and subsystem tags. Tooling shows that. Keep a convention the project requires.
- **Names describe side effects (N7):** a name states everything the function does. `getStream` that also creates it is `getOrCreateStream`. Or move the effect.
- **Name and behavior disagree:** rename, or change the behavior so the name is true. `includeInactive` that drops inactive records needs a name that matches the filter.
- **Pun:** two ideas sharing one word get two names. Two words for one idea collapse to the project's word.
- **Weak noun:** replace `data`, `info`, `manager`, `processor`, and `helper` with the domain noun or the verb performed, unless it is the project's real term.

## Tests

- **Insufficient tests (T1):** the suite covers everything that could break. Add the behavior, branch, or calculation your change left unproved.
- **Use a coverage tool (T2):** read uncovered lines and branches of the code you touched. Each untested `if` or error path is a question.
- **Don't skip trivial tests (T3):** they cost little and document behavior. Write them.
- **Ignored test is a question (T4):** a skipped or commented test states the open ambiguity. Name what is unknown and who must answer.
- **Test boundaries (T5):** the middle of an algorithm is usually right and the edges wrong. Test empty, single, max, and one past.
- **Exhaustively test near bugs (T6):** bugs cluster. After a fix, test the surrounding function thoroughly, not only the reported case.
- **Patterns of failure (T7):** look at which tests fail together (all long inputs, all negative second arguments) before reading code. Order tests so patterns show.
- **Coverage patterns (T8):** see what failing tests run and passing ones skip. The gap often points to the cause.
- **Fast tests (T9):** a slow test is a test that gets skipped. Keep network, sleep, and shared process state out of unit tests.
- **Bug without a pin:** add the case that reproduced the bug.
- **Several concepts:** split a test that fails for unrelated reasons into one concept per test.
- **Unreadable setup:** extract a domain helper when construction hides the scenario. Keep assertions in the test.
- **Hidden dependency:** a test that needs a sibling to run first gets its own setup.
- **Dirty test code:** rename, deduplicate, and delete dead helpers in the tests you touched.

## Smells to name in a review

Use these words so a finding stays specific:

| Smell | Meaning |
| --- | --- |
| Rigidity | A small change forces edits in many modules |
| Fragility | A change breaks something that should have been unrelated |
| Immobility | Useful logic cannot be reused without dragging a large context |
| Needless complexity | Structure that no current caller requires |
| Needless repetition | The same rule written more than once |
| Opacity | A reader cannot tell what the code does or why |

One finding, one smell, one concrete change. Skip a smell you cannot point to in the diff.

Dropped as dated: J1 (wildcard imports). Follow the project's import style and let the formatter sort imports.

Source: adapted from Robert C. Martin, *Clean Code* ch. 17.
