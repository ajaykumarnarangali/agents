from database import connection

async def is_file_exist(file_hash: str) -> bool:
    query = """
        SELECT EXISTS (
            SELECT 1
            FROM song_files
            WHERE file_hash = $1
        );
    """
    return await connection.pool.fetchval(query, file_hash)