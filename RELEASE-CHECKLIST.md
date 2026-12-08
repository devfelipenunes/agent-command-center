# Before declaring a stable release

- Run `python -m acc.live` against a restricted real Notion integration and a restricted real GitHub token.
- Verify positive and negative access, pagination, expired credentials, API rate limits and real response schemas.
- Verify native SKILL.md installation and trigger recognition on each supported host.
- Add durable session state with authenticated ownership and concurrency controls if required.
- Implement live MCP negotiation, explicit capability mapping and schema checks.
- Add remaining integrations and RAG with ACL filtering, citations and untrusted-content isolation.
- Perform independent security review and cross-host evaluations.
- Confirm naming/license, publish repository and tag only after review.
