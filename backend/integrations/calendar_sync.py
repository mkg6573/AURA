import hashlib
import json

from datetime import timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google.auth.exceptions import RefreshError
from googleapiclient.errors import HttpError

from backend.auth.google_token_encryption import (
    encrypt_token,
    decrypt_token,
)

from backend.models.google_calendar_connection import (
    GoogleCalendarConnection,
)

from backend.models.task import Task

from backend.integrations.google_calendar import (
    get_google_calendar_service,
    SCOPES,
)


IST = ZoneInfo("Asia/Kolkata")


# ==========================================
# Normalize datetime to Indian timezone
# ==========================================

def normalize_ist(value):

    if value.tzinfo is None:
        return value.replace(tzinfo=IST)

    return value.astimezone(IST)


# ==========================================
# Generate deterministic event ID
# ==========================================

def generate_event_id(user_id: int, task_id: int):

    value = f"aura-user-{user_id}-task-{task_id}"

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


# ==========================================
# Load Google Calendar credentials
# ==========================================

def get_user_calendar_service(user_id: int, db):

    connection = db.query(
        GoogleCalendarConnection
    ).filter(
        GoogleCalendarConnection.user_id == user_id
    ).first()

    if connection is None:

        raise HTTPException(
            status_code=409,
            detail="Google Calendar is not connected",
        )

    decrypted_credentials = decrypt_token(
        connection.encrypted_credentials
    )

    credentials = Credentials.from_authorized_user_info(
        json.loads(decrypted_credentials),
        scopes=SCOPES,
    )

    if not credentials.valid:

        if not credentials.refresh_token:

            raise HTTPException(
                status_code=409,
                detail="Please reconnect Google Calendar",
            )

        try:

            credentials.refresh(Request())

        except RefreshError as error:

            raise HTTPException(
                status_code=409,
                detail=(
                    "Google Calendar authorization expired. "
                    "Please reconnect your account."
                ),
            ) from error

        connection.encrypted_credentials = encrypt_token(
            credentials.to_json()
        )

        db.commit()

    service = get_google_calendar_service(credentials)

    return service, connection.calendar_id


# ==========================================
# Synchronize one scheduled task
# ==========================================

def sync_task_to_calendar(
    task_id: int,
    user_id: int,
    db,
):

    task = db.query(Task).filter(
        Task.id == task_id,
        Task.user_id == user_id,
    ).first()

    if task is None:

        raise HTTPException(
            status_code=404,
            detail="Task not found",
        )

    if task.status not in ("pending", "in_progress"):

        raise HTTPException(
            status_code=409,
            detail="Only active tasks can be synchronized",
        )

    if task.scheduled_at is None:

        raise HTTPException(
            status_code=422,
            detail="Task has not been scheduled",
        )

    duration = task.duration_minutes

    if duration is None or duration <= 0:

        raise HTTPException(
            status_code=422,
            detail="Task does not have a valid duration",
        )

    start_time = normalize_ist(task.scheduled_at)

    end_time = start_time + timedelta(
        minutes=duration
    )

    event_id = generate_event_id(
        user_id,
        task_id,
    )

    service, calendar_id = get_user_calendar_service(
        user_id,
        db,
    )

    event_body = {
        "id": event_id,

        "summary": f"AURA: {task.title}",

        "description": (
            f"{task.description or ''}\n\n"
            f"AURA Task ID: {task.id}\n"
            f"Priority: {task.priority}\n"
            f"Difficulty: {task.difficulty}"
        ),

        "start": {
            "dateTime": start_time.isoformat(),
            "timeZone": "Asia/Kolkata",
        },

        "end": {
            "dateTime": end_time.isoformat(),
            "timeZone": "Asia/Kolkata",
        },

        "extendedProperties": {
            "private": {
                "aura_task_id": str(task.id),
                "aura_user_id": str(user_id),
            }
        },
    }

    try:

        try:

            event = service.events().insert(
                calendarId=calendar_id,
                body=event_body,
            ).execute()

            sync_status = "created"

        except HttpError as error:

            if error.resp.status != 409:
                raise

            # Event already exists.
            # Update it instead of creating a duplicate.

            event = service.events().patch(
                calendarId=calendar_id,
                eventId=event_id,
                body={
                    key: value
                    for key, value in event_body.items()
                    if key != "id"
                },
            ).execute()

            sync_status = "updated"

    except HttpError as error:

        if error.resp.status == 401:

            raise HTTPException(
                status_code=409,
                detail="Please reconnect Google Calendar",
            ) from error

        raise HTTPException(
            status_code=502,
            detail="Google Calendar synchronization failed",
        ) from error

    return {
        "message": "Task synchronized with Google Calendar",
        "task_id": task.id,
        "event_id": event["id"],
        "sync_status": sync_status,
        "calendar_id": calendar_id,
        "event_link": event.get("htmlLink"),
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "duration_minutes": duration,
        "timezone": "Asia/Kolkata",
    }