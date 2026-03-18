"""
DataSaathi — Flask Backend API
Provides REST endpoints for AI insights, chat, WhatsApp, and history.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os

from database import init_db, save_upload, get_history, get_upload_by_id, get_recent_uploads
from gemini import configure_gemini, get_insights, chat_with_data
from whatsapp import send_whatsapp_summary, format_summary_message

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()


@app.route("/api/insights", methods=["POST"])
def api_insights():
    """Generate AI insights from data summary."""
    data = request.get_json()
    
    if not data or "summary" not in data:
        return jsonify({"error": "Missing 'summary' in request body"}), 400

    api_key = data.get("api_key", os.environ.get("GEMINI_API_KEY", ""))
    if not api_key:
        return jsonify({"error": "Gemini API key not provided"}), 400

    language = data.get("language", "English")
    
    configure_gemini(api_key)
    insights = get_insights(data["summary"], language)
    
    return jsonify({"insights": insights})


@app.route("/api/chat", methods=["POST"])
def api_chat():
    """Answer a user's question about their business data."""
    data = request.get_json()
    
    if not data or "question" not in data or "summary" not in data:
        return jsonify({"error": "Missing 'question' or 'summary' in request body"}), 400

    api_key = data.get("api_key", os.environ.get("GEMINI_API_KEY", ""))
    if not api_key:
        return jsonify({"error": "Gemini API key not provided"}), 400

    language = data.get("language", "English")
    
    configure_gemini(api_key)
    answer = chat_with_data(data["question"], data["summary"], language)
    
    return jsonify({"answer": answer})


@app.route("/api/whatsapp", methods=["POST"])
def api_whatsapp():
    """Send WhatsApp message via Twilio."""
    data = request.get_json()
    
    if not data or "to_number" not in data or "message" not in data:
        return jsonify({"error": "Missing 'to_number' or 'message' in request body"}), 400

    account_sid = data.get("account_sid", os.environ.get("TWILIO_ACCOUNT_SID", ""))
    auth_token = data.get("auth_token", os.environ.get("TWILIO_AUTH_TOKEN", ""))
    from_number = data.get("from_number", os.environ.get("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886"))

    if not account_sid or not auth_token:
        return jsonify({"error": "Twilio credentials not provided"}), 400

    result = send_whatsapp_summary(
        to_number=data["to_number"],
        message=data["message"],
        account_sid=account_sid,
        auth_token=auth_token,
        from_number=from_number
    )
    
    return jsonify(result)


@app.route("/api/history", methods=["GET"])
def api_history():
    """Get upload history."""
    history = get_history()
    return jsonify({"history": history})


@app.route("/api/upload", methods=["POST"])
def api_save_upload():
    """Save an upload record."""
    data = request.get_json()
    
    if not data or "filename" not in data or "summary" not in data:
        return jsonify({"error": "Missing 'filename' or 'summary' in request body"}), 400

    upload_id = save_upload(data["filename"], data["summary"])
    return jsonify({"upload_id": upload_id, "message": "Upload saved successfully"})


@app.route("/api/compare", methods=["GET"])
def api_compare():
    """Get the two most recent uploads for comparison."""
    uploads = get_recent_uploads(limit=2)
    if len(uploads) < 2:
        return jsonify({"error": "Need at least 2 uploads to compare", "uploads": uploads})
    return jsonify({"current": uploads[0], "previous": uploads[1]})


@app.route("/api/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "app": "DataSaathi API"})


if __name__ == "__main__":
    print("🚀 DataSaathi Flask API starting...")
    print("📡 Server running at http://localhost:5050")
    app.run(debug=True, port=5050)
