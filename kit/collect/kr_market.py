"""국내 시세 · 수급 · 자금."""

import io

import pandas as pd

from .registry import source
from .util import clip, get_csv, get_json, http, ymd

P_RANGE = {"start": ("", "시작일 (예: 2020-01-01, 비우면 처음부터)"), "end": ("", "끝일 (비우면 오늘까지)")}


def _naver_chart(kind, code, start, end):
    s = ymd(start, "1990-01-01").strftime("%Y%m%d0000")
    e = ymd(end, pd.Timestamp.today()).strftime("%Y%m%d2359")
    rows = get_json(f"https://api.stock.naver.com/chart/domestic/{kind}/{code}/day",
                    host="naver-stock", params={"startDateTime": s, "endDateTime": e})
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "code", "open", "high", "low", "close", "volume", "foreign_rate"])
    return pd.DataFrame({
        "date": pd.to_datetime(df["localDate"], format="%Y%m%d"), "code": code,
        "open": df["openPrice"], "high": df["highPrice"], "low": df["lowPrice"], "close": df["closePrice"],
        "volume": df["accumulatedTradingVolume"], "foreign_rate": df.get("foreignRetentionRate"),
    })


@source(id="kr.price.naver", endpoint="https://api.stock.naver.com/chart/domestic/item/<종목코드>/day?startDateTime=199001010000&endDateTime=202612310000",
        name="종목 일봉 (수정주가 · 외국인 보유율)", group="price", region="kr", level="company",
        freq="일", start="1990-01", provider="네이버 증권", url="https://stock.naver.com", official=False,
        lag="당일 장 마감 뒤", verified="2026-12-09",
        note="수정주가. 상장폐지 종목도 코드로 받을 수 있다. foreign_rate는 외국인 보유율(%). 시가총액은 없다.",
        params={"code": ("005930", "종목코드 6자리"), **P_RANGE})
def naver_price(code, start, end):
    return _naver_chart("item", code, start, end)


@source(id="kr.index.naver", endpoint="https://api.stock.naver.com/chart/domestic/index/KOSPI/day?startDateTime=199001010000&endDateTime=202612310000",
        name="국내 지수 일봉 (코스피 · 코스닥)", group="price", region="kr", level="market",
        freq="일", start="1990-01", provider="네이버 증권", url="https://stock.naver.com", official=False,
        lag="당일 장 마감 뒤", verified="2026-12-09",
        params={"code": ("KOSPI", "KOSPI · KOSDAQ · KPI200"), **P_RANGE})
def naver_index(code, start, end):
    return _naver_chart("index", code, start, end).drop(columns=["foreign_rate"])


@source(id="kr.flow.daum", name="종목별 외국인 · 기관 순매수", group="flow", region="kr", level="company",
        freq="일", start="2022-01", provider="다음 금융", url="https://finance.daum.net", official=False,
        lag="당일 저녁", verified="2026-12-09",
        note="순매수는 주식 수. 약 5년치만 남아 있다. pages 1개가 100거래일.",
        params={"code": ("005930", "종목코드 6자리"), "pages": (3, "받을 쪽 수 (1쪽 = 100거래일)")})
def daum_flow(code, pages):
    out = []
    for page in range(1, int(pages) + 1):
        j = get_json("https://finance.daum.net/api/investor/days", host="daum",
                     params={"symbolCode": f"A{code}", "page": page, "perPage": 100},
                     headers={"Referer": f"https://finance.daum.net/quotes/A{code}"})
        data = j.get("data") or []
        out += data
        if len(data) < 100:
            break
    df = pd.DataFrame(out)
    if df.empty:
        return pd.DataFrame(columns=["date", "code", "foreign_net", "institution_net", "foreign_shares", "foreign_rate", "close"])
    return pd.DataFrame({
        "date": pd.to_datetime(df["date"]).dt.normalize(), "code": code,
        "foreign_net": df["foreignStraightPurchaseVolume"], "institution_net": df["institutionStraightPurchaseVolume"],
        "foreign_shares": df["foreignOwnShares"], "foreign_rate": df["foreignOwnSharesRate"] * 100, "close": df["tradePrice"],
    })


def _freesis(obj, start, end):
    body = {"dmSearch": {"tmpV40": "1000000", "tmpV41": "1", "tmpV1": "D",
                         "tmpV45": ymd(start, "2000-01-01").strftime("%Y%m%d"),
                         "tmpV46": ymd(end, pd.Timestamp.today()).strftime("%Y%m%d"), "OBJ_NM": obj}}
    j = get_json("https://freesis.kofia.or.kr/meta/getMetaDataList.do", host="freesis", method="POST", json=body)
    return pd.DataFrame(j.get("ds1") or [])


@source(id="kr.flow.deposit", endpoint="POST https://freesis.kofia.or.kr/meta/getMetaDataList.do (본문 JSON, OBJ_NM=STATSCU0100000060BO)",
        name="증시 자금 (고객예탁금 · 미수금 · 반대매매)", group="flow", region="kr", level="market",
        freq="일", start="2000-01", provider="금융투자협회 종합통계", url="https://freesis.kofia.or.kr", lag="2영업일 뒤",
        verified="2026-12-09", note="금액 단위는 백만 원.", params=dict(P_RANGE))
def kofia_deposit(start, end):
    df = _freesis("STATSCU0100000060BO", start, end)
    if df.empty:
        return pd.DataFrame(columns=["date", "deposit", "derivative_deposit", "rp", "unsettled", "forced_sale", "forced_sale_pct"])
    cols = ["date", "deposit", "derivative_deposit", "rp", "unsettled", "forced_sale", "forced_sale_pct"]
    df = df[["TMPV1", "TMPV2", "TMPV3", "TMPV4", "TMPV5", "TMPV6", "TMPV7"]]
    df.columns = cols
    df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
    return df


@source(id="kr.flow.credit", endpoint="POST https://freesis.kofia.or.kr/meta/getMetaDataList.do (본문 JSON, OBJ_NM=STATSCU0100000070BO)",
        name="신용공여 잔고 (신용융자 · 대주)", group="flow", region="kr", level="market",
        freq="일", start="2000-01", provider="금융투자협회 종합통계", url="https://freesis.kofia.or.kr", lag="2영업일 뒤",
        verified="2026-12-09", note="금액 단위는 백만 원. 열 이름은 원본 순서 그대로(v2부터)이며 첫 열이 신용융자 전체.",
        params=dict(P_RANGE))
def kofia_credit(start, end):
    df = _freesis("STATSCU0100000070BO", start, end)
    if df.empty:
        return pd.DataFrame(columns=["date"])
    df = df.rename(columns={"TMPV1": "date", "TMPV2": "credit_total", "TMPV3": "credit_kospi", "TMPV4": "credit_kosdaq"})
    df.columns = [c.lower().replace("tmpv", "v") for c in df.columns]
    df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
    return df


@source(id="kr.crypto.upbit", name="가상자산 일봉 · 거래대금", group="price", region="kr", level="market",
        freq="일", start="2017-10", provider="업비트", url="https://docs.upbit.com", lag="실시간", verified="2026-12-09",
        note="거래대금(value)은 원. 가상자산 관련주 · 개인 투자 열기와 견줘 볼 때 쓴다. days 200개씩 나눠 받는다.",
        params={"market": ("KRW-BTC", "마켓 코드 (KRW-BTC, KRW-ETH ...)"), "days": (400, "받을 날 수")})
def upbit(market, days):
    out, to, left = [], None, int(days)
    while left > 0:
        params = {"market": market, "count": min(200, left)}
        if to:
            params["to"] = to
        rows = get_json("https://api.upbit.com/v1/candles/days", host="upbit", params=params, interval=0.2)
        if not rows:
            break
        out += rows
        left -= len(rows)
        to = rows[-1]["candle_date_time_utc"] + "Z"
        if len(rows) < params["count"]:
            break
    df = pd.DataFrame(out)
    if df.empty:
        return pd.DataFrame(columns=["date", "market", "open", "high", "low", "close", "volume", "value"])
    return pd.DataFrame({
        "date": pd.to_datetime(df["candle_date_time_kst"]).dt.normalize(), "market": market,
        "open": df["opening_price"], "high": df["high_price"], "low": df["low_price"], "close": df["trade_price"],
        "volume": df["candle_acc_trade_volume"], "value": df["candle_acc_trade_price"],
    }).drop_duplicates("date")


@source(id="kr.price.marcap", name="전 종목 일별 시세 + 시가총액 (한 해 치)", group="price", region="kr", level="company",
        freq="일", start="1995-05", provider="marcap 복사본 저장소 (개인)", url="https://github.com/suyblue/marcap",
        official=False, lag="2024년 중반에서 멈춤", verified="2026-12-09",
        note="수정주가가 아니다(분할 구간 주의). 원본 저장소는 사라졌고 개인 복사본이라 언제든 없어질 수 있다. 재배포 조건이 적혀 있지 않다.",
        params={"year": (2023, "연도 (1995 ~ 2024)")})
def marcap(year):
    r = http(f"https://github.com/suyblue/marcap/raw/master/data/marcap-{int(year)}.csv.gz", host="github", timeout=300)
    df = pd.read_csv(io.BytesIO(r.content), compression="gzip", dtype={"Code": str})
    df = df.rename(columns={c: c.lower() for c in df.columns})
    df["date"] = pd.to_datetime(df["date"])
    return df
