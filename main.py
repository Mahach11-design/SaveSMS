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
# VIEW MESSAGES
# ─────────────────────────────
@app.get("/messages")
async def get_messages():

    cursor.execute("""
        SELECT * FROM messages
        ORDER BY id DESC
        LIMIT 100
    """)

    rows = cursor.fetchall()

    result = []

    for row in rows:
        result.append({
            "id": row[0],
            "chat_id": row[1],
            "message_id": row[2],
            "user_id": row[3],
            "username": row[4],
            "text": row[5],
            "is_deleted": row[6]
        })

    return result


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
            VALUES (%s, %s, %s, %s, %s, FALSE)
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
    # EDIT MESSAGE
    # ─────────────────────────────
    if "edited_message" in data:

        msg = data["edited_message"]

        cursor.execute("""
            UPDATE messages
            SET text = %s
            WHERE chat_id = %s AND message_id = %s
        """, (
            msg.get("text"),
            msg["chat"]["id"],
            msg["message_id"]
        ))

        conn.commit()

        print("EDITED:", msg["message_id"])

    # ─────────────────────────────
    # DELETE MESSAGE
    # ─────────────────────────────
    if "business_message_deleted" in data:

        deleted = data["business_message_deleted"]

        chat_id = deleted["chat"]["id"]

        for message_id in deleted["message_ids"]:

            cursor.execute("""
                UPDATE messages
                SET is_deleted = TRUE
                WHERE chat_id = %s AND message_id = %s
            """, (
                chat_id,
                message_id
            ))

        conn.commit()

        print("DELETED:", deleted)

    return {"ok": True}