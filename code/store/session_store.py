"""Exosoma — session recorder (the labeled-dataset foundation).

Persists every Exosoma run to SQLite so it can later train the personal band
classifier. The three event types drive three tables:

    SenseFrames      -> frames (raw feature values per tick)
    StateEstimates   -> estimates (band + confidence, when the model produces one)
    RegulateCommands -> commands (what was output)
    self_reports     -> the LABEL: the user's own interoceptive rating of how
                        the session went (the ground truth for training).

Why this is the gating dependency: a session store with self-reports is the
"expert-label" set that every downstream model option (sklearn/LightGBM, deep
pretrain) is fine-tuned against. Start collecting labeled data from day one,
even before any classifier exists.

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

_SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    source_id   TEXT NOT NULL,
    session_id  TEXT NOT NULL,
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
    band       TEXT NOT NULL,
    confidence REAL,
    features   TEXT            -- JSON feature values
);
CREATE TABLE IF NOT EXISTS commands (
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    ts         REAL NOT NULL,
    modality   TEXT NOT NULL,
    intensity  REAL,
    duration_s REAL,
    target     TEXT,
    params     TEXT
);
CREATE TABLE IF NOT EXISTS narrative (
    session_id INTEGER NOT NULL REFERENCES sessions(id),
    ts         REAL NOT NULL,
    state      TEXT,                -- target nervous-state band
    generated  INTEGER,            -- 1 = LLM-enriched, 0 = deterministic template
    text       TEXT NOT NULL,      -- the line actually delivered
    command_id TEXT                -- optional link back to the RegulateCommand
);
CREATE INDEX IF NOT EXISTS idx_frames_sess ON frames(session_id);
CREATE INDEX IF NOT EXISTS idx_est_sess   ON estimates(session_id);
CREATE INDEX IF NOT EXISTS idx_narr_sess  ON narrative(session_id);
"""


class SessionStore:
    """Passive SQLite recorder for frames, estimates, commands + self-reports."""

    def __init__(self, bus: EventBus, db_path: str | Path,
                 source_id: str, session_id: str) -> None:
        self.bus = bus
        self.source_id = source_id
        self.session_id = session_id
        db_path = Path(db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

        # Register session row and get its id.
        cur = self._conn.execute(
            "INSERT INTO sessions (source_id, session_id, started_at) VALUES (?,?,?)",
            (source_id, session_id, time.time()),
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
        the user was given alongside their self-report label. This is the pairing
        required to later model 'which line/register actually helped'."""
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
                # Frames arrive at ~1 Hz, so per-event commit is cheap.
                self._conn.commit()
        except Exception as e:  # a broken recorder must never break the loop
            LOGGER.warning("store frame failed: %s", e)

    def _on_estimate(self, est: StateEstimate) -> None:
        try:
            with self._lock:
                self._conn.execute(
                    "INSERT INTO estimates (session_id, ts, band, confidence, features) "
                    "VALUES (?,?,?,?,?)",
                    (self._session_pk, est.timestamp, est.band.value,
                     est.confidence, json.dumps(est.values)),
                )
                self._conn.commit()
        except Exception as e:
            LOGGER.warning("store estimate failed: %s", e)

    def _on_command(self, cmd: RegulateCommand) -> None:
        try:
            with self._lock:
                self._conn.execute(
                    "INSERT INTO commands (session_id, ts, modality, intensity, "
                    "duration_s, target, params) VALUES (?,?,?,?,?,?,?)",
                    (self._session_pk, cmd.timestamp, cmd.modality.value,
                     cmd.intensity, cmd.duration_s,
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
            "SELECT ts, band, confidence, features FROM estimates WHERE session_id=?",
            (self._session_pk,),
        ).fetchall()
        return [{"ts": ts, "band": band, "confidence": conf,
                 "values": json.loads(v)} for ts, band, conf, v in rows]

    @staticmethod
    def load_all(db_path: str | Path) -> "sqlite3.Connection":
        """Open the store read-only for analytics / training across sessions."""
        return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
