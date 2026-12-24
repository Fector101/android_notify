"""Guard against calling instance methods on temporary Java receivers in android_notify.

pyjnius 1.7.0 stores the receiver of an instance method on the shared
``JavaMethod.j_self`` descriptor. If the Java receiver is a temporary expression
(``Foo().bar()`` or ``get_notification_manager().notify(...)``), another thread
can overwrite that descriptor and delete the receiver's JNI global reference
while this thread is inside ``Call*MethodA``, aborting ART with
``jobject is an invalid global reference``. Bind Java receivers to named locals
before calling instance methods on them.
"""

import ast
from pathlib import Path

import pytest

ANDROID_NOTIFY = Path(__file__).resolve().parent.parent / "android_notify"

# Calls known to return pure-Python objects (never JNI global references).
# Exemptions are keyed on the receiver expression, not on method names, so a
# Java chain like connection.getInputStream().close() is still caught.
_PYTHON_ROOTS = {
    "files", "get_package_name", "input", "open", "set", "str", "super", "vars",
}

_PYTHON_ATTRIBUTE_ROOTS = {
    ("instance", "properties"),
    ("logging", "getLogger"),
    ("os", "getenv"),
    ("threading", "Timer"),
    ("threading", "Thread"),
}

# Methods safe to chain on a known Python value or a plain Python variable.
_PYTHON_VALUE_METHODS = {
    "__init__", "__new__", "close", "decode", "encode", "format", "items",
    "joinpath", "keys", "lower", "replace", "setLevel", "split", "start",
    "startswith", "strip", "upper",
}


def _is_python_receiver(call_node):
    """True when `call_node` is known to produce a Python (non-JNI) object."""
    if not isinstance(call_node, ast.Call):
        return False
    func = call_node.func
    if isinstance(func, ast.Name):
        return func.id in _PYTHON_ROOTS
    if isinstance(func, ast.Attribute):
        parts = []
        node = func
        while isinstance(node, ast.Attribute):
            parts.append(node.attr)
            node = node.value
        if isinstance(node, ast.Name):
            parts.append(node.id)
            return tuple(reversed(parts)) in _PYTHON_ATTRIBUTE_ROOTS
    return False


def _is_safe_chain(node):
    """True when every link of a chained call is known to be pure Python."""
    methods = []
    current = node
    while isinstance(current, ast.Call) and isinstance(current.func, ast.Attribute):
        methods.append(current.func.attr)
        receiver = current.func.value
        if isinstance(receiver, ast.Call) and _is_python_receiver(receiver):
            return all(method in _PYTHON_VALUE_METHODS for method in methods)
        current = receiver
    return isinstance(current, (ast.Name, ast.Constant)) and all(
        method in _PYTHON_VALUE_METHODS for method in methods
    )


def _offenders(node_or_source):
    """Line numbers of chained calls on possibly temporary Java receivers."""
    tree = (ast.parse(node_or_source) if isinstance(node_or_source, str)
            else node_or_source)
    return sorted({
        node.lineno for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Call)
        and not _is_safe_chain(node)
    })


def _files():
    return sorted(p for p in ANDROID_NOTIFY.rglob("*.py")
                  if p.relative_to(ANDROID_NOTIFY).as_posix() != "internal/facade.py")


@pytest.mark.parametrize("path", _files(), ids=lambda p: p.relative_to(ANDROID_NOTIFY).as_posix())
def test_no_instance_method_on_temporary_java_receiver(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    offenders = _offenders(tree)
    assert not offenders, (
        f"{path.relative_to(ANDROID_NOTIFY)}: chained call on a possibly "
        f"temporary Java receiver at lines {offenders}; "
        "bind the receiver to a named local first"
    )


@pytest.mark.parametrize("source, expected_offenders", [
    ("connection.getInputStream().close()", [1]),
    ("connection.getInputStream().read()", [1]),
    ("ActionBuilder(icon, title, intent).build()", [1]),
    ("MediaMetadataBuilder().putString(k, v).build()", [1]),
    ("open(path).close()", []),
    ("threading.Thread(target=f).start()", []),
    ("super().__init__(**kwargs)", []),
    ("channel_name.replace(' ', '_').lower()", []),
])
def test_guard_distinguishes_java_and_python_chains(source, expected_offenders):
    assert _offenders(source) == expected_offenders
