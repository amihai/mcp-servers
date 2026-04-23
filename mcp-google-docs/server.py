#!/usr/bin/env python3
"""MCP Server for Google Docs & Drive API - Read-only operations."""

import json
import os
import re
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from mcp.server.fastmcp import FastMCP

SCOPES = [
    "https://www.googleapis.com/auth/documents.readonly",
    "https://www.googleapis.com/auth/drive.readonly",
]

TOKEN_PATH = os.environ.get(
    "GOOGLE_DOCS_TOKEN_PATH",
    str(Path(__file__).parent / "token.json"),
)
CREDENTIALS_PATH = os.environ.get(
    "GOOGLE_DOCS_CREDENTIALS_PATH",
    str(Path(__file__).parent / "credentials.json"),
)

mcp = FastMCP("google-docs")


def get_google_docs_service():
    """Authenticate and return a Google Docs API service instance."""
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                raise FileNotFoundError(
                    f"credentials.json not found at {CREDENTIALS_PATH}. "
                    "Download it from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())

    return build("docs", "v1", credentials=creds)


def get_google_drive_service():
    """Authenticate and return a Google Drive API service instance."""
    creds = None

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_PATH):
                raise FileNotFoundError(
                    f"credentials.json not found at {CREDENTIALS_PATH}. "
                    "Download it from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_PATH, SCOPES)
            creds = flow.run_local_server(port=0)

        with open(TOKEN_PATH, "w") as token_file:
            token_file.write(creds.to_json())

    return build("drive", "v3", credentials=creds)


def extract_doc_id(doc_id_or_url: str) -> str:
    """Extract document ID from a URL or return as-is if already an ID."""
    match = re.search(r"/document/d/([a-zA-Z0-9-_]+)", doc_id_or_url)
    if match:
        return match.group(1)
    return doc_id_or_url


def extract_text_from_elements(elements: list) -> str:
    """Recursively extract plain text from document structural elements."""
    text = ""
    for element in elements:
        if "paragraph" in element:
            for para_element in element["paragraph"].get("elements", []):
                if "textRun" in para_element:
                    text += para_element["textRun"]["content"]
        elif "table" in element:
            for row in element["table"].get("tableRows", []):
                for cell in row.get("tableCells", []):
                    text += extract_text_from_elements(cell.get("content", []))
        elif "sectionBreak" in element:
            pass
        elif "tableOfContents" in element:
            text += extract_text_from_elements(
                element["tableOfContents"].get("content", [])
            )
    return text


def format_paragraph_style(paragraph: dict) -> str:
    """Return a label for the paragraph's named style."""
    style = paragraph.get("paragraphStyle", {})
    named = style.get("namedStyleType", "NORMAL_TEXT")
    mapping = {
        "HEADING_1": "# ",
        "HEADING_2": "## ",
        "HEADING_3": "### ",
        "HEADING_4": "#### ",
        "HEADING_5": "##### ",
        "HEADING_6": "###### ",
        "TITLE": "# ",
        "SUBTITLE": "## ",
    }
    return mapping.get(named, "")


def extract_markdown_from_elements(elements: list) -> str:
    """Extract text from elements with basic markdown-style heading prefixes."""
    parts: list[str] = []
    for element in elements:
        if "paragraph" in element:
            prefix = format_paragraph_style(element["paragraph"])
            line = ""
            for para_el in element["paragraph"].get("elements", []):
                if "textRun" in para_el:
                    line += para_el["textRun"]["content"]
            stripped = line.rstrip("\n")
            if stripped:
                parts.append(prefix + stripped)
            else:
                parts.append("")
        elif "table" in element:
            for row in element["table"].get("tableRows", []):
                cells = []
                for cell in row.get("tableCells", []):
                    cells.append(
                        extract_text_from_elements(cell.get("content", [])).strip()
                    )
                parts.append("| " + " | ".join(cells) + " |")
        elif "tableOfContents" in element:
            parts.append(
                extract_markdown_from_elements(
                    element["tableOfContents"].get("content", [])
                )
            )
    return "\n".join(parts)


# ---------- MCP Tools ----------


@mcp.tool()
def get_document(document_id: str) -> str:
    """Get the full content of a Google Doc as plain text.

    Args:
        document_id: The Google Doc ID or full URL.
    """
    service = get_google_docs_service()
    doc_id = extract_doc_id(document_id)
    doc = service.documents().get(documentId=doc_id).execute()
    title = doc.get("title", "Untitled")
    body = doc.get("body", {})
    text = extract_text_from_elements(body.get("content", []))
    return f"Title: {title}\n\n{text}"


@mcp.tool()
def get_document_markdown(document_id: str) -> str:
    """Get the content of a Google Doc formatted with markdown headings.

    Args:
        document_id: The Google Doc ID or full URL.
    """
    service = get_google_docs_service()
    doc_id = extract_doc_id(document_id)
    doc = service.documents().get(documentId=doc_id).execute()
    title = doc.get("title", "Untitled")
    body = doc.get("body", {})
    md = extract_markdown_from_elements(body.get("content", []))
    return f"# {title}\n\n{md}"


@mcp.tool()
def get_document_metadata(document_id: str) -> str:
    """Get metadata of a Google Doc (title, locale, revision ID, etc.).

    Args:
        document_id: The Google Doc ID or full URL.
    """
    service = get_google_docs_service()
    doc_id = extract_doc_id(document_id)
    doc = service.documents().get(documentId=doc_id).execute()
    metadata = {
        "documentId": doc.get("documentId"),
        "title": doc.get("title"),
        "revisionId": doc.get("revisionId"),
        "suggestionsViewMode": doc.get("suggestionsViewMode"),
    }
    doc_style = doc.get("documentStyle", {})
    if doc_style:
        page_size = doc_style.get("pageSize", {})
        metadata["pageSize"] = {
            "width": page_size.get("width", {}),
            "height": page_size.get("height", {}),
        }
    return json.dumps(metadata, indent=2)


@mcp.tool()
def get_document_headers_and_footers(document_id: str) -> str:
    """Get all headers and footers from a Google Doc.

    Args:
        document_id: The Google Doc ID or full URL.
    """
    service = get_google_docs_service()
    doc_id = extract_doc_id(document_id)
    doc = service.documents().get(documentId=doc_id).execute()

    result = {"headers": {}, "footers": {}}

    for header_id, header in doc.get("headers", {}).items():
        result["headers"][header_id] = extract_text_from_elements(
            header.get("content", [])
        )

    for footer_id, footer in doc.get("footers", {}).items():
        result["footers"][footer_id] = extract_text_from_elements(
            footer.get("content", [])
        )

    return json.dumps(result, indent=2)


@mcp.tool()
def get_document_comments(document_id: str) -> str:
    """Get all comments from a Google Doc.

    Requires the Drive API scope for comments — uses the Drive comments endpoint.

    Args:
        document_id: The Google Doc ID or full URL.
    """
    creds = None
    drive_scopes = ["https://www.googleapis.com/auth/drive.readonly"]

    if os.path.exists(TOKEN_PATH):
        creds = Credentials.from_authorized_user_file(TOKEN_PATH, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            raise RuntimeError(
                "Not authenticated. Run the server once interactively first."
            )

    # Comments require Drive API
    drive_service = build("drive", "v3", credentials=creds)
    doc_id = extract_doc_id(document_id)

    try:
        comments_response = (
            drive_service.comments()
            .list(fileId=doc_id, fields="comments", includeDeleted=False)
            .execute()
        )
    except Exception as e:
        return f"Could not fetch comments (may need drive.readonly scope): {e}"

    comments = comments_response.get("comments", [])
    if not comments:
        return "No comments found."

    results = []
    for c in comments:
        entry = {
            "author": c.get("author", {}).get("displayName", "Unknown"),
            "content": c.get("content", ""),
            "resolved": c.get("resolved", False),
            "createdTime": c.get("createdTime", ""),
            "quotedContent": c.get("quotedFileContent", {}).get("value", ""),
        }
        replies = []
        for r in c.get("replies", []):
            replies.append(
                {
                    "author": r.get("author", {}).get("displayName", "Unknown"),
                    "content": r.get("content", ""),
                    "createdTime": r.get("createdTime", ""),
                }
            )
        if replies:
            entry["replies"] = replies
        results.append(entry)

    return json.dumps(results, indent=2)


@mcp.tool()
def search_in_document(document_id: str, query: str) -> str:
    """Search for text within a Google Doc and return matching paragraphs.

    Args:
        document_id: The Google Doc ID or full URL.
        query: The text to search for (case-insensitive).
    """
    service = get_google_docs_service()
    doc_id = extract_doc_id(document_id)
    doc = service.documents().get(documentId=doc_id).execute()
    body = doc.get("body", {})

    matches = []
    query_lower = query.lower()

    for element in body.get("content", []):
        if "paragraph" in element:
            text = ""
            for para_el in element["paragraph"].get("elements", []):
                if "textRun" in para_el:
                    text += para_el["textRun"]["content"]
            if query_lower in text.lower():
                matches.append(text.strip())

    if not matches:
        return f"No matches found for '{query}'."

    return f"Found {len(matches)} matching paragraph(s):\n\n" + "\n---\n".join(matches)


@mcp.tool()
def list_named_ranges(document_id: str) -> str:
    """List all named ranges in a Google Doc.

    Args:
        document_id: The Google Doc ID or full URL.
    """
    service = get_google_docs_service()
    doc_id = extract_doc_id(document_id)
    doc = service.documents().get(documentId=doc_id).execute()

    named_ranges = doc.get("namedRanges", {})
    if not named_ranges:
        return "No named ranges found."

    results = {}
    for name, data in named_ranges.items():
        ranges = []
        for nr in data.get("namedRanges", []):
            for r in nr.get("ranges", []):
                ranges.append(
                    {
                        "startIndex": r.get("startIndex"),
                        "endIndex": r.get("endIndex"),
                    }
                )
        results[name] = ranges

    return json.dumps(results, indent=2)


@mcp.tool()
def get_document_structure(document_id: str) -> str:
    """Get the structural outline of a Google Doc (headings and their hierarchy).

    Args:
        document_id: The Google Doc ID or full URL.
    """
    service = get_google_docs_service()
    doc_id = extract_doc_id(document_id)
    doc = service.documents().get(documentId=doc_id).execute()
    body = doc.get("body", {})

    headings = []
    heading_styles = {
        "TITLE": 0,
        "SUBTITLE": 1,
        "HEADING_1": 1,
        "HEADING_2": 2,
        "HEADING_3": 3,
        "HEADING_4": 4,
        "HEADING_5": 5,
        "HEADING_6": 6,
    }

    for element in body.get("content", []):
        if "paragraph" in element:
            style = (
                element["paragraph"]
                .get("paragraphStyle", {})
                .get("namedStyleType", "")
            )
            if style in heading_styles:
                text = ""
                for para_el in element["paragraph"].get("elements", []):
                    if "textRun" in para_el:
                        text += para_el["textRun"]["content"]
                text = text.strip()
                if text:
                    level = heading_styles[style]
                    indent = "  " * level
                    headings.append(f"{indent}- {text}")

    if not headings:
        return "No headings found in the document."

    title = doc.get("title", "Untitled")
    return f"Document: {title}\n\nStructure:\n" + "\n".join(headings)


# ---------- Google Drive Tools ----------


@mcp.tool()
def list_drive_files(
    page_size: int = 50,
    page_token: str = "",
    order_by: str = "modifiedTime desc",
) -> str:
    """List files in Google Drive.

    Args:
        page_size: Number of files to return per page (max 100, default 50).
        page_token: Token for fetching the next page of results (empty for first page).
        order_by: Sort order. Options: 'modifiedTime desc', 'name', 'createdTime desc', etc.
    """
    service = get_google_drive_service()
    page_size = min(page_size, 100)

    params = {
        "pageSize": page_size,
        "fields": "nextPageToken, files(id, name, mimeType, modifiedTime, createdTime, size, webViewLink, parents)",
        "orderBy": order_by,
    }
    if page_token:
        params["pageToken"] = page_token

    results = service.files().list(**params).execute()
    files = results.get("files", [])
    next_token = results.get("nextPageToken", "")

    if not files:
        return "No files found in Drive."

    output_lines = []
    for f in files:
        size = f.get("size", "N/A")
        if size != "N/A":
            size = f"{int(size):,} bytes"
        output_lines.append(
            f"- {f['name']}\n"
            f"  ID: {f['id']}\n"
            f"  Type: {f.get('mimeType', 'unknown')}\n"
            f"  Modified: {f.get('modifiedTime', 'unknown')}\n"
            f"  Size: {size}\n"
            f"  Link: {f.get('webViewLink', 'N/A')}"
        )

    header = f"Found {len(files)} file(s):\n"
    footer = ""
    if next_token:
        footer = f"\n\n--- More results available. Use page_token='{next_token}' to get the next page. ---"

    return header + "\n".join(output_lines) + footer


@mcp.tool()
def search_drive_files(
    query: str,
    page_size: int = 50,
    page_token: str = "",
) -> str:
    """Search for files in Google Drive using a text query.

    Searches file names and content. For advanced queries, use Google Drive query syntax
    (e.g. "name contains 'report'", "mimeType='application/vnd.google-apps.document'",
    "fullText contains 'jenkins'").

    Args:
        query: Search query. Simple text searches file names and content. Supports Drive query syntax.
        page_size: Number of results per page (max 100, default 50).
        page_token: Token for the next page of results.
    """
    service = get_google_drive_service()
    page_size = min(page_size, 100)

    # If the query doesn't look like Drive query syntax, wrap it as a fullText search
    drive_query_keywords = [
        "name", "fullText", "mimeType", "modifiedTime", "createdTime",
        "trashed", "starred", "parents", "owners", "writers", "readers",
        "sharedWithMe", "visibility",
    ]
    is_raw_query = not any(kw in query for kw in drive_query_keywords)
    if is_raw_query:
        escaped = query.replace("\\", "\\\\").replace("'", "\\'")
        q = f"fullText contains '{escaped}'"
    else:
        q = query

    params = {
        "q": q,
        "pageSize": page_size,
        "fields": "nextPageToken, files(id, name, mimeType, modifiedTime, createdTime, size, webViewLink)",
    }
    if page_token:
        params["pageToken"] = page_token

    results = service.files().list(**params).execute()
    files = results.get("files", [])
    next_token = results.get("nextPageToken", "")

    if not files:
        return f"No files found matching '{query}'."

    output_lines = []
    for f in files:
        size = f.get("size", "N/A")
        if size != "N/A":
            size = f"{int(size):,} bytes"
        output_lines.append(
            f"- {f['name']}\n"
            f"  ID: {f['id']}\n"
            f"  Type: {f.get('mimeType', 'unknown')}\n"
            f"  Modified: {f.get('modifiedTime', 'unknown')}\n"
            f"  Size: {size}\n"
            f"  Link: {f.get('webViewLink', 'N/A')}"
        )

    header = f"Found {len(files)} file(s) matching '{query}':\n"
    footer = ""
    if next_token:
        footer = f"\n\n--- More results available. Use page_token='{next_token}' to get the next page. ---"

    return header + "\n".join(output_lines) + footer


@mcp.tool()
def list_folder_contents(
    folder_id: str = "root",
    page_size: int = 50,
    page_token: str = "",
) -> str:
    """List files inside a specific Google Drive folder.

    Args:
        folder_id: The folder ID to list contents of. Use 'root' for the top-level Drive folder.
        page_size: Number of files to return per page (max 100, default 50).
        page_token: Token for fetching the next page of results.
    """
    service = get_google_drive_service()
    page_size = min(page_size, 100)

    q = f"'{folder_id}' in parents and trashed = false"

    params = {
        "q": q,
        "pageSize": page_size,
        "fields": "nextPageToken, files(id, name, mimeType, modifiedTime, createdTime, size, webViewLink)",
        "orderBy": "folder, name",
    }
    if page_token:
        params["pageToken"] = page_token

    results = service.files().list(**params).execute()
    files = results.get("files", [])
    next_token = results.get("nextPageToken", "")

    if not files:
        return f"No files found in folder '{folder_id}'."

    output_lines = []
    for f in files:
        is_folder = f.get("mimeType") == "application/vnd.google-apps.folder"
        icon = "[Folder]" if is_folder else "[File]"
        size = f.get("size", "N/A")
        if size != "N/A":
            size = f"{int(size):,} bytes"
        output_lines.append(
            f"- {icon} {f['name']}\n"
            f"  ID: {f['id']}\n"
            f"  Type: {f.get('mimeType', 'unknown')}\n"
            f"  Modified: {f.get('modifiedTime', 'unknown')}\n"
            f"  Size: {size}\n"
            f"  Link: {f.get('webViewLink', 'N/A')}"
        )

    header = f"Found {len(files)} item(s) in folder:\n"
    footer = ""
    if next_token:
        footer = f"\n\n--- More results available. Use page_token='{next_token}' to get the next page. ---"

    return header + "\n".join(output_lines) + footer


@mcp.tool()
def get_file_metadata(file_id: str) -> str:
    """Get detailed metadata for a specific file in Google Drive.

    Args:
        file_id: The file ID.
    """
    service = get_google_drive_service()
    f = (
        service.files()
        .get(
            fileId=file_id,
            fields="id, name, mimeType, modifiedTime, createdTime, size, webViewLink, description, starred, trashed, parents, owners, lastModifyingUser, shared",
        )
        .execute()
    )

    owners = [o.get("displayName", "Unknown") for o in f.get("owners", [])]
    last_mod_user = f.get("lastModifyingUser", {}).get("displayName", "Unknown")

    return json.dumps(
        {
            "id": f.get("id"),
            "name": f.get("name"),
            "mimeType": f.get("mimeType"),
            "description": f.get("description"),
            "createdTime": f.get("createdTime"),
            "modifiedTime": f.get("modifiedTime"),
            "size": f.get("size"),
            "webViewLink": f.get("webViewLink"),
            "owners": owners,
            "lastModifyingUser": last_mod_user,
            "shared": f.get("shared"),
            "starred": f.get("starred"),
            "trashed": f.get("trashed"),
            "parents": f.get("parents"),
        },
        indent=2,
    )


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "auth":
        print("Starting Google Docs authentication...")
        service = get_google_docs_service()
        print("Authentication successful! token.json has been saved.")
    else:
        mcp.run()
