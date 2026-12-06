
from src.models import AuditEvent


class AuditService:

    def __init__(self, existing_events=None):
        self._events = list(existing_events or [])

    def record(
        self,
        actor_id,
        entry_id,
        event_type,
        details=""
    ):
        event = AuditEvent(
            actor_id=actor_id,
            entry_id=entry_id,
            event_type=event_type,
            details=details,
        )

        self._events.append(event)

        return event

    def get_events(self, entry_id=None):
        if entry_id is None:
            return list(self._events)

        return [
            event for event in self._events
            if event.entry_id == entry_id
        ]
