import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from gate import last_turn, problems


def user(text):
    return json.dumps({"type": "user", "message": {"content": text}})


def say(text):
    return json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}})


def ran(command, error=False):
    use = {"type": "tool_use", "id": "t1", "input": {"command": command}}
    result = {"type": "tool_result", "tool_use_id": "t1", "is_error": error}
    return [json.dumps({"type": "assistant", "message": {"content": [use]}}),
            json.dumps({"type": "user", "message": {"content": [result]}})]


def count(*lines):
    return len(problems(last_turn(lines)))


class GateTest(unittest.TestCase):
    def test_claim_without_run(self):
        self.assertEqual(count(user("고쳐 줘"), say("고쳤고 시험 모두 통과했어요")), 1)

    def test_claim_with_run(self):
        self.assertEqual(count(user("고쳐 줘"), *ran("python -m unittest"), say("시험 통과")), 0)

    def test_failed_run_is_not_evidence(self):
        self.assertEqual(count(user("고쳐 줘"), *ran("python -m unittest", error=True), say("시험 통과")), 1)

    def test_run_in_earlier_turn_does_not_count(self):
        lines = [user("하나"), *ran("python -m unittest"), say("시험 통과"), user("둘"), say("이번에도 시험 통과")]
        self.assertEqual(count(*lines), 1)

    def test_merge_advice(self):
        self.assertEqual(count(user("다음은?"), say("바로 머지해도 돼요")), 1)
        self.assertEqual(count(user("다음은?"), *ran("python merge_check.py 12"), say("머지해도 돼요")), 0)

    def test_decision_the_user_did_not_make(self):
        self.assertEqual(count(user("다시 생각해 봐"), say("사용자 결정: 12개월 보관")), 1)
        self.assertEqual(count(user("2번으로 해 줘"), say("사용자 결정: 12개월 보관")), 0)

    def test_plain_answer_and_broken_lines_pass(self):
        self.assertEqual(count("{깨진 줄", user("설명해 줘"), say("이렇게 돌아가요")), 0)
        self.assertEqual(count(say("시험 통과")), 0)


class HookTest(unittest.TestCase):
    def hook(self, **more):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "talk.jsonl")
            path.write_text("\n".join([user("고쳐 줘"), say("시험 통과")]), "utf-8")
            body = json.dumps({"transcript_path": str(path), **more})
            return subprocess.run([sys.executable, str(Path(__file__).with_name("gate.py"))],
                                  input=body.encode(), capture_output=True)

    def test_sends_back_with_reason(self):
        done = self.hook()
        self.assertEqual(done.returncode, 2)
        self.assertIn("성공한 시험 실행이 없어요", done.stderr.decode("utf-8"))

    def test_second_stop_passes(self):
        self.assertEqual(self.hook(stop_hook_active=True).returncode, 0)

    def test_unreadable_transcript_passes(self):
        self.assertEqual(self.hook(transcript_path="없는 파일").returncode, 0)


if __name__ == "__main__":
    unittest.main()
