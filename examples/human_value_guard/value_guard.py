"""사람이 넣은 값은 덮어쓰지 않고, 다르면 차이만 알린다.

항목마다 by 칸이 있다. "bot" 이면 자동으로 넣은 것이고, 그 밖의 값이나 빈칸은 사람이 넣은 것으로 본다.
"""
BOT = "bot"
EMPTY = (None, "", [])


def merge(entries, incoming, fields):
    """(합친 결과, 바뀐 것, 사람 값과의 차이). 받은 entries 는 고치지 않는다."""
    merged = {key: dict(entry) for key, entry in entries.items()}
    updated, differs = [], []
    for key, new in sorted(incoming.items()):
        values = {f: new[f] for f in fields if new.get(f) not in EMPTY}  # 못 읽은 칸은 지우라는 뜻이 아니다
        if key not in merged:
            merged[key] = {**values, "by": BOT}
            updated.append((key, sorted(values)))
            continue
        entry = merged[key]
        changed = {f: v for f, v in values.items() if entry.get(f) != v}
        if entry.get("by") == BOT:
            if changed:
                entry.update(changed)
                updated.append((key, sorted(changed)))
            continue
        for field, value in sorted(changed.items()):
            differs.append({"key": key, "field": field, "human": entry.get(field), "read": value})
    return merged, updated, differs
