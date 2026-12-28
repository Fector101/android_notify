#!/usr/bin/env python3
"""Generate VitePress API reference pages and home version highlights.

Run with: python3 scripts/generate.py (or `npm run generate` from docs/)

The API reference is generated from live Python signatures and docstrings, and
the home page highlights come from the latest changelog entry, so both stay in
sync without manual edits.
"""

from __future__ import annotations

import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from android_notify import (  # noqa: E402
    Notification,
    NotificationHandler,
    NotificationStyles,
    send_notification,
)
from android_notify.media import MediaNotification  # noqa: E402
from android_notify.media.music.helper import (  # noqa: E402
    MediaPermissionHandler,
    SoundLoader,
)

OUT = ROOT / "docs" / "reference"

NOTIFICATION_GROUPS: list[tuple[str, list[str]]] = [
    (
        "Sending & updating",
        ["send", "send_", "refresh", "updateTitle", "updateMessage", "cancel", "cancelAll", "isInTray"],
    ),
    (
        "Content & styling",
        [
            "addLine", "setLines", "setBigText", "setSubText", "setBigPicture",
            "setLargeIcon", "setSmallIcon", "setColor", "setData", "setWhen", "isUsingCustom",
        ],
    ),
    ("Buttons & callbacks", ["addButton", "removeButtons"]),
    ("Progress bars", ["updateProgressBar", "showInfiniteProgressBar", "removeProgressBar"]),
    (
        "Channels",
        [
            "createChannel", "channelExists", "doChannelsExist",
            "getChannels", "deleteChannel", "deleteAllChannel",
        ],
    ),
    ("Sound & vibration", ["setSound", "setVibrate", "fVibrate"]),
    ("Behaviour & priority", ["setObeyUserClear", "setOnlyAlertOnce", "setPriority"]),
    (
        "Foreground services & internals",
        ["fill_args", "start_building", "start_foreground_service", "validate_args"],
    ),
]


def signature(obj: object) -> str:
    try:
        return str(inspect.signature(obj))
    except (TypeError, ValueError):
        return "(...)"


def clean_doc(raw: str) -> str:
    """Turn reST/Google-style docstrings into readable Markdown."""
    lines = (raw or "").strip().splitlines()
    out: list[str] = []
    in_params = False
    in_google_args = False
    in_returns = False
    returns: list[str] = []

    def inline(text: str) -> str:
        text = re.sub(r"``([^`]+)``", r"`\1`", text)
        text = re.sub(r":(?:class|meth|func|attr|mod):`~?([^`]+)`", r"`\1`", text)
        return text.strip()

    for line in lines:
        stripped = line.strip()

        if stripped.lower() in {"args:", "arguments:", "parameters:"}:
            in_params = False
            in_google_args = True
            in_returns = False
            out.append("**Parameters**")
            out.append("")
            continue

        if stripped.lower() in {"returns:", "return:"}:
            in_params = False
            in_google_args = False
            in_returns = True
            continue

        m = re.match(r":(?:param|parameter|arg|argument|key|keyword)\s+([^:]+):\s*(.*)", stripped)
        if m:
            if not in_params:
                prev = next((l for l in reversed(out) if l.strip()), "")
                if not (prev.endswith(":") or prev.startswith("**") or prev == ""):
                    out += ["", "**Parameters**", ""]
            in_params = True
            in_google_args = False
            out.append(f"- `{m.group(1).strip()}` — {inline(m.group(2))}")
            continue

        m = re.match(r":(?:returns?|rtype)\s*:?\s*(.*)", stripped, re.IGNORECASE)
        if m:
            in_params = False
            in_google_args = False
            text = inline(m.group(1))
            if text:
                returns.append(text)
            continue

        m = re.match(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(?[^:)]*\)?\s*:\s*(.*)", stripped)
        if in_google_args and m and line.startswith((" ", "\t")):
            out.append(f"- `{m.group(1)}` — {inline(m.group(2))}")
            continue

        if (in_params or in_google_args or in_returns) and line.startswith((" ", "\t")) and stripped:
            if out:
                out[-1] += " " + inline(stripped)
            continue

        if in_params and not stripped:
            in_params = False
        if stripped and not line.startswith((" ", "\t")):
            in_google_args = False
            in_returns = False
        out.append(inline(line) if stripped else "")

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if returns:
        text = (text + "\n\n" if text else "") + "**Returns:** " + " ".join(returns)
    return text


def method_block(owner: str, name: str, obj: object, heading: str = "###") -> str:
    if name == "__init__":
        sig_line = f"{owner}{signature(obj)}"
        title = "Constructor"
    else:
        sig_line = f"{owner}.{name}{signature(obj)}"
        title = f"`{name}`"

    parts = [f"{heading} {title}", "", "```python", sig_line, "```", ""]
    doc = clean_doc(inspect.getdoc(obj) or "")
    if doc:
        parts += [doc, ""]
    return "\n".join(parts).rstrip()


def class_methods(cls: type) -> list[tuple[str, object]]:
    members = [
        (name, member)
        for name, member in inspect.getmembers(cls)
        if not name.startswith("_") and (inspect.isfunction(member) or inspect.ismethod(member))
    ]
    return members


BOILERPLATE_INIT_DOC = "Initialize self.  See help(type(self)) for accurate signature."


def render_constructor(cls: type, heading: str = "##") -> list[str]:
    init = getattr(cls, "__init__", None)
    if init is object.__init__:
        return []
    out = [f"{heading} Constructor", "", "```python", f"{cls.__name__}{signature(init)}", "```", ""]
    init_doc = clean_doc(inspect.getdoc(init) or "")
    if init_doc and init_doc != BOILERPLATE_INIT_DOC:
        out += [init_doc, ""]
    return out


def render_grouped_class(cls: type, groups: list[tuple[str, list[str]]]) -> str:
    methods = dict(class_methods(cls))
    out = render_constructor(cls)
    used: set[str] = set()

    for title, names in groups:
        present = [n for n in names if n in methods]
        if not present:
            continue
        used.update(present)
        out += [f"## {title}", ""]
        for n in sorted(present):
            out += [method_block(cls.__name__, n, methods[n]), ""]

    leftovers = sorted(set(methods) - used)
    if leftovers:
        out += ["## Other methods", ""]
        for n in leftovers:
            out += [method_block(cls.__name__, n, methods[n]), ""]

    return "\n".join(out).rstrip() + "\n"


def render_simple_class(cls: type, heading: str = "##", include_heading: bool = True) -> str:
    methods = class_methods(cls)
    out = []
    if include_heading:
        out += [f"{heading} {cls.__name__}", ""]
        doc = clean_doc(inspect.getdoc(cls) or "")
        if doc:
            out += [doc, ""]
    out += render_constructor(cls, heading="###")
    for name, obj in methods:
        out += [method_block(cls.__name__, name, obj), ""]
    return "\n".join(out).rstrip() + "\n"


def shorten_highlight(text: str, max_len: int = 80) -> str:
    """Reduce a changelog bullet to a short one-line highlight."""
    text = re.split(r"(?::|\s+\(|\s+—|\.\s)", text, maxsplit=1)[0].strip()
    if len(text) > max_len:
        text = text[:max_len].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return text


def generate_home_highlights() -> None:
    """Build the home page's short "What's new" block from the latest changelog entry."""
    changelog = (OUT / "changelog.md").read_text()
    versions = list(re.finditer(r"^## Version\s+([\d.]+)\s*$", changelog, re.MULTILINE))
    if not versions:
        return

    first = versions[0]
    version = first.group(1)
    body = changelog[first.end(): versions[1].start() if len(versions) > 1 else len(changelog)]

    # Use hand-written highlight bullets for this version when available.
    data_file = OUT.parent / ".vitepress" / "version-highlights.json"
    all_highlights = json.loads(data_file.read_text()) if data_file.exists() else {}
    highlights = all_highlights.get(version)

    if not highlights:
        improvements = re.search(r"\*\*Improvements\*\*(.*?)(?=\*\*[A-Za-z]+\*\*|\Z)", body, re.DOTALL)
        source = improvements.group(1) if improvements else body
        highlights = [shorten_highlight(b) for b in re.findall(r"^- (.+)$", source, re.MULTILINE)[:2]]
        highlights = [re.sub(r"\s+", " ", h).strip() for h in highlights]

    anchor = "version-" + version.replace(".", "-")
    payload = {
        "version": version,
        "highlights": highlights,
        "link": f"/reference/changelog#{anchor}",
    }
    generated = OUT.parent / ".vitepress" / "generated"
    generated.mkdir(parents=True, exist_ok=True)
    (generated / "version-highlights.json").write_text(json.dumps(payload, indent=2) + "\n")
    old = generated / "version-highlights.md"
    if old.exists():
        old.unlink()
    print("Generated home version highlights for v" + version)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    (OUT / "notification.md").write_text(
        "# Notification\n\n"
        + clean_doc(inspect.getdoc(Notification) or "")
        + "\n\n"
        + render_grouped_class(Notification, NOTIFICATION_GROUPS)
    )

    (OUT / "notification-handler.md").write_text(
        "# NotificationHandler\n\n"
        "Handles permission prompts, click/open state, and notification callback payloads.\n\n"
        + render_simple_class(NotificationHandler, include_heading=False)
        + "\n"
    )

    media = ["# Media API", "", "Media playback notification and helpers.", ""]
    media.append(render_simple_class(MediaNotification))
    media.append("")
    media.append(render_simple_class(SoundLoader))
    media.append("")
    media.append(render_simple_class(MediaPermissionHandler))
    (OUT / "media.md").write_text("\n".join(media).rstrip() + "\n")

    utilities = [
        "# Utilities",
        "",
        "## `send_notification`",
        "",
        "```python",
        f"send_notification{signature(send_notification)}",
        "```",
        "",
        clean_doc(inspect.getdoc(send_notification) or ""),
        "",
        "---",
        "",
        "## `NotificationStyles` (deprecated)",
        "",
        clean_doc(inspect.getdoc(NotificationStyles) or ""),
        "",
        "### Constants",
        "",
    ]
    for name, value in vars(NotificationStyles).items():
        if not name.startswith("_") and not callable(value):
            utilities.append(f"- `{name}` = `{value!r}`")
    utilities.append("")
    for name, obj in class_methods(NotificationStyles):
        utilities.append(method_block("NotificationStyles", name, obj))
        utilities.append("")
    (OUT / "utilities.md").write_text("\n".join(utilities).rstrip() + "\n")

    (OUT / "api.md").write_text(
        "# API Reference\n\n"
        "API reference for the `android_notify` package.\n\n"
        "## Modules\n\n"
        "- [Notification](./notification) — create, style, send, update, and cancel notifications.\n"
        "- [NotificationHandler](./notification-handler) — permission and notification-open/callback handling.\n"
        "- [Media API](./media) — `MediaNotification`, `SoundLoader`, and media permission helpers.\n"
        "- [Utilities](./utilities) — `send_notification()` and `NotificationStyles`.\n"
    )

    print("Generated API reference in", OUT)
    generate_home_highlights()


if __name__ == "__main__":
    main()
