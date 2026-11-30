# Functions

Load when writing, splitting, or reviewing a function; choosing parameters or return types; deciding how a function reports failure; or refactoring a long or nested function.

## Size and one thing
- The book's target (2 to 4 lines, indent depth 1 to 2) is an aim, not a limit. Working limit: a function you can read without scrolling, with at most two levels of nesting, that has one reason to change. Past that, look for a seam.
- Do not split just to hit a number. A flat 30-line function that reads as one table or one pipeline can stay. Three 10-line functions that each need the other two to make sense are worse.
- A function does one thing when all its statements are one level below its name. Test: can you pull out a piece whose name says more than "the same code, written out" (G30, G34)? If yes, the parent still does more than one thing.
- Symptoms of several things: sections separated by blank lines or comments ("// validate", "// save"); a name with "and"; setup, work, and cleanup tangled together; a block body that is more than one statement.
- Make the body of an `if`, `else`, or loop one statement, usually a call. The called name documents the branch.
- Keep one level of abstraction per function. Do not mix a domain step (`chargeCustomer`) with string building, index arithmetic, or raw I/O. Move the low-level lines into a helper with a name at their level.

## Stepdown order
- Write the file as a story told from the top. The public or high-level function is first. Each helper it calls sits below it, in the order called.
- Read test: you should be able to say "to do A, we do B, then C; to do B, we..." down the file. If a reader must jump up and down, reorder.
- Some languages require definition before use (Python scripts, some C-family). Then follow the language, and keep helpers directly above their only caller.
- Follow the file's current order if it differs; do not reshuffle a whole file inside a small change.

## Switches and conditionals
- A switch or if-chain does N things by nature and tends to repeat. When the same branch on a type or kind appears in two or more functions, or a new variant would force edits in several places, move behavior into the variant (polymorphism, a strategy table) and branch once where the variant is chosen (G23).
- A switch in one place that maps an external value or enum to an internal type (a parser, a factory, a message router) is acceptable. Leave it.
- Do not introduce a class hierarchy for two stable cases. Exhaustive pattern matching over a sum type is a fine form of this switch; the compiler finds the missing cases.
- Pull a non-obvious condition into a named predicate (G28): `if (isEligibleForRefund(order))`, not `if (o.paid && !o.shipped && o.age < 30)`. Prefer positive predicates (G29).

## Names
- A function name states what it does, including every side effect (N7). Long and exact beats short and vague. Longer is fine when the function is called from few places.
- Use the same verbs and phrases across a family of functions so the set reads as a sequence (`includeSetup`, `includeTeardown`). A gap in the pattern is a clue to a missing case.
- Hunting for the name is design work. If no accurate name comes, the function probably mixes two jobs.
- Read [names.md](names.md) for the naming rules; the domain term wins over a synonym.

## Arguments
- Fewer is better: 0, then 1, then 2. Three needs a reason you can state in a sentence. More than three: group them (below) or split the function (F1).
- Each argument is something the reader must understand at every call site, and each doubles the cases to test.
- Good one-argument forms: ask a question about it (`isValid(x)`), transform it and return the result (`parse(text)`), or an event (`onLoginFailed(attempts)`) where the name makes the event clear. Avoid a one-argument function that mutates the argument.
- Do not pass a value the function can get from its own object. If two functions always share an argument, make it a field or move both onto a type that holds it.
- Flag arguments (F3): a boolean or mode that switches behavior means two functions in one. `render(true)` is unreadable at the call site. Split into `renderForSuite()` and `renderForSingleTest()`, or pass a named option when the behavior difference is small and the project does that (an options object, keyword argument, or enum). A boolean that only picks data (not logic) is less of a problem.
- Selector arguments, including `null` meaning "use default", are flags in disguise (G15). Use overloads, defaults, or separate functions.
- Two arguments are fine when they are naturally ordered parts of one value (`Point(x, y)`, `range(start, end)`). Be wary when order has no natural basis (`copy(a, b)`); the cost is swapped arguments. Fixes: a method on one of them, a field, a small type, or a name that encodes the roles (`assertExpectedEquals(expected, actual)`). In languages with keyword arguments, use them at call sites with 2 or more same-typed arguments.
- Three arguments are harder again: order, pause, and ignore costs multiply. Keep only if each one reads clearly at the call site.
- Replace clumps that travel together with a named type. `makeCircle(center, radius)` beats `makeCircle(x, y, radius)`. Name it for the concept, not "Params" or "Options" (see names.md). Do not make a grab-bag object just to cut the count; its fields must belong together.
- A varargs or list parameter counts as one argument if its elements are treated alike.
- Do not leave an unused parameter, and delete a function nothing calls (F4). Remove it and fix the callers, unless a public contract or interface forces it.

## Side effects and temporal coupling
- A side effect is a promise the name did not make: a "check" that also writes, a getter that mutates, a helper that touches a global, a function that changes its parameter (G31 when it implies order).
- Fix by splitting, or rename to state all of it. Splitting is usually better, because a function named `...And...` still does two things.
- Watch for hidden order: `init()` must run before `process()`. Make it structural: a constructor that sets up, one function that runs both, or a value returned from step one and required by step two (so the compiler enforces the order) (G31).
- Prefer functions that depend only on their inputs and return a result. They are easier to test, reuse, and reason about. Isolate I/O and mutation at the edges.

## Output arguments
- A reader assumes arguments go in and the result comes out. A parameter that is also written (`appendFooter(report)`) forces a look at the signature (F2).
- Return the result instead. If state must change, change the owner's state through a method (`report.appendFooter()`).
- Exceptions: an API that needs an out buffer for performance, a language or FFI with no tuple return, an explicit "fill this" contract like `read(buffer)`. Name it clearly and keep the mutation obvious.
- Returning a tuple, record, or result type is better than several out parameters.

## Command and query separation
- A function changes state or returns information about state, not both. `set(name, value)` returning a boolean reads ambiguously in `if (set(...))`.
- Split into `hasAttribute` and `setAttribute`. Callers then say exactly what they mean.
- Accepted exceptions, when the project uses them: an atomic operation that must test and change in one step (`compareAndSet`, `pop`, insert-if-absent, upsert returning the row). The name should still say both, and the reason is correctness under concurrency or the caller needing the new value.
- A command may return an identity or the created object (`create` returns the id) when that is the project's habit and the return is not a status flag.

## Errors
- Prefer a failure channel that the caller cannot ignore silently, in the style the project already uses. Exceptions keep the happy path free of nested `if (result == OK)` checks; typed results (`Result`, `Either`, `(value, error)`) serve the same goal in languages built around them. Match the file. Do not mix styles inside one function.
- Do not return error codes from commands. They turn commands into conditions and force immediate, nested handling.
- A shared error enum is a dependency hub: every module imports it, so it becomes expensive to extend. Prefer error types that can be added locally.
- Extract the bodies of `try` and `catch` into functions. The wrapper function then only handles failure; the extracted function only does the work. If a function has `try`, that is nearly all it has (nothing after the `catch`/`finally` block).
- Catch only what you can handle at that level. Do not catch and swallow, and do not catch a broad type to log and rethrow without adding context. Add the operation and identity, then let it propagate.
- Do not use exceptions for normal control flow (loop exit, expected "not found"); return an absence value.

## Duplication (G5)
- Find the repeated algorithm even when the copies are not identical: same shape, different strings or names. Extract the shared part and pass the differences in.
- Duplication means one decision lives in several places, so one change needs several edits (and one is missed). Apply the rule to knowledge, not to similar text. Two lines that look alike but change for different reasons can stay separate until a third use shows the real pattern.
- Prefer a small named function over a copy. Prefer a table or data-driven structure over a repeated branch.

## Early returns
- One entry and one exit mattered for long functions. In small functions an early `return`, `continue`, or `break` is clearer than a flag variable or deep nesting. Use guard clauses to dispose of edge and error cases first.
- Do not return from the middle of a block that holds a resource without a `finally`, `defer`, `with`, or `using`. Avoid `goto` except in the language's cleanup idiom.

## How to get there
- First make it work, with a test around it. Clean as a second step, with the tests running at each step. Do not try to write the final shape in one pass.
- Refactor in small steps: rename, extract a function, remove duplication, reorder to stepdown, shrink argument lists, move behavior to the type that owns the data. Run the tests after each.
- Do this for the function you were changing. Do not reshape unrelated functions; mention them or leave them.
- If there is no test and the function is risky, add a characterization test first.
- Stop when a reader gets the story from names alone and no function needs a comment to explain what it does.

## Checks
- Does each new or changed function do one thing, with all statements at one level below its name?
- Does the body read top to bottom, with helpers below callers, no sections, and no deep nesting?
- Is each function and argument count justified (0 to 2, three with a reason)?
- Is any boolean, mode, or nullable argument really two functions?
- Does any function change a parameter or hidden state not in its name?
- Does a function both answer and change, with an ambiguous return value?
- Do errors use the project's style, with try/catch bodies extracted and no swallowed exceptions?
- Is a repeated branch or algorithm extracted into one place?
- Does any required call order exist only in someone's memory?
- Did you split only where a name says something the parent code did not?

Source: adapted from Robert C. Martin, *Clean Code* ch. 3 (Functions) and ch. 17 (F1 to F4, G5, G15, G23, G28 to G31, G34, N7).
