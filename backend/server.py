"""
Zero-dependency Python stdlib backend server for the 2026 TOEFL iBT Simulator.

Implements the exact same REST API and SQLite schema as backend/main.py using
only Python 3.10 standard library (sqlite3 + http.server.ThreadingHTTPServer),
so the simulator runs cleanly out of the box without needing external packages.
"""

import email.parser
import email.policy
import json
import sqlite3
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlparse
from uuid import uuid4

from .scoring import (
    calculate_full_report,
    compute_listening_routing,
    compute_reading_routing,
)
from .test_bank import TEST_1_DATA, strip_answer_keys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_ROOT / "toefl_simulator.db"
UPLOADS_DIR = PROJECT_ROOT / "backend" / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    """Ensure SQLite tables exist with the 2026 schema (migrating older prototype DBs)."""
    with sqlite3.connect(DB_PATH) as conn:
        def _cols(table: str) -> set:
            return {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}

        if "testsession" in {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}:
            if "answers_json" not in _cols("testsession"):
                conn.execute("DROP TABLE testsession")
        if "questionitem" in {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}:
            if "test_id" not in _cols("questionitem"):
                conn.execute("DROP TABLE questionitem")

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS testsession (
                id TEXT PRIMARY KEY,
                test_id TEXT NOT NULL DEFAULT 'test1',
                selected_section TEXT,
                created_at TEXT NOT NULL,
                current_section TEXT NOT NULL DEFAULT 'reading',
                reading_path TEXT,
                listening_path TEXT,
                answers_json TEXT NOT NULL DEFAULT '{}',
                sentence_orders_json TEXT NOT NULL DEFAULT '{}',
                writing_content_json TEXT NOT NULL DEFAULT '{}',
                recordings_json TEXT NOT NULL DEFAULT '{}',
                self_ratings_json TEXT NOT NULL DEFAULT '{}',
                completed_sections_json TEXT NOT NULL DEFAULT '[]',
                overall_score REAL,
                is_completed INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS questionitem (
                id TEXT PRIMARY KEY,
                test_id TEXT NOT NULL DEFAULT 'test1',
                section TEXT NOT NULL,
                module TEXT NOT NULL,
                task_type TEXT NOT NULL,
                content_meta TEXT NOT NULL DEFAULT '{}'
            )
            """
        )
        conn.commit()


def seed_sqlite() -> int:
    """Populate questionitem catalog cleanly from TEST_1_DATA."""
    init_db()
    rows = []
    r = TEST_1_DATA["reading"]
    for mod_name, mod in [("module1", r), ("module2Hard", r["module2Hard"]), ("module2Easy", r["module2Easy"])]:
        for ctw in mod.get("completeTheWords", []):
            rows.append((ctw["id"], "test1", "Reading", mod_name, "complete_the_words", json.dumps(ctw)))
        for dl in mod.get("dailyLife", []):
            rows.append((dl["id"], "test1", "Reading", mod_name, f"daily_life_{dl['textType']}", json.dumps(dl)))
        for ap in mod.get("academicPassages", []):
            rows.append((ap["id"], "test1", "Reading", mod_name, "academic_passage", json.dumps(ap)))

    l = TEST_1_DATA["listening"]
    for mod_name, mod in [("module1", l["modules"][0]), ("module2Hard", l["module2Hard"]), ("module2Easy", l["module2Easy"])]:
        for cr in mod.get("chooseResponse", []):
            rows.append((cr["id"], "test1", "Listening", mod_name, "choose_response", json.dumps(cr)))
        for grp, ttype in [("conversations", "conversation"), ("announcements", "announcement"), ("academicTalks", "academic_talk")]:
            for ctx in mod.get(grp, []):
                rows.append((ctx["id"], "test1", "Listening", mod_name, ttype, json.dumps(ctx)))

    w = TEST_1_DATA["writing"]
    for bas in w["buildASentence"]:
        rows.append((bas["id"], "test1", "Writing", "module1", "build_a_sentence", json.dumps(bas)))
    rows.append((w["writeAnEmail"]["id"], "test1", "Writing", "module2", "write_email", json.dumps(w["writeAnEmail"])))
    rows.append((w["academicDiscussion"]["id"], "test1", "Writing", "module3", "academic_discussion", json.dumps(w["academicDiscussion"])))

    s = TEST_1_DATA["speaking"]
    for lr in s["listenAndRepeat"]:
        rows.append((lr["id"], "test1", "Speaking", "part1", "listen_and_repeat", json.dumps(lr)))
    for iq in s["interview"]["questions"]:
        rows.append((iq["id"], "test1", "Speaking", "part2", "interview_video", json.dumps(iq)))

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM questionitem")
        conn.executemany(
            "INSERT INTO questionitem (id, test_id, section, module, task_type, content_meta) VALUES (?, ?, ?, ?, ?, ?)",
            rows,
        )
        conn.commit()
    return len(rows)


def _row_to_session(row: sqlite3.Row) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "test_id": row["test_id"],
        "selected_section": row["selected_section"],
        "created_at": row["created_at"],
        "current_section": row["current_section"],
        "reading_path": row["reading_path"],
        "listening_path": row["listening_path"],
        "answers": json.loads(row["answers_json"] or "{}"),
        "sentence_orders": json.loads(row["sentence_orders_json"] or "{}"),
        "writing_content": json.loads(row["writing_content_json"] or "{}"),
        "recordings": json.loads(row["recordings_json"] or "{}"),
        "self_ratings": json.loads(row["self_ratings_json"] or "{}"),
        "completed_sections": json.loads(row["completed_sections_json"] or "[]"),
        "overall_score": row["overall_score"],
        "is_completed": bool(row["is_completed"]),
    }


def _get_session(conn: sqlite3.Connection, sid: str) -> Optional[Dict[str, Any]]:
    cur = conn.execute("SELECT * FROM testsession WHERE id = ?", (sid,))
    row = cur.fetchone()
    return _row_to_session(row) if row else None


def _parse_multipart(content_type: str, body: bytes) -> Tuple[Dict[str, str], Optional[Tuple[str, bytes]]]:
    raw = b"Content-Type: " + content_type.encode("latin-1") + b"\r\nMIME-Version: 1.0\r\n\r\n" + body
    msg = email.parser.BytesParser(policy=email.policy.default).parsebytes(raw)
    fields: Dict[str, str] = {}
    file_part: Optional[Tuple[str, bytes]] = None
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if filename is not None:
            file_part = (filename, payload)
        elif name:
            fields[name] = payload.decode("utf-8", errors="replace")
    return fields, file_part


class ToeflRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        pass

    def _send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", "0") or "0")
        return self.rfile.read(length) if length > 0 else b""

    def _read_json(self) -> Dict[str, Any]:
        raw = self._read_body()
        if not raw:
            return {}
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._send_cors_headers()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:
        path = urlparse(self.path).path

        if path == "/health":
            self._send_json(200, {"status": "ok", "format": "2026"})
            return

        if path == "/test/test1":
            self._send_json(200, strip_answer_keys(TEST_1_DATA))
            return

        if path.startswith("/uploads/"):
            rel = path[len("/uploads/"):].lstrip("/")
            target = (UPLOADS_DIR / rel).resolve()
            if UPLOADS_DIR.resolve() not in target.parents or not target.is_file():
                self._send_json(404, {"detail": "File not found"})
                return
            data = target.read_bytes()
            ctype = "audio/webm" if target.suffix == ".webm" else "application/octet-stream"
            self.send_response(200)
            self._send_cors_headers()
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        parts = [p for p in path.split("/") if p]
        if len(parts) == 2 and parts[0] == "session":
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                sess = _get_session(conn, parts[1])
            if not sess:
                self._send_json(404, {"detail": "Session not found"})
                return
            self._send_json(200, sess)
            return

        if len(parts) == 3 and parts[0] == "session" and parts[2] == "score":
            self._handle_score(parts[1])
            return

        self._send_json(404, {"detail": "Not found"})

    def do_POST(self) -> None:
        path = urlparse(self.path).path
        parts = [p for p in path.split("/") if p]

        if path == "/session/start":
            body = self._read_json()
            sid = uuid4().hex
            test_id = body.get("test_id") or "test1"
            selected_section = body.get("selected_section")
            current_section = selected_section or "reading"
            created_at = datetime.now().isoformat()
            with sqlite3.connect(DB_PATH) as conn:
                conn.execute(
                    """
                    INSERT INTO testsession (id, test_id, selected_section, created_at, current_section)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (sid, test_id, selected_section, created_at, current_section),
                )
                conn.commit()
            self._send_json(
                200,
                {
                    "id": sid,
                    "test_id": test_id,
                    "selected_section": selected_section,
                    "current_section": current_section,
                    "created_at": created_at,
                },
            )
            return

        if len(parts) == 3 and parts[0] == "session" and parts[2] == "save-answers":
            sid = parts[1]
            body = self._read_json()
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                sess = _get_session(conn, sid)
                if not sess:
                    self._send_json(404, {"detail": "Session not found"})
                    return
                if body.get("answers") is not None:
                    sess["answers"].update(body["answers"])
                if body.get("sentence_orders") is not None:
                    sess["sentence_orders"].update(body["sentence_orders"])
                if body.get("writing_content") is not None:
                    sess["writing_content"].update(body["writing_content"])
                if body.get("current_section") is not None:
                    sess["current_section"] = body["current_section"]
                conn.execute(
                    """
                    UPDATE testsession
                    SET answers_json = ?, sentence_orders_json = ?, writing_content_json = ?, current_section = ?
                    WHERE id = ?
                    """,
                    (
                        json.dumps(sess["answers"]),
                        json.dumps(sess["sentence_orders"]),
                        json.dumps(sess["writing_content"]),
                        sess["current_section"],
                        sid,
                    ),
                )
                conn.commit()
            self._send_json(200, {"status": "saved"})
            return

        if len(parts) == 4 and parts[0] == "session" and parts[2] == "route":
            sid, section = parts[1], parts[3]
            body = self._read_json()
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                sess = _get_session(conn, sid)
                if not sess:
                    self._send_json(404, {"detail": "Session not found"})
                    return
                if body.get("answers"):
                    sess["answers"].update(body["answers"])
                if section == "reading":
                    res = compute_reading_routing(TEST_1_DATA["reading"], sess["answers"])
                    col = "reading_path"
                elif section == "listening":
                    res = compute_listening_routing(TEST_1_DATA["listening"], sess["answers"])
                    col = "listening_path"
                else:
                    self._send_json(400, {"detail": "Only reading and listening are adaptive"})
                    return
                conn.execute(
                    f"UPDATE testsession SET answers_json = ?, {col} = ? WHERE id = ?",
                    (json.dumps(sess["answers"]), res["routingPath"], sid),
                )
                conn.commit()
            self._send_json(200, res)
            return

        if len(parts) == 3 and parts[0] == "session" and parts[2] == "complete-section":
            sid = parts[1]
            body = self._read_json()
            sec = body.get("section", "")
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                sess = _get_session(conn, sid)
                if not sess:
                    self._send_json(404, {"detail": "Session not found"})
                    return
                done = sess["completed_sections"]
                if sec and sec not in done:
                    done.append(sec)
                order = ["reading", "listening", "writing", "speaking"]
                is_completed = sess["is_completed"]
                cur_sec = sess["current_section"]
                if sess["selected_section"]:
                    is_completed = True
                elif sec in order:
                    idx = order.index(sec)
                    if idx < len(order) - 1:
                        cur_sec = order[idx + 1]
                    else:
                        is_completed = True
                conn.execute(
                    """
                    UPDATE testsession
                    SET completed_sections_json = ?, current_section = ?, is_completed = ?
                    WHERE id = ?
                    """,
                    (json.dumps(done), cur_sec, int(is_completed), sid),
                )
                conn.commit()
            self._send_json(
                200,
                {
                    "completed_sections": done,
                    "current_section": cur_sec,
                    "is_completed": is_completed,
                },
            )
            return

        if len(parts) == 3 and parts[0] == "session" and parts[2] == "upload-audio":
            sid = parts[1]
            ctype = self.headers.get("Content-Type", "")
            raw = self._read_body()
            fields, file_part = _parse_multipart(ctype, raw)
            task_id = fields.get("task_id", "unknown")
            duration = float(fields.get("duration", "0") or 0)
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                sess = _get_session(conn, sid)
                if not sess:
                    self._send_json(404, {"detail": "Session not found"})
                    return
                session_dir = UPLOADS_DIR / sid
                session_dir.mkdir(parents=True, exist_ok=True)
                ext = Path(file_part[0]).suffix if file_part else ".webm"
                safe_task = "".join(c for c in task_id if c.isalnum() or c in "-_")
                dest = session_dir / f"{safe_task}{ext or '.webm'}"
                if file_part:
                    dest.write_bytes(file_part[1])
                audio_url = f"http://localhost:8000/uploads/{sid}/{dest.name}"
                recs = sess["recordings"]
                recs[task_id] = {"audioUrl": audio_url, "duration": duration}
                conn.execute(
                    "UPDATE testsession SET recordings_json = ? WHERE id = ?",
                    (json.dumps(recs), sid),
                )
                conn.commit()
            self._send_json(200, {"task_id": task_id, "audioUrl": audio_url, "duration": duration})
            return

        if len(parts) == 3 and parts[0] == "session" and parts[2] == "rate-self":
            sid = parts[1]
            body = self._read_json()
            ratings = body.get("ratings") or {}
            with sqlite3.connect(DB_PATH) as conn:
                conn.row_factory = sqlite3.Row
                sess = _get_session(conn, sid)
                if not sess:
                    self._send_json(404, {"detail": "Session not found"})
                    return
                merged = sess["self_ratings"]
                for k, v in ratings.items():
                    merged[k] = max(0.0, min(5.0, float(v)))
                conn.execute(
                    "UPDATE testsession SET self_ratings_json = ? WHERE id = ?",
                    (json.dumps(merged), sid),
                )
                conn.commit()
            self._handle_score(sid)
            return

        self._send_json(404, {"detail": "Not found"})

    def _handle_score(self, sid: str) -> None:
        with sqlite3.connect(DB_PATH) as conn:
            conn.row_factory = sqlite3.Row
            sess = _get_session(conn, sid)
            if not sess:
                self._send_json(404, {"detail": "Session not found"})
                return
            sections_filter = [sess["selected_section"]] if sess["selected_section"] else None
            report = calculate_full_report(
                TEST_1_DATA,
                sess["answers"],
                sess["sentence_orders"],
                sess["writing_content"],
                sess["recordings"],
                reading_path=sess["reading_path"],
                listening_path=sess["listening_path"],
                self_ratings=sess["self_ratings"],
                sections_filter=sections_filter,
            )
            conn.execute(
                "UPDATE testsession SET overall_score = ?, is_completed = 1 WHERE id = ?",
                (report["overallBand"], sid),
            )
            conn.commit()
        self._send_json(
            200,
            {
                "session_id": sid,
                "test_id": sess["test_id"],
                "selected_section": sess["selected_section"],
                **report,
            },
        )


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    count = seed_sqlite()
    print(f"Database ready ({count} TOEFL 2026 blocks seeded) at {DB_PATH}")
    server = ThreadingHTTPServer((host, port), ToeflRequestHandler)
    print(f"2026 TOEFL iBT Simulator API listening on http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
