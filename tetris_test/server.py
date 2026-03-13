#!/usr/bin/env python3
import os
from pathlib import Path

import pymysql
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__, static_folder="static")


def get_connection() -> pymysql.connections.Connection:
    return pymysql.connect(
        host=os.environ["TIDB_HOST"],
        port=int(os.environ.get("TIDB_PORT", "4000")),
        user=os.environ["TIDB_USER"],
        password=os.environ["TIDB_PASSWORD"],
        database=os.environ.get("TIDB_DATABASE", "tetris_game"),
        charset="utf8mb4",
        autocommit=True,
        ssl={"ssl": {}},
    )


def init_db() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS scores (
                    id BIGINT PRIMARY KEY AUTO_INCREMENT,
                    username VARCHAR(64) NOT NULL,
                    score INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )


@app.get("/")
def index():
    return send_from_directory(BASE_DIR / "static", "index.html")


@app.get("/api/health")
def health():
    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
    except Exception as exc:  # noqa: BLE001
        return jsonify({"status": "error", "message": str(exc)}), 500

    return jsonify({"status": "ok"})


@app.post("/api/scores")
def save_score():
    payload = request.get_json(silent=True) or {}
    username = str(payload.get("username", "")).strip()
    score = payload.get("score")

    if not username:
        return jsonify({"error": "username is required"}), 400

    try:
        score = int(score)
    except (TypeError, ValueError):
        return jsonify({"error": "score must be an integer"}), 400

    if score < 0:
        return jsonify({"error": "score must be >= 0"}), 400

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO scores (username, score) VALUES (%s, %s)",
                (username[:64], score),
            )

    return jsonify({"message": "saved", "username": username[:64], "score": score})


@app.get("/api/leaderboard")
def leaderboard():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT username, MAX(score) AS best_score
                FROM scores
                GROUP BY username
                ORDER BY best_score DESC, username ASC
                LIMIT 20
                """
            )
            rows = cur.fetchall()

    data = [{"username": row[0], "score": int(row[1])} for row in rows]
    return jsonify({"leaderboard": data})


def main() -> int:
    init_db()
    port = int(os.environ.get("APP_PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
