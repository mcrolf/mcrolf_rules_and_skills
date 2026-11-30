# Comments and Formatting

Load when you are adding, editing, or deleting a comment or doc block, reviewing a diff for comment noise, or reordering and spacing code by hand where the formatter does not decide.

## Default stance

- A comment is a patch for code that failed to express itself. The only fully good comment is one you found a way not to write. Try a rename, an extracted function, or a named constant first.
- Do not comment a mess. Clean it. Clear code with few comments beats tangled code with many.
- Comments rot: code moves, comments stay behind, and the farther a comment sits from its code the likelier it is wrong. Only the code tells the truth. A wrong comment is worse than none.
- Project convention wins. If the project requires doc blocks on public APIs, write them, and make them say more than the signature.

## Comments worth keeping

- Legal header the repository requires. Point to a standard license or external document instead of pasting terms.
- Intent or rationale: why this choice, why not the obvious one. Even a disputable decision is better with its reason attached.
- Warning of consequences: required call order, units, thread safety, lifetime, cost, a slow test, a non-obvious reason for a construct. Say what breaks.
- Amplification: stress a detail that looks trivial but is not (a `trim` that stops one item parsing as another).
- Informative note on a regex, format string, or encoded constant, when no clearer form exists. Moving that code into a named helper that owns the format often removes the need.
- Clarification of an obscure argument or return value you cannot change (a library call, generated code). Rename or wrap first. A clarifying comment can itself be wrong, so check it.
- Public API documentation, where the project documents public APIs. Be as strict about accuracy here as anywhere; doc blocks can mislead too.
- TODO: a task you cannot do now (remove after a planned event, ask someone to rename, finish after a dependency lands). Say why it waits and who owns it. It is never an excuse to leave bad code. Do not add one for work you can do in this change. Delete a TODO whose work is done. Scan and clear them.

## Comments to remove or not write

- Mumbling (C4): a comment written only because process asked, which leaves the reader to read other modules to decode it. Write the best comment you can (correct, brief, no rambling, no stating the obvious) or write none.
- Redundant (C3): repeats the next line or the signature. `i++; // increment i`. A doc block that lists params and returns without adding meaning. Delete.
- Misleading: nearly true. A header saying "returns when closed" over code that waits for a timeout first. Fix to exact or delete.
- Mandated: a rule that every function or field gets a comment breeds noise and lies. Do not meet such a rule with filler; raise it if it is project policy.
- Journal, byline, attribution, dates, ticket numbers (C1): version control and the tracker hold these. Delete. Keep technical notes only.
- Obsolete (C2): update or delete in the same change. After editing code, re-read every comment near it.
- Commented-out code (C5): delete. Nobody dares remove it later, and it rots against changing names. Version control remembers.
- Noise: restating defaults and the obvious (`/** The name. */` on a field `name`), and venting comments. If a block annoys you, restructure it (extract the last try/catch into its own function) instead of venting. Copy-paste errors in noise comments show nobody reads them.
- Replaceable by code: a comment above a dense condition becomes a named local or function (`isEligibleForFullBenefits()`, `dependsOnOurSubsystem`).
- Position markers and banners: delete. If you must group, use them rarely and only when the gain is clear, or they become background noise.
- Closing-brace labels: delete and shorten the function. Only a long, deeply nested function might want them, and that function is the real problem.
- Nonlocal information: a comment describes the code beside it. A note about a default defined elsewhere goes stale; put it where the default lives.
- Too much information: history lessons, RFC excerpts, essays. Keep a reference (the RFC number), drop the text.
- Inobvious connection: if the comment needs its own explanation (what is a "filter byte", why `+ 200`), fix the code or the wording.
- HTML or markup inside comments: leave presentation to the doc tool. Keep source comments readable in the editor.
- Doc blocks on internal code: generated reference pages for non-public code are formality and clutter. Plain short comments, where needed.
- Function headers on short functions: a well-named small function needs none.

## Formatting

Formatting is communication. The code changes, but its layout sets habits that outlast it. Precedence: the project's formatter, then the file's layout, then the rules below. Run the formatter; do not hand-fight it. Do not reformat lines you did not change.

### Vertical

- File size: small files are easier to read. Many healthy systems sit near 200 lines per file with a ceiling near 500. A guide, not a hard rule; a file growing past it often holds several modules.
- Newspaper metaphor: a simple, telling name at the top; high-level concepts first; detail rises as you read down; lowest-level helpers last. A reader can stop early and still know the shape.
- Vertical openness: a blank line between concepts (imports, declarations, each function). Each blank is a cue that a new idea starts.
- Vertical density: tightly related lines touch. Do not slice a pair of related fields apart with comments or blanks.
- Vertical distance: closely related concepts stay close. Declare a local variable at or just above its first use; loop variables in the loop head. Put private helpers just below their first caller (G10). Do not separate related things across files without a good reason.
- Instance fields: declare them in one well-known place, usually the top of the type (per project convention). Not halfway down.
- Dependent functions: caller above callee, close together, so definitions follow their use and the file flows downward.
- Conceptual affinity: functions that do variants of one job, or share a naming scheme, sit together even if they do not call each other (an overload set, `assertTrue` and `assertFalse`).
- Keep configurable constants at the level that knows them and pass them down (G35). A default buried in a low-level helper hides a well-known value.

### Horizontal

- Line length: short lines are the norm. The 80 limit is arbitrary; 100 to 120 is acceptable and past that is careless. Use the project's limit. Do not shrink the font to hide long lines.
- Spaces show relations. Space around assignment to separate its two sides. No space between a function name and its `(`, since they belong together. Space after commas between arguments.
- Spacing may show precedence (`b*b - 4*a*c`). Formatters often flatten this; accept what the formatter produces.
- Do not hand-align declaration or assignment columns. It pulls the eye to names or values and away from meaning, and tools erase it. If a list seems to need alignment, the list is too long; split the type or use a table or data file.
- Indentation shows the scope hierarchy. Do not collapse short `if`, loop, or function bodies onto one line; you will usually expand them again.
- A dummy body (loop with an empty body) hides a stray semicolon. Avoid it. If unavoidable, put the empty body on its own indented line or in braces so it is visible.

### Team rules

- The team style wins over your preference. Agree on one set, encode it in the formatter, and use it. The aim is code that looks like one author wrote it, so a layout gesture means the same thing in every file.
- With no formatter, match neighbors and say so rather than introduce a style.
- Whitespace-only churn hides real changes in review. Put formatting changes in their own commit or leave them out.

## Checks

- Did I try a rename or extraction before each new comment?
- Does each new comment say why or warn, rather than repeat the code or signature?
- Did I remove commented-out code, bylines, journals, banners, and brace labels from lines I touched?
- Are comments near the code I changed still true?
- Does each TODO say why it waits and who owns it, and could I do it now?
- Does the file read top-down, with callers above callees and helpers near their caller?
- Are locals declared near first use, related lines together, unrelated ones split by one blank line?
- Did I run the project formatter and avoid unrelated reformatting?
- Did I avoid hand-aligned columns and one-line collapsed scopes?

Source: adapted from Robert C. Martin, *Clean Code* ch. 4, 5, and 17 (C1 to C5, G10, G35).
