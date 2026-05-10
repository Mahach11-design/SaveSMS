from fastapi import FastAPI, Request
from db import cursor, conn
from config import BOT_TOKEN

app = FastAPI()


@app.post("/webhook")
async def webhook(request: Request):
    data = await request.json()

    print("UPDATE:", data)

    # ───────────── NEW MESSAGE ─────────────
    if "message" in data:
        msg = data["message"]

        cursor.execute("""
            INSERT INTO messages (chat_id, message_id, user_id, username, text, is_deleted)
            VALUES (?, ?, ?, ?, ?, 0)
        """, (
            msg["chat"]["id"],
            msg["message_id"],
            msg.get("from", {}).get("id"),
            msg.get("from", {}).get("username"),
            msg.get("text")
        ))

        conn.commit()

    # ───────────── EDIT MESSAGE ─────────────
    if "edited_message" in data:
        msg = data["edited_message"]

        cursor.execute("""
            UPDATE messages
            SET text = ?
            WHERE chat_id = ? AND message_id = ?
        """, (
            msg.get("text"),
            msg["chat"]["id"],
            msg["message_id"]
        ))

        conn.commit()

    # ───────────── DELETE MESSAGE ─────────────
    if "business_message_deleted" in data:
        chat_id = data["business_message_deleted"]["chat"]["id"]

        for msg_id in data["business_message_deleted"]["message_ids"]:
            cursor.execute("""
                UPDATE messages
                SET is_deleted = 1
                WHERE chat_id = ? AND message_id = ?
            """, (chat_id, msg_id))

        conn.commit()

    return {"ok": True}


@app.get("/")
async def home():
    return {"status": "SaveMod running"}