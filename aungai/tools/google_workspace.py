from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from ..config import AppSettings
from ..security import TokenVault
from .base import Tool


class GoogleAuthManager:
    def __init__(self, settings: AppSettings) -> None:
        if not settings.token_encryption_key:
            raise ValueError("TOKEN_ENCRYPTION_KEY must be configured for Google OAuth token encryption.")
        self._settings = settings
        self._vault = TokenVault(settings.google_token_file, settings.token_encryption_key)

    def get_credentials(self) -> Credentials:
        token_payload = self._vault.load_json()
        creds: Credentials | None = None

        if token_payload:
            creds = Credentials.from_authorized_user_info(token_payload, self._settings.oauth_scopes)

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            self._vault.save_json(json.loads(creds.to_json()))
            return creds

        if not creds or not creds.valid:
            secret_file = Path(self._settings.google_client_secrets_file)
            if not secret_file.exists():
                raise FileNotFoundError(
                    f"Google client secret file not found: {self._settings.google_client_secrets_file}"
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(secret_file), self._settings.oauth_scopes)
            creds = flow.run_local_server(port=0)
            self._vault.save_json(json.loads(creds.to_json()))

        return creds


class GoogleSheetsTool(Tool):
    name = "google_sheets"

    def __init__(self, auth: GoogleAuthManager) -> None:
        self._auth = auth

    def run(self, **kwargs: Any) -> dict[str, Any]:
        operation = kwargs.get("operation", "read")
        dry_run = bool(kwargs.get("dry_run", True))
        spreadsheet_id = kwargs.get("spreadsheet_id")
        cell_range = kwargs.get("range")
        values = kwargs.get("values", [])

        if operation in ("update", "append") and dry_run:
            return {
                "mode": "dry-run",
                "operation": operation,
                "spreadsheet_id": spreadsheet_id,
                "range": cell_range,
                "values_preview": values,
            }

        service = build("sheets", "v4", credentials=self._auth.get_credentials())
        sheets = service.spreadsheets()

        if operation == "read":
            result = (
                sheets.values().get(spreadsheetId=spreadsheet_id, range=cell_range).execute()
                if spreadsheet_id and cell_range
                else {"values": []}
            )
            return {"operation": "read", "values": result.get("values", [])}

        if operation == "update":
            result = (
                sheets.values()
                .update(
                    spreadsheetId=spreadsheet_id,
                    range=cell_range,
                    valueInputOption="RAW",
                    body={"values": values},
                )
                .execute()
            )
            return {"operation": "update", "updated": result}

        if operation == "append":
            result = (
                sheets.values()
                .append(
                    spreadsheetId=spreadsheet_id,
                    range=cell_range,
                    valueInputOption="RAW",
                    insertDataOption="INSERT_ROWS",
                    body={"values": values},
                )
                .execute()
            )
            return {"operation": "append", "updated": result}

        raise ValueError(f"Unsupported sheets operation: {operation}")


class GoogleDocsTool(Tool):
    name = "google_docs"

    def __init__(self, auth: GoogleAuthManager) -> None:
        self._auth = auth

    def run(self, **kwargs: Any) -> dict[str, Any]:
        operation = kwargs.get("operation", "create")
        dry_run = bool(kwargs.get("dry_run", True))
        title = kwargs.get("title", "AungAI Report")
        document_id = kwargs.get("document_id")
        requests = kwargs.get("requests", [])

        if operation in ("create", "update") and dry_run:
            return {
                "mode": "dry-run",
                "operation": operation,
                "title": title,
                "document_id": document_id,
                "requests_preview": requests,
            }

        service = build("docs", "v1", credentials=self._auth.get_credentials())
        docs = service.documents()

        if operation == "create":
            created = docs.create(body={"title": title}).execute()
            return {"operation": "create", "document_id": created.get("documentId"), "title": title}

        if operation == "update":
            if not document_id:
                raise ValueError("document_id is required for Docs update operation.")
            result = docs.batchUpdate(documentId=document_id, body={"requests": requests}).execute()
            return {"operation": "update", "result": result}

        raise ValueError(f"Unsupported docs operation: {operation}")

