# Classes and Systems

Load when adding or splitting a class or module, wiring dependencies, deciding where construction happens, handling cross-cutting behavior (logging, auth, retries, transactions), choosing a framework or standard, or judging whether a design is simple enough.

## Class shape
- Order members: constants, then fields, then public API, then private helpers placed under the public function that uses them. Follow the language's formatter and local order if it differs.
- Keep fields private. Widen visibility for a test only after you have tried to test through the public surface. Widening is the last resort, and it names the test seam, not a general API.
- Count responsibilities, not lines or methods. Five methods can still be two responsibilities (a UI handle plus version tracking).
- Name test: if the class name needs "and", "Manager", "Processor", "Handler", "Util", or "Super" to be accurate, it holds more than one job. Rename to the narrowest honest noun; if none exists, split.
- Description test: say what the class does in one sentence without "and", "or", "if", or "but". A forced conjunction marks the seam to split on.

## Finding reasons to change
- List the kinds of change that would touch the class: a new variant, a new output format, a new rule, a new transport, a new storage engine. Two unrelated entries mean two classes.
- Look for groups of methods that read different subsets of the fields. Each group is a candidate class with its own fields.
- Look for private helpers used by only one public method. Together they are often a class (or a strategy) waiting to be named.
- Act when change forces you to open the class again, not on a hunch. A class that is logically done and never edited can stay large. Do not pre-split for imagined variation.
- Many small classes have the same total moving parts as one large class, but each is readable alone. The goal is that a reader finds the one place to look and can ignore the rest.

## Cohesion and what extraction reveals
- High cohesion: most methods use most fields. A field that only a few methods touch, or a method that touches almost none, is a smell.
- Extracting a function from a long one often tempts you to promote locals to fields so the helper needs no arguments. Fields that exist only so a few helpers can share state mean those helpers and fields are a separate class. Make that class, pass it the inputs, and keep the old class thin.
- Do the split in small steps with tests green after each: promote, extract, notice the cluster, move the cluster. Never rewrite behind a refactor.
- After splitting, check that each piece has one reason to change and a name that matches. Example: one script that parses, computes, and prints becomes an entry point (environment and wiring), a computation, and a formatter. A change in invocation, algorithm, or layout then touches one file.
- A class that is only a namespace for static state (shared mutable fields across static functions) hides a global. Prefer an object with its own state or a pure function.

## Organizing for change
- Open/closed in practice: adding a variant should mean adding a file or entry, not editing a core function. Signs you violate it: one class with a method per statement type, format, or provider; a switch repeated in several places.
- Replace such a class with a small base contract plus one implementation per variant, shared helpers extracted beside them. A new variant then touches nothing that exists.
- Limit: do this when the variants are real and growing. For two stable cases a plain conditional is clearer. A language with sum types or exhaustive matching may be a better fit than inheritance; follow local style.
- Depend on a small abstraction you own for anything volatile or external: clock, exchange rate feed, payment gateway, file system, random source. The caller states the question it needs answered ("current price for symbol"); the adapter answers it.
- That abstraction is also the test seam: a fixed stub returns known values, so a test never depends on a live system or the time of day. If a class is hard to test, coupling to a concrete detail is usually why.
- Do not add an interface per class by reflex. One implementation, no volatile detail, no test pain means no interface.

## Separate construction from use
- Building objects and wiring them is a different job from using them. Put it in the entry point (main, bootstrap, composition root, a module the entry point calls) and let the rest of the code assume its collaborators exist.
- Dependencies point from the entry point into the application, never back. Application code must not know how it was assembled.
- Replace lazy getters that hide a `new ConcreteThing(...)` inside runtime logic. They hard-code a global choice into a local class, force tests to cover the construction branch, and scatter setup idioms through the code.
- Pass collaborators in (constructor parameters, function arguments, closure). The class takes no step to locate them. This is injection; a container is optional tooling, not the principle.
- When the application must decide when to create something (a line item per order row), pass a factory (a function or small object) that the entry point supplies. The application controls timing and arguments; the entry point controls the concrete type.
- Lazy creation is still fine, but keep it in the wiring layer or a named lazy wrapper, not in each consumer.
- Keep one consistent strategy for major dependencies. Mixed service locators, singletons, and constructor passing in one codebase is the smell.

## Cross-cutting concerns
- Logging, authentication, authorization, caching, retries, transactions, metrics, and tracing apply to many classes. Do not paste them into each domain method; the domain logic gets buried and each copy drifts.
- Apply them from outside the domain code with the project's mechanism: middleware or interceptor chains, decorators or wrappers around a collaborator, higher-order functions, framework hooks, or declarative annotations that name policy without implementing it.
- Wrapping layers compose in order (for example auth, then transaction, then cache, then the real object). Keep each layer single-purpose and the order explicit in the wiring.
- Domain code should be plain: no framework base classes, no lifecycle methods you must implement, no container calls. If a unit test needs the framework running, the coupling is too tight.
- A thin declarative marker (a persistence or serialization annotation) is acceptable; logic and policy are not. Move mapping details out when they change often.
- Limit: a heavy aspect or code-generation tool must pay for itself. Prefer the simplest wrapper that works; adopt a tool only when the same concern repeats widely.

## Decide late, scale incrementally
- Implement today's requirement with a plain, decoupled design, then extend. Software architecture can grow if concerns stay separate; the cost of change stays low only then.
- Postpone a decision (database, queue, framework, deployment shape) until evidence forces it. Isolate the decision behind a boundary so changing it later is cheap.
- Avoid big design up front. Keep a rough sense of scope and direction, but treat an early architecture sketch as a hypothesis, not a commitment.
- Use a standard or framework when it brings demonstrable value (reuse, hiring, interoperability, proven handling of a hard problem). Do not adopt one because it is popular or mandated by habit; an invasive standard taxes every story.
- A good dependency fades into the background. If the team spends its effort on the tool instead of the domain, it is too heavy for the job.

## Domain-specific languages
- When domain experts speak in a fixed vocabulary, make the code read in it: a fluent builder, a small configuration schema, a rules table, a set of well-named combinators. Use the project's domain language (see domain-language) so code, tests, and conversation match.
- A DSL is worth it when many statements share the same structure and a reader could check them against the business rule. For three one-off cases, ordinary functions are cheaper.
- Keep DSL code as plain code or data. It should not need its own debugger, build step, or parser unless the payoff is clear.

## Four rules of simple design
Apply in this order. A higher rule beats a lower one.
1. Runs all tests. A design nobody can verify is not done. Testability pushes toward small single-purpose classes and injected dependencies; if a class resists tests, treat it as a design finding.
2. No duplication. Collapse equal code, near-equal code (make it identical, then extract), and duplicated knowledge (derive `isEmpty` from `size`, do not track both).
3. Expressive. Names, size, standard pattern vocabulary where it fits, and tests that read as examples. The next reader is probably you.
4. Minimal classes and methods. Stop extracting when the next piece has no real name or reason. Resist an interface per class and a data class beside every behavior class.

Refactor in short loops: add a few lines, pause, ask whether the design degraded, clean up, run tests.

- Tiny extractions find hidden classes. Two methods repeating "dispose old, swap in new" become one private replace function; once it matters elsewhere, it may deserve its own home.
- Template method removes duplicated sequences where only one step varies. Today, a function parameter or a strategy object often does the same job with less inheritance. Pick what the codebase uses.
- Reuse in the small (one shared helper) is the training ground for reuse in the large.

## Checks
- Can you state this class's job in one sentence with no "and"?
- Can you name two unrelated reasons it would change? If so, are you splitting now because you are already editing it, not on speculation?
- Do all methods use most of the fields? If not, have you moved the odd group out?
- Did extraction leave fields that exist only to share state between helpers?
- Does adding the next variant touch existing code, or only add new code?
- Does the class create its own concrete collaborators at runtime instead of receiving them?
- Is a volatile or external detail (clock, network, vendor SDK) reached through a small abstraction you own?
- Is a cross-cutting concern copied into many methods instead of applied in one wrapper or layer?
- Do tests run, and did you add no interface, base class, or helper that has a single use and no reason to exist?

Source: adapted from Robert C. Martin, *Clean Code* ch. 10 (with Jeff Langr), ch. 11 (Dr. Kevin Dean Wampler), ch. 12 (Jeff Langr).
