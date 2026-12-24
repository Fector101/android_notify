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

# Pure-Python chained calls that do not involve JNI global references.
PYTHON_CHAIN_METHODS = {
    "__init__", "__new__", "close", "decode", "encode", "format", "getenv",
    "getLogger", "items", "joinpath", "keys", "lower", "replace", "setLevel",
    "split", "start", "startswith", "strip", "upper",
}


def _files():
    return sorted(p for p in ANDROID_NOTIFY.rglob("*.py")
                  if p.relative_to(ANDROID_NOTIFY).as_posix() != "internal/facade.py")


@pytest.mark.parametrize("path", _files(), ids=lambda p: p.relative_to(ANDROID_NOTIFY).as_posix())
def test_no_instance_method_on_temporary_java_receiver(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    offenders = [
        node.lineno for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Call)
        and node.func.attr not in PYTHON_CHAIN_METHODS
    ]
    assert not offenders, (
        f"{path.relative_to(ANDROID_NOTIFY)}: chained call on a possibly "
        f"temporary Java receiver at lines {offenders}; "
        "bind the receiver to a named local first"
    )
