# mcp-servers

A collection of [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) servers that expose external APIs as tools for AI assistants such as Claude Code and Cursor.

> 🇷🇴 [Versiunea în limba română](#mcp-servers-română) este mai jos.

---

## Servers in this repo

| Server | Description | Language | Mode |
|--------|-------------|----------|------|
| [mcp-google-docs](mcp-google-docs/) | Read-only access to Google Docs (content, structure, metadata, comments, search) | Python | stdio |

Each server lives in its own subdirectory and ships with its own `README.md`, dependencies, and setup instructions.

## What is MCP?

The Model Context Protocol is an open standard that lets AI assistants talk to external tools and data sources through a uniform interface. An MCP server advertises a set of tools; the AI client (Claude Code, Cursor, Claude Desktop, etc.) calls those tools on the user's behalf.

## Repo layout

```
mcp-servers/
├── README.md                   # this file
└── mcp-google-docs/            # Google Docs read-only MCP server
    ├── server.py
    ├── requirements.txt
    └── README.md
```

## Getting started

1. Pick a server from the table above.
2. Open its folder and follow the `README.md` inside — each server has its own setup (API enablement, OAuth credentials, Python virtualenv, etc.).
3. Register the server in your MCP client (`~/.cursor/mcp.json` for Cursor, `~/.claude/claude_desktop_config.json` for Claude Desktop, or the equivalent for Claude Code).

## Conventions followed by every server in this repo

- **Read-only by default** — no tool mutates external data.
- **Two-mode entry point** — `python server.py auth` runs the interactive auth flow; `python server.py` starts the MCP server over stdio.
- **Environment-variable overrides** — credential and token paths can be relocated via env vars; defaults are relative to the script directory.
- **Accepts IDs or URLs** — tools auto-extract resource IDs from full URLs where it makes sense.
- **Secrets are gitignored** — `credentials.json`, `token.json`, and similar are never committed.

## Contributing a new server

When adding a new MCP server to this repo, create a new subdirectory and follow the conventions above. The [mcp-google-docs/README.md](mcp-google-docs/README.md) contains a reusable prompt (at the bottom of the file) that can regenerate a similarly-structured server for any read-only API.

## License

Released under the [MIT License](LICENSE) — free to use, modify, and redistribute, including for commercial purposes, as long as the copyright notice is preserved.

---

<a id="mcp-servers-română"></a>
# mcp-servers (Română)

O colecție de servere [Model Context Protocol](https://modelcontextprotocol.io/) (MCP) care expun API-uri externe sub formă de unelte pentru asistenți AI precum Claude Code și Cursor.

> 🇬🇧 [English version](#mcp-servers) is above.

---

## Servere din acest repo

| Server | Descriere | Limbaj | Mod |
|--------|-----------|--------|-----|
| [mcp-google-docs](mcp-google-docs/) | Acces doar-citire la Google Docs (conținut, structură, metadate, comentarii, căutare) | Python | stdio |

Fiecare server se află în propriul subdirector și vine cu propriul `README.md`, cu dependențele și instrucțiunile de configurare aferente.

## Ce este MCP?

Model Context Protocol este un standard deschis care permite asistenților AI să comunice cu unelte și surse de date externe printr-o interfață uniformă. Un server MCP expune un set de unelte; clientul AI (Claude Code, Cursor, Claude Desktop etc.) apelează acele unelte în numele utilizatorului.

## Structura repo-ului

```
mcp-servers/
├── README.md                   # fișierul curent
└── mcp-google-docs/            # server MCP doar-citire pentru Google Docs
    ├── server.py
    ├── requirements.txt
    └── README.md
```

## Cum începi

1. Alege un server din tabelul de mai sus.
2. Deschide directorul său și urmează `README.md`-ul intern — fiecare server are propria configurare (activarea API, credențiale OAuth, mediu virtual Python etc.).
3. Înregistrează serverul în clientul tău MCP (`~/.cursor/mcp.json` pentru Cursor, `~/.claude/claude_desktop_config.json` pentru Claude Desktop sau echivalentul pentru Claude Code).

## Convenții respectate de fiecare server din acest repo

- **Doar-citire implicit** — nicio unealtă nu modifică date externe.
- **Punct de intrare cu două moduri** — `python server.py auth` rulează fluxul interactiv de autentificare; `python server.py` pornește serverul MCP prin stdio.
- **Suprascrieri prin variabile de mediu** — căile pentru credențiale și token pot fi mutate prin variabile de mediu; valorile implicite sunt relative la directorul scriptului.
- **Acceptă ID-uri sau URL-uri** — uneltele extrag automat ID-ul resursei dintr-un URL complet acolo unde are sens.
- **Secretele sunt în `.gitignore`** — `credentials.json`, `token.json` și similare nu sunt niciodată comise.

## Cum adaugi un server nou

Când adaugi un server MCP nou în acest repo, creează un subdirector nou și respectă convențiile de mai sus. [mcp-google-docs/README.md](mcp-google-docs/README.md) conține un prompt reutilizabil (la finalul fișierului) care poate regenera un server similar structurat pentru orice API doar-citire.

## Licență

Distribuit sub [Licența MIT](LICENSE) — poate fi folosit, modificat și redistribuit liber, inclusiv în scopuri comerciale, atât timp cât notița de copyright este păstrată.
