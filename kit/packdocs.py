"""라운드 묶음(zip) 맨 위에 넣는 문서: README.md · 규칙.md · 데이터_목록.md.

kit data pack 이 묶을 때마다 그 묶음의 날짜 · 설정 · 카탈로그(db/catalog.json)로 새로 쓴다.
참가자가 kit data unpack 으로 풀면 data/docs/ 에 들어간다.
"""

import pandas as pd

from .db import category_title

KIT_FILES = [
    ("prices.parquet", "일별 시세: 날짜 · 종목코드 · 이름 · 시장 · 시가 · 고가 · 저가 · 종가 · 전일 대비 · 거래량 · 거래대금 · 상장주식수 (그날 실제 값)"),
    ("universe.csv", "매달 마지막 거래일의 시가총액 상위 종목 = 다음 달 투자 대상"),
    ("stocks.csv", "종목 이름 · 시장 · 첫 거래일 · 마지막 거래일 · 상장폐지 여부"),
    ("index.csv", "코스피 · 코스닥 지수 종가"),
    ("fundamentals.parquet", "사업보고서 주요 계정 (매출 · 영업이익 · 순이익 · 자산 · 부채 · 자본), 원본 공시일 기준"),
    ("manifest.json", "만든 날 · 기간 · 데이터 지문"),
]


def _d(x):
    return f"{pd.Timestamp(x):%Y-%m-%d}" if x else ""


def _won(x):
    x = int(x)
    if x % 100_000_000 == 0:
        return f"{x // 100_000_000:,}억 원"
    if x % 10_000 == 0:
        return f"{x // 10_000:,}만 원"
    return f"{x:,}원"


def _tax_at(table, day):
    """자르는 날의 증권거래세 (그 뒤에 바뀐 세율은 그때 몰랐던 정보라 적지 않는다)."""
    day = pd.Timestamp(day)
    rate = table[0][1] if table else 0.0
    for d, v in table:
        if day >= d:
            rate = v
    return f"{rate * 100:.2f}%"


def _ctx(cfg, manifest, db_cat, round_info):
    cut = manifest.get("cut") or manifest["end"]
    r = round_info or {}
    tax = cfg.sell_tax.get("KOSPI") or []
    return {
        "cut": cut,
        "name": r.get("name") or f"{cut} 묶음",
        "no": r.get("no", ""),
        "research_end": _d(r.get("research_end")) or manifest["end"],
        "compare_start": _d(r.get("compare_start")),
        "compare_end": _d(r.get("compare_end")),
        "start": manifest["start"],
        "end": manifest["end"],
        "codes": manifest.get("codes"),
        "delisted": manifest.get("delisted"),
        "top_n": manifest.get("top_n", cfg.top_n),
        "fp": manifest.get("fingerprint", ""),
        "db_fp": manifest.get("db_fingerprint", ""),
        "tables": len((db_cat or {}).get("datasets", {})),
        "cash": _won(cfg.initial_cash),
        "commission": f"{cfg.commission * 100:g}%",
        "tax": _tax_at(tax, cut),
        "buffer": f"{cfg.cash_buffer * 100:.1f}%",
    }


def _category_rows(db_cat):
    ds = (db_cat or {}).get("datasets", {})
    by = {}
    for key, e in ds.items():
        by.setdefault(e.get("category", key.split("/")[0]), []).append((key, e))
    return by


# ---------------------------------------------------------------- README.md

def readme(c, db_cat):
    by = _category_rows(db_cat)
    lines = [
        f"# {c['name']} 연구용 묶음",
        "",
        f"{c['name']} 준비용 데이터입니다. **{c['cut']}까지 알 수 있었던 자료만** 들어 있습니다.",
        "",
        "| 항목 | 내용 |",
        "|---|---|",
        f"| 자료 끝 (자르는 날) | {c['cut']} |",
    ]
    if c["compare_start"]:
        lines.append(f"| 모의투자 기간 | {c['compare_start']} ~ {c['compare_end']} |")
    lines += [
        f"| 시세 · 투자 대상 · 재무 | {c['start']} ~ {c['end']} · 전체 {c['codes']}종목 (상장폐지 {c['delisted']}) · 매달 시가총액 상위 {c['top_n']}종목이 투자 대상 |",
        f"| 추가 데이터 | 표 {c['tables']}개 ({len(by)}개 분류) |",
        f"| 데이터 지문 | 키트 데이터 {c['fp']} · 추가 데이터 {c['db_fp'] or '없음'} |",
        "",
        "## 먼저 읽을 것",
        "",
        "1. `규칙.md`: 규칙(묶음 밖 자료 금지) · 시점 · 제출 · 결과 계산. **제출 전에 꼭 읽습니다.**",
        "2. `데이터_목록.md`: 들어 있는 표, 열 설명, 공개 시차, 나중에 고쳐지는 자료.",
        "",
        "키트로 풀면 이 세 문서는 `data/docs/` 에 들어갑니다. AI에게 일을 시킬 때도 이 세 문서를 먼저 읽게 합니다.",
        "",
        "## 시작하기",
        "",
        "```",
    ]
    cmds = [("uv run kit data unpack <이 zip 파일 경로>", "data/ 에 풀기 (이전 묶음은 지워짐)")]
    if c["no"]:
        cmds.append((f"uv run kit round {c['no']}", "이 라운드로 맞추기"))
    cmds += [("uv run kit check", "설치 · 데이터 지문 확인"), ("uv run kit db list", "추가 데이터 표 목록")]
    lines += [f"{a:<40} # {b}" for a, b in cmds]
    lines += [
        "```",
        "",
        "## 들어 있는 것",
        "",
        "| 폴더 | 내용 | 표 수 |",
        "|---|---|---|",
        "| `data/` | 키트 기본 데이터: 시세 · 투자 대상 · 종목 정보 · 지수 · 재무 | 6개 파일 |",
    ]
    for cat, rows in sorted(by.items()):
        lines.append(f"| `data/db/{cat}/` | {category_title(db_cat, cat)} | {len(rows)} |")
    lines += [
        "",
        "## 데이터 쓰는 법",
        "",
        "모든 표는 같은 규칙을 따릅니다: `date` = 기준일, `avail_date` = 공개일. 전략에서는 공개일 **다음 날**부터 보입니다.",
        "",
        "엑셀 · 메모장으로 보기 (CSV 로 꺼내기):",
        "",
        "```",
        "uv run kit db info macro/ecos_기준금리         # 표 설명 · 열 설명",
        "uv run kit db show macro/ecos_기준금리         # 앞 · 뒤 몇 줄",
        "uv run kit db export macro/ecos_기준금리       # outputs/db/ 에 CSV 로 저장",
        "```",
        "",
        "전략 파일(`strategies/*.py`) 안에서:",
        "",
        "```python",
        "rate = market.data(\"macro/ecos_기준금리\")              # 오늘 알 수 있는 행만",
        "flow = market.data(\"flows/stocks\", days=30)            # 기준일이 최근 30일 안인 행",
        "last = market.latest(\"flows/stocks\")                   # 종목마다 가장 최근 한 줄",
        "fin = market.fundamentals()                            # 재무 (사업보고서)",
        "r = market.ratios()                                    # PER · PBR · ROE ...",
        "```",
        "",
        "연구 스크립트(`research/`)에서:",
        "",
        "```python",
        "from kit import db",
        "db.datasets()                                          # 표 목록",
        f"df = db.table(\"macro/ecos_기준금리\", asof=\"{c['cut']}\")   # 그날 전략이 볼 수 있던 행",
        "```",
        "",
        "## 제출 (두 가지 방법)",
        "",
        "| 방법 | 파일 | 점검 |",
        "|---|---|---|",
        "| 1. 규칙 전략 | `strategies/<이름>.py` (모든 종목에 같은 조건) | `uv run kit backtest <파일>` · `uv run kit lookahead <파일>` |",
        "| 2. 직접 고른 종목 | `picks/<이름>.csv` (종목코드 · 비중 · 이유) | `uv run kit picks check <파일>` |",
        "",
        "자세한 규칙은 `규칙.md` 에 있습니다. 모의투자 기간 결과는 진행자가 전체 데이터로 계산합니다.",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------- 규칙.md

def rules(c, db_cat):
    ds = (db_cat or {}).get("datasets", {})
    revised = [k for k, e in ds.items() if e.get("revised_later")]
    vintage = [k for k, e in ds.items() if e.get("kind") == "vintage"]
    univ = [k for k, e in ds.items() if e.get("universe_only")]
    start_line = (f"- 모의투자 기간은 **{c['compare_start']} ~ {c['compare_end']}** 입니다. 첫 결정은 {c['compare_start']} 장 마감 뒤, "
                  "첫 매매는 그다음 거래일 시가입니다.") if c["compare_start"] else "- 모의투자 기간은 진행자가 알려 줍니다."
    lines = [
        f"# {c['name']} 규칙",
        "",
        "규칙은 하나, **이 묶음 밖의 자료를 쓰지 않는 것**입니다. 나머지는 모두가 같은 조건에서 겨루기 위한 안내입니다. "
        "규칙을 지키지 않은 제출은 순위에서 뺄 수 있습니다.",
        "",
        "## 1. 규칙: 묶음 밖 자료 금지",
        "",
        "연구 · 판단 · 종목 선택에는 이 묶음 안의 자료만 씁니다. 묶음 밖 자료는 이런 것입니다.",
        "",
        "- 인터넷 검색, 지금의 증권 앱 · 기사 원문 사이트",
        f"- AI가 기억하는 {c['cut']} 뒤의 일(주가 · 실적 · 사건). AI(챗봇 · 코딩 도우미)는 학습한 자료 때문에 그 뒤의 일을 알고 있을 수 있습니다. "
        "그 뒤의 일을 묻지 않고, AI가 말하더라도 쓰지 않습니다.",
        "- `kit collect` 로 따로 받은 자료(`data/collected/`), 손으로 고친 묶음 파일 (`uv run kit data verify` 로 지문을 확인합니다)",
        "",
        "꼭 필요한 공개 자료가 있으면 진행자에게 요청합니다.",
        "",
        f"도움말: AI에게 일을 시킬 때 처음에 이렇게 적어 두면 지키기 쉽습니다. \"지금은 {c['cut']}이다. 그 뒤의 일은 모르는 것으로 하고, "
        "근거는 data/ 폴더의 자료에서만 찾아라. data/docs/규칙.md 를 먼저 읽어라.\"",
        "",
        "## 2. 시점",
        "",
        f"- 이 라운드는 **{c['cut']}에 서 있다고 보고** 준비합니다. 연구 · 판단은 그날까지 알 수 있었던 자료로만 합니다.",
        start_line,
        "- 이 묶음에는 그날까지 **공개된** 자료만 들어 있습니다. 모의투자 기간의 자료는 참가자 PC에 없고, 결과는 진행자가 계산합니다.",
        "- 앞 라운드의 결과는 다 보고 고쳐도 됩니다.",
        "",
        "## 3. 데이터 시점 (미래 정보 막기)",
        "",
        "- 모든 표에 공개일(`avail_date`)이 있습니다. 공개일은 발표 시차를 넉넉히(늦게) 잡은 날입니다. 예: 월별 소비자물가는 다음 달 초, 경상수지는 약 두 달 뒤.",
        "- 전략은 장 마감 뒤 결정하므로 **공개일 다음 날부터** 그 행이 보입니다. `market.data()` 가 알아서 거릅니다.",
        "- 연구 스크립트에서 직접 표를 읽을 때도 날짜를 맞출 때는 `date` 가 아니라 `avail_date` 를 씁니다 (`db.table(이름, asof=날짜)` 가 대신 해 줍니다).",
        "- 재무(`fundamentals.parquet`)는 사업보고서 **원본** 공시일 다음 날부터 보입니다. 숫자는 정정이 반영된 값입니다.",
    ]
    if revised:
        lines.append(f"- **나중에 고쳐지는 자료** ({len(revised)}개 표, `데이터_목록.md` 의 '고쳐짐' 칸): 처음 발표 뒤 값이 바뀌는 지표입니다. "
                     "그때의 첫 발표값이 아니라 지금 받은 값이 들어 있는 것이 있으니, 숫자 하나의 작은 차이에 기대는 규칙은 피합니다.")
    if vintage:
        lines.append(f"- **그때 발표값** ({', '.join(k.split('/')[-1] for k in vintage)}): 발표 이력이 그대로 들어 있습니다. "
                     "`known_from` ~ `known_to` 동안 알려져 있던 값이고, `market.data()` 는 그날 알려져 있던 판만 줍니다.")
    if univ:
        lines.append(f"- **투자 대상 종목만 모은 표** ({len(univ)}개): 그날까지 투자 대상(시가총액 상위 {c['top_n']})에 든 적이 있는 종목만 들어 있습니다. "
                     "나중에 상위권에 들 회사가 미리 드러나지 않게 하기 위해서입니다.")
    lines += [
        "",
        "## 4. 제출",
        "",
        "두 가지 방법이 있습니다. 편한 쪽으로 냅니다.",
        "",
        "### 방법 1. 규칙 전략 (`strategies/<이름>.py`)",
        "",
        "- `NAME` · `DESCRIPTION` · `REBALANCE` 와 `decide(market)` 을 둡니다 (`uv run kit new <이름>` 으로 틀을 만듭니다).",
        "- 모든 종목에 같은 조건을 적용합니다. 종목코드 · 종목 이름 · 업종 이름 · 날짜 · 연도를 코드에 직접 적지 않고, `market.name()` 으로 고르지 않습니다. 업종은 분산에만 씁니다.",
        "- 쓸 수 있는 자료: `market` 의 시세 · 투자 대상 · 재무 · 비율, 그리고 `market.data()` 로 읽는 추가 데이터. 파일 · 인터넷 접근은 안 됩니다.",
        "- 점검: `uv run kit backtest <파일>` (연구 기간) · `uv run kit lookahead <파일>` (미래 데이터 · 무작위 검사).",
        "- 진행자에게 보낼 것: `.py` 파일 하나.",
        "",
        "### 방법 2. 직접 고른 종목 (`picks/<이름>.csv`)",
        "",
        "- 틀 만들기: `uv run kit picks new <이름>`. 열은 `종목코드,비중,이유` 세 개입니다 (엑셀에서 CSV UTF-8 로 저장).",
        f"- 종목: 모의투자 시작 때의 투자 대상(지난달 말 시가총액 상위 {c['top_n']}) 안에서 고릅니다. 이 묶음의 마지막 달 투자 대상이 그것입니다.",
        "- 비중: % 로 적습니다 (예: 30). 합이 100 보다 작으면 나머지는 현금입니다. 100 을 넘으면 안 됩니다.",
        "- 이유: 고른 근거를 짧게 적어 두면 결과를 볼 때 함께 볼 수 있습니다 (비워도 됩니다).",
        "- 매매: 모의투자 첫날 장 마감 뒤 결정 → 다음 거래일 시가에 사서 **기간 끝까지 그대로 들고 갑니다** (중간에 바꾸지 않음). 상장폐지되면 마지막 종가로 정리해 현금으로 둡니다.",
        "- 점검: `uv run kit picks check <파일>` → 화면 표와 `outputs/picks/<이름>_점검.csv` (종목명 · 업종 · PER · PBR · ROE 등).",
        "- 진행자에게 보낼 것: `.csv` 파일 하나.",
        "",
        "## 5. 결과 계산 (두 방법 모두 같음)",
        "",
        f"- 시작 금액 {c['cash']}, 1주 단위 매매, 수수료 살 때 · 팔 때 각각 {c['commission']}, 증권거래세 팔 때 "
        f"({c['cut']} 기준 {c['tax']}, 기간 중 세율이 바뀌면 바뀐 날부터 그 세율).",
        f"- 수수료 · 세금 여유분으로 현금 {c['buffer']}를 남깁니다. 공매도 · 빚(신용)은 없습니다.",
        "- 결정은 장 마감 뒤, 매매는 다음 거래일 시가. 거래가 없는 날(거래정지)에는 그 종목을 사고팔 수 없습니다.",
        "- 진행자가 `uv run kit submit <파일>` 로 같은 엔진에서 계산해 결과 CSV 를 만들고, `uv run kit race` 로 비교합니다.",
        "",
    ]
    return "\n".join(lines)


# ---------------------------------------------------------------- 데이터_목록.md

def _yn(b):
    return "고쳐짐" if b else ""


def data_list(c, db_cat):
    ds = (db_cat or {}).get("datasets", {})
    by = _category_rows(db_cat)
    lines = [
        f"# 데이터 목록 ({c['cut']}까지)",
        "",
        "## 공통 규칙",
        "",
        "- `date`: 기준일 (그 값이 가리키는 날. 월 · 분기 자료는 그 기간의 첫날 또는 마지막 날).",
        "- `avail_date`: 공개일. 그날 장 마감 뒤 알 수 있었다고 보는 날입니다. 전략에서는 **공개일 다음 날부터** 보입니다.",
        "- '고쳐짐': 처음 발표 뒤 값이 바뀌는 지표. 지금 받은 값이 들어 있을 수 있습니다.",
        "- 종목 열(`code` · `stock_code`)은 6자리 종목코드 글자입니다.",
        "- 표 이름은 `분류/이름` 입니다. `uv run kit db info <이름>` 으로 이 문서의 내용을 화면에서도 볼 수 있습니다.",
        "",
        "## 키트 기본 데이터 (`data/`)",
        "",
        f"기간 {c['start']} ~ {c['end']} · 전체 {c['codes']}종목 (상장폐지 {c['delisted']})",
        "",
        "| 파일 | 내용 |",
        "|---|---|",
    ]
    lines += [f"| `{f}` | {d} |" for f, d in KIT_FILES]
    lines += [
        "",
        "전략에서는 `market.close` · `market.universe()` · `market.fundamentals()` · `market.ratios()` 등으로 씁니다 (`docs/strategy-guide.md`).",
        "",
        f"## 추가 데이터 (`data/db/`) 요약: 표 {len(ds)}개",
        "",
        "| 분류 | 내용 | 표 수 | 행 수 |",
        "|---|---|---|---|",
    ]
    for cat, rows in sorted(by.items()):
        lines.append(f"| `{cat}` | {category_title(db_cat, cat)} | {len(rows)} | {sum(int(e.get('rows') or 0) for _, e in rows):,} |")
    for cat, rows in sorted(by.items()):
        lines += ["", f"## {cat}: {category_title(db_cat, cat)}", "",
                  "| 이름 | 내용 | 주기 | 기간 (기준일) | 행 | 공개 시차 | 고쳐짐 |", "|---|---|---|---|---|---|---|"]
        for key, e in rows:
            lines.append(f"| `{key}` | {e.get('title', '')} | {e.get('freq', '')} | {e.get('from', '')} ~ {e.get('to', '')} | "
                         f"{int(e.get('rows') or 0):,} | {e.get('lag', '')} | {_yn(e.get('revised_later'))} |")
        notes = [(k, e) for k, e in rows if e.get("note") or e.get("source")]
        if notes:
            lines.append("")
            for k, e in notes:
                bits = [x for x in (e.get("note"), f"출처: {e['source']}" if e.get("source") else "") if x]
                lines.append(f"- `{k}`: {' · '.join(bits)}")
    # 열 설명: 같은 열 설명을 쓰는 표는 묶는다
    groups = {}
    for key, e in ds.items():
        cols = e.get("columns") or {}
        sig = tuple((k, v) for k, v in cols.items() if k not in ("date", "avail_date"))
        groups.setdefault(sig, []).append(key)
    lines += ["", "## 열 설명", "", "`date` · `avail_date` 는 위 공통 규칙과 같아 뺐습니다.", ""]
    for sig, keys in sorted(groups.items(), key=lambda kv: kv[1][0]):
        if not sig:
            continue
        names = ", ".join(f"`{k}`" for k in keys)
        lines += [f"### {names}" if len(keys) <= 3 else f"### {', '.join(f'`{k}`' for k in keys[:3])} 외 {len(keys) - 3}개", ""]
        if len(keys) > 3:
            lines += [f"같은 열: {names}", ""]
        lines += ["| 열 | 설명 |", "|---|---|"]
        lines += [f"| `{k}` | {v} |" for k, v in sig]
        lines.append("")
    return "\n".join(lines)


def render(cfg, manifest, db_cat, round_info=None):
    """{zip 안 파일 이름: 내용}."""
    c = _ctx(cfg, manifest, db_cat, round_info)
    return {"README.md": readme(c, db_cat), "규칙.md": rules(c, db_cat), "데이터_목록.md": data_list(c, db_cat)}
