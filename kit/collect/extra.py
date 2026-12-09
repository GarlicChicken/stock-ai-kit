"""그 밖의 키 없는 출처: 가상자산 · 예측 시장 · 제품 관심도 · 미국 공시 검색 · 기후."""

import pandas as pd

from ..console import KitError
from .registry import source
from .util import clip, get_json, http, ymd

SEC_UA = {"User-Agent": "stock-ai-kit research tool"}


@source(id="us.sec.search", name="미국 공시 전문 검색 (글귀가 들어간 공시 찾기)", group="filing", region="us", level="company", freq="수시",
        start="2001", provider="SEC EDGAR", url="https://efts.sec.gov/LATEST/search-index?q=", lag="제출 즉시", verified="2026-12-09",
        note='미국 회사의 10-K에서 한국 회사가 고객 · 공급사로 언급된 곳을 찾는다. 예: query="Samsung Electronics" forms=10-K. 한 쪽 100건.',
        params={"query": ('"Samsung Electronics"', "찾을 글귀 (따옴표로 묶으면 그대로 일치)"), "forms": ("10-K", "공시 종류 (쉼표로 여러 개)"),
                "start": ("2024-01-01", "시작일"), "end": ("", "끝일"), "pages": (1, "받을 쪽 수")})
def sec_search(query, forms, start, end, pages):
    rows = []
    for page in range(int(pages)):
        j = get_json("https://efts.sec.gov/LATEST/search-index", host="sec", interval=0.3, headers=SEC_UA, params={
            "q": query, "forms": forms, "dateRange": "custom", "startdt": str(ymd(start).date()),
            "enddt": str(ymd(end, pd.Timestamp.today()).date()), "from": page * 100})
        hits = j.get("hits", {}).get("hits", [])
        for h in hits:
            s = h.get("_source", {})
            adsh = s.get("adsh", "")
            cik = (s.get("ciks") or [""])[0].lstrip("0")
            rows.append({"date": s.get("file_date"), "company": "; ".join(s.get("display_names") or []), "form": s.get("form"),
                         "period": s.get("period_ending"), "file": h.get("_id", "").split(":")[-1],
                         "url": f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{h.get('_id', '').split(':')[-1]}"})
        if len(hits) < 100:
            break
    return pd.DataFrame(rows, columns=["date", "company", "form", "period", "file", "url"])


@source(id="us.treasury.cash", name="미국 재무부 현금 잔고 (TGA)", group="macro", region="us", level="market", freq="일", start="2005-10",
        provider="U.S. Treasury Fiscal Data", url="https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/", lag="다음 영업일",
        verified="2026-12-09", note="시중 유동성을 볼 때 쓴다. account 열에 기초 잔고 · 마감 잔고 · 입금 · 출금이 줄로 나뉘어 있다. 단위는 백만 달러.", params={"start": ("2022-01-01", "시작일"), "end": ("", "끝일")})
def treasury_cash(start, end):
    rows, page = [], 1
    while True:
        j = get_json("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance",
                     host="fiscaldata", params={"filter": f"record_date:gte:{ymd(start).date()}", "page[size]": 10000, "page[number]": page,
                                                "sort": "record_date"})
        rows += j.get("data", [])
        if page >= int(j.get("meta", {}).get("total-pages", 1)):
            break
        page += 1
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "account", "close"])
    out = pd.DataFrame({"date": pd.to_datetime(df["record_date"]), "account": df["account_type"],
                        "value": pd.to_numeric(df["open_today_bal"], errors="coerce")})
    return clip(out, None, end)


@source(id="global.oni", name="엘니뇨 · 라니냐 지수 (ONI)", group="commodity", region="global", level="market", freq="월", start="1950",
        provider="NOAA", url="https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", lag="다음 달 초", revises=True, verified="2026-12-09",
        note="+0.5 이상이 이어지면 엘니뇨, -0.5 이하면 라니냐. 곡물 · 식품 · 에너지 수요와 엮어 본다. date는 석 달 구간의 가운데 달.", params={})
def oni():
    text = http("https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt", host="noaa").text
    seasons = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
    rows = []
    for line in text.splitlines()[1:]:
        p = line.split()
        if len(p) >= 4 and p[0] in seasons:
            rows.append({"date": pd.Timestamp(int(p[1]), seasons.index(p[0]) + 1, 1), "season": p[0], "sst": float(p[2]), "anomaly": float(p[3])})
    return pd.DataFrame(rows)


@source(id="tw.twse.revenue", name="대만 상장사 월 매출 (가장 최근 달, 전 종목)", group="company", region="global", level="company", freq="월",
        start="최신 달만", provider="대만증권거래소 OpenAPI", url="https://openapi.twse.com.tw", lag="매월 10일까지", verified="2026-12-09",
        note="전 종목의 이번 달 매출 · 전월 대비 · 전년 대비. 한 회사의 과거는 tw.revenue.", params={})
def twse_revenue():
    df = pd.DataFrame(get_json("https://openapi.twse.com.tw/v1/opendata/t187ap05_L", host="twse"))
    if df.empty:
        raise KitError("대만증권거래소 응답이 비어 있습니다.")
    ym = df["資料年月"].astype(str)
    out = pd.DataFrame({"date": pd.to_datetime((ym.str[:-2].astype(int) + 1911).astype(str) + "-" + ym.str[-2:] + "-01"),
                        "code": df["公司代號"], "name": df["公司名稱"], "industry": df["產業別"],
                        "revenue": pd.to_numeric(df["營業收入-當月營收"], errors="coerce") * 1000,
                        "mom_pct": pd.to_numeric(df["營業收入-上月比較增減(%)"], errors="coerce"),
                        "yoy_pct": pd.to_numeric(df["營業收入-去年同月增減(%)"], errors="coerce")})
    return out


# ---------------------------------------------------------------- 가상자산

@source(id="kr.crypto.bithumb", name="가상자산 일봉 · 거래대금 (빗썸)", group="price", region="kr", level="market", freq="일", start="2013-12",
        provider="빗썸", url="https://apidocs.bithumb.com", lag="실시간", verified="2026-12-09", note="업비트와 응답 모양이 같다.",
        params={"market": ("KRW-BTC", "마켓 코드"), "days": (400, "받을 날 수")})
def bithumb(market, days):
    rows, to = [], None
    while len(rows) < int(days):
        params = {"market": market, "count": min(200, int(days) - len(rows))}
        if to:
            params["to"] = to
        got = get_json("https://api.bithumb.com/v1/candles/days", host="bithumb", interval=0.2, params=params)
        if not isinstance(got, list) or not got:
            break
        rows += got
        to = got[-1]["candle_date_time_utc"].replace("T", " ")
        if len(got) < 200:
            break
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "market", "close"])
    return pd.DataFrame({"date": pd.to_datetime(df["candle_date_time_kst"]).dt.normalize(), "market": market,
                         "open": df["opening_price"], "high": df["high_price"], "low": df["low_price"], "close": df["trade_price"],
                         "volume": df["candle_acc_trade_volume"], "value": df["candle_acc_trade_price"]}).drop_duplicates("date")


@source(id="crypto.defillama.tvl", name="디파이 예치금 (TVL, 전체 또는 체인별)", group="flow", region="global", level="market", freq="일",
        start="2017", provider="DefiLlama", url="https://defillama.com/docs/api", official=True, lag="당일", verified="2026-12-09",
        note="단위는 달러.", params={"chain": ("", "체인 이름 (예: Ethereum, 비우면 전체)")})
def defillama_tvl(chain):
    j = get_json("https://api.llama.fi/v2/historicalChainTvl" + (f"/{chain}" if chain else ""), host="llama")
    df = pd.DataFrame(j)
    return pd.DataFrame({"date": pd.to_datetime(df["date"], unit="s"), "tvl_usd": df["tvl"]})


@source(id="crypto.stablecoin", name="스테이블코인 발행 잔액", group="flow", region="global", level="market", freq="일", start="2017-11",
        provider="DefiLlama", url="https://defillama.com/docs/api", lag="당일", verified="2026-12-09",
        note="가상자산 시장으로 들어온 돈의 대용 지표. 단위는 달러.", params={})
def stablecoin():
    j = get_json("https://stablecoins.llama.fi/stablecoincharts/all", host="llama")
    return pd.DataFrame([{"date": pd.to_datetime(int(r["date"]), unit="s"),
                          "circulating_usd": (r.get("totalCirculatingUSD") or {}).get("peggedUSD")} for r in j])


@source(id="crypto.blockchain", name="비트코인 온체인 지표 (해시레이트 · 거래 수 · 수수료 등)", group="sentiment", region="global", level="market",
        freq="일", start="2009", provider="Blockchain.com", url="https://www.blockchain.com/explorer/charts", lag="당일", verified="2026-12-09",
        note="chart: hash-rate · n-transactions · transaction-fees-usd · miners-revenue · market-price · n-unique-addresses 등.",
        params={"chart": ("hash-rate", "지표 이름"), "start": ("", "시작일"), "end": ("", "끝일")})
def blockchain_chart(chart, start, end):
    j = get_json(f"https://api.blockchain.info/charts/{chart}", host="blockchain", params={"timespan": "all", "format": "json", "sampled": "false"})
    df = pd.DataFrame(j.get("values", []))
    out = pd.DataFrame({"date": pd.to_datetime(df["x"], unit="s").dt.normalize(), "value": df["y"], "chart": chart, "unit": j.get("unit")})
    return clip(out, start, end)


# ---------------------------------------------------------------- 예측 시장 · 일정

@source(id="alt.kalshi", name="예측 시장 (Kalshi: 금리 결정 · 물가 · 선거 확률)", group="sentiment", region="us", level="market", freq="수시",
        start="2021", provider="Kalshi", url="https://trading-api.readme.io", lag="실시간", verified="2026-12-09",
        note="series에 묶음 코드를 넣는다(예: KXFED 연준 금리). 가격은 센트 = 확률(%). date는 마감 시각.",
        params={"series": ("KXFED", "묶음 코드 (비우면 전체에서 앞쪽)"), "status": ("open", "open · closed · settled"), "pages": (2, "받을 쪽 수 (쪽당 200건)")})
def kalshi(series, status, pages):
    rows, cursor = [], None
    for _ in range(int(pages)):
        params = {"limit": 200, "status": status}
        if series:
            params["series_ticker"] = series
        if cursor:
            params["cursor"] = cursor
        j = get_json("https://api.elections.kalshi.com/trade-api/v2/markets", host="kalshi", interval=0.3, params=params)
        rows += j.get("markets", [])
        cursor = j.get("cursor")
        if not cursor:
            break
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "ticker", "title"])
    keep = [c for c in ("ticker", "event_ticker", "title", "subtitle", "yes_sub_title", "yes_bid", "yes_ask", "last_price",
                        "yes_bid_dollars", "yes_ask_dollars", "last_price_dollars", "volume", "open_interest", "status", "result") if c in df]
    out = df[keep].copy()
    out.insert(0, "date", pd.to_datetime(df["close_time"], errors="coerce").dt.tz_localize(None))
    return out


@source(id="alt.calendar", name="이번 주 경제 지표 일정 (예상치 · 이전치)", group="event", region="global", level="market", freq="주",
        start="이번 주만 (쌓아야 이어짐)", provider="Forex Factory", url="https://www.forexfactory.com/calendar", official=False,
        lag="발표 전", verified="2026-12-09", note="발표 전 예상치를 남겨 두려면 매주 받아 쌓는다. date는 한국 시간.", params={})
def calendar():
    df = pd.DataFrame(get_json("https://nfs.faireconomy.media/ff_calendar_thisweek.json", host="ff"))
    when = pd.to_datetime(df["date"], utc=True, errors="coerce").dt.tz_convert("Asia/Seoul").dt.tz_localize(None)
    return pd.DataFrame({"date": when, "country": df["country"], "title": df["title"], "impact": df["impact"],
                         "forecast": df["forecast"], "previous": df["previous"]})


# ---------------------------------------------------------------- 제품 · 관심도

@source(id="alt.tranco", name="웹사이트 순위 추이 (도메인별)", group="sentiment", region="global", level="company", freq="일",
        start="최근 30일 (쌓아야 이어짐)", provider="Tranco", url="https://tranco-list.eu", lag="다음 날", verified="2026-12-09",
        note="순위가 작을수록 방문이 많다.", params={"domain": ("naver.com", "도메인")})
def tranco(domain):
    j = get_json(f"https://tranco-list.eu/api/ranks/domain/{domain}", host="tranco", interval=1.0)
    df = pd.DataFrame(j.get("ranks", []))
    if df.empty:
        return pd.DataFrame(columns=["date", "domain", "rank"])
    return pd.DataFrame({"date": pd.to_datetime(df["date"]), "domain": domain, "rank": df["rank"]})


@source(id="alt.pypi", name="파이썬 패키지 다운로드 수", group="sentiment", region="global", level="company", freq="일", start="최근 180일",
        provider="pypistats.org", url="https://pypistats.org/api", lag="다음 날", verified="2026-12-09",
        note="개발자 도구 · AI 라이브러리의 쓰임새를 본다(예: torch, openai).", params={"package": ("torch", "패키지 이름")})
def pypi(package):
    j = get_json(f"https://pypistats.org/api/packages/{package}/overall", host="pypistats", interval=1.0, params={"mirrors": "false"})
    df = pd.DataFrame(j.get("data", []))
    return pd.DataFrame({"date": pd.to_datetime(df["date"]), "package": package, "downloads": df["downloads"]})


@source(id="alt.npm", name="npm 패키지 다운로드 수", group="sentiment", region="global", level="company", freq="일", start="2015-01",
        provider="npm", url="https://github.com/npm/registry/blob/main/docs/download-counts.md", lag="다음 날", verified="2026-12-09",
        note="한 번에 최대 18개월.", params={"package": ("react", "패키지 이름"), "start": ("", "시작일 (비우면 1년 전)"), "end": ("", "끝일")})
def npm(package, start, end):
    e = ymd(end, pd.Timestamp.today().normalize())
    s = ymd(start, e - pd.Timedelta(days=365))
    j = get_json(f"https://api.npmjs.org/downloads/range/{s.date()}:{e.date()}/{package}", host="npm")
    df = pd.DataFrame(j.get("downloads", []))
    out = pd.DataFrame({"date": pd.to_datetime(df["day"]), "package": package, "downloads": df["downloads"]})
    return out[out["date"] < pd.Timestamp.today().normalize()]   # 오늘 치는 아직 집계 전이라 0으로 온다


@source(id="alt.github", name="GitHub 저장소 관심도 (별 · 포크 · 이슈, 지금 값)", group="sentiment", region="global", level="company", freq="수시",
        start="지금 값만 (쌓아야 이어짐)", provider="GitHub", url="https://docs.github.com/rest", lag="실시간", verified="2026-12-09",
        note="키 없이 시간당 60회.", params={"repo": ("pytorch/pytorch", "소유자/저장소")})
def github(repo):
    j = get_json(f"https://api.github.com/repos/{repo}", host="github-api", interval=1.0, headers={"Accept": "application/vnd.github+json"})
    return pd.DataFrame([{"date": pd.Timestamp.now(tz="Asia/Seoul").tz_localize(None).normalize(), "repo": repo, "stars": j.get("stargazers_count"),
                          "forks": j.get("forks_count"), "open_issues": j.get("open_issues_count"), "watchers": j.get("subscribers_count"),
                          "pushed_at": j.get("pushed_at")}])


@source(id="alt.app.rank", name="앱스토어 순위 (지금 순위)", group="sentiment", region="global", level="company", freq="일",
        start="지금 값만 (쌓아야 이어짐)", provider="Apple RSS", url="https://rss.marketingtools.apple.com", lag="당일", verified="2026-12-09",
        note="게임 · 서비스 신작의 반응을 본다. 과거 순위는 받을 수 없어 매일 받아 쌓는다.",
        params={"country": ("kr", "나라 코드"), "chart": ("top-free", "top-free · top-paid"), "count": (100, "받을 개수 (최대 100)")})
def app_rank(country, chart, count):
    j = get_json(f"https://rss.marketingtools.apple.com/api/v2/{country}/apps/{chart}/{int(count)}/apps.json", host="apple")
    rows = j.get("feed", {}).get("results", [])
    today = pd.Timestamp.now(tz="Asia/Seoul").tz_localize(None).normalize()
    return pd.DataFrame([{"date": today, "rank": i + 1, "app": r.get("name"), "maker": r.get("artistName"), "app_id": r.get("id"),
                          "released": r.get("releaseDate")} for i, r in enumerate(rows)])
