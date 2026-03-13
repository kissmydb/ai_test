#!/usr/bin/env python3
import json
from pathlib import Path

import pymysql
import requests

TAG = "ai_test_tetris"
DEFAULT_DB = "tetris_game"


def create_zero_instance() -> dict:
    resp = requests.post(
        "https://zero.tidbapi.com/v1beta1/instances",
        json={"tag": TAG},
        timeout=30,
    )
    resp.raise_for_status()
    payload = resp.json()
    return payload["instance"]


def init_database(host: str, port: int, username: str, password: str, db_name: str) -> None:
    conn = pymysql.connect(
        host=host,
        port=port,
        user=username,
        password=password,
        charset="utf8mb4",
        autocommit=True,
        ssl={"ssl": {}},
    )
    try:
        with conn.cursor() as cur:
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}`")
    finally:
        conn.close()


def write_env(instance: dict, db_name: str) -> Path:
    conn = instance["connection"]
    env_path = Path(__file__).resolve().parent / ".env"
    lines = [
        f"TIDB_HOST={conn['host']}",
        f"TIDB_PORT={conn['port']}",
        f"TIDB_USER={conn['username']}",
        f"TIDB_PASSWORD={conn['password']}",
        f"TIDB_DATABASE={db_name}",
        "APP_PORT=8000",
    ]
    env_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return env_path


def main() -> int:
    instance = create_zero_instance()
    conn = instance["connection"]

    init_database(
        host=conn["host"],
        port=int(conn["port"]),
        username=conn["username"],
        password=conn["password"],
        db_name=DEFAULT_DB,
    )
    env_path = write_env(instance, DEFAULT_DB)

    safe_summary = {
        "instance_id": instance["id"],
        "expires_at": instance.get("expiresAt"),
        "claim_url": instance.get("claimInfo", {}).get("claimUrl"),
        "env_file": str(env_path),
    }
    print(json.dumps(safe_summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
