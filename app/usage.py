"""One list per synchronous API operation. Store only provider counters."""
from contextlib import contextmanager
from contextvars import ContextVar

_active = ContextVar("gemini_calls", default=None)


@contextmanager
def track():
    calls = []
    token = _active.set(calls)
    try:
        yield calls
    finally:
        _active.reset(token)


FIELDS = {"input": "promptTokenCount", "output": "candidatesTokenCount",
          "thinking": "thoughtsTokenCount", "total": "totalTokenCount"}


def begin(model):
    call = dict.fromkeys(FIELDS)
    call["model"] = model
    calls = _active.get()
    if calls is not None:
        calls.append(call)
    return call


def capture(call, metadata):
    if isinstance(metadata, dict):
        for key, field in FIELDS.items():
            value = metadata.get(field)
            if type(value) is int and value >= 0:
                call[key] = value
