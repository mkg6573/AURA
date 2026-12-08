
import json
import os
from datetime import datetime, timedelta

import httplib2
from fastapi import HTTPException
from google_auth_httplib2 import AuthorizedHttp
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from dotenv import load_dotenv

from backend.auth.google_token_encryption import decrypt_token
from backend.models.google_calendar_connection import GoogleCalendarConnection

load_dotenv()

CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")

SCOPES = [
    "https://www.googleapis.com/auth/calendar.events"
]


def get_google_oauth_flow(state=None):
    client_config = {
        "web": {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [REDIRECT_URI],
        }
    }

    return Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI,
        state=state,
    )


def get_google_calendar_service(credentials):
    return build(
        "calendar",
        "v3",
        http=AuthorizedHttp(credentials, http=httplib2.Http(timeout=15)),
    )


def calendar_enabled() -> bool:
    return bool(CLIENT_ID and CLIENT_SECRET and REDIRECT_URI and os.getenv("GOOGLE_TOKEN_ENCRYPTION_KEY"))


def sync_calendar_event(
    connection: GoogleCalendarConnection,
    event_id: str,
    title: str,
    description: str,
    start: datetime,
    minutes: int,
    time_zone: str,
) -> str:
    body = {
        "summary": title,
        "description": description,
        "start": {"dateTime": start.isoformat(), "timeZone": time_zone},
        "end": {"dateTime": (start + timedelta(minutes=minutes)).isoformat(), "timeZone": time_zone},
    }
    try:
        credentials = Credentials.from_authorized_user_info(
            json.loads(decrypt_token(connection.encrypted_credentials)), scopes=SCOPES
        )
        with get_google_calendar_service(credentials) as service:
            events = service.events()
            patch = events.patch(calendarId=connection.calendar_id, eventId=event_id, body=body)
            try:
                event = patch.execute()
            except HttpError as missing:
                if missing.resp.status != 404:
                    raise
                try:
                    event = events.insert(
                        calendarId=connection.calendar_id, body={**body, "id": event_id}
                    ).execute()
                except HttpError as duplicate:
                    if duplicate.resp.status != 409:
                        raise
                    event = patch.execute()
        return event.get("htmlLink") or "https://calendar.google.com"
    except Exception:
        raise HTTPException(502, "Could not sync with Google Calendar. Check the connection or reconnect.") from None
