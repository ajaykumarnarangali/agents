import asyncpg
import os
from dotenv import load_dotenv

load_dotenv()

pool = None

async def connect_db():
    global pool

    pool = await asyncpg.create_pool(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

async def close_db():
    await pool.close()