"""재무 표 (사업보고서 주요 계정): 만들기 · 그날 기준으로 꺼내기.

진행자가 `uv run kit data fundamentals` 로 data/fundamentals.parquet 을 만든다 (DART_API_KEY 필요).
`kit data pack` 으로 묶을 때 함께 들어가고, 전략에서는 market.fundamentals() · market.ratios() 로 쓴다.

시점 규칙
- available_date 는 사업보고서가 처음 공시된 날(정정 전 원본 접수일)이다. 그 다음 거래일부터 보인다
  (접수 시각이 없어 장 마감 뒤 공시로 본다).
- 숫자는 정정이 반영된 최신값이다. revised_date 가 숫자가 온 보고서의 접수일이다.
- 2013 · 2014 사업연도는 DART 재무 API에 없어서 2015 보고서의 전기 · 전전기 칸에서 가져온다(restated=True).
  공시일은 그 해 보고서의 실제 원본 접수일을 쓴다.
- 금융업(은행 · 보험 · 증권 · 금융지주)은 2023 사업연도부터만 있다. 그 앞은 비어 있다.
"""

import pandas as pd

from .console import KitError

ACCOUNTS = {"매출액": "sales", "영업이익": "op_income", "당기순이익": "net_income",
            "자산총계": "assets", "부채총계": "liabilities", "자본총계": "equity"}
COLUMNS = ["code", "year", "available_date", "revised_date", "restated", *ACCOUNTS.values()]
FILE = "fundamentals.parquet"


def build(codes, first_year=2013, last_year=None, log=print):
    """종목들의 사업연도별 주요 계정 표. 12월 결산 사업보고서 기준."""
    from .connectors import dart

    last_year = last_year or pd.Timestamp.today().year - 1
    codes = sorted({str(c).zfill(6) for c in codes})
    frames = []
    plan = [(y, y, "this") for y in range(max(first_year, 2015), last_year + 1)]
    plan += [(y, 2015, {2014: "prev", 2013: "prev2"}[y]) for y in (2014, 2013) if y >= first_year]
    for year, report_year, term in plan:
        try:
            df = dart.key_accounts_many(codes, report_year, accounts=tuple(ACCOUNTS), term=term)
        except KitError as e:
            log(f"  {year} 사업연도: 받지 못함 ({e})")
            continue
        if df.empty:
            log(f"  {year} 사업연도: 없음")
            continue
        df = df.rename(columns=ACCOUNTS)
        if term == "this":
            df = _fill_sales(dart, df, year, log)
        df["restated"] = term != "this"
        frames.append(df.reindex(columns=COLUMNS))
        log(f"  {year} 사업연도: {len(df)}개 회사" + (" (2015 보고서의 앞선 해 값)" if term != "this" else ""))
    if not frames:
        raise KitError("재무 표를 하나도 받지 못했습니다. DART_API_KEY 를 확인해 주세요 (uv run kit keys).")
    out = pd.concat(frames, ignore_index=True)
    out = out.dropna(subset=["available_date"])
    out["available_date"] = pd.to_datetime(out["available_date"])
    out["revised_date"] = pd.to_datetime(out["revised_date"])
    return out.sort_values(["code", "year"]).reset_index(drop=True)


FILL = {"sales": ("매출액", "영업수익", "수익(매출액)", "매출", "수익"),
        "op_income": ("영업이익", "영업이익(손실)", "영업손익")}


def _fill_sales(dart, df, year, log):
    """주요 계정 API가 매출 · 영업이익을 주지 않는 회사(매출을 '영업수익'으로 적는 곳 등)는 전체 재무제표에서 찾는다."""
    miss = df.index[df[list(FILL)].isna().any(axis=1)]
    found = 0
    for i in miss:
        try:
            fs = dart.financials(df.at[i, "code"], year, full=True)
        except KitError:
            continue
        if fs.empty:
            continue
        inc = fs[fs["statement"].astype(str).str.contains("손익")]
        names = inc["account"].str.replace(r"\s", "", regex=True)
        filled = False
        for col, wants in FILL.items():
            if pd.notna(df.at[i, col]):
                continue
            for want in wants:
                hit = inc[names == want]
                if len(hit) and pd.notna(hit["this_term"].iloc[0]):
                    df.at[i, col] = hit["this_term"].iloc[0]
                    filled = True
                    break
        found += filled
    if len(miss):
        log(f"    매출 · 영업이익이 빠진 {len(miss)}곳 중 {found}곳을 전체 재무제표에서 채움")
    return df


def read(folder):
    path = folder / FILE
    if not path.exists():
        return None
    df = pd.read_parquet(path)
    df["code"] = df["code"].astype(str).str.zfill(6)
    df["available_date"] = pd.to_datetime(df["available_date"])
    return df


def cut(df, end):
    """end 까지 공시된 것만 (데이터 묶음을 자를 때). end 뒤의 정정일은 그때 몰랐던 정보라 지운다."""
    end = pd.Timestamp(end)
    out = df[df["available_date"] <= end].reset_index(drop=True)
    if "revised_date" in out.columns:
        out["revised_date"] = pd.to_datetime(out["revised_date"]).where(lambda s: s <= end)
    return out


def asof(df, today, years=1):
    """today 에 알 수 있는 사업연도 값. 공시일 '다음 날'부터 보인다.

    years=1: 종목마다 가장 최근 사업연도 한 줄 (index=code).
    years>1: 종목마다 최근 years 개 사업연도 (열: code, year, ...).
    """
    if df is None:
        raise KitError("재무 표(data/fundamentals.parquet)가 없습니다. 진행자가 나눠 준 데이터를 쓰거나 "
                       "'uv run kit data fundamentals' 로 만들어 주세요 (DART_API_KEY 필요).")
    seen = df[df["available_date"] < pd.Timestamp(today)]
    seen = seen.sort_values(["code", "year"])
    if years == 1:
        return seen.groupby("code").tail(1).set_index("code")
    return seen.groupby("code").tail(int(years)).reset_index(drop=True)


def ratios(latest, marcap):
    """가장 최근 사업연도 값과 오늘 시가총액으로 비율 계산. 음수 · 0 이익이면 PER은 비운다."""
    m = pd.Series(marcap, dtype="float64")
    f = latest.reindex(m.index)
    out = pd.DataFrame(index=m.index)
    ni, eq, sales = f["net_income"].astype(float), f["equity"].astype(float), f["sales"].astype(float)
    out["PER"] = (m / ni).where(ni > 0)
    out["PBR"] = (m / eq).where(eq > 0)
    out["PSR"] = (m / sales).where(sales > 0)
    out["ROE"] = (ni / eq).where(eq > 0)
    out["부채비율"] = (f["liabilities"].astype(float) / eq).where(eq > 0)
    out["영업이익률"] = (f["op_income"].astype(float) / sales).where(sales > 0)
    out["사업연도"] = f["year"]
    return out
