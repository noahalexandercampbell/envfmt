from __future__ import annotations

import re
from typing import Iterable, List, Optional


class EnvEntry:
    __slots__ = ("key", "value", "comment", "export", "blank")

    def __init__(
        self,
        key: str = "",
        value: str = "",
        comment: str = "",
        export: bool = False,
        blank: bool = False,
    ) -> None:
        self.key = key
        self.value = value
        self.comment = comment
        self.export = export
        self.blank = blank

    def __repr__(self) -> str:
        return (
            f"EnvEntry(key={self.key!r}, value={self.value!r}, "
            f"comment={self.comment!r}, export={self.export}, blank={self.blank})"
        )


_ENTRY_RE = re.compile(
    r"^(?P<export>\s*export\s+)?"
    r"(?P<key>[A-Za-z_][A-Za-z0-9_]*)\s*=\s*"
    r"(?P<value>.*?)\s*"
    r"(?P<comment>#.*)?$"
)


def _needs_quotes(value: str) -> bool:
    if value == "":
        return False
    if value.startswith(("'", '"')) and value.endswith(("'", '"')):
        return False
    needs = False
    for ch in value:
        if ch == " " or ch == "\t":
            needs = True
            break
        if ch in {"#", "\\", '"', "'", "$", "`", "&", "|", ";", "<", ">"}:
            needs = True
            break
    return needs


def _quote_value(value: str) -> str:
    if value == "":
        return '""'
    if _needs_quotes(value):
        return '"' + value.replace('"', '\\"') + '"'
    return value


def parse_text(text: str) -> List[EnvEntry]:
    entries: List[EnvEntry] = []
    for raw_line in text.splitlines():
        line = raw_line.rstrip("\n").rstrip("\r")
        if line.strip() == "":
            entries.append(EnvEntry(blank=True))
            continue
        if line.strip().startswith("#"):
            comment = line.strip()
            entries.append(EnvEntry(comment=comment))
            continue
        match = _ENTRY_RE.match(line)
        if not match:
            entries.append(EnvEntry(comment="# " + line.strip()))
            continue
        entries.append(
            EnvEntry(
                key=match.group("key"),
                value=match.group("value").rstrip(),
                comment=(match.group("comment") or "").rstrip(),
                export=bool(match.group("export")),
            )
        )
    return entries


def format_entries(
    entries: Iterable[EnvEntry],
    *,
    sort: bool = True,
    lowercase_keys: bool = True,
    drop_empty: bool = False,
    drop_blank: bool = False,
    drop_comments: bool = False,
) -> str:
    lines: List[str] = []
    working = list(entries)

    if drop_blank:
        working = [entry for entry in working if not entry.blank]

    assignments = []
    non_assignments = []

    for entry in working:
        if entry.blank:
            non_assignments.append(entry)
        elif entry.key:
            assignments.append(entry)
        else:
            non_assignments.append(entry)

    if drop_empty:
        assignments = [entry for entry in assignments if entry.value != ""]

    if sort:
        assignments.sort(key=lambda entry: entry.key.lower())

    if lowercase_keys:
        assignments = [
            EnvEntry(
                key=entry.key.lower(),
                value=entry.value,
                comment=entry.comment,
                export=entry.export,
                blank=entry.blank,
            )
            for entry in assignments
        ]

    if not drop_comments:
        for entry in non_assignments:
            if entry.blank and not drop_blank:
                lines.append("")
            elif entry.comment:
                lines.append(entry.comment)

    for entry in assignments:
        prefix = "export " if entry.export else ""
        value = _quote_value(entry.value)
        line = f"{prefix}{entry.key}={value}"
        if entry.comment and not drop_comments:
            line = f"{line} {entry.comment}"
        lines.append(line)

    formatted = "\n".join(lines)
    if text_has_trailing_newline(working, drop_blank, drop_comments):
        formatted += "\n"
    return formatted


def text_has_trailing_newline(
    entries: List[EnvEntry],
    drop_blank: bool,
    drop_comments: bool,
) -> bool:
    for entry in reversed(entries):
        if entry.blank:
            if not drop_blank:
                return True
            continue
        if entry.comment:
            if not drop_comments:
                return True
            continue
        if entry.key:
            return True
    return False


def format_text(
    text: str,
    *,
    sort: bool = True,
    lowercase_keys: bool = True,
    drop_empty: bool = False,
    drop_blank: bool = False,
    drop_comments: bool = False,
) -> str:
    entries = parse_text(text)
    return format_entries(
        entries,
        sort=sort,
        lowercase_keys=lowercase_keys,
        drop_empty=drop_empty,
        drop_blank=drop_blank,
        drop_comments=drop_comments,
    )


def format_file(
    path: str,
    *,
    sort: bool = True,
    lowercase_keys: bool = True,
    drop_empty: bool = False,
    drop_blank: bool = False,
    drop_comments: bool = False,
    in_place: bool = False,
) -> str:
    with open(path, "r", encoding="utf-8") as handle:
        text = handle.read()
    formatted = format_text(
        text,
        sort=sort,
        lowercase_keys=lowercase_keys,
        drop_empty=drop_empty,
        drop_blank=drop_blank,
        drop_comments=drop_comments,
    )
    if in_place:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(formatted)
    return formatted
