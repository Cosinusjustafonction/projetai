import asyncio
from school_management.database import user_collection

async def list_users():
    print("Users in DB:")
    async for user in user_collection.find():
        print(f"- {user.get('email')} ({user.get('role')})")

if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(list_users())
