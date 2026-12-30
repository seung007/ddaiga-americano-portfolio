# 정답표로 채점하고 비교하기

고치기 전과 뒤를 같은 문제로 채점해서 나란히 봐요. 좋아진 것만이 아니라 나빠진 것도 같이 나와요.

- 모름과 틀림을 나눠 세요
- 사람도 원인을 모르는 문제에 원인을 대면 지어냄으로 세요
- 같은 문제를 여러 번 풀게 하고, 절반을 넘긴 답만 써요
- 같은 실패가 되풀이되면 건수가 부풀려져서, 원인 종류로도 세요
- 고치는 동안 보지 않은 문제는 따로 세요

`sample.json` 은 지어낸 문제 6개예요. 돌려 보면 좋아진 문제 셋 옆에 나빠진 문제 둘이 보여요.

```bash
python examples/eval_harness/harness.py
python -m unittest discover -s examples/eval_harness
```
