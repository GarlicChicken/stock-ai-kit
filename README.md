# stock-ai-kit

국내 주식을 연구하는 데 필요한 것들을 한곳에 모은 파이썬 키트입니다.
데이터 받기 · 외부 연동 · 백테스트(시뮬레이션) · 신호 검증 · 결과 비교를 모듈로 나눠 두었고,
모두 같은 데이터 · 같은 규칙 · 같은 결과 양식으로 동작합니다.

> 실제 주문 기능은 없습니다. 과거 데이터로 하는 모의 실험이며 투자 권유가 아닙니다.

## 들어 있는 것

| 모듈 | 하는 일 | 문서 |
|---|---|---|
| 표준 데이터 (`kit.data`) | 한국거래소 일봉(2000 ~ 2025), 매달 그때의 시가총액 상위 200종목, **상장폐지 종목 포함**, 수정주가, 업종표, 데이터 지문 | [데이터 출처](docs/data-sources.md) |
| 데이터 수집 (`kit.collect`) | 가치 평가에 쓸 공개 데이터 출처 목록과 받기: 공시 세부 · 회사별 직원 수 · 증권사 리포트 · 수급 · 거시 · 산업 · 해외 · 관심도 | [데이터 수집](docs/collect.md) |
| 외부 연동 (`kit.connectors`) | DART 공시 · 재무제표, 네이버 뉴스, 한국은행 ECOS, 한국투자증권(조회), KRX, 해외 지수 · 미국 경제지표 | [외부 연동](docs/connectors.md) |
| 백테스트 (`kit.engine`) | 시작 금액 1억 원, 다음 날 시가 체결, 수수료 · 연도별 증권거래세, 거래정지 · 상장폐지 처리, 매일 · N주 · N달 리밸런싱, 연구 기간 잠금, 종목 직접 지정 점검 | [백테스트 규칙](docs/rules.md) · [전략 작성법](docs/strategy-guide.md) |
| 연구 도구 (`kit.lab`) | 기본 신호 12종, 신호 검증(IC · 5분위), 우연 검사(플라시보 · 신뢰구간 · 다중 검정 보정), 이벤트 스터디, 거래일 · 공시 시점 처리 | [연구 방법](docs/research-guide.md) |
| 결과 양식 (`kit.result`) | 모든 결과를 같은 CSV(날짜별 평가금액)로 저장 · 점검 | [결과 CSV 양식](docs/result-spec.md) |
| 수익 레이스 (`race.html`) | 여러 결과 CSV를 끌어다 놓으면 평가금액 그래프와 순위가 움직이며 재생. 개인 · 팀(평균) 보기, 기간 바꾸기 | [결과 모아 비교하기](docs/race.md) |
| 라운드 · 재무 (`kit round` · `kit data fundamentals`) | 연구 → 모의투자를 여러 라운드로 이어 가기(라운드마다 그 날까지만 자른 데이터), 사업보고서 재무 표(원본 공시일 기준)와 전략 안의 PER · PBR · ROE | [라운드 진행](docs/rounds.md) |
| 추가 데이터 (`kit.db` · `kit db`) | 거시 · 수급 · 공시 · 리포트 · 뉴스 등 어떤 표든 한 규칙(기준일 · 공개일)으로: 전략에서 `market.data()`, 연구에서 `db.table()`, CSV 로 꺼내기. 그때 발표값 · 투자 대상 종목만 보이기 | [추가 데이터](docs/db.md) |
| 직접 고른 종목 (`kit picks`) | 종목코드 · 비중 · 이유 CSV 로 내는 두 번째 제출 방법. 같은 엔진 · 같은 결과 CSV | [직접 고른 종목](docs/picks.md) |

## 기간 (설정 `config/kit.toml`)

| 구분 | 기간 |
|---|---|
| 연구 기간 | 2000-01-04 ~ 2022-12-29: 전략을 만들고 시험. 연구 명령은 이 기간만 봄 |
| 모의투자 기간 | 2023-01-02 ~ 2025-12-30 (3년): `kit submit`으로 마지막에 한 번 계산 |

## 설치

| | 윈도우 | 맥 |
|---|---|---|
| 1. uv 설치 | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| 2. 키트 받기 | [ZIP 받기](https://github.com/GarlicChicken/stock-ai-kit/archive/refs/heads/main.zip) → `C:\stock-ai-kit` | [ZIP 받기](https://github.com/GarlicChicken/stock-ai-kit/archive/refs/heads/main.zip) → `~/stock-ai-kit` |
| 3. 설치 | `uv sync --locked` | `uv sync --locked` |
| 4. 점검 | `uv run kit check` | `uv run kit check` |
| 5. 데이터 | `uv run kit data download` 또는 받은 zip을 `uv run kit data unpack <zip>` | 같음 |

키트 폴더는 영문 짧은 경로에 둡니다(한글 경로 · OneDrive 동기화 폴더는 피함).
파이썬 3.13과 패키지 버전이 `uv.lock`으로 고정되어 윈도우 · 맥 어디서나 같은 숫자가 나옵니다.

## 명령

키트 폴더에서 `uv run kit <명령>`으로 실행합니다. `uv run kit --help`로 전체 목록을 봅니다.

| 분류 | 명령 | 하는 일 |
|---|---|---|
| 점검 | `check` · `sources` | 설치 점검(샘플 기준값) · 데이터 출처 연결 점검 |
| 데이터 | `data download` · `unpack` · `pack` · `verify` · `info` · `calendar` · `minute` | 받기 · 풀기 · 묶기(`--round N` 라운드 묶음) · 지문 확인 · 현황 · 거래일 목록 · 분봉 쌓기 |
| 추가 데이터 | `db list` · `db info <이름>` · `db show <이름>` · `db export <이름>` | 표 목록 · 설명 · 앞뒤 몇 줄 · CSV 저장 (`outputs/db/`) |
| 데이터 수집 | `collect list` · `collect info <id>` · `collect get <id> [이름=값]` · `collect check` · `collect docs` | 출처 목록 · 설명(요청 주소 · 받는 순서) · 받기(`data/collected/`) · 연결 점검 · 출처별 문서 생성 |
| 외부 연동 | `keys` · `keys set <이름>` · `keys test` | 키 보기 · 설정(터미널에서 직접 입력) · 연결 점검 |
| 전략 | `new` · `backtest` · `lookahead` · `screen` | 새 전략 · 백테스트(`--cost-x`로 비용 민감도) · 미래 데이터 검사 · 그날 고르는 종목 |
| 연구 | `factor list` · `factor <신호>` · `event <CSV>` | 신호 목록 · 신호 검증 · 이벤트 스터디 |
| 직접 고른 종목 | `picks new <이름>` · `picks check <CSV>` | 종목코드 · 비중 · 이유 CSV 틀 · 점검 (가치 지표 점검 표) |
| 결과 | `submit` · `validate` · `race` | 모의투자 기간 결과 CSV(전략 `.py` 또는 종목 `.csv`, `--team`으로 팀 이름) · 양식 점검 · 수익 레이스 |

## 폴더

```
stock-ai-kit/
├ strategies/          전략 파일 (examples/ 예시 7개: 동일 비중 · 골든크로스 · 모멘텀 · 추세추종 · 눌림목 · 섹터분산 · 현금 비중 조절)
├ research/            자유 연구 · examples/ 연동 · 연구 도구 사용 예시
├ picks/               직접 고른 종목 CSV (종목코드 · 비중 · 이유)
├ data/                표준 데이터 · db/ 추가 데이터 · docs/ 묶음 문서 (저장소에 없음)
├ outputs/             결과 CSV · 리포트
├ submissions/         모으는 결과 CSV
├ kit/                 엔진
│  ├ collect/          데이터 수집 (출처 목록 · 받기 · 저장)
│  ├ connectors/       외부 연동 (dart · naver_news · ecos · kis · krx · world)
│  ├ lab/              연구 도구 (signals · factor_test · robustness · event_study · calendar)
│  └ reference/        업종표 (sectors.csv)
├ config/              공통 설정
├ docs/                설명서
├ race.html            수익 레이스 화면
└ .env.example         외부 연동 키 자리 (실제 키는 .env, 저장소에 올라가지 않음)
```

## 업데이트

새 버전은 ZIP을 다시 받아 키트 폴더를 바꾸고, 내 `strategies/` · `research/` · `.env`만 옮겨 옵니다.
그다음 `uv sync --locked`와 `uv run kit check`를 다시 실행합니다.

## 사용한 오픈소스 · 데이터

[FinanceData/marcap](https://github.com/FinanceData/marcap) · 업종: OpenDART 기업개황 업종코드(KSIC) · [FinanceDataReader](https://github.com/FinanceData/FinanceDataReader) · [pykrx](https://github.com/sharebook-kr/pykrx) · [yfinance](https://github.com/ranaroussi/yfinance) · [pandas](https://pandas.pydata.org) · [numpy](https://numpy.org) · [pyarrow](https://arrow.apache.org) · [uv](https://github.com/astral-sh/uv) ·
OpenDART · NAVER API HUB · 한국은행 ECOS · 한국투자증권 Open API · KRX Open API · FRED
