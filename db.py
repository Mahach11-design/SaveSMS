import os
import psycopg2

DATABASE_URL = os.getenv("DATABASE_URL")

conn = psycopg2.connect(DATABASE_URL)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS messages (
    id SERIAL PRIMARY KEY,
    chat_id BIGINT,
    message_id BIGINT,
    user_id BIGINT,
    username TEXT,
    text TEXT,
    is_deleted BOOLEAN DEFAULT FALSE
)
""")

conn.commit()