"""redo(): take back the last undo(), as in every editor (reflex names #21, approved by Manish 2026-12-02).

Every object with undo() keeps its earlier states in _history. undo() here also remembers the state it left and the
history as it was, so redo() can put both back. A step made after undo() starts a new line of steps: then there is
nothing to redo (as in an editor), and redo() says so.
"""

from __future__ import annotations

_MISSING = object()
_STACK = "_redo_stack"
_BUSY = "_redo_busy"


def _state(obj, attrs):
    return {name: obj.__dict__.get(name, _MISSING) for name in attrs}


def undo_with_redo(obj, attrs, undo_now):
    """Run undo_now() and, when it took a step back, remember what redo() needs."""
    if obj.__dict__.get(_BUSY):  # an undo() inside another undo() (a block on disk): the outer one remembers
        return undo_now()
    history = obj.__dict__.get("_history")
    before_state = _state(obj, attrs)
    before_history = list(history) if history is not None else None
    object.__setattr__(obj, _BUSY, True)
    try:
        result = undo_now()
    finally:
        object.__setattr__(obj, _BUSY, False)
    history = obj.__dict__.get("_history")
    if history is not None and before_history is not None and len(history) < len(before_history):
        stack = obj.__dict__.get(_STACK)
        if stack is None:
            stack = []
            object.__setattr__(obj, _STACK, stack)
        after = {name: id(value) for name, value in _state(obj, attrs).items()}
        stack.append((before_state, before_history, after, len(history)))
    return result


def redo(obj, attrs, kind):
    """Put back the state the last undo() took away; print what came back."""
    stack = obj.__dict__.get(_STACK) or []
    history = obj.__dict__.get("_history")
    if not stack:
        print(f"Nothing to redo: undo() has not taken a step back on this {kind}.")
        return obj
    before_state, before_history, after, length = stack[-1]
    now = {name: id(value) for name, value in _state(obj, attrs).items()}
    if now != after or history is None or len(history) != length:
        stack.clear()
        print(f"Nothing to redo: a step was made on this {kind} after undo(), so the steps undo() took back are "
              "gone (as in an editor).")
        return obj
    stack.pop()
    for name, value in before_state.items():
        if value is _MISSING:
            obj.__dict__.pop(name, None)
        else:
            object.__setattr__(obj, name, value)
    back = before_history[len(history):]
    history[:] = before_history
    if hasattr(obj, "_cache"):
        object.__setattr__(obj, "_cache", None)
    said = [str(entry[1] if kind == "chart" else entry[0]) for entry in back]
    print("Redone: " + "; ".join(said) if said else "Redone.")
    return obj
