
from flask import Flask, request, jsonify, render_template
import requests
import sqlite3

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "qwen2.5:1.5b"
DATABASE = "assistant.db"


# DATABASE SETUP

def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE
            )
        """)


init_db()


# HOMEPAGE

@app.route("/")
def home():
    return render_template("index.html")


# LIST ALL CONVERSATIONS

@app.route("/api/conversations", methods=["GET"])
def get_conversations():
    with get_db() as conn:
        chats = conn.execute("""
            SELECT * FROM conversations
            ORDER BY id DESC
        """).fetchall()

    return jsonify([dict(chat) for chat in chats])


# LOAD A CONVERSATION

@app.route("/api/conversations/<int:chat_id>", methods=["GET"])
def get_conversation(chat_id):
    with get_db() as conn:
        chat = conn.execute(
            "SELECT * FROM conversations WHERE id = ?",
            (chat_id,)
        ).fetchone()

        if chat is None:
            return jsonify({"error": "Conversation not found"}), 404

        messages = conn.execute("""
            SELECT role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
        """, (chat_id,)).fetchall()

    return jsonify({
        "conversation": dict(chat),
        "messages": [dict(message) for message in messages]
    })


# AI CHAT WITH PERMANENT MEMORY

@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}

    messages = data.get("messages", [])
    chat_id = data.get("conversation_id")

    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "No messages provided"}), 400

    user_message = messages[-1]

    if (
        not isinstance(user_message, dict)
        or user_message.get("role") != "user"
        or not isinstance(user_message.get("content"), str)
        or not user_message["content"].strip()
    ):
        return jsonify({"error": "Invalid user message"}), 400

    user_text = user_message["content"].strip()

    try:
        with get_db() as conn:

            if chat_id is None:
                cursor = conn.execute(
                    "INSERT INTO conversations (title) VALUES (?)",
                    (user_text[:60],)
                )
                chat_id = cursor.lastrowid
            else:
                existing = conn.execute(
                    "SELECT id FROM conversations WHERE id = ?",
                    (chat_id,)
                ).fetchone()

                if existing is None:
                    return jsonify({
                        "error": "Conversation not found"
                    }), 404

            conn.execute("""
                INSERT INTO messages (conversation_id, role, content)
                VALUES (?, 'user', ?)
            """, (chat_id, user_text))

            history = conn.execute("""
                SELECT role, content
                FROM messages
                WHERE conversation_id = ?
                ORDER BY id DESC
                LIMIT 12
            """, (chat_id,)).fetchall()

            history = [dict(message) for message in reversed(history)]

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "messages": history,
                "stream": False
            },
            timeout=180
        )

        response.raise_for_status()
        result = response.json()
        ai_reply = result["message"]["content"]

        with get_db() as conn:
            conn.execute("""
                INSERT INTO messages (conversation_id, role, content)
                VALUES (?, 'assistant', ?)
            """, (chat_id, ai_reply))

        return jsonify({
            "reply": ai_reply,
            "conversation_id": chat_id
        })

    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "Cannot connect to Ollama."
        }), 503

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "AI response timed out."
        }), 504

    except requests.exceptions.RequestException as error:
        return jsonify({"error": str(error)}), 500


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
