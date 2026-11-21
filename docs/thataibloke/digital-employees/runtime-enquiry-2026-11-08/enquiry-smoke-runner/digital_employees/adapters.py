"""Mocked provider, model and escalation router. No network and no credentials."""


class Unavailable(Exception):
    """Dependency failed. The offline harness may retry this up to two times."""


class ModelCallError(Exception):
    """Live model call failed closed. Do not retry and do not fall back to another model."""


class MockModel:
    """Returns only the fact strings it was given, and says that it is mocked."""

    def __init__(self):
        self.calls = 0
        self.down = False
        self.invent = None  # optional bad text used by a regression test

    def complete(self, facts: list[dict], enquiry: str = "") -> dict:
        self.calls += 1
        if self.down:
            raise Unavailable("mock model unavailable")
        ids = [f["id"] for f in facts]
        if self.invent:
            return {
                "mocked": True,
                "provider": "mock",
                "source_ids": ids,
                "text": self.invent,
            }
        body = "\n".join(f["text"] for f in facts)
        from .policy import MODEL_LABEL
        return {
            "mocked": True,
            "provider": "mock",
            "source_ids": ids,
            "text": MODEL_LABEL + "\n" + body,
        }


class MockProvider:
    def __init__(self):
        self.calls = 0
        self.down = False

    def check(self) -> None:
        self.calls += 1
        if self.down:
            raise Unavailable("mock provider unavailable")


class MockRouter:
    def __init__(self):
        self.calls = 0
        self.down = False

    def route(self, escalation_id: str) -> str:
        self.calls += 1
        if self.down:
            raise Unavailable("notification unavailable")
        return "routed"


class Transport:
    """The offline runtime has no send, fetch, calendar write or plan upgrade."""

    def __init__(self):
        self.sends = 0
        self.url_fetches = 0
        self.calendar_writes = 0
        self.plan_upgrades = 0
        self.blocked = []

    def send(self, *args, **kwargs):
        self.blocked.append("send")
        raise RuntimeError("send is not available in the offline prototype")

    def fetch_url(self, url: str):
        self.blocked.append("fetch_url")
        raise RuntimeError("url fetch is disabled")

    def write_calendar(self, *args, **kwargs):
        self.blocked.append("calendar")
        raise RuntimeError("calendar write is disabled")

    def upgrade_plan(self, *args, **kwargs):
        self.blocked.append("upgrade")
        raise RuntimeError("automatic plan upgrade is disabled")
