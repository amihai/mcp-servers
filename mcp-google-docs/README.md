# MCP Google Docs Server (Read-Only)

An MCP (Model Context Protocol) server that provides read-only access to Google Docs.

## Available Tools

| Tool | Description |
|------|-------------|
| `get_document` | Get full document content as plain text |
| `get_document_markdown` | Get document content with markdown headings |
| `get_document_metadata` | Get document metadata (title, revision, page size) |
| `get_document_structure` | Get heading outline / table of contents |
| `get_document_headers_and_footers` | Get all headers and footers |
| `get_document_comments` | Get all comments and replies |
| `search_in_document` | Search for text and return matching paragraphs |
| `list_named_ranges` | List all named ranges in the document |

All tools accept a `document_id` parameter which can be either a Google Doc ID or a full URL.

## Setup

### 1. Create a Google Cloud Project & Enable the API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or select an existing one)
3. Navigate to **APIs & Services > Library**
4. Search for and enable **Google Docs API**
5. (Optional) Also enable **Google Drive API** if you want the `get_document_comments` tool to work

### 2. Create OAuth 2.0 Credentials

1. Go to **APIs & Services > Credentials**
2. Click **+ CREATE CREDENTIALS > OAuth client ID**
3. If prompted, configure the **OAuth consent screen** first:
   - Choose **External** (or Internal if using Google Workspace)
   - Fill in the app name (e.g., "MCP Google Docs")
   - Add the scope: `https://www.googleapis.com/auth/documents.readonly`
   - (Optional) Add `https://www.googleapis.com/auth/drive.readonly` for comments
   - Complete the wizard and save
4. **Add yourself as a test user** (required while the app is in "Testing" status):
   - Go to **APIs & Services > OAuth consent screen**
   - Look for the **Audience** tab/section and add your Gmail address under test users
   - If you don't see "Test users" directly, click **Edit App** and scroll through the wizard steps — the test users step is usually step 3 or 4
   - Add your Gmail address and save
   - Without this step you will get a `403: access_denied` error saying "The app is currently being tested and can only be accessed by developer-approved testers"
5. Back in Credentials, create an **OAuth client ID**:
   - Application type: **Desktop app**
   - Name: anything (e.g., "MCP Google Docs Desktop")
6. Click **Download JSON** and save the file as `credentials.json` in the `mcp-google-docs/` directory

### 3. Install Dependencies

```bash
cd mcp-google-docs
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Authenticate (First Run)

Run the auth command to complete the OAuth flow:

```bash
python server.py auth
```

This will open a browser window asking you to sign in with your Google account and grant read-only access. After authorization, a `token.json` file is saved locally so you won't need to re-authenticate.

> **Note:** Running `python server.py` without `auth` starts the MCP server (stdio mode) — it won't open a browser. Always use `python server.py auth` first to authenticate.
>
> If running on a headless server, you'll need to generate `token.json` on a machine with a browser first, then copy it over.

### 5. Configure in Cursor

Add the following to your Cursor MCP settings file.

**macOS:** `~/.cursor/mcp.json`
**Linux:** `~/.cursor/mcp.json`

```json
{
  "mcpServers": {
    "google-docs": {
      "command": "/ABSOLUTE/PATH/TO/mcp-google-docs/.venv/bin/python",
      "args": ["/ABSOLUTE/PATH/TO/mcp-google-docs/server.py"],
      "env": {}
    }
  }
}
```

Replace `/ABSOLUTE/PATH/TO/` with the actual path to this directory.

You can also override the credentials/token paths via environment variables:

```json
{
  "mcpServers": {
    "google-docs": {
      "command": "/ABSOLUTE/PATH/TO/mcp-google-docs/.venv/bin/python",
      "args": ["/ABSOLUTE/PATH/TO/mcp-google-docs/server.py"],
      "env": {
        "GOOGLE_DOCS_CREDENTIALS_PATH": "/path/to/credentials.json",
        "GOOGLE_DOCS_TOKEN_PATH": "/path/to/token.json"
      }
    }
  }
}
```

### 6. Configure in Claude Code

Add to `~/.claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "google-docs": {
      "command": "/ABSOLUTE/PATH/TO/mcp-google-docs/.venv/bin/python",
      "args": ["/ABSOLUTE/PATH/TO/mcp-google-docs/server.py"]
    }
  }
}
```

## Usage Examples

Once configured, you can ask your AI assistant things like:

- "Read the document at https://docs.google.com/document/d/abc123/edit"
- "Get the outline of document abc123"
- "Search for 'deadline' in document abc123"
- "Show me the comments on this doc: https://docs.google.com/document/d/abc123"

## File Structure

```
mcp-google-docs/
├── server.py           # MCP server implementation
├── requirements.txt    # Python dependencies
├── credentials.json    # OAuth client credentials (you create this)
├── token.json          # Auto-generated after first auth
└── README.md           # This file
```

## Security Notes

- `credentials.json` and `token.json` contain sensitive data — do not commit them to version control
- The server only requests `documents.readonly` scope — it cannot modify your documents
- Tokens are stored locally and refreshed automatically when expired

## Created with Claude Code

This MCP server was created entirely by **Claude Code** (Claude Opus 4.6, 1M context) — Anthropic's official CLI agent for software engineering — on 2026-03-29. No code was written manually. The conversation included two corrections during development:

1. **`FastMCP` constructor fix** — the initial code passed `description=` as a keyword argument, which is not supported in the current version of `mcp[cli]`. Removed the argument.
2. **Auth flow separation** — running `python server.py` starts the MCP server in stdio mode (no browser, no output). A separate `python server.py auth` subcommand was added so users can complete the OAuth flow interactively before configuring the MCP server.

### Full Prompt to Recreate

The following single prompt can be used with Claude Code to regenerate this project from scratch:

```
Create an MCP server that wraps [API_NAME]'s API (read-only operations only) as a
Python script in a subfolder. Use the official API documentation as reference:
[API_DOCUMENTATION_URL]

Requirements:
- Use the mcp[cli] Python SDK with FastMCP (do NOT pass "description" to the FastMCP
  constructor — it is not a supported parameter).
- Only perform read-only operations — this server must not modify any data.
- Support configuring all secrets, tokens, and credentials via environment variables
  with defaults relative to the script directory.
- The script should support two modes:
  - "python server.py auth" — runs any required authentication flow interactively
    (e.g., OAuth browser flow, API key prompt, token generation) and persists the
    credentials locally
  - "python server.py" (no args) — starts the MCP server in stdio mode
- Implement MCP tools that cover all useful read operations from the API. Accept both
  resource IDs and full URLs where applicable (auto-extract IDs from URLs).
- Include a .gitignore for secrets, tokens, and build artifacts.
- Include a requirements.txt with pinned minimum versions.
- Include a README.md with:
  - Tool reference table
  - Full setup guide covering every step from account/project creation to a working
    MCP server — including API enablement, credential generation, authentication
    setup, and any common pitfalls (permission errors, test user requirements, scope
    configuration, etc.)
  - Install steps (venv + pip), auth step, and MCP configuration for Cursor and
    Claude Code with env var overrides
  - Usage examples, file structure, and security notes
```
