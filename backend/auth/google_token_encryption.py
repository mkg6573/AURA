import os

from cryptography.fernet import Fernet
from dotenv import load_dotenv

load_dotenv()


def get_fernet():
    key = os.getenv("GOOGLE_TOKEN_ENCRYPTION_KEY")

    if not key:
        raise RuntimeError(
            "GOOGLE_TOKEN_ENCRYPTION_KEY is not configured"
        )

    return Fernet(key.encode())


def encrypt_token(token: str) -> str:
    fernet = get_fernet()

    encrypted = fernet.encrypt(token.encode())

    return encrypted.decode()


def decrypt_token(encrypted_token: str) -> str:
    fernet = get_fernet()

    decrypted = fernet.decrypt(
        encrypted_token.encode()
    )

    return decrypted.decode()