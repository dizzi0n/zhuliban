import aiosqlite

DB_NAME = "users.db"


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            total REAL DEFAULT 0
        )
        """)
        await db.commit()


async def update_username(user_id: int, new_name: str):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET username=? WHERE user_id=?",
            (new_name, user_id)
        )
        await db.commit()

async def register_user(user_id: int, username: str):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT user_id FROM users WHERE user_id=?",
            (user_id,)
        )
        user = await cursor.fetchone()

        if not user:
            await db.execute(
                "INSERT INTO users (user_id, username, total) VALUES (?, ?, ?)",
                (user_id, username, 0)
            )
            await db.commit()
            return True

        return False


async def add_amount(user_id: int, amount: float):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET total = total + ? WHERE user_id=?",
            (amount, user_id)
        )
        await db.commit()


async def get_user_total(user_id: int):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT total FROM users WHERE user_id=?",
            (user_id,)
        )
        result = await cursor.fetchone()

        if result:
            return result[0]

        return 0


async def get_all_users():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute(
            "SELECT username, total FROM users ORDER BY total DESC"
        )
        return await cursor.fetchall()