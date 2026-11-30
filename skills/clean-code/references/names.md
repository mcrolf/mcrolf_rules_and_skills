# Names

Load when naming or renaming a variable, function, type, file, or module; reviewing a diff for unclear names; or deciding whether a rename is worth its churn.

## Reveal intent
- A name answers three questions: why it exists, what it holds or does, how it is used. If you need a comment to say so, the name failed (N1).
- Hidden context is the usual cause, not complexity. `list`, `data`, `x[0] == 4` are hard to read because the reader must know what the items are, what position 0 means, and what 4 means. Name each of those: `flaggedCells`, `cell.status`, `Status.Flagged`.
- Better still, replace a positional tuple or array with a small type that has a predicate (`cell.isFlagged()`). Do this when the same magic position appears in more than one place.
- Put the unit in the name when the type does not carry it: `timeoutMs`, `ageInDays`. Prefer a type that carries it (`Duration`) when the project has one.
- Meanings drift. When behavior changes, rename in the same change (N1). A name that was right last year and is wrong now is disinformation.
- Try two or three candidates and read the call sites with each in place. Trouble finding a name often means the function does two things or the concept is not understood yet; fix that first.

## Do not mislead
- Do not use a word with a fixed technical meaning for something else. `accountList` that is a set or map lies; use `accounts` or `accountGroup`. Same for `queue`, `cache`, `stack`, `id`, `hash`.
- Avoid names that differ by one word in a long identifier, and names that are easy to confuse by shape (`l`, `O`, `I`, `rn`/`m`).
- Keep spelling consistent for similar things so they sort together in completion lists and search results.
- Do not leave a type or scope in a name that has since changed (`phoneString` holding a `PhoneNumber`). This is a main reason to avoid encodings (N6).

## Make distinctions real
- If two names in one scope must differ, they must mean different things. Do not satisfy the compiler with `a1`/`a2`, a misspelling, or a noise word.
- Noise words add no meaning: `Data`, `Info`, `Object`, `Thing`, `Item` (as a suffix), `the`/`my`, and type words like `String` or `Variable`. `Product` vs `ProductInfo` vs `ProductData` is one concept under three names.
- Test: if you can swap two names in a sentence without changing its meaning, they are not distinct. `getActiveAccount`, `getActiveAccounts`, `getActiveAccountInfo` fail this.
- Prefer role names over numbered names: `source`/`destination`, `previous`/`next`, `oldest`/`newest`.
- A prefix or suffix is fine when it carries a convention the project defines and uses uniformly (a `Draft` vs `Published` pair, a `Dto` suffix for wire types). Check the project before adding or dropping one.

## Say it aloud, find it again
- Names must be pronounceable. If you cannot say it in a review without spelling it, rename it (`generationTimestamp`, not `genymdhms`).
- Names that will be searched need to be unique in text. Replace a literal like `7` or `86400` with a named constant; a bare `e` or `id` shows up everywhere.
- Name length follows scope (N5). One letter is fine for a loop index or lambda parameter in a few lines (`i`, `x`, `p`). A name visible across a file, a module, or the public API is long and precise. If a short name has grown a wide scope, rename it or shrink the scope.

## Avoid encodings and mental mapping
- Do not encode type, scope, or subsystem in a name (N6): no `strName`, `m_count`, `vis_`, `IFoo` for an interface. Types and editors show this. If the language or project convention requires it (an `I` prefix in C#, `_private` in Python, a leading underscore for unused), follow it; local convention wins.
- If an interface and implementation need distinct names, name the implementation for how it differs (`FileStore`, `InMemoryStore`) and leave the interface as the plain concept (`Store`).
- Do not invent a private shorthand the reader must translate (`r` for "url minus scheme and host"). The reader should never keep a lookup table in their head. Use a term from the problem domain or the solution domain (see below).
- Do not be cute. `whack`, `holyHandGrenade`, `eatMyShorts` need the author's jokes. Say what you mean.

## Grammar by kind
- Types, modules, and variables holding things are nouns or noun phrases: `Customer`, `AddressParser`. Avoid `Manager`, `Processor`, `Handler`, `Helper`, `Util` unless the project has an established meaning. They hide a type with no clear job. Find the job and name it.
- Functions and methods are verbs: `postPayment`, `deletePage`. Predicates read as a yes/no question: `isPosted`, `hasAccess`, `canRetry`. Prefer positive forms (`isEnabled`, not `isNotDisabled`) (G29).
- When overloaded constructors are confusing, use named factory functions that say what they take: `Money.fromCents(500)`, `Range.between(a, b)`.
- The name states every side effect (N7). A getter that creates and caches on first call is `getOrCreate`. A `check` that also logs the user in is wrong; split it or name both parts.
- Name at the level of the abstraction you are in, not the current implementation (N2). `connect(locator)` survives a new transport; `dial(phoneNumber)` does not. Re-check names whenever an implementation changes underneath.
- A name that cannot be told apart from a neighbor inside the same function is ambiguous (N4). A `doRename` that calls `renamePage` says nothing. Say what differs: `renamePageAndOptionallyReferences`. A long name for a function called once is fine.

## One word per concept; do not pun
- Choose one word for one concept and use it across the codebase. Do not mix `fetch`, `get`, `retrieve`, `load` for the same kind of read; do not mix `Controller`, `Manager`, `Handler`, `Service` for the same kind of role. Read the neighbors and copy their word.
- The reverse also applies. Do not reuse a word for a different concept just for consistency. If `add` means "combine two values" everywhere, a method that appends into a collection is `append` or `insert`.
- A second word in the diff is a second concept unless you can state the difference in one sentence. If you cannot, use the existing word.

## Solution domain and problem domain
- For programmer concepts, use programmer terms and standard pattern names (N3): `Queue`, `Visitor`, `Decorator`, `retry`, `toString` equivalents. Readers know them.
- For business concepts, use the project's domain term exactly (see [domain-language.md](domain-language.md)). Do not translate into generic tech words (`Item`, `Record`) or invent a synonym. If the code does not have the term yet, ask or state your assumption; do not coin one.
- Code with more domain content uses domain names; plumbing uses technical names. Do not mix the two layers in one identifier unless that is the project's style.

## Context
- A name alone often means little. Give it context by putting it in the right type, function, or module: `address.state`, not a bare `state` next to `city` and `street`. A prefix such as `addrState` is the weak fallback; a real `Address` type is better.
- When variables are shared by several steps of a long function, a small type or object that owns them is both context and a way to split the function.
- Do not add context the scope already gives. No product-wide prefix on every type (`GSDAccount`), no repeating the class in a member (`user.userName`, `Order.orderTotal`). Use the shortest name that is still unambiguous at the widest place it is used.
- Specific names belong to specific types: `PostalAddress` and `MacAddress` when both exist; a variable `accountAddress` is fine for an instance of a plain `Address`.

## Rename safely
- Do rename. A better name is a gift to the next reader and the code you are changing is the cheapest time to do it. Fear of surprising someone is not a reason to keep a misleading name.
- Before renaming a domain term, check domain-language: is the old word the project's term? A rename that moves away from the domain term is a regression. If the domain term itself is wrong or ambiguous, say so and propose it; do not do it silently.
- Use the editor or language server rename so references, imports, and tests move together. Then search for strings, config keys, docs, and generated code that a tool rename missed.
- Treat public APIs, serialized field names, database columns, event names, URLs, and CLI flags as contracts. Rename inside; keep the outside stable, or add the new name and deprecate the old in a separate, announced change.
- Keep a rename in its own step from behavior changes, or at least call it out, so the diff is reviewable. Mechanical renames and logic edits do not mix well in one hunk.
- After renaming, sweep neighbors: comments, test names, variables holding the same concept, plural forms. Leave unrelated renames for a separate cleanup unless asked.

## Checks
- Can a reader tell what each new name holds or does without opening its definition?
- Does any name claim a type, shape, or behavior it does not have?
- Do two names in one scope differ only by a noise word, a number, or a spelling?
- Can each name be said aloud and found by search? Is any bare literal now a named constant?
- Does name length match scope, with no wide-scope one-letter name?
- Does the diff use one existing word per concept, and no new synonym for an existing domain term?
- Does each function name state every side effect, and does each predicate read as a question?
- Did a changed behavior leave a stale name behind?
- Does any rename touch a public contract or serialized name without an explicit decision?

Source: adapted from Robert C. Martin, *Clean Code* ch. 2 (Meaningful Names) and ch. 17 (N1 to N7, G29).
