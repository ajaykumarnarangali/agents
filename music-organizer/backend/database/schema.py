import asyncio
from database import connection


async def create_tables():
    try:
        await connection.connect_db()
        print("Database connected successfully")

        async with connection.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS selected_folders (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

                    folder_name VARCHAR(255) NOT NULL,
                    folder_path TEXT NOT NULL,

                    computer_id UUID,
                    volume_id TEXT,
                    filesystem_id TEXT,

                    selected_at TIMESTAMPTZ DEFAULT NOW(),
                    last_scanned_at TIMESTAMPTZ,

                    is_active BOOLEAN DEFAULT TRUE,

                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    updated_at TIMESTAMPTZ DEFAULT NOW()
                );

                CREATE TABLE IF NOT EXISTS folders (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),

                    selected_folder_id UUID NOT NULL
                        REFERENCES selected_folders(id) ON DELETE CASCADE,

                    parent_id UUID
                        REFERENCES folders(id) ON DELETE CASCADE,

                    name VARCHAR(255) NOT NULL,
                    folder_path TEXT NOT NULL,

                    created_at TIMESTAMPTZ DEFAULT NOW()
                );
            """)

        print("Database tables created successfully")

    except Exception as e:
        print(f"Failed to create database tables: {e}")

    finally:
        if connection.pool is not None:
            await connection.close_db()
            print("Database connection closed")


if __name__ == "__main__":
    asyncio.run(create_tables())