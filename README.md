# Agent Command Center

An open-source conversational navigation protocol, Agent Skill and Python read-only reference engine.

**Status:** v0.6.0-alpha.1 — local alpha candidate. The full source distribution is being staged; this initial README is not a release.

The project turns connected workspaces into contextual, numbered menus with explicit commands, project discovery, adaptive action ordering and session navigation. It separates the host skill from a standalone engine and from future RAG and MCP adapters.

The local alpha reported 38 passing automated tests. Authenticated REST smoke tests, native skill installation, live MCP discovery, durable session persistence and independent security review remain pending.

Planned architecture:
- Portable prompt and Agent Skill.
- Python reference engine with Notion and GitHub read-only adapters.
- Contextual menu generation and isolated session state.
- Optional RAG integration using an external, access-controlled vector database.

No personal knowledge base, embeddings, API credentials or private documents belong in this public repository.

Proposed license: MIT.
