from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from threading import RLock
from typing import Dict

from agent.state import CDFState, default_state


@dataclass
class SessionRecord:
    session_id: str
    state: CDFState
    updated_at: datetime


class InMemorySessionStore:
    def __init__(self) -> None:
        self._lock = RLock()
        self._sessions: Dict[str, SessionRecord] = {}

    def create(self, *, session_id: str, patient_id: str) -> SessionRecord:
        with self._lock:
            rec = SessionRecord(
                session_id=session_id,
                state=default_state(session_id=session_id, patient_id=patient_id),
                updated_at=datetime.now(timezone.utc),
            )
            self._sessions[session_id] = rec
            return rec

    def get(self, session_id: str) -> SessionRecord | None:
        with self._lock:
            return self._sessions.get(session_id)

    def save(self, *, session_id: str, state: CDFState) -> SessionRecord:
        with self._lock:
            rec = self._sessions.get(session_id)
            if not rec:
                raise KeyError("session_not_found")
            rec.state = state
            rec.updated_at = datetime.now(timezone.utc)
            return rec


store = InMemorySessionStore()

