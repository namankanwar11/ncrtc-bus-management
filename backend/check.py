import asyncio
from app.database import SessionLocal
from app.models import User
from sqlalchemy import select
from app.models.user import UserRole

async def run():
    async with SessionLocal() as db:
        user = (await db.execute(select(User).where(User.username=='vivaan.verma1'))).scalar_one()
        print(f"Type: {type(user.role)}, Value: '{user.role}', IsEnum: {isinstance(user.role, UserRole)}")
        print(f"Checks: {user.role == UserRole.DRIVER}, {user.role in [UserRole.DRIVER]}")

asyncio.run(run())
