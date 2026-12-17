import os
import secrets
import uuid

from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    session
)

from chatbot.nlp_engine import ChatbotNLP
from chatbot.database import ChatDatabase


app = Flask(__name__)

app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY")
    or secrets.token_urlsafe(32),

    MAX_CONTENT_LENGTH=16 * 1024,

    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("FLASK_HTTPS", "0") == "1"
)


# Initialize application components.
chatbot = ChatbotNLP()
database = ChatDatabase()


def get_session_id():
    """Get or create a unique conversation session."""

    if "chat_session_id" not in session:
        session["chat_session_id"] = uuid.uuid4().hex

    return session["chat_session_id"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "status": "online",
        "message": "AI Chatbot backend is running."
    })


@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "A valid JSON request is required."
        }), 400

    user_message = data.get("message")

    if not isinstance(user_message, str):
        return jsonify({
            "success": False,
            "error": "Message must be a string."
        }), 400

    user_message = user_message.strip()

    if not user_message:
        return jsonify({
            "success": False,
            "error": "Message cannot be empty."
        }), 400

    if len(user_message) > 1000:
        return jsonify({
            "success": False,
            "error": "Message cannot exceed 1000 characters."
        }), 400

    chat_session = get_session_id()

    previous_messages = database.get_history(
        session_id=chat_session,
        limit=10
    )

    previous_intent = next(
        (
            message["intent"]
            for message in reversed(previous_messages)
            if (
                message["role"] == "assistant"
                and message["intent"]
                and message["intent"] != "unknown"
            )
        ),
        None
    )

    database.save_message(
        session_id=chat_session,
        role="user",
        content=user_message
    )

    result = chatbot.get_response(
        user_message,
        previous_intent=previous_intent
    )

    database.save_message(
        session_id=chat_session,
        role="assistant",
        content=result["response"],
        intent=result["tag"],
        confidence=result["confidence"]
    )

    return jsonify({
        "success": True,
        "reply": result["response"],
        "intent": result["tag"],
        "confidence": result["confidence"]
    })


@app.route("/api/history", methods=["GET"])
def history():

    chat_session = get_session_id()

    messages = database.get_history(
        session_id=chat_session,
        limit=50
    )

    return jsonify({
        "success": True,
        "messages": messages
    })


@app.route("/api/history", methods=["DELETE"])
def clear_history():

    chat_session = get_session_id()

    deleted_count = database.delete_session(
        session_id=chat_session
    )

    return jsonify({
        "success": True,
        "message": "Conversation history cleared.",
        "deleted_count": deleted_count
    })


@app.errorhandler(413)
def request_too_large(error):

    return jsonify({
        "success": False,
        "error": "Request is too large."
    }), 413


if __name__ == "__main__":

    debug_mode = os.environ.get("FLASK_DEBUG", "0") == "1"

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=debug_mode
    )