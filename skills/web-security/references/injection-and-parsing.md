# Injection and unsafe parsing

Read when untrusted data reaches a query, command, interpreter, template, parser, deserializer, regular expression, object merge, header, or log. XSS lives in [browser-security.md](browser-security.md); file paths, uploads, and SSRF live in [files-and-outbound-requests.md](files-and-outbound-requests.md). Standards: OWASP Top 10:2025 A05 (Injection) and A08 (Software or Data Integrity Failures); ASVS 5.0 V1 (Encoding and Sanitization) and V2 (Validation and Business Logic); CWE-89, CWE-78, CWE-94, CWE-1336, CWE-502, CWE-611, CWE-943, CWE-1321, CWE-1333, CWE-93, CWE-117.

## The model

Injection happens when data crosses into a place where it is interpreted as code or structure. The fix is always the same shape: keep data and code in separate channels (parameters, argument arrays, typed objects, templates compiled from files), and validate the data's type and shape before it gets there. Filtering or escaping "bad characters" with blocklists loses; attackers have encodings, polyglots, and parser quirks you have not listed.

Parser differentials are the same problem one layer up: when a proxy, gateway, or middleware decides on one copy of a value (a header, the raw path, a parsed body) and the application acts on another, attackers make the two disagree. Verify they match, or make the application decide from the same source it acts on.

Untrusted means anything not compiled into your code: request bodies, query strings, headers (including `Host`, `X-Forwarded-*`, `User-Agent`, `Referer`), cookies, path segments, uploaded file names and contents, WebSocket messages, database rows that users wrote, third-party API responses, queue messages, environment of a shared host, and model (LLM) output.

## Input validation at the boundary

- Validate every input against an allowlist schema at the trust boundary: type, length, range, format, enum, and structure (Zod, Joi, Ajv, Pydantic, marshmallow, Bean Validation, FluentValidation, `go-playground/validator`). Reject, do not repair.
- Reject objects or arrays where scalars are expected. This alone stops NoSQL operator injection and many prototype pollution and type confusion bugs.
- Canonicalize before validating: decode once, normalize Unicode (NFC or NFKC), and resolve paths, then check. Double-decoding later reopens the hole.
- Validation reduces attack surface; it does not replace parameterization or output encoding. Do both.
- Bound sizes: body, field length, array length, nesting depth, number of parameters.

## SQL injection

- Use parameterized queries or prepared statements for every value, through the driver or ORM: `cursor.execute("... WHERE id = %s", (id,))`, `db.query('... WHERE id = $1', [id])`, `PreparedStatement`, `SqlCommand` with parameters, Go `db.Query("... = ?", id)`.
- ORMs are safe until you use their raw escape hatches: `raw()`, `extra()`, `RawSQL`, `Sequelize.literal`, `knex.raw` with interpolation, `$queryRawUnsafe` (Prisma), `whereRaw`, `FromSqlRaw` with interpolation, string-built JPQL/HQL. Use the parameterized variant (`$queryRaw` tagged template, `FromSqlInterpolated`, bindings).
- Identifiers (table, column, sort direction) cannot be parameters. Map user choices through an allowlist: `{"name": "users.name", "created": "users.created_at"}[sort]`.
- `LIKE` patterns: escape `%` and `_` in user input when they should be literal.
- Stored procedures are safe only if they do not build dynamic SQL inside.
- The database account has least privilege: no DDL, no superuser, no `FILE`, no `xp_cmdshell`, no access to other schemas. Errors never reach the client (SQL error text is an exploitation aid).

## NoSQL injection

- MongoDB-style query operators arrive through JSON bodies (`{"password": {"$ne": null}}`) and through bracket syntax in form or query parameters (`password[$ne]=x`), which extended parsers such as Express's `qs` expand into objects.
- Validate types with a schema so only strings reach string fields. Use `express.urlencoded({ extended: false })` unless nested objects are required, and set the query parser explicitly for your Express version (Express 5 defaults to the simple parser).
- Enable Mongoose `sanitizeFilter` globally with `mongoose.set('sanitizeFilter', true)` (it is off by default) and review every `trusted()` call, or wrap user values in `$eq`; reject keys beginning with `$` or containing `.` from untrusted objects, and never pass a request object directly as a filter.
- Disable server-side JavaScript (`$where`, `mapReduce` with user functions; `security.javascriptEnabled: false`).
- Never query by password. Look up by username, then verify the hash in code.
- The same caution applies to Elasticsearch query DSL, Redis commands built from strings, GraphQL filters passed through to databases, and LDAP filters.

## OS command injection

- Do not shell out when a library exists (image processing, archive handling, git, DNS lookups).
- If you must run a program: pass an argument array with no shell (`execFile`/`spawn` without `shell: true`, `subprocess.run([...], shell=False)`, `ProcessBuilder` with separate args, Go `exec.Command(name, args...)`). Never `exec(string)`, `os.system`, `shell=True`, backticks, or `Runtime.exec(String)` with user data.
- Prevent argument injection: a user value beginning with `-` becomes an option (`--output=/etc/...`, `git` `--upload-pack`). Validate against an allowlist pattern and insert `--` before positional arguments where the program supports it.
- Run the process with least privilege, a timeout, and resource limits.

## Server-side template injection (SSTI)

- Occurs when user input becomes part of template source that is then compiled: `render_template_string(f"Hello {name}")`, `Template(user_text)`, `pug.render(\`p ${msg}\`)`, `ejs.render(userInput)`, `handlebars.compile(userInput)`, `nunjucks.renderString(userInput)`, Freemarker, Velocity, Thymeleaf expression preprocessing (`__${...}__`), and Spring Expression Language evaluated on request data. The engine evaluates expressions and usually reaches code execution.
- Templates are files under version control. User data goes in as variables only.
- If users must author templates (email or notification customization, CMS themes), use a logic-less engine (Mustache, Liquid in strict mode) or a sandboxed environment (Jinja2 `SandboxedEnvironment`) with an allowlist of variables and filters, run in an isolated low-privilege process with resource limits. Sandboxes have a history of escapes; isolation is what limits damage.
- Test probe for your own app: submit `{{7*7}}`, `${7*7}`, `<%= 7*7 %>`, and `#{7*7}` into fields that end up in pages, emails, or notifications. Seeing `49` means evaluation. Stop at that proof.

## Code evaluation

- No `eval`, `new Function`, `vm.runInContext` (Node's `vm` is not a security boundary), `exec`/`compile` in Python, `ScriptEngine` evaluation, `Kernel#eval`/`instance_eval`/`send` with user-chosen method names, or dynamic `require`/`import` of user-chosen paths.
- Expression features (spreadsheet formulas, rule engines, filters) use a purpose-built parser with an explicit grammar, never the host language's evaluator.

## Unsafe deserialization

- Native object deserialization of untrusted bytes leads to remote code execution through gadget chains: Java `ObjectInputStream`, XStream, Jackson polymorphic typing (`enableDefaultTyping`, `@JsonTypeInfo` with class names), .NET `BinaryFormatter` (throws in .NET 9 and later unless the unsupported `System.Runtime.Serialization.Formatters` package is referenced; flag that package in review), `NetDataContractSerializer`, `TypeNameHandling` in Json.NET other than `None`, Python `pickle`/`shelve`/`marshal`/`yaml.load` without `SafeLoader`, PHP `unserialize`, Ruby `Marshal.load` and `YAML.load` on older Psych, Node `node-serialize` and `funcster`.
- Use data-only formats (JSON, Protobuf, MessagePack without extension types) with schema validation. Use `yaml.safe_load`, `YAML.safe_load`, Java serialization filters (`jdk.serialFilter`) if legacy code requires native serialization.
- Never put serialized objects in cookies, hidden fields, or caches that clients can write. If state must round-trip through the client, sign it (HMAC) and verify before parsing, and keep it data-only.
- Framework wire protocols are deserializers too. CVE-2025-55182 (December 2025, CVSS 10.0) gave unauthenticated code execution through the React Server Components payload decoder in any app that supports RSC, even one with no Server Functions, and follow-up denial-of-service and source-exposure CVEs continued into 2026. Your own code cannot mitigate decoder bugs: track and patch framework runtimes (`react-server-dom-*`, Next.js, React Router) promptly. Separately, authorize every server function like any endpoint.
- Model files: load ML weights in `safetensors`, not pickle-based formats from untrusted sources.

## XML: XXE and entity expansion

- Disable DTDs or at least external entities and external DTD loading in every parser, including those inside libraries (SAML, SOAP, Office document, SVG, RSS, XLSX importers):
  - Java: `factory.setFeature("http://apache.org/xml/features/disallow-doctype-decl", true)` on `DocumentBuilderFactory` and `SAXParserFactory`; for `XMLInputFactory` set `SUPPORT_DTD` false and `IS_SUPPORTING_EXTERNAL_ENTITIES` false; for `TransformerFactory` and `SchemaFactory` set `ACCESS_EXTERNAL_DTD` and `ACCESS_EXTERNAL_STYLESHEET`/`ACCESS_EXTERNAL_SCHEMA` to `""`.
  - Python: `defusedxml`; with `lxml` use `XMLParser(resolve_entities=False, no_network=True)` (lxml 5 stopped expanding external entities by default but still expands internal ones, so set `resolve_entities=False` explicitly).
  - .NET: `DtdProcessing.Prohibit` and `XmlResolver = null` (defaults are safe since .NET Framework 4.5.2 and in .NET Core; do not re-enable).
  - PHP: libxml 2.9 and later does not load external entities by default; never pass `LIBXML_NOENT` or `LIBXML_DTDLOAD`.
  - Node: avoid `libxmljs` with `noent: true`; prefer parsers without DTD support.
- Entity expansion ("billion laughs") is a denial of service even without external entities; disabling DTDs covers it.
- Blind XXE exfiltrates through out-of-band requests to attacker servers; egress filtering on parsing workers limits it.
- Prefer JSON for new APIs.

## Prototype pollution (JavaScript)

- Merging untrusted JSON into objects (`_.merge`, `$.extend(true, ...)`, `Object.assign` in recursive helpers, `qs`-parsed bodies, path setters like `set(obj, userPath, value)`) can write to `__proto__`, `constructor`, or `prototype`, changing behavior for every object: authorization flags, template options, child process options (leading to RCE).
- Validate input with a schema that rejects unknown keys. Reject `__proto__`, `constructor`, and `prototype` keys in any recursive merge or path setter. Use `Map` or `Object.create(null)` for dictionaries keyed by user input. Keep lodash and similar libraries updated.
- Hardening: `node --disable-proto=delete` (removes only the `__proto__` accessor; `constructor.prototype` paths still work), and `Object.freeze(Object.prototype)` at startup where dependencies allow.
- Client-side prototype pollution leads to DOM XSS through gadget libraries; the same rules apply in front-end code.

## Regular expression denial of service (ReDoS)

- Backtracking engines (JavaScript, Python `re`, Java, .NET, PCRE) can take exponential time on nested quantifiers like `(a+)+$` or alternations with overlap.
- Bound input length before matching. Avoid nested quantifiers. Use linear-time engines for user-supplied or complex patterns (RE2, Rust `regex`, Go `regexp`, .NET `RegexOptions.NonBacktracking`, `re2` bindings) and set match timeouts where supported (.NET `Regex` timeout).
- Never compile user-supplied regular expressions on the server without a linear-time engine and limits.
- Lint for vulnerable patterns (`eslint-plugin-regexp`, `recheck`, Semgrep rules).

## HTTP header, email, and log injection

- Strip or reject CR and LF in any value placed in a response header (`Location`, `Set-Cookie`, `Content-Disposition`) to prevent response splitting; modern frameworks reject them, hand-built headers do not. Encode file names in `Content-Disposition` with RFC 6266 `filename*`.
- Email headers: never place user input in `To`, `Cc`, `Bcc`, or `Subject` without CR/LF validation; use the mail library's structured API.
- `Host` header: do not use the incoming `Host` or `X-Forwarded-Host` to build absolute URLs (password reset links, OAuth callbacks, cache keys). Use configured canonical origins and validate `Host` against an allowlist at the server or proxy.
- Log injection (CWE-117): use structured logging (JSON) so user data cannot forge new entries; encode CR/LF when writing text logs, and render logs safely in log viewers (stored XSS in admin log viewers is a real path).
- Log4Shell-style lookups: never let logging frameworks interpret user data (keep Log4j 2 at a patched version; avoid format strings built from user input in any logger).

## LDAP, XPath, and other interpreters

- LDAP: escape filter values with the library's encoder (RFC 4515), or use parameterized search APIs; bind with a least-privilege account.
- XPath and XQuery: use parameterized (variable-bound) queries.
- CSV and spreadsheet export: neutralize cells starting with `=`, `+`, `-`, `@`, tab, or carriage return.
- PDF and image generators that take HTML (wkhtmltopdf, headless Chrome) become SSRF and local file read engines when given user HTML; sanitize the HTML and isolate the renderer (see files-and-outbound-requests.md).

## Review checks

- Grep the diff for sinks: string-built SQL (`+`, f-strings, template literals, `format` near `SELECT|INSERT|UPDATE|DELETE`), `raw(`, `exec(`, `system(`, `shell=True`, `eval(`, `Function(`, `render_template_string`, `compile(` on templates, `pickle.loads`, `yaml.load(`, `ObjectInputStream`, `unserialize(`, `merge(` on request data, `new RegExp(` with user input.
- Add negative tests per endpoint: object-instead-of-string bodies, quote and comment characters, template arithmetic probes, a DOCTYPE document for XML inputs, `__proto__` keys for JSON merges, and a long pathological string for regex validators.
- Run SAST (Semgrep, CodeQL) with injection rules enabled on every pull request.
