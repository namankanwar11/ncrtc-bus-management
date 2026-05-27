import asyncio
from app.database import SessionLocal
from app.models import User
from sqlalchemy import select

async def run():
    async with SessionLocal() as db:
        user = (await db.execute(select(User).where(User.username=='vivaan.verma1'))).scalar_one()
        print(f"Type: {type(user.role)}, Value: {user.role}, Is Enum: {user.role == 'driver'}")

asyncio.run(run())
