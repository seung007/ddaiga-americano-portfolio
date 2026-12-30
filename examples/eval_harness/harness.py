"""정답표로 채점하고 앞 결과와 비교한다.

    python examples/eval_harness/harness.py

답은 원인 이름 하나이고, None 은 모름이다. 정답이 None 인 문제는 사람도 원인을 모르는 문제다.
"""
from collections import Counter
import json
from pathlib import Path

RIGHT, WRONG, UNKNOWN = "맞음", "틀림", "모름"
MADE_UP, HONEST = "지어냄", "모름이 맞음"


def vote(answers):
    """같은 문제를 여러 번 푼 답을 하나로. 절반을 넘긴 답이 없으면 모름."""
    top, count = Counter(answers).most_common(1)[0]
    return top if count * 2 > len(answers) else None


def grade(truth, answers):
    """문제 번호 → 판정. 답이 빠진 문제가 있으면 멈춘다."""
    if truth.keys() != answers.keys():
        raise ValueError(f"문제와 답이 맞지 않음: {sorted(truth.keys() ^ answers.keys())}")
    out = {}
    for item, want in truth.items():
        got = answers[item]
        if want is None:
            out[item] = HONEST if got is None else MADE_UP
        else:
            out[item] = UNKNOWN if got is None else RIGHT if got == want else WRONG
    return out


def by_kind(truth, marks):
    """원인 종류마다 가장 나쁜 판정. 같은 실패가 되풀이되면 건수가 부풀려져서 따로 센다."""
    kinds = {}
    for item, want in truth.items():
        if want is not None:
            kinds.setdefault(want, []).append(marks[item])
    return {k: next(m for m in (WRONG, UNKNOWN, RIGHT) if m in found) for k, found in kinds.items()}


def compare(truth, before, after, held=()):
    """두 결과를 나란히. held 는 고치는 동안 답을 보지 않은 문제라 따로 센다."""
    a, b = grade(truth, before), grade(truth, after)
    held = set(held)
    count = lambda marks, items: dict(Counter(marks[i] for i in items))
    groups = {"본 문제": [i for i in truth if i not in held], "떼어 둔 문제": [i for i in truth if i in held]}
    return {
        "건수": {name: (count(a, items), count(b, items)) for name, items in groups.items()},
        "종류": (by_kind(truth, a), by_kind(truth, b)),
        "좋아짐": [i for i in truth if b[i] in (RIGHT, HONEST) and a[i] not in (RIGHT, HONEST)],
        "나빠짐": [i for i in truth if a[i] in (RIGHT, HONEST) and b[i] not in (RIGHT, HONEST)],
        "새로 틀림": [i for i in truth if b[i] in (WRONG, MADE_UP) and a[i] not in (WRONG, MADE_UP)],
    }


def main():
    data = json.loads(Path(__file__).with_name("sample.json").read_text("utf-8"))
    runs = {name: {i: vote(tries) for i, tries in data[name].items()} for name in ("before", "after")}
    result = compare(data["truth"], runs["before"], runs["after"], data["held"])
    for name, (old, new) in result["건수"].items():
        print(f"{name}: 전 {old} → 뒤 {new}")
    print(f"종류: 전 {result['종류'][0]} → 뒤 {result['종류'][1]}")
    for name in ("좋아짐", "나빠짐", "새로 틀림"):
        print(f"{name}: {result[name]}")


if __name__ == "__main__":
    main()
