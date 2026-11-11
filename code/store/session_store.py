"""Exosoma — session recorder & unified training-set store.

Persists every Exosoma run to SQLite so it can later train the personal band
classifier, AND bridges phone-testbed sessions (`dash/backend/exosoma.db`) into
the same canonical schema (`schema_version = 1`).

The event types drive four child tables under `sessions`:

    SenseFrames      -> frames (raw feature values per tick)
    StateEstimates   -> estimates (per-wearer band + confidence + features)
    RegulateCommands -> commands (per-wearer modality + observed/target states)
    narrative        -> delivered voice lines (template vs LLM)
    self_report      -> the LABEL on `sessions`: the user's own interoceptive
                        rating of how the session went (ground truth for ML).

Design notes:
  * SQLite is right-sized: frames at ~1 Hz are tiny, whole sessions fit trivially.
  * One row per session; self-report is attached to the session, not per-frame.
  * The recorder is a passive subscriber, so it adds no latency to the loop and
    never blocks producers.
  * LOCAL-FIRST: the DB lives on this machine; nothing is uploaded.
"""
from __future__ import annotations

import json
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from core.registry import LOGGER
from core.types import EventBus, RegulateCommand, SenseFrame, StateEstimate

CANONICAL_SCHEMA_VERSION = 1

_SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id   TEXT NOT NULL,
    session_id  TEXT NOT NULL,
    user_id     TEXT,
    started_at  REAL NOT NULL,
    ended_at    REAL,
    self_report TEXT          -- the user's rating of the session (the label)
);
CREATE TABLE IF NOT EXISTS frames (
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    ts         REAL NOT NULL,
    seq        INTEGER,
    source_id  TEXT,
    metrics    TEXT NOT NULL       -- JSON {name: value}
);
CREATE TABLE IF NOT EXISTS estimates (
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    ts         REAL NOT NULL,
    source_id  TEXT,
    band       TEXT NOT NULL,
    confidence REAL,
    features   TEXT            -- JSON feature values
);
CREATE TABLE IF NOT EXISTS commands (
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    ts         REAL NOT NULL,
    source_id  TEXT,
    modality   TEXT NOT NULL,
    intensity  REAL,
    duration_s REAL,
    observed   TEXT,
    target     TEXT,
    params     TEXT
);
CREATE TABLE IF NOT EXISTS narrative (
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    ts         REAL NOT NULL,
    state      TEXT,                -- observed nervous-state band when spoken
    generated  INTEGER,            -- 1 = LLM-enriched, 0 = deterministic template
    text       TEXT NOT NULL,      -- the line actually delivered
    command_id TEXT                -- optional link back to the RegulateCommand
);
CREATE INDEX IF NOT EXISTS idx_sessions_sid ON sessions(session_id);
CREATE INDEX IF NOT EXISTS idx_frames_sess  ON frames(session_id);
CREATE INDEX IF NOT EXISTS idx_est_sess     ON estimates(session_id);
CREATE INDEX IF NOT EXISTS idx_cmd_sess     ON commands(session_id);
CREATE INDEX IF NOT EXISTS idx_narr_sess    ON narrative(session_id);
"""


def _ensure_column(conn: sqlite3.Connection, table: str, col: str, decl: str) -> None:
    cols = {r[1] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if col not in cols:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {decl}")


def _init_and_migrate(conn: sqlite3.Connection) -> None:
    conn.execute("PRAGMA journal_mode=WAL")
    conn.executescript(_SCHEMA)
    # Forward-migrate pre-existing session DBs cleanly without data loss.
    _ensure_column(conn, "sessions", "user_id", "TEXT")
    _ensure_column(conn, "estimates", "source_id", "TEXT")
    _ensure_column(conn, "commands", "source_id", "TEXT")
    _ensure_column(conn, "commands", "observed", "TEXT")
    conn.commit()


class SessionStore:
    """Passive SQLite recorder for frames, estimates, commands + self-reports."""

    def __init__(self, bus: EventBus, db_path: str | Path,
                 source_id: str, session_id: str,
                 user_id: str | None = None) -> None:
        self.bus = bus
        self.source_id = source_id
        self.session_id = session_id
        self.user_id = user_id
        db_path = Path(db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        _init_and_migrate(self._conn)

        # Register session row and get its id.
        cur = self._conn.execute(
            "INSERT INTO sessions (source_id, session_id, user_id, started_at) VALUES (?,?,?,?)",
            (source_id, session_id, user_id, time.time()),
        )
        self._session_pk: int = cur.lastrowid
        self._conn.commit()

        self._lock = threading.Lock()
        # Passive subscribers; none raise, none block the loop.
        self._subs = [
            bus.subscribe(SenseFrame, self._on_frame),
            bus.subscribe(StateEstimate, self._on_estimate),
            bus.subscribe(RegulateCommand, self._on_command),
        ]

    # -- label ----------------------------------------------------------------- #
    def add_self_report(self, report: str) -> None:
        """Attach the user's self-report rating to this session."""
        with self._lock:
            self._conn.execute(
                "UPDATE sessions SET self_report=? WHERE id=?",
                (report, self._session_pk),
            )
            self._conn.commit()

    # -- event handlers --------------------------------------------------------- #
    def record_narrative(self, state: str, text: str,
                         generated: bool = False, command_id: str | None = None) -> None:
        """Store a delivered narrative line, so the session store carries *what*
        the user was given alongside their self-report label."""
        try:
            with self._lock:
                self._conn.execute(
                    "INSERT INTO narrative (session_id, ts, state, generated, text, command_id) "
                    "VALUES (?,?,?,?,?,?)",
                    (self._session_pk, time.time(), state,
                     int(generated), text, command_id),
                )
                self._conn.commit()
        except Exception as e:
            LOGGER.warning("store narrative failed: %s", e)

    def _on_frame(self, frame: SenseFrame) -> None:
        try:
            with self._lock:
                self._conn.execute(
                    "INSERT INTO frames (session_id, ts, seq, source_id, metrics) "
                    "VALUES (?,?,?,?,?)",
                    (self._session_pk, frame.timestamp, frame.sequence,
                     frame.source_id, json.dumps(frame.metrics)),
                )
                # Durability: a crash mid-session must not lose the session.
                self._conn.commit()
        except Exception as e:  # a broken recorder must never break the loop
            LOGGER.warning("store frame failed: %s", e)

    def _on_estimate(self, est: StateEstimate) -> None:
        try:
            with self._lock:
                self._conn.execute(
                    "INSERT INTO estimates (session_id, ts, source_id, band, confidence, features) "
                    "VALUES (?,?,?,?,?,?)",
                    (self._session_pk, est.timestamp, est.source_id,
                     est.band.value, est.confidence, json.dumps(est.values)),
                )
                self._conn.commit()
        except Exception as e:
            LOGGER.warning("store estimate failed: %s", e)

    def _on_command(self, cmd: RegulateCommand) -> None:
        try:
            with self._lock:
                self._conn.execute(
                    "INSERT INTO commands (session_id, ts, source_id, modality, intensity, "
                    "duration_s, observed, target, params) VALUES (?,?,?,?,?,?,?,?,?)",
                    (self._session_pk, cmd.timestamp, cmd.source_id,
                     cmd.modality.value, cmd.intensity, cmd.duration_s,
                     cmd.observed_state.value if cmd.observed_state else None,
                     cmd.target_state.value if cmd.target_state else None,
                     json.dumps(cmd.params)),
                )
                self._conn.commit()
        except Exception as e:
            LOGGER.warning("store command failed: %s", e)

    # -- lifecycle --------------------------------------------------------------- #
    def close(self) -> None:
        """Finalize (set ended_at) and close."""
        for sub in self._subs:
            sub.cancel()
        try:
            with self._lock:
                self._conn.execute(
                    "UPDATE sessions SET ended_at=? WHERE id=?",
                    (time.time(), self._session_pk),
                )
                self._conn.commit()
        except Exception:
            pass
        self._conn.close()

    # -- query helpers (for the analytics/model training path) ------------------- #
    def session_frames(self) -> List[Dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT ts, seq, source_id, metrics FROM frames WHERE session_id=?",
            (self._session_pk,),
        ).fetchall()
        return [{"ts": ts, "seq": seq, "source_id": src,
                 "metrics": json.loads(metrics)} for ts, seq, src, metrics in rows]

    def session_estimates(self) -> List[Dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT ts, source_id, band, confidence, features FROM estimates WHERE session_id=?",
            (self._session_pk,),
        ).fetchall()
        return [{"ts": ts, "source_id": src, "band": band, "confidence": conf,
                 "values": json.loads(v) if v else {}} for ts, src, band, conf, v in rows]

    def session_commands(self) -> List[Dict[str, Any]]:
        rows = self._conn.execute(
            "SELECT ts, source_id, modality, intensity, duration_s, observed, target, params "
            "FROM commands WHERE session_id=?",
            (self._session_pk,),
        ).fetchall()
        return [
            {
                "ts": ts, "source_id": src, "modality": mod,
                "intensity": inten, "duration_s": dur,
                "observed_state": obs, "target_state": tgt,
                "params": json.loads(p) if p else {},
            }
            for ts, src, mod, inten, dur, obs, tgt, p in rows
        ]

    @staticmethod
    def load_all(db_path: str | Path) -> "sqlite3.Connection":
        """Open the store read-only for analytics / training across sessions."""
        return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)

    # -- unified canonical interchange (bridges code/store <-> dash) ------------- #
    @staticmethod
    def export_canonical_sessions(db_path: str | Path) -> List[Dict[str, Any]]:
        """Export all sessions in `db_path` in the unified v1 training format."""
        conn = sqlite3.connect(str(db_path))
        _init_and_migrate(conn)
        out: List[Dict[str, Any]] = []
        try:
            sess_rows = conn.execute(
                "SELECT id, session_id, source_id, user_id, started_at, ended_at, self_report "
                "FROM sessions ORDER BY started_at ASC, id ASC"
            ).fetchall()
            for pk, sid, src, uid, st, et, rep in sess_rows:
                frames = [
                    {
                        "ts": ts, "seq": seq, "source_id": fsrc or src,
                        "metrics": json.loads(m) if m else {},
                    }
                    for ts, seq, fsrc, m in conn.execute(
                        "SELECT ts, seq, source_id, metrics FROM frames WHERE session_id=? ORDER BY ts ASC",
                        (pk,),
                    ).fetchall()
                ]
                estimates = [
                    {
                        "ts": ts, "source_id": esrc or src, "band": band,
                        "confidence": conf, "values": json.loads(f) if f else {},
                    }
                    for ts, esrc, band, conf, f in conn.execute(
                        "SELECT ts, source_id, band, confidence, features FROM estimates WHERE session_id=? ORDER BY ts ASC",
                        (pk,),
                    ).fetchall()
                ]
                commands = [
                    {
                        "ts": ts, "source_id": csrc or src, "modality": mod,
                        "intensity": inten, "duration_s": dur,
                        "observed_state": obs, "target_state": tgt,
                        "params": json.loads(p) if p else {},
                    }
                    for ts, csrc, mod, inten, dur, obs, tgt, p in conn.execute(
                        "SELECT ts, source_id, modality, intensity, duration_s, observed, target, params "
                        "FROM commands WHERE session_id=? ORDER BY ts ASC",
                        (pk,),
                    ).fetchall()
                ]
                narratives = [
                    {
                        "ts": ts, "state": state, "generated": bool(gen),
                        "text": txt, "command_id": cid,
                    }
                    for ts, state, gen, txt, cid in conn.execute(
                        "SELECT ts, state, generated, text, command_id FROM narrative WHERE session_id=? ORDER BY ts ASC",
                        (pk,),
                    ).fetchall()
                ]
                out.append({
                    "schema_version": CANONICAL_SCHEMA_VERSION,
                    "session_id": sid,
                    "source_id": src,
                    "user_id": uid,
                    "started_at": st,
                    "ended_at": et,
                    "self_report": rep or "",
                    "frames": frames,
                    "estimates": estimates,
                    "commands": commands,
                    "narrative": narratives,
                })
        finally:
            conn.close()
        return out

    @staticmethod
    def import_canonical_session(db_path: str | Path, record: Dict[str, Any]) -> bool:
        """Idempotently insert one canonical session dict into `db_path`.

        Returns True if inserted, False if `session_id` was already present.
        """
        sid = str(record["session_id"])
        src = str(record.get("source_id") or "imported")
        uid = record.get("user_id")
        started_at = float(record.get("started_at") or 0.0)
        ended_at = float(record["ended_at"]) if record.get("ended_at") is not None else None
        self_report = str(record.get("self_report") or "")

        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(db_path))
        _init_and_migrate(conn)
        try:
            existing = conn.execute(
                "SELECT 1 FROM sessions WHERE session_id=? LIMIT 1", (sid,)
            ).fetchone()
            if existing is not None:
                return False

            cur = conn.execute(
                "INSERT INTO sessions (source_id, session_id, user_id, started_at, ended_at, self_report) "
                "VALUES (?,?,?,?,?,?)",
                (src, sid, uid, started_at, ended_at, self_report),
            )
            pk = cur.lastrowid

            for idx, f in enumerate(record.get("frames") or []):
                metrics = f.get("metrics")
                if metrics is None:
                    # Support flat phone-frame style {ts, hr, hrv_rmssd}
                    metrics = {
                        k: float(f[k])
                        for k in ("hr", "hrv_rmssd", "eda", "breath_rate")
                        if f.get(k) is not None
                    }
                conn.execute(
                    "INSERT INTO frames (session_id, ts, seq, source_id, metrics) VALUES (?,?,?,?,?)",
                    (pk, float(f.get("ts", started_at)), f.get("seq", idx + 1),
                     f.get("source_id") or src, json.dumps(metrics)),
                )

            for e in record.get("estimates") or []:
                conn.execute(
                    "INSERT INTO estimates (session_id, ts, source_id, band, confidence, features) "
                    "VALUES (?,?,?,?,?,?)",
                    (pk, float(e.get("ts", ended_at or started_at)),
                     e.get("source_id") or src, str(e.get("band", "settled")),
                     float(e.get("confidence", 1.0)),
                     json.dumps(e.get("values") or {})),
                )

            for c in record.get("commands") or []:
                conn.execute(
                    "INSERT INTO commands (session_id, ts, source_id, modality, intensity, "
                    "duration_s, observed, target, params) VALUES (?,?,?,?,?,?,?,?,?)",
                    (pk, float(c.get("ts", started_at)), c.get("source_id") or src,
                     str(c.get("modality", "none")), float(c.get("intensity", 0.0)),
                     float(c.get("duration_s", 0.0)),
                     c.get("observed_state"), c.get("target_state"),
                     json.dumps(c.get("params") or {})),
                )

            for n in record.get("narrative") or []:
                conn.execute(
                    "INSERT INTO narrative (session_id, ts, state, generated, text, command_id) "
                    "VALUES (?,?,?,?,?,?)",
                    (pk, float(n.get("ts", ended_at or started_at)),
                     n.get("state"), int(bool(n.get("generated", False))),
                     str(n.get("text", "")), n.get("command_id")),
                )

            conn.commit()
            return True
        finally:
            conn.close()

    @classmethod
    def import_dash_sessions(cls, session_db_path: str | Path,
                             dash_db_path: str | Path) -> int:
        """Bridge `phone_test_sessions` from the Dash SQLite DB into the unified
        `SessionStore` SQLite DB. Idempotent across repeated runs; returns the
        number of newly imported sessions."""
        dash_conn = sqlite3.connect(f"file:{dash_db_path}?mode=ro", uri=True)
        imported = 0
        try:
            rows = dash_conn.execute(
                "SELECT id, user_id, source, started_at, ended_at, band, "
                "narrative, self_report, frames_json FROM phone_test_sessions "
                "ORDER BY started_at ASC"
            ).fetchall()
        finally:
            dash_conn.close()

        for sid, uid, src, st, et, band, narr, rep, fjson in rows:
            raw_frames = json.loads(fjson) if fjson else []
            frames = []
            for idx, rf in enumerate(raw_frames):
                metrics = {
                    k: float(rf[k])
                    for k in ("hr", "hrv_rmssd", "eda", "breath_rate")
                    if rf.get(k) is not None
                }
                frames.append({
                    "ts": float(rf.get("ts", st)),
                    "seq": idx + 1,
                    "source_id": src,
                    "metrics": metrics,
                })
            estimates = [{
                "ts": float(et or st),
                "source_id": src,
                "band": band,
                "confidence": 1.0,
                "values": {},
            }] if band else []
            narratives = [{
                "ts": float(et or st),
                "state": band or "settled",
                "generated": False,
                "text": narr,
                "command_id": None,
            }] if narr else []
            record = {
                "schema_version": CANONICAL_SCHEMA_VERSION,
                "session_id": sid,
                "source_id": src,
                "user_id": uid,
                "started_at": st,
                "ended_at": et,
                "self_report": rep or "",
                "frames": frames,
                "estimates": estimates,
                "commands": [],
                "narrative": narratives,
            }
            if cls.import_canonical_session(session_db_path, record):
                imported += 1
        return imported
