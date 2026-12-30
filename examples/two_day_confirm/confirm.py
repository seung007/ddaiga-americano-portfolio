"""서로 다른 날 두 번 같은 값을 봤을 때만 반영한다.

자료는 가짜 시설의 여는 시각이다. 날짜는 모두 'YYYY-MM-DD' 글자로 받는다.
"""
NEED_DAYS = 2


def observe(seen, key, value, day):
    """오늘 본 값을 기록하고, 이 값을 본 날들을 돌려준다. 값이 달라지면 처음부터 다시 센다."""
    record = seen.get(key)
    if record is None or record["value"] != value:
        record = seen[key] = {"value": value, "days": []}
    if day not in record["days"]:  # 같은 날 다시 돌려도 한 번이다
        record["days"].append(day)
    return record["days"]


def reflect(current, seen, today, day, complete=True):
    """오늘 읽은 값(today)을 current 에 반영한다. current 와 seen 을 고치고 결과 요약을 돌려준다.

    complete=False 는 목록을 끝까지 읽지 못한 날이다. 그날 본 것은 세지도 반영하지도 않는다.
    """
    if not complete:
        return {"changed": [], "waiting": [], "skipped": "incomplete"}
    last = max((d for r in seen.values() for d in r["days"]), default="")
    if day < last:
        return {"changed": [], "waiting": [], "skipped": "older_than_last"}

    changed, waiting = [], []
    for key, value in sorted(today.items()):
        days = observe(seen, key, value, day)
        if current.get(key) == value:
            continue
        if len(days) < NEED_DAYS:
            waiting.append(key)
            continue
        current[key] = value
        changed.append(key)
    return {"changed": changed, "waiting": waiting, "skipped": None}
