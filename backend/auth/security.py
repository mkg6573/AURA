from datetime import datetime,timedelta,timezone
from jose import jwt,JWTError
from fastapi import Depends,HTTPException
from fastapi.security import OAuth2PasswordBearer


import os
from dotenv import load_dotenv

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/login")

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")


def signing_key() -> str:
    if not SECRET_KEY:
        raise HTTPException(503, "Set SECRET_KEY to enable account sign-in.")
    return SECRET_KEY

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(user_id:int):
    expire = datetime.now(timezone.utc)+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload = {
        "sub":str(user_id),
        "exp":expire
    }

    token = jwt.encode(
        payload,
        signing_key(),
        algorithm=ALGORITHM
    )

    return token

def get_current_user(
        token:str = Depends(oauth2_schema)
):
    try:
        payload = jwt.decode(
            token,
            signing_key(),
            algorithms=[ALGORITHM]
        )
        user_id = payload.get("sub")

        if user_id is None or payload.get("purpose") is not None:
            raise HTTPException(
                status_code=401,
                detail="Invalid token"
            )

        return int(user_id)

    except (JWTError,ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )
    