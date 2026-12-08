# Integration guide

Discover actual host tools before use. These are capability examples, not tool names or permissions.

| Provider | Entities | Read capabilities | Changes (explicit authorization) |
|---|---|---|---|
| Notion | pages, databases, projects | search, read, status, pending, roadmap | create/update pages |
| GitHub | repositories | search, PRs, issues, CI, releases | create/update issues, branches, PRs |
| Gmail | threads | search, unread, summaries | draft, send, archive |
| Calendar | calendars, events | upcoming events, availability | create, update, cancel |
| Drive | files, folders | search, read, revisions | create, update, share |
| Vercel | projects | deployments, build logs, status | deploy, promote, rollback |
| MCP | server-scoped resources | discovered allowed tools | only explicitly approved scoped actions |

For MCP, use host-supported capability negotiation and tools/list (including pagination); never connect to unknown servers or classify a tool as safe based only on its name or annotations. Use a trusted host-maintained mapping for effects and scopes. No discovery implies permission to execute. Distinguish provider unavailable from an empty result.
