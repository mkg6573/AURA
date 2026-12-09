import base64
import hashlib
import hmac
import secrets
import logging

from datetime import datetime, timedelta, timezone
from backend.integrations.calendar_sync import (
    sync_task_to_calendar,
)
from fastapi import APIRouter, Depends, HTTPException, Request
from jose import jwt, JWTError

from backend.auth.security import (
    get_current_user,
    SECRET_KEY,
    ALGORITHM,
)

from backend.auth.google_token_encryption import encrypt_token

from backend.database.connection import SessionLocal

from backend.models.google_calendar_connection import (
    GoogleCalendarConnection,
)

from backend.integrations.google_calendar import (
    get_google_oauth_flow,
)


router = APIRouter(
    prefix="/auth/google",
    tags=["Google Calendar"],
)


# ==========================================
# OAuth state generation
# ==========================================

def create_oauth_state(user_id: int) -> str:

    expire = datetime.now(timezone.utc) + timedelta(minutes=10)

    payload = {
        "sub": str(user_id),
        "purpose": "google_calendar",
        "nonce": secrets.token_urlsafe(32),
        "exp": expire,
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )


# ==========================================
# OAuth state validation
# ==========================================

def validate_oauth_state(state: str) -> int:

    try:

        payload = jwt.decode(
            state,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        if (
            payload.get("purpose") != "google_calendar"
            or not payload.get("nonce")
        ):
            raise HTTPException(
                status_code=400,
                detail="Invalid OAuth state",
            )

        return int(payload["sub"])

    except (JWTError, ValueError, KeyError):

        raise HTTPException(
            status_code=400,
            detail="Invalid or expired OAuth state",
        )


# ==========================================
# Secure PKCE verifier
# ==========================================

def create_pkce_verifier(state: str) -> str:

    digest = hmac.new(
        SECRET_KEY.encode("utf-8"),
        f"google-calendar-pkce:{state}".encode("utf-8"),
        hashlib.sha256,
    ).digest()

    return base64.urlsafe_b64encode(
        digest
    ).decode("utf-8").rstrip("=")


# ==========================================
# Connect Google Calendar
# ==========================================

@router.get("/connect")
def connect_google_calendar(
    current_user_id: int = Depends(get_current_user),
):

    state = create_oauth_state(current_user_id)

    code_verifier = create_pkce_verifier(state)

    flow = get_google_oauth_flow(
        state=state,
        code_verifier=code_verifier,
    )

    authorization_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )

    return {
        "authorization_url": authorization_url
    }


# ==========================================
# Google OAuth callback
# ==========================================

@router.get("/callback")
def google_calendar_callback(
    request: Request,
):

    state = request.query_params.get("state")

    if not state:
        raise HTTPException(
            status_code=400,
            detail="Missing OAuth state",
        )

    user_id = validate_oauth_state(state)

    if request.query_params.get("error"):
        raise HTTPException(
            status_code=400,
            detail="Google authorization was denied",
        )

    code = request.query_params.get("code")

    if not code:
        raise HTTPException(
            status_code=400,
            detail="Missing Google authorization code",
        )

    code_verifier = create_pkce_verifier(state)

    db = SessionLocal()

    try:

        flow = get_google_oauth_flow(
            state=state,
            code_verifier=code_verifier,
        )

        flow.fetch_token(code=code)

        credentials = flow.credentials

        if not credentials.refresh_token:
            raise HTTPException(
                status_code=400,
                detail=(
                    "Google did not provide a refresh token. "
                    "Please reconnect and grant permission."
                ),
            )

        encrypted_credentials = encrypt_token(
            credentials.to_json()
        )

        connection = db.query(
            GoogleCalendarConnection
        ).filter(
            GoogleCalendarConnection.user_id == user_id
        ).first()

        if connection:

            connection.encrypted_credentials = (
                encrypted_credentials
            )

        else:

            connection = GoogleCalendarConnection(
                user_id=user_id,
                encrypted_credentials=encrypted_credentials,
                calendar_id="primary",
            )

            db.add(connection)

        db.commit()

        return {
            "message": "Google Calendar connected successfully",
            "user_id": user_id,
            "calendar_id": "primary",
        }

    except HTTPException:

        db.rollback()
        raise

    except Exception as error:

        db.rollback()

        logging.error(
            "Google Calendar OAuth callback failed: %s",
            type(error).__name__,
        )

        raise HTTPException(
            status_code=400,
            detail="Google Calendar authorization failed",
        ) from error

    finally:

        db.close()


# ==========================================
# Google Calendar connection status
# ==========================================

@router.get("/status")
def google_calendar_status(
    current_user_id: int = Depends(get_current_user),
):

    db = SessionLocal()

    try:

        connection = db.query(
            GoogleCalendarConnection
        ).filter(
            GoogleCalendarConnection.user_id == current_user_id
        ).first()

        return {
            "connected": connection is not None,
            "calendar_id": (
                connection.calendar_id
                if connection else None
            ),
        }

    finally:

        db.close()


# ==========================================
# Disconnect Google Calendar
# ==========================================

@router.delete("/disconnect")
def disconnect_google_calendar(
    current_user_id: int = Depends(get_current_user),
):

    db = SessionLocal()

    try:

        connection = db.query(
            GoogleCalendarConnection
        ).filter(
            GoogleCalendarConnection.user_id == current_user_id
        ).first()

        if connection is None:

            raise HTTPException(
                status_code=404,
                detail="Google Calendar is not connected",
            )

        db.delete(connection)
        db.commit()

        return {
            "message": "Google Calendar disconnected successfully"
        }

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()

# ==========================================
# Synchronize scheduled task to Calendar
# ==========================================

@router.post("/sync/{task_id}")
def sync_google_calendar_task(
    task_id: int,
    current_user_id: int = Depends(get_current_user),
):

    db = SessionLocal()

    try:

        return sync_task_to_calendar(
            task_id=task_id,
            user_id=current_user_id,
            db=db,
        )

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()