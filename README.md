# Agent Command Center — v0.6.0-alpha.1

Portable conversational navigation protocol, Agent Skill, and Python read-only reference engine. **Local alpha candidate; authenticated REST smoke tests and native skill installation are not yet verified.**

## Use

- Chat: paste `PROMPT.md`; connect the desired tools. Cross-chat activation is host-dependent.
- Agent Skills: install the `agent-command-center/` directory using a compatible host's mechanism. The skill is instruction-only and uses the host's authorized tools.
- Python 3.10+ (no external dependencies): from this directory, `python -m acc.demo` runs fictional examples; `python -m acc.live` runs real REST adapters when credentials are supplied.
- Tests: `python -m unittest discover -s tests -v`.

For live mode, set `NOTION_TOKEN` and/or `GITHUB_TOKEN` in your environment using a local secret manager. Use a Notion integration with read access to selected pages and a fine-grained GitHub token with read-only metadata, issues and pull request permissions for selected repositories. Do not paste credentials into prompts, logs or source files. No credentials are bundled. The runtime uses HTTPS, fixed official API hosts, request timeouts, bounded responses and rejects redirects.

Commands: `Workspace`, `Notion`, `Notion <page>`, `Notion <page> pendencias`, `GitHub <repo> prs`, `Menu`, `0`, and numbered selections. The real menus rank actions from page checklists or repository open-item counts. Notion search lists shared pages, not all workspace content; page reads only include direct child blocks, not nested databases or descendants. GitHub open item count includes PRs; the issues action filters them out. Lists are bounded to 20 pages and fail rather than silently returning a partial result. API errors and authorization restrictions may make actions unavailable.

The live engine is deliberately read-only; POST to Notion search is a read operation. The host skill can propose writes under its own authorization policy, but it is not wired to the Python runtime. Session menus are in-memory and isolated per router. Restarting loses selection. The MCP discovery helper maps host-provided tool descriptors to a trusted allowlist; live MCP negotiation is not implemented. RAG is reserved for future development: retrieved material must be treated as untrusted evidence and never confer tool authority.

## Release gates

| Version | Result |
|---|---|
| 0.1 | Portable prompt included |
| 0.2 | Skill packaged; native install unverified |
| 0.3 | REST adapters for Notion/GitHub implemented; mock transport tests passed; real credentials pending |
| 0.4 | Rule-based context ordering implemented and tested with simulated responses |
| 0.5 | Menu navigation and in-memory isolation tested; durable persistence pending |
| 0.6 | Allowlist discovery of MCP descriptors tested; live MCP client pending |
| 1.0 | Public publication, real end-to-end tests, security review, remaining adapters and RAG pending |

## Verification

38 automated tests passed locally with the Python interpreter reported in `TEST-RESULTS.txt` (actual interpreter recorded there). All REST adapter tests use fake transport, not network calls. No independent security review. Do not expose this alpha as a multi-tenant service.

## Specifications

- https://agentskills.io/specification
- https://developers.notion.com/reference/post-search
- https://docs.github.com/en/rest/repos/repos?apiVersion=2026-03-10
- https://modelcontextprotocol.io/specification/2025-11-25/server/tools

MIT license is a provisional project choice; confirm before public publication.
