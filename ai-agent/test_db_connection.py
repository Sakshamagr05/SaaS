from sqlalchemy import text
from database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT VERSION(), DATABASE()")
        )
        version, database = result.fetchone()

        print("Connected successfully!")
        print("MySQL version:", version)
        print("Database:", database)

except Exception as e:
    print("Database connection failed:", e)