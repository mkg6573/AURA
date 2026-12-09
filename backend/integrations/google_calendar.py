import os
from pathlib import Path

from fastapi import HTTPException
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from dotenv import load_dotenv


# Load backend/.env explicitly.
BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")


CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI")


SCOPES = [
    "https://www.googleapis.com/auth/calendar.events"
]


def validate_google_config():

    config = {
        "GOOGLE_CLIENT_ID": CLIENT_ID,
        "GOOGLE_CLIENT_SECRET": CLIENT_SECRET,
        "GOOGLE_REDIRECT_URI": REDIRECT_URI,
    }

    missing = [
        name
        for name, value in config.items()
        if not value or not value.strip()
    ]

    if missing:
        raise HTTPException(
            status_code=503,
            detail=(
                "Google Calendar configuration is incomplete: "
                + ", ".join(missing)
            ),
        )


def get_google_oauth_flow(
    state=None,
    code_verifier=None,
):

    validate_google_config()

    client_config = {
        "web": {
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "auth_uri": (
                "https://accounts.google.com/o/oauth2/auth"
            ),
            "token_uri": (
                "https://oauth2.googleapis.com/token"
            ),
            "redirect_uris": [REDIRECT_URI],
        }
    }

    return Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=REDIRECT_URI,
        state=state,
        code_verifier=code_verifier,
        autogenerate_code_verifier=False,
    )


def get_google_calendar_service(credentials):

    return build(
        "calendar",
        "v3",
        credentials=credentials,
    )