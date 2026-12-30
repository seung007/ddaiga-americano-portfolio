"""실패 기록에서 행동을 고르고, 안전 검사를 모두 지났을 때만 실행한다.

순서: choose(행동 고르기) → blocks(막는 까닭 모으기) → respond(기록하고 한 번 부르기)
로그 글은 자료로만 다룬다. 정해 둔 모양에 맞는지만 보고, 맞는 모양이 없으면 모름이다.
"""
import re

RETRY, TURN_OFF, FIX_CODE, UNKNOWN = "retry", "turn_off_source", "fix_code", "unknown"
RULES = [
    (re.compile(r"^(connection reset|name lookup failed|HTTP 429)\b"), RETRY),
    (re.compile(r"^source \S+ refused \d+ runs in a row$"), TURN_OFF),
    (re.compile(r"^test failed: "), FIX_CODE),
]
# 여러 문제가 섞이면 앞의 것이 대표다. RETRY 가 맨 뒤라서, 모든 문제가 일시적일 때만 다시 돌린다
ORDER = (TURN_OFF, FIX_CODE, UNKNOWN, RETRY)
PER_PROBLEM, PER_DAY = 1, 3


def choose(problems):
    """문제 줄 목록 → (행동, 근거 줄)."""
    found = [(next((a for shape, a in RULES if shape.search(p)), UNKNOWN), p) for p in problems]
    if not found:
        return UNKNOWN, "기록이 없음"
    return min(found, key=lambda pair: ORDER.index(pair[0]))


def blocks(action, reason, failed, runs, log, today, stopped=False):
    """실행을 막는 까닭 전부. 빈 목록일 때만 실행한다."""
    why = []
    if stopped:
        why.append("긴급 정지가 켜져 있음")
    if action == UNKNOWN:
        why.append("원인을 모름")
    elif action != RETRY:
        why.append(f"{action} 은 사람이 할 일")
    if failed["status"] != "failure":
        why.append("실패로 끝난 회차가 아님")
    if failed["day"] != today:
        why.append("오늘 몫의 실패가 아님")
    if failed["id"] in {row.get("started") for row in log}:
        why.append("우리가 부른 회차라 다시 반응하지 않음")
    if not runs:  # 목록을 못 읽은 것과 도는 회차가 없는 것은 다르다
        why.append("회차 목록을 읽지 못함")
    else:
        if any(r["status"] == "running" for r in runs):
            why.append("다른 회차가 도는 중")
        if any(r["status"] == "success" and r["day"] == today for r in runs):
            why.append("오늘 몫이 이미 성공함")
    tried = [row for row in log if row["day"] == today]
    if len(tried) >= PER_DAY:
        why.append("하루 횟수를 다 씀")
    if sum(row["reason"] == reason for row in tried) >= PER_PROBLEM:
        why.append("같은 문제로 오늘 이미 실행함")
    return why


def respond(failed, runs, log, today, start, stopped=False, dry_run=True):
    """start 는 회차를 하나 띄우고 번호를 돌려주는 함수. 기본은 보여 주기만 한다."""
    action, reason = choose(failed["problems"])
    why = blocks(action, reason, failed, runs, log, today, stopped)
    result = {"action": action, "reason": reason, "blocked": why, "started": None}
    if why or dry_run:
        return result
    row = {"day": today, "reason": reason, "started": None}
    log.append(row)  # 먼저 적는다. 부르다 죽어도 한 번 쓴 것으로 남는다
    row["started"] = result["started"] = start()
    return result
