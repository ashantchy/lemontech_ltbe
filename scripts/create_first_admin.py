import asyncio
import os
import certifi

from datetime import datetime, timezone
from getpass import getpass

from pymongo import AsyncMongoClient
from pymongo.errors import DuplicateKeyError

from lib.apps.config.settings import settings
from lib.apps.adapters.security.password import hash_password


async def main():

    email = input("Admin email: ").strip().lower()
    name = input("Admin name: ").strip()

    password = getpass("Admin password (minimum 12 characters): ")
    confirm_password = getpass("Confirm password: ")

    if len(password) < 12:
        print("Password must contain at least 12 characters.")
        return

    if password != confirm_password:
        print("Passwords do not match.")
        return

    client = AsyncMongoClient(
        settings.MONGO_URI,
        tlsCAFile=certifi.where(),
    )

    try:
        database = client[settings.DATABASE_NAME]
        admins = database["admins"]

        await admins.create_index("email", unique=True)

        existing = await admins.find_one({})

        if existing:
            print("An administrator already exists. Bootstrap stopped.")
            return

        await admins.insert_one({
            "name": name,
            "email": email,
            "password_hash": hash_password(password),
            "role": "admin",
            "is_active": True,
            "created_at": datetime.now(timezone.utc)
        })

        print("First administrator created successfully.")

    except DuplicateKeyError:
        print("This email is already registered.")

    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())