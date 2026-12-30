"""AI 가 답을 보내기 직전에, 근거 없이 한 말을 찾아 돌려보낸다.

코딩 도구의 멈춤 훅으로 붙인다. 표준 입력으로 {"transcript_path": ..., "stop_hook_active": ...} 를 받고,
걸리면 까닭을 표준 오류에 적고 2 로 끝난다. 대화 기록은 한 줄에 JSON 하나다.
"""
import json
from pathlib import Path
import re
import sys

# (답에 이런 말이 있으면, 이번 차례에 이 명령이 성공했어야 한다, 돌려보내는 말)
NEEDS_RUN = [
    (re.compile(r"시험(을|은|이)?\s*(모두|전부)?\s*통과"), re.compile(r"\bunittest\b|\bpytest\b"),
     "시험이 통과했다고 적었는데 이번 차례에 성공한 시험 실행이 없어요. 돌린 뒤 결과를 적으세요."),
    (re.compile(r"머지해도\s*(돼|됩|괜찮)|순서는?\s*상관\s*없"), re.compile(r"\bmerge_check\b"),
     "머지를 안내했는데 이번 차례에 성공한 merge_check 가 없어요. 못 돌리면 확인 못 했다고 적으세요."),
]
DECIDED = re.compile(r"사용자(가|께서)?\s*(결정|선택)")
CHOSE = re.compile(r"결정|그걸로|그렇게\s*(해|하자|진행)|\d\s*번(으로|이\s*좋)")


def last_turn(lines):
    """마지막 사용자 말부터의 {user, answer, commands}. commands 는 성공한 명령만. 사용자 말이 없으면 None."""
    turn, waiting = None, {}
    for line in lines:
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        content = (entry.get("message") or {}).get("content") or []
        blocks = [{"type": "text", "text": content}] if isinstance(content, str) else content
        said = "\n".join(b["text"] for b in blocks if b.get("type") == "text")
        if entry.get("type") == "user" and said.strip():
            turn, waiting = {"user": said, "answer": "", "commands": []}, {}
            continue
        if turn is None:
            continue
        for b in blocks:
            if b.get("type") == "tool_use":
                waiting[b["id"]] = str((b.get("input") or {}).get("command", ""))
            elif b.get("type") == "tool_result" and not b.get("is_error"):
                turn["commands"].append(waiting.pop(b.get("tool_use_id"), ""))
        if entry.get("type") == "assistant":
            turn["answer"] += said + "\n"
    return turn


def problems(turn):
    if turn is None:
        return []
    out = [message for claim, command, message in NEEDS_RUN
           if claim.search(turn["answer"]) and not any(command.search(c) for c in turn["commands"])]
    if DECIDED.search(turn["answer"]) and not CHOSE.search(turn["user"]):
        out.append("사용자가 정했다고 적었는데 이번 말에는 고른 말이 없어요. 추천으로 바꾸거나 물어보세요.")
    return out


def main():
    try:
        hook = json.load(sys.stdin)
        if hook.get("stop_hook_active"):  # 한 번 돌려보낸 뒤에는 막지 않는다. 끝없이 도는 것을 막는다
            return 0
        lines = Path(hook["transcript_path"]).read_text("utf-8").splitlines()
        found = problems(last_turn(lines))
    except (ValueError, KeyError, TypeError, AttributeError, OSError):
        return 0  # 검사기가 고장 나도 일은 멈추지 않는다
    if found:
        print("\n".join(f"- {p}" for p in found), file=sys.stderr)
    return 2 if found else 0


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
