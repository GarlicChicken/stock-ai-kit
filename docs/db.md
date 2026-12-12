# 추가 데이터 (`data/db/`)

시세 · 재무 말고도 거시 지표 · 수급 · 공시 · 리포트 · 뉴스 같은 표를 **한 가지 규칙**으로 다룹니다.
진행자가 나눠 주는 라운드 묶음(zip)에 들어 있고, `uv run kit data unpack <zip>` 으로 풀면 `data/db/` 에 들어갑니다.
표 이름 · 수가 바뀌어도 키트 코드는 그대로이고, 카탈로그(`data/db/catalog.json`)만 보고 동작합니다.

## 폴더

```
data/
├ prices.parquet · universe.csv · stocks.csv · index.csv · fundamentals.parquet · manifest.json   키트 기본 데이터
├ db/
│  ├ catalog.json            표 목록과 설명 (제목 · 출처 · 주기 · 공개 시차 · 열 설명 · 기간 · 지문)
│  ├ macro/ecos_기준금리.parquet
│  ├ flows/stocks.parquet
│  └ ...                     <분류>/<이름>.parquet (CSV 도 됨)
└ docs/                      묶음의 README.md · 규칙.md · 데이터_목록.md
```

표 이름은 `분류/이름` 입니다 (예: `macro/ecos_기준금리`). 겹치지 않으면 `ecos_기준금리` 처럼 이름만 적어도 됩니다.

## 표 하나의 규칙

| 열 · 설정 | 뜻 |
|---|---|
| `date` | 기준일: 그 값이 가리키는 날 (꼭 있어야 함) |
| `avail_date` | 공개일: 그 값을 알 수 있게 된 날. 없으면 `date` 를 공개일로 본다 |
| `kind = "vintage"` | 그때 발표값: 행마다 `known_from`(발표일) · `known_to`(그 값이 통하던 마지막 날, 비면 아직 그 값) |
| `universe_only = true` | 투자 대상(매달 시가총액 상위)에 든 종목만 모아 받은 표 |
| `code_column` | 종목 열 이름 (`code` · `stock_code`) |

보이는 규칙 (전략 · `db.table(asof=)` · `kit db --asof` 모두 같음):

1. **공개일 다음 날부터** 보입니다. 전략은 장 마감 뒤 결정하므로 오늘 공개된 것은 내일 결정부터 씁니다 (재무 표와 같은 규칙).
2. 그때 발표값은 **그날 알려져 있던 판**만 보입니다. 나중에 고쳐진 값은 고쳐진 다음 날부터 바뀝니다.
3. `universe_only` 표는 **그날까지 투자 대상에 든 적이 있는 종목**의 행만 보입니다. 나중에 상위권에 들 회사가 미리 드러나지 않게 하기 위해서입니다.

## 전략에서

```python
def decide(market):
    rate = market.data("macro/ecos_국고채3년", days=120)       # 기준일이 최근 120일 안인 행
    flow = market.data("flows/stocks", days=30, codes=market.tradable())
    last = market.latest("flows/stocks")                       # 종목마다 가장 최근 한 줄 (index=종목코드)
    names = market.datasets()                                  # 쓸 수 있는 표 이름 목록
    ...
```

- 돌려받는 표는 읽기 전용입니다. 새 열을 붙이는 것(`df["x"] = ...`)은 되고, 있던 값을 고치려면 `.copy()` 로 복사해서 씁니다.
- 종목 · 업종 이름이나 날짜를 글자로 적어 거르는 것은 전략 규칙상 안 됩니다 (`docs/strategy-guide.md`).
- 진행자는 같은 표의 전체 기간 판으로 `kit submit` 을 돌립니다. 위 규칙 덕분에 연구 때와 같은 방식으로 보입니다.

## 연구 스크립트에서

```python
from kit import db

db.datasets()                                              # 표 목록 (DataFrame)
db.info("macro/ecos_기준금리")                              # 설명 · 열 설명
df = db.table("macro/ecos_기준금리")                         # 파일 전체
df = db.table("flows/stocks", asof="2018-06-01", codes=["005930"])   # 그날 전략이 볼 수 있던 행만
```

여러 표를 날짜로 붙일 때는 `date` 가 아니라 `avail_date`(또는 `asof=`)로 맞춥니다. 월별 지표의 기준일은 그달 첫날이지만, 발표는 한참 뒤입니다.

## 명령

```
uv run kit db list [글자]           # 표 목록 (분류 · 행 수 · 기간 · 공개 시차 · 고쳐짐)
uv run kit db info <이름>           # 표 설명과 열 설명
uv run kit db show <이름>           # 앞 · 뒤 10줄 (--rows 20 · --asof 날짜 · --code 005930)
uv run kit db export <이름>         # outputs/db/ 에 CSV (엑셀로 열림). --start · --end · --code · --asof
```

라운드로 연구 중이면(연구 기간 잠금) 모의투자 시작 전날까지 공개된 행만 보여 줍니다.

## 진행자: 새 표 넣기 · 묶기

1. 전체 기간 데이터 폴더(예: `data/`)의 `db/<분류>/` 에 parquet 을 둡니다. `date` 와 `avail_date`(보수적으로 늦게 잡은 공개일)를 넣습니다.
2. `uv run kit db index` 로 카탈로그를 맞춥니다 (새 표 추가 · 없어진 표 삭제 · 행 수 · 기간 · 지문 계산).
3. `data/db/catalog.json` 의 그 표 칸에 `title` · `source` · `freq` · `lag` · `revised_later` · `columns`(열 설명) · `note` 를 적습니다. 그때 발표값이면 `kind: "vintage"`, 투자 대상 종목만 모은 표면 `universe_only: true`.
4. `uv run kit data pack --round N` 으로 라운드 묶음을 만듭니다. 자르는 날(모의투자 시작 전날)까지 공개된 행만 남기고, 그때 발표값의 다음 정정일은 지우고, 투자 대상 종목만 모은 표는 그날까지의 투자 대상으로 거릅니다. zip 맨 위에 `README.md` · `규칙.md` · `데이터_목록.md` 를 카탈로그로 만들어 넣습니다.

카탈로그 칸:

| 칸 | 뜻 |
|---|---|
| `file` | `db/` 안의 파일 경로 |
| `title` · `category` · `source` · `freq` · `note` | 제목 · 분류 · 출처 · 주기 · 메모 |
| `lag` | 공개 시차 (사람이 읽는 글. 실제 규칙은 `avail_date` 열) |
| `revised_later` | 처음 발표 뒤 값이 고쳐지는 지표인지 |
| `kind` | `table` 또는 `vintage` |
| `code_column` · `universe_only` | 종목 열 이름 · 투자 대상 종목만 모은 표인지 |
| `columns` | {열 이름: 설명} |
| `rows` · `from` · `to` · `avail_to` · `sha256` | `kit db index` · `kit data pack` 이 채움 |
