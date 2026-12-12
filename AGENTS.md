# 저장소 작업 규칙 (stock-ai-kit)

국내 주식 연구 키트입니다. 데이터 · 외부 연동 · 백테스트 · 연구 도구 · 결과 양식을 모듈로 나눠 두었습니다.
여러 사람이 같은 데이터 · 같은 규칙으로 결과를 내고 비교할 수 있게 하는 것이 목적이라, 아래 규칙을 지킵니다.

## 고치지 않는 것
- `kit/`(엔진 · 연동 · 연구 도구), `config/`, `data/`, `race.html`
- `pyproject.toml`, `uv.lock`, `.python-version`, `AGENTS.md`, `CLAUDE.md`, `.claude/`, `.github/`
- 패키지를 추가하거나 버전을 바꾸지 않습니다 (`uv add` · `pip install` · `uv lock --upgrade` 금지).

작업하는 곳은 `strategies/`(전략 파일) · `picks/`(직접 고른 종목) · `research/`(자유 연구)입니다.

## 라운드 묶음을 받았으면
- `data/docs/README.md` · `data/docs/규칙.md` · `data/docs/데이터_목록.md` 를 먼저 읽고 그 규칙을 따릅니다.
- 그 묶음의 자르는 날에 서 있다고 보고 일합니다. 그날 뒤의 일(주가 · 실적 · 사건)은 기억나더라도 쓰지 않고, 근거는 `data/` 의 자료에서만 찾습니다.
- 추가 데이터는 `uv run kit db list` · `uv run kit db info <이름>` 으로 보고, 전략에서는 `market.data(이름)`, 연구에서는 `from kit import db; db.table(이름, asof=날짜)` 로 씁니다 (`docs/db.md`).

## 실행
- 파이썬은 항상 `uv run`으로 실행합니다. 예: `uv run kit check`, `uv run python research/examples/factor_lab.py`
- 명령 목록: `uv run kit --help` · 문서: `README.md`

## 키 · 주문
- 외부 연동 키는 `.env`에만 있습니다. 키 값을 묻거나, 출력하거나, 다른 파일에 적지 않습니다.
  키 설정은 사용자가 터미널에서 직접 `uv run kit keys set <이름>`으로 합니다. 확인은 `uv run kit keys test`.
- 주문(매수 · 매도) 기능은 없고 만들지 않습니다. 연동은 조회만 합니다.

## 전략 파일 (`strategies/*.py`)
- `NAME` · `DESCRIPTION` · `REBALANCE`(daily · weekly · monthly · 2weeks · 3weeks · 10days 등)와 `decide(market)`를 둡니다. `decide`는 `{종목코드: 비중}`, 종목코드 목록, `{}`(전부 현금), `KEEP`(그대로 둠) 중 하나를 돌려줍니다.
- 고를 수 있는 종목은 그날의 투자 대상(`market.tradable()`)뿐입니다.
- 이미 아는 결과로 고르지 않습니다: 종목코드 · 종목 이름 · 업종 이름 · 날짜 · 연도를 코드에 직접 적지 않고, `market.name()`으로 고르지 않습니다. 업종(`market.sector()`)은 분산에만 씁니다. backtest · submit이 자동으로 점검합니다.
- 연구는 연구 기간(설정 `research_end`)까지의 데이터로만 합니다. 모의투자 기간 결과는 `kit submit`으로만 계산합니다.
- 파일 · 인터넷 접근, 허용되지 않은 import(pandas · numpy · math · statistics · datetime · functools · itertools · collections · typing · dataclasses · kit.helpers 외), `_`로 시작하는 속성, 시드 없는 무작위는 쓰지 않습니다. `kit.connectors`도 전략 파일에서는 쓰지 않습니다.
- 추가 데이터는 `market.data(이름)` · `market.latest(이름)` 로만 읽습니다 (공개일 다음 날부터 보임).
- 자세한 내용: `docs/strategy-guide.md`, 백테스트 규칙: `docs/rules.md`

## 직접 고른 종목 (`picks/*.csv`)
- 열: `종목코드,비중,이유`. 비중은 % (합 100 이하, 나머지 현금). 이유에는 고른 근거를 짧게 적습니다 (비워도 됩니다).
- 종목은 모의투자 시작 때의 투자 대상 안에서. 첫날 결정 → 다음 거래일 시가에 사서 끝까지 보유합니다.
- 점검: `uv run kit picks check picks/<파일>.csv` (`docs/picks.md`)

## 연구 (`research/`)
- 데이터 수집: `kit.collect` (`docs/collect.md`, 목록은 `uv run kit collect list`). 받은 자료는 `data/collected/`에 쌓이고 저장소에 올라가지 않습니다. 출처마다 적힌 발표 시차만큼 미뤄서 씁니다.
- 외부 연동: `kit.connectors` (`docs/connectors.md`), 연구 도구: `kit.lab` (`docs/research-guide.md`)
- 외부 자료는 '알 수 있게 된 시각' 기준으로 붙입니다 (공시 · 수급 · 거시 지표 · 해외 지수의 시차는 `docs/research-guide.md`).
- 결과 파일은 `research/outputs/`에 저장합니다. `data/`에는 저장하지 않습니다.

## 결과
- 백테스트 결과는 `outputs/<전략 파일 이름>/`에 결과 CSV 양식(`docs/result-spec.md`)으로 저장됩니다. 결과 파일은 읽기만 하고 고치지 않습니다.
- 모의투자 기간 결과 CSV: `uv run kit submit strategies/<파일>.py --name <이름> --team <팀 이름>` (직접 고른 종목은 `picks/<파일>.csv`)
