from fastapi import FastAPI, Request
from db import cursor, conn

app = FastAPI()


# ─────────────────────────────
# HOME
# ─────────────────────────────
@app.get("/")
async def home():
    return {"status": "SaveMod backend running"}


# ─────────────────────────────
# TELEGRAM WEBHOOK
# ─────────────────────────────
@app.post("/webhook")
async def webhook(request: Request):

    data = await request.json()

    print("UPDATE:", data)

    # ─────────────────────────────
    # NEW MESSAGE
    # ─────────────────────────────
    if "message" in data:

        msg = data["message"]

        cursor.execute("""
            INSERT INTO messages (
                chat_id,
                message_id,
                user_id,
                username,
                text,
                is_deleted
            )
            VALUES (?, ?, ?, ?, ?, 0)
        """, (
            msg["chat"]["id"],
            msg["message_id"],
            msg.get("from", {}).get("id"),
            msg.get("from", {}).get("username"),
            msg.get("text")
        ))

        conn.commit()

        print("SAVED:", msg["message_id"])

    # ─────────────────────────────
    # EDITED MESSAGE
    # ─────────────────────────────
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

        print("EDITED:", msg["message_id"])

    # ─────────────────────────────
    # BUSINESS MESSAGE DELETE
    # ─────────────────────────────
    if "business_message_deleted" in data:

        deleted = data["business_message_deleted"]

        chat_id = deleted["chat"]["id"]

        for message_id in deleted["message_ids"]:

            cursor.execute("""
                UPDATE messages
                SET is_deleted = 1
                WHERE chat_id = ? AND message_id = ?
            """, (
                chat_id,
                message_id
            ))

        conn.commit()

        print("DELETED:", deleted)

    return {"ok": True}