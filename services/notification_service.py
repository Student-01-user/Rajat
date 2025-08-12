from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Optional, Protocol, runtime_checkable


@runtime_checkable
class Subscriber(Protocol):
    """
    A subscriber interface shall be declared for Observer pattern conformance.
    """

    def notify(self, message: str) -> None:
        """
        A notification message shall be received by the subscriber.
        """
        ...


@dataclass(frozen=True)
class Notification:
    """
    A simple notification record shall be stored per customer.
    """
    id: int
    customer_id: int
    event_type: str
    message: str
    timestamp: datetime


class CustomerSubscriber:
    """
    A concrete subscriber tied to a single customer shall be provided.
    It shall collect messages for later display by the console.
    """

    def __init__(self, customer_id: int) -> None:
        self.customer_id: int = customer_id
        self.messages: List[str] = []

    def notify(self, message: str) -> None:  # pragma: no cover (trivial)
        self.messages.append(message)


class NotificationService:
    """
    A publisher service (Observer) shall fan out domain events to subscribers.
    It shall also retain a per-customer log of Notification records for retrieval.
    """

    def __init__(self) -> None:
        self._subs: Dict[int, List[Subscriber]] = {}
        self._store: Dict[int, List[Notification]] = {}
        self._seq: int = 0

    # ------------- subscription -------------

    def subscribe(self, customer_id: int, subscriber: Subscriber) -> None:
        """
        A subscriber shall be registered for a given customer id.
        """
        self._subs.setdefault(customer_id, []).append(subscriber)

    def unsubscribe_all(self, customer_id: int) -> None:
        """
        All subscribers for a customer id shall be cleared.
        """
        self._subs.pop(customer_id, None)

    # ------------- publishing -------------

    def _next_id(self) -> int:
        self._seq += 1
        return self._seq

    def publish(self, *, customer_id: int, event_type: str, message: Optional[str] = None) -> Notification:
        """
        A notification shall be created, stored, and dispatched to subscribers.
        The message shall be auto-generated when not supplied.
        """
        text = message or f"Event {event_type} for customer {customer_id}"
        record = Notification(
            id=self._next_id(),
            customer_id=customer_id,
            event_type=event_type,
            message=text,
            timestamp=datetime.now(),
        )
        self._store.setdefault(customer_id, []).append(record)

        # fan-out to subscribers (if any)
        for sub in self._subs.get(customer_id, []):
            try:
                sub.notify(text)
            except Exception:
                # Subscriber failures shall be ignored to avoid publisher failure.
                pass
        return record

    # ------------- queries -------------

    def list_notifications(self, customer_id: int) -> List[Notification]:
        """
        A read-only copy of a customer's notifications shall be returned.
        """
        return list(self._store.get(customer_id, []))

    def last_message(self, customer_id: int) -> Optional[str]:
        """
        The most recent message for a customer shall be returned when present.
        """
        records = self._store.get(customer_id, [])
        if not records:
            return None
        return records[-1].message

    def clear(self, customer_id: int) -> None:
        """
        All stored notifications for a customer shall be removed.
        """
        self._store.pop(customer_id, None)
