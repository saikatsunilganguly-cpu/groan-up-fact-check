import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))


class FakeClient:
    """Stands in for the OpenAI client so tests never call the network."""

    def __init__(self, reply="Octopuses have three hearts [f002].", error=None):
        self.reply, self.error, self.calls = reply, error, 0
        self.prompt = ""
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.calls += 1
        self.prompt = "\n".join(m["content"] for m in kwargs["messages"])
        if self.error:
            raise self.error
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=self.reply))], usage=None)


@pytest.fixture
def fake_client():
    return FakeClient
