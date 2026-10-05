from backend.database.connection import engine

try:
    with engine.connect() as connection:
        print("Database connected successfully!")

except Exception as e:
    print("Database connection faild ")
    print(e)