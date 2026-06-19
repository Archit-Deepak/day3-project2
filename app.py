from flask import Flask, request, jsonify
from dotenv import load_dotenv
import redis
import json
import os
from datetime import datetime, timezone

load_dotenv()

app = Flask(__name__)

r = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"), decode_responses=True)

SESSION_TTL = 1800  # 30 minutes


def session_key(caller_id):
    return f"session:{caller_id}"


@app.route("/api/health", methods=["GET"])
def health():
    r.ping()
    return jsonify({"status": "ok"})


@app.route("/api/start-session", methods=["POST"])
def start_session():
    caller_id = request.args.get("caller_id")
    if not caller_id:
        return jsonify({"error": "caller_id required"}), 400

    key = session_key(caller_id)
    session = {
        "caller_id": caller_id,
        "step": "greeting",
        "started_at": datetime.now(timezone.utc).isoformat(),
    }
    r.setex(key, SESSION_TTL, json.dumps(session))
    return jsonify({"message": "Session started", "session": session}), 201


@app.route("/api/get-session", methods=["GET"])
def get_session():
    caller_id = request.args.get("caller_id")
    if not caller_id:
        return jsonify({"error": "caller_id required"}), 400

    key = session_key(caller_id)
    raw = r.get(key)
    if not raw:
        return jsonify({"error": "Session not found"}), 404

    return jsonify({"session": json.loads(raw), "ttl_seconds": r.ttl(key)})


@app.route("/api/update-session", methods=["POST"])
def update_session():
    caller_id = request.args.get("caller_id")
    step = request.args.get("step")
    if not caller_id or not step:
        return jsonify({"error": "caller_id and step required"}), 400

    key = session_key(caller_id)
    raw = r.get(key)
    if not raw:
        return jsonify({"error": "Session not found"}), 404

    session = json.loads(raw)
    session["step"] = step
    r.setex(key, SESSION_TTL, json.dumps(session))
    return jsonify({"message": "Session updated", "session": session})


if __name__ == "__main__":
    app.run(debug=True, port=5002)
