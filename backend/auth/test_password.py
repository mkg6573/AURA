from backend.database.user_repository import hash_password, verify_password

password = "mypassword123"

hashed = hash_password(password)

print("Original:", password)
print("Hashed:", hashed)
print("Verified:", verify_password(password, hashed))