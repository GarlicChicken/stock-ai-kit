# picks

직접 고른 종목 CSV 를 두는 곳입니다 (두 번째 제출 방법).

```
uv run kit picks new 내_종목                 # picks/내_종목.csv 틀 만들기
uv run kit picks check picks/내_종목.csv     # 형식 · 투자 대상 점검, 점검 표는 outputs/picks/
```

열은 `종목코드,비중,이유` 입니다. 비중은 % (합 100 이하, 나머지 현금), 이유는 고른 근거 메모 (비워도 됨).
자세한 내용: `docs/picks.md`
