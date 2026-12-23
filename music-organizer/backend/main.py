import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from dotenv import load_dotenv
import uvicorn

from api.routes.folder_router import router as folder_router
from api.routes.song_router import router as song_router
from database.connection import connect_db, close_db

load_dotenv()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await connect_db()
        print("Database connected successfully")

        yield

    except Exception as e:
        print(f"Application error: {e}")
        raise

    finally:
        await close_db()
        print("Database connection pool closed")


app = FastAPI(lifespan=lifespan)

app.include_router(folder_router)
app.include_router(song_router)


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))

    uvicorn.run("main:app", host="127.0.0.1", port=port, reload=True)
