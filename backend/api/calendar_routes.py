import os
from datetime import datetime, timedelta, timezone
from urllib.parse import urlencode

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import RedirectResponse
from jose import JWTError, jwt
from pydantic import BaseModel, Field
from sqlalchemy import select

from backend.auth.google_token_encryption import encrypt_token
from backend.auth.security import ALGORITHM, get_current_user, signing_key
from backend.database.connection import SessionLocal
from backend.integrations.google_calendar import calendar_enabled, get_google_oauth_flow
from backend.models.google_calendar_connection import GoogleCalendarConnection
from backend.models.user import User

router = APIRouter(prefix="/auth/google", tags=["Google Calendar"])


class OAuthGrant(BaseModel):
    code: str = Field(min_length=1, max_length=2048)
    state: str = Field(min_length=1, max_length=2048)


def create_oauth_state(user_id: int) -> str:
    return jwt.encode(
        {"sub": str(user_id), "purpose": "google_calendar",
         "exp": datetime.now(timezone.utc) + timedelta(minutes=10)},
        signing_key(), algorithm=ALGORITHM,
    )


def validate_oauth_state(state: str) -> int:
    try:
        payload = jwt.decode(state, signing_key(), algorithms=[ALGORITHM])
        if payload.get("purpose") != "google_calendar":
            raise ValueError
        return int(payload["sub"])
    except (JWTError, ValueError, KeyError):
        raise HTTPException(400, "Invalid or expired Google Calendar connection request.") from None


@router.get("/connect")
def connect_google_calendar(user_id: int = Depends(get_current_user)):
    if not calendar_enabled():
        raise HTTPException(503, "Google Calendar has not been configured.")
    flow = get_google_oauth_flow(state=create_oauth_state(user_id))
    authorization_url, _ = flow.authorization_url(
        access_type="offline", include_granted_scopes="true", prompt="consent",
    )
    return {"authorization_url": authorization_url}


@router.get("/callback")
def google_calendar_callback(
    state: str | None = Query(None, max_length=2048),
    code: str | None = Query(None, max_length=2048),
    error: str | None = None,
):
    # The browser must finish the exchange with its own AURA bearer token.
    frontend = os.getenv("AURA_FRONTEND_URL", "http://127.0.0.1:5173").rstrip("/")
    values = {"calendar": "denied"}
    if state and code and not error:
        values = {"calendar": "finish", "code": code, "state": state}
    return RedirectResponse(
        f"{frontend}/#{urlencode(values)}",
        status_code=303,
        headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"},
    )


@router.post("/finish")
def finish_google_calendar(grant: OAuthGrant, user_id: int = Depends(get_current_user)):
    if not calendar_enabled():
        raise HTTPException(503, "Google Calendar has not been configured.")
    if validate_oauth_state(grant.state) != user_id:
        raise HTTPException(403, "Sign in to the AURA account that started the connection.")
    try:
        flow = get_google_oauth_flow(state=grant.state)
        flow.fetch_token(code=grant.code, timeout=12)
        credentials = flow.credentials
        if not credentials.refresh_token:
            raise HTTPException(400, "Reconnect Google Calendar and grant offline access.")
        encrypted_credentials = encrypt_token(credentials.to_json())
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(400, "Google Calendar authorization failed. Start the connection again.") from None

    with SessionLocal() as db:
        if db.scalar(select(User.id).where(User.id == user_id).with_for_update()) is None:
            raise HTTPException(401, "Sign in again to connect Google Calendar.")
        connection = db.scalar(
            select(GoogleCalendarConnection).where(GoogleCalendarConnection.user_id == user_id)
        )
        if connection is None:
            connection = GoogleCalendarConnection(user_id=user_id, calendar_id="primary")
            db.add(connection)
        connection.encrypted_credentials = encrypted_credentials
        db.commit()
    return {"connected": True, "calendar_id": "primary"}


@router.get("/status")
def google_calendar_status(user_id: int = Depends(get_current_user)):
    with SessionLocal() as db:
        calendar_id = db.scalar(
            select(GoogleCalendarConnection.calendar_id).where(GoogleCalendarConnection.user_id == user_id)
        ) if calendar_enabled() else None
    return {"connected": calendar_id is not None, "calendar_id": calendar_id}


@router.delete("/disconnect")
def disconnect_google_calendar(user_id: int = Depends(get_current_user)):
    with SessionLocal() as db:
        db.scalar(select(User.id).where(User.id == user_id).with_for_update())
        connection = db.scalar(
            select(GoogleCalendarConnection).where(GoogleCalendarConnection.user_id == user_id)
        )
        if connection is not None:
            db.delete(connection)
            db.commit()
    return {"connected": False}
