"""샘플 키 · 무료 키로 받는 국내 공공 API와, 키 없는 해외 기관 통계 추가분."""

import io

import pandas as pd

from ..connectors.base import get_key
from ..console import KitError
from .registry import source
from .util import clip, get_json, http, ymd


def _key(name, fallback):
    return get_key(name, required=False) or fallback


def _rows(j, service):
    """서울 · 국회 · 부동산원이 같이 쓰는 응답 모양에서 줄만 꺼낸다."""
    body = j.get(service)
    if body is None:
        result = j.get("RESULT", {})
        if result.get("CODE") in ("INFO-200",):
            return []
        raise KitError(f"응답 오류: {result.get('CODE', '')} {result.get('MESSAGE', str(j)[:120])}")
    if isinstance(body, dict):
        return body.get("row", [])
    for part in body:
        if "row" in part:
            return part["row"]
    return []


# ---------------------------------------------------------------- 국내 (샘플 키로도 열림)

@source(id="kr.seoul.subway", name="서울 지하철 역별 승하차 인원", group="industry", region="kr", level="industry", freq="일", start="2015-01",
        provider="서울 열린데이터광장", url="https://data.seoul.go.kr/dataList/OA-12914/S/1/datasetView.do", key="SEOUL_API_KEY",
        lag="3일 뒤", verified="2026-12-09",
        note="키가 없으면 시험용 키(sample)로 하루에 5줄만 온다. 성수 · 홍대입구 같은 상권의 유동 인구를 본다.",
        params={"date": ("", "하루 (비우면 4일 전)"), "station": ("", "역 이름에 들어 있는 글자 (선택)")})
def seoul_subway(date, station):
    d = ymd(date, pd.Timestamp.today().normalize() - pd.Timedelta(days=4))
    key = _key("SEOUL_API_KEY", "sample")
    end = 5 if key == "sample" else 1000
    j = get_json(f"http://openapi.seoul.go.kr:8088/{key}/json/CardSubwayStatsNew/1/{end}/{d:%Y%m%d}", host="seoul")
    df = pd.DataFrame(_rows(j, "CardSubwayStatsNew"))
    if df.empty:
        return pd.DataFrame(columns=["date", "line", "station", "boarding", "alighting"])
    out = pd.DataFrame({"date": pd.to_datetime(df["USE_YMD"], format="%Y%m%d"), "line": df["SBWY_ROUT_LN_NM"], "station": df["SBWY_STNS_NM"],
                        "boarding": pd.to_numeric(df["GTON_TNOPE"], errors="coerce"), "alighting": pd.to_numeric(df["GTOFF_TNOPE"], errors="coerce")})
    return out[out["station"].str.contains(station, regex=False)] if station else out


@source(id="kr.assembly.bills", name="국회 의안 (발의 법률안 목록)", group="event", region="kr", level="industry", freq="수시", start="2004 (17대)",
        provider="열린국회정보", url="https://open.assembly.go.kr/portal/openapi/openApiDevPage.do", key="ASSEMBLY_API_KEY", lag="발의 당일",
        verified="2026-12-09", note="키가 없어도 한 번에 5건까지는 온다. name에 법 이름을 넣어 업종 관련 법안을 찾는다(예: 반도체, 전자금융).",
        params={"age": (22, "국회 대수"), "name": ("", "의안 이름에 들어 있는 글자"), "pages": (1, "받을 쪽 수 (쪽당 100건, 키 없으면 5건)")})
def assembly_bills(age, name, pages):
    key = get_key("ASSEMBLY_API_KEY", required=False)
    rows = []
    for page in range(1, int(pages) + 1):
        params = {"Type": "json", "pIndex": page, "pSize": 100 if key else 5, "AGE": age}
        if key:
            params["KEY"] = key
        if name:
            params["BILL_NAME"] = name
        got = _rows(get_json("https://open.assembly.go.kr/portal/openapi/nzmimeepazxkubdpn", host="assembly", params=params), "nzmimeepazxkubdpn")
        rows += got
        if len(got) < 100:
            break
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "bill_no", "name"])
    return pd.DataFrame({"date": pd.to_datetime(df["PROPOSE_DT"], errors="coerce"), "bill_no": df["BILL_NO"], "name": df["BILL_NAME"],
                         "committee": df["COMMITTEE"], "result": df["PROC_RESULT"], "decided": df["PROC_DT"], "url": df["DETAIL_LINK"]})


@source(id="kr.kamis", name="농축산물 도소매 가격 (품목별 일별)", group="commodity", region="kr", level="industry", freq="일", start="1996",
        provider="한국농수산식품유통공사 KAMIS", url="https://www.kamis.or.kr/customer/reference/openapi_list.do", key="KAMIS_API_KEY",
        lag="당일", verified="2026-12-09",
        note="키가 없으면 시험용 키(test)로 최근 1년만 온다. 키는 KAMIS_API_KEY, 신청 때 쓴 아이디는 KAMIS_API_ID에 넣는다. "
             "품목 코드: 111 쌀 · 211 배추 · 245 양파 · 411 사과 · 4301 돼지 · 9901 닭. 분류 코드는 품목 코드 앞자리 + 00 (100 식량 · 200 채소 · 400 과일 · 500 축산).",
        params={"item": ("111", "품목 코드"), "category": ("100", "분류 코드"), "kind": ("01", "품종 코드"), "rank": ("04", "등급 코드 (04 상품)"),
                "retail": ("02", "01 소매 · 02 도매"), "start": ("", "시작일 (비우면 한 달 전)"), "end": ("", "끝일")})
def kamis(item, category, kind, rank, retail, start, end):
    e = ymd(end, pd.Timestamp.today().normalize())
    s = ymd(start, e - pd.Timedelta(days=31))
    j = get_json("https://www.kamis.or.kr/service/price/xml.do", host="kamis", params={
        "action": "periodProductList", "p_cert_key": _key("KAMIS_API_KEY", "test"), "p_cert_id": _key("KAMIS_API_ID", "test"),
        "p_returntype": "json", "p_startday": str(s.date()), "p_endday": str(e.date()), "p_itemcategorycode": category, "p_itemcode": item,
        "p_kindcode": kind, "p_productrankcode": rank, "p_countrycode": "", "p_productclscode": retail, "p_convert_kg_yn": "N"})
    data = j.get("data")
    items = data.get("item", []) if isinstance(data, dict) else []
    rows = [{"date": f"{r['yyyy']}/{r['regday']}", "area": r.get("countyname"), "market": r.get("marketname") or None,
             "price": pd.to_numeric(str(r.get("price", "")).replace(",", ""), errors="coerce")} for r in items if r.get("regday")]
    df = pd.DataFrame(rows, columns=["date", "area", "market", "price"])
    df["market"] = df["market"].map(lambda v: v if isinstance(v, str) else None)
    df["date"] = pd.to_datetime(df["date"], format="%Y/%m/%d", errors="coerce")
    return df.dropna(subset=["price"])


@source(id="kr.reb", name="부동산 통계 (매매 · 전세 가격지수, 지가, 거래량)", group="industry", region="kr", level="industry", freq="주 · 월",
        start="2003-11", provider="한국부동산원 R-ONE", url="https://www.reb.or.kr/r-one/portal/openapi/openApiDevPage.do", key="REB_API_KEY",
        lag="주간은 목요일, 월간은 다음 달 15일경", verified="2026-12-09",
        note="키가 없어도 한 번에 10건 안팎은 온다. table은 R-ONE 통계표 번호(누리집의 통계표 목록에서 확인). A_2024_00045 = 아파트 매매가격지수(월).",
        params={"table": ("A_2024_00045", "통계표 번호"), "cycle": ("MM", "MM 월 · WK 주 · YY 연"), "area": ("", "지역 이름에 들어 있는 글자"),
                "start": ("", "시작 (예: 202001)"), "pages": (1, "받을 쪽 수 (쪽당 1000건)")})
def reb(table, cycle, area, start, pages):
    key = get_key("REB_API_KEY", required=False)
    rows = []
    for page in range(1, int(pages) + 1):
        params = {"STATBL_ID": table, "DTACYCLE_CD": cycle, "Type": "json", "pIndex": page, "pSize": 1000 if key else 10}
        if key:
            params["KEY"] = key
        if start:
            params["START_WRTTIME"] = start
        got = _rows(get_json("https://www.reb.or.kr/r-one/openapi/SttsApiTblData.do", host="reb", params=params), "SttsApiTblData")
        rows += got
        if len(got) < 1000:
            break
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "area", "item", "value"])
    t = df["WRTTIME_IDTFR_ID"].astype(str)
    out = pd.DataFrame({"date": pd.to_datetime(t.str[:6] + "01", format="%Y%m%d", errors="coerce"), "period": t, "area": df["CLS_FULLNM"],
                        "item": df["ITM_NM"], "value": pd.to_numeric(df["DTA_VAL"], errors="coerce"), "unit": df["UI_NM"]})
    return out[out["area"].fillna("").str.contains(area, regex=False)] if area else out


@source(id="kr.kobis", name="영화 일별 박스오피스 (관객 · 매출)", group="industry", region="kr", level="company", freq="일", start="2003-11",
        provider="영화진흥위원회 KOBIS", url="https://www.kobis.or.kr/kobisopenapi/homepg/apiservice/searchServiceInfo.do", key="KOBIS_API_KEY",
        lag="다음 날", note="하루에 상위 10편. 배급사 · 제작사 · 극장 주식과 엮는다. 키는 가입 뒤 바로 나온다(하루 3000회).",
        params={"date": ("", "하루 (비우면 어제)")})
def kobis(date):
    d = ymd(date, pd.Timestamp.today().normalize() - pd.Timedelta(days=1))
    j = get_json("https://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json", host="kobis",
                 params={"key": get_key("KOBIS_API_KEY"), "targetDt": f"{d:%Y%m%d}"})
    if "faultInfo" in j:
        raise KitError(f"KOBIS 오류: {j['faultInfo'].get('message')}")
    df = pd.DataFrame(j.get("boxOfficeResult", {}).get("dailyBoxOfficeList", []))
    if df.empty:
        return pd.DataFrame(columns=["date", "rank", "movie"])
    return pd.DataFrame({"date": d, "rank": pd.to_numeric(df["rank"]), "movie": df["movieNm"], "opened": df["openDt"],
                         "sales": pd.to_numeric(df["salesAmt"]), "audience": pd.to_numeric(df["audiCnt"]),
                         "audience_total": pd.to_numeric(df["audiAcc"]), "screens": pd.to_numeric(df["scrnCnt"])})


# ---------------------------------------------------------------- 미국

@source(id="us.fred.vintage", name="미국 지표의 '그때 발표된 값' (ALFRED)", group="macro", region="us", level="market", freq="계열마다 다름",
        start="계열마다 다름", provider="세인트루이스 연준 FRED API", url="https://fred.stlouisfed.org/docs/api/fred/series_observations.html",
        key="FRED_API_KEY", lag="발표 즉시", note="asof 날짜에 알려져 있던 값을 준다. 나중에 고쳐진 값으로 과거를 검증하는 잘못을 피한다. 키는 가입 뒤 바로 나온다.",
        params={"series": ("GDP", "계열 코드"), "asof": ("", "기준일 (비우면 오늘 알려진 값)"), "start": ("2015-01-01", "시작일")})
def fred_vintage(series, asof, start):
    params = {"series_id": series, "api_key": get_key("FRED_API_KEY"), "file_type": "json", "observation_start": str(ymd(start).date())}
    if asof:
        params["realtime_start"] = params["realtime_end"] = str(ymd(asof).date())
    j = get_json("https://api.stlouisfed.org/fred/series/observations", host="fredapi", params=params)
    df = pd.DataFrame(j.get("observations", []))
    if df.empty:
        return pd.DataFrame(columns=["date", "series", "value"])
    return pd.DataFrame({"date": pd.to_datetime(df["date"]), "series": series, "value": pd.to_numeric(df["value"], errors="coerce"),
                         "known_from": df["realtime_start"], "known_to": df["realtime_end"]})


@source(id="us.umich", name="미시간대 소비자심리지수", group="sentiment", region="us", level="market", freq="월", start="1952-11",
        provider="University of Michigan", url="http://www.sca.isr.umich.edu/tables.html", lag="당월 중순 잠정, 월말 확정", revises=True,
        verified="2026-12-09", params={"start": ("", "시작일"), "end": ("", "끝일")})
def umich(start, end):
    df = pd.read_csv(io.BytesIO(http("http://www.sca.isr.umich.edu/files/tbmics.csv", host="umich").content))
    df.columns = [c.strip() for c in df.columns]
    date = pd.to_datetime(df["Month"].str.strip() + " " + df["YYYY"].astype(str), format="%B %Y", errors="coerce")
    return clip(pd.DataFrame({"date": date, "sentiment": pd.to_numeric(df["ICS_ALL"], errors="coerce")}).dropna(), start, end)


@source(id="us.nfci", name="미국 금융여건지수 (NFCI)", group="macro", region="us", level="market", freq="주", start="1971-01",
        provider="시카고 연준", url="https://www.chicagofed.org/research/data/nfci/current-data", lag="다음 주 수요일", revises=True,
        verified="2026-12-09", note="0보다 크면 평균보다 빡빡한 금융 여건. 값이 매주 전체 다시 계산된다. 이 CSV 는 2026-04 에서 멈춰 있었다(2026-12 확인). 최신 값은 us.fred series=NFCI.",
        params={"start": ("", "시작일"), "end": ("", "끝일")})
def nfci(start, end):
    df = pd.read_csv(io.BytesIO(http("https://www.chicagofed.org/-/media/publications/nfci/nfci-data-series-csv.csv", host="chicagofed").content))
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={"friday_of_week": "date"})
    df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y", errors="coerce")
    return clip(df, start, end)


@source(id="us.claims", name="미국 주간 실업수당 청구 (전국 합계)", group="macro", region="us", level="market", freq="주", start="1986-02",
        provider="U.S. Department of Labor", url="https://oui.doleta.gov/unemploy/claims.asp", lag="약 2주", revises=True, verified="2026-12-09",
        note="주별 원자료(13MB)를 받아 전국 합계를 낸다. 계절조정 전 값이다. 계절조정 값은 us.fred series=ICSA.",
        params={"start": ("2015-01-01", "시작일"), "end": ("", "끝일")})
def claims(start, end):
    df = pd.read_csv(io.BytesIO(http("https://oui.doleta.gov/unemploy/csv/ar539.csv", host="dol", timeout=180).content), low_memory=False)
    df["date"] = pd.to_datetime(df["rptdate"], errors="coerce")
    out = df.groupby("date", as_index=False).agg(initial_claims=("c3", "sum"), continued_claims=("c8", "sum"), states=("st", "nunique"))
    return clip(out, start, end)


@source(id="us.drought", name="미국 가뭄 면적 비율 (주간)", group="commodity", region="us", level="industry", freq="주", start="2000-01",
        provider="U.S. Drought Monitor", url="https://droughtmonitor.unl.edu/DmData/DataDownload.aspx", lag="매주 목요일", verified="2026-12-09",
        note="d0 ~ d4 는 가뭄 단계별 면적 비율(%). 곡물 가격 · 식품 원가와 엮는다.", params={"start": ("2020-01-01", "시작일"), "end": ("", "끝일")})
def drought(start, end):
    s, e = ymd(start), ymd(end, pd.Timestamp.today())
    r = http("https://usdmdataservices.unl.edu/api/USStatistics/GetDroughtSeverityStatisticsByAreaPercent", host="usdm", timeout=120,
             params={"aoi": "us", "startdate": f"{s.month}/{s.day}/{s.year}", "enddate": f"{e.month}/{e.day}/{e.year}", "statisticsType": 1})
    df = pd.read_csv(io.BytesIO(r.content))
    df.columns = [c.strip().lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["mapdate"].astype(str), format="%Y%m%d", errors="coerce")
    return df[["date", "none", "d0", "d1", "d2", "d3", "d4"]]


@source(id="us.congress.bills", name="미국 의회 법안 목록", group="event", region="us", level="industry", freq="수시", start="1973",
        provider="Congress.gov", url="https://api.congress.gov", key="CONGRESS_API_KEY", lag="당일", verified="2026-12-09",
        note="키가 없으면 공개 시험 키(DEMO_KEY)로 받는다(시간당 호출이 적다). 최근에 바뀐 순서로 온다. date는 발의일.",
        params={"congress": (119, "의회 대수"), "count": (100, "받을 건수 (최대 250)")})
def congress_bills(congress, count):
    j = get_json(f"https://api.congress.gov/v3/bill/{int(congress)}", host="congress", interval=1.0,
                 params={"api_key": _key("CONGRESS_API_KEY", "DEMO_KEY"), "limit": min(int(count), 250), "format": "json", "sort": "updateDate+desc"})
    rows = [{"date": b.get("introducedDate") or b.get("updateDate"), "bill": f"{b.get('type')}{b.get('number')}", "title": b.get("title"),
             "chamber": b.get("originChamber"), "updated": b.get("updateDate"), "last_action": (b.get("latestAction") or {}).get("text"),
             "last_action_date": (b.get("latestAction") or {}).get("actionDate")} for b in j.get("bills", [])]
    return pd.DataFrame(rows, columns=["date", "bill", "title", "chamber", "updated", "last_action", "last_action_date"])


@source(id="us.zillow", name="미국 주택 가격 지수 (도시권별, Zillow)", group="industry", region="us", level="industry", freq="월", start="2000-01",
        provider="Zillow Research", url="https://www.zillow.com/research/data/", lag="다음 달 중순", revises=True, verified="2026-12-09",
        note="가전 · 건자재 수출과 엮는다. region에 도시권 이름 일부를 넣는다(United States = 전국).", params={"region": ("United States", "지역 이름에 들어 있는 글자")})
def zillow(region):
    r = http("https://files.zillowstatic.com/research/public_csvs/zhvi/Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv", host="zillow", timeout=120)
    df = pd.read_csv(io.BytesIO(r.content))
    df = df[df["RegionName"].str.contains(region, regex=False, na=False)]
    long = df.melt(id_vars=["RegionID", "SizeRank", "RegionName", "RegionType", "StateName"], var_name="date", value_name="home_value")
    long["date"] = pd.to_datetime(long["date"], errors="coerce")
    return long.rename(columns={"RegionName": "region"})[["date", "region", "home_value"]].dropna()


# ---------------------------------------------------------------- 해외 · 국제

def _sdmx_csv(url, host, **params):
    return pd.read_csv(io.BytesIO(http(url, host=host, timeout=120, params=params or None).content))


@source(id="global.oecd.cli", name="OECD 경기선행지수 (나라별)", group="macro", region="global", level="market", freq="월", start="1960년대",
        provider="OECD", url="https://data-explorer.oecd.org", lag="다음 달 둘째 주", revises=True, verified="2026-12-09",
        note="100보다 크면 추세 위. 매달 과거 값까지 다시 계산되므로 과거 검증에는 조심해서 쓴다. country는 세 글자 코드(KOR · USA · CHN · JPN · G20).",
        params={"country": ("KOR", "나라 코드"), "start": ("2000-01", "시작 연월")})
def oecd_cli(country, start):
    df = _sdmx_csv(f"https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI/{country}.M.LI...AA...H", "oecd",
                   startPeriod=str(start)[:7], format="csvfilewithlabels")
    return pd.DataFrame({"date": pd.to_datetime(df["TIME_PERIOD"] + "-01"), "country": df["REF_AREA"], "cli": df["OBS_VALUE"]})


@source(id="global.bis.rate", name="각국 중앙은행 정책금리 (일별)", group="macro", region="global", level="market", freq="일", start="1946 (나라마다 다름)",
        provider="BIS", url="https://data.bis.org/topics/CBPOL", lag="며칠", verified="2026-12-09", note="country는 두 글자 코드(KR · US · JP · XM 유로 · CN).",
        params={"country": ("KR", "나라 코드"), "start": ("2000-01-01", "시작일"), "end": ("", "끝일")})
def bis_rate(country, start, end):
    df = _sdmx_csv(f"https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/D.{country}", "bis", format="csv", startPeriod=str(ymd(start).date()))
    out = pd.DataFrame({"date": pd.to_datetime(df["TIME_PERIOD"], errors="coerce"), "country": df["REF_AREA"], "rate": pd.to_numeric(df["OBS_VALUE"], errors="coerce")})
    return clip(out.dropna(), None, end)


@source(id="eu.ecb.fx", name="ECB 기준 환율 (유로 대비)", group="commodity", region="global", level="market", freq="일", start="1999-01",
        provider="ECB", url="https://data.ecb.europa.eu/help/api/overview", lag="당일", verified="2026-12-09",
        params={"currency": ("KRW", "통화 코드"), "start": ("2015-01-01", "시작일"), "end": ("", "끝일")})
def ecb_fx(currency, start, end):
    df = _sdmx_csv(f"https://data-api.ecb.europa.eu/service/data/EXR/D.{currency}.EUR.SP00.A", "ecb", format="csvdata", startPeriod=str(ymd(start).date()))
    out = pd.DataFrame({"date": pd.to_datetime(df["TIME_PERIOD"]), "currency": currency, "per_eur": pd.to_numeric(df["OBS_VALUE"], errors="coerce")})
    return clip(out, None, end)


@source(id="global.quake", name="세계 지진 (규모 · 위치)", group="event", region="global", level="market", freq="수시", start="1900",
        provider="USGS", url="https://earthquake.usgs.gov/fdsnws/event/1/", lag="수 분", verified="2026-12-09",
        note="대만 · 일본 지진은 반도체 공급망 사건의 날짜를 잡는 데 쓴다. date는 한국 시간.",
        params={"min_magnitude": ("6.5", "최소 규모"), "start": ("2020-01-01", "시작일"), "end": ("", "끝일")})
def quake(min_magnitude, start, end):
    params = {"format": "geojson", "minmagnitude": min_magnitude, "starttime": str(ymd(start).date()), "orderby": "time-asc"}
    if end:
        params["endtime"] = str(ymd(end).date())
    j = get_json("https://earthquake.usgs.gov/fdsnws/event/1/query", host="usgs", params=params)
    rows = []
    for f in j.get("features", []):
        p, c = f["properties"], f["geometry"]["coordinates"]
        rows.append({"date": pd.to_datetime(p["time"], unit="ms", utc=True).tz_convert("Asia/Seoul").tz_localize(None), "magnitude": p["mag"],
                     "place": p["place"], "lon": c[0], "lat": c[1], "depth_km": c[2], "tsunami": p.get("tsunami"), "url": p.get("url")})
    return pd.DataFrame(rows, columns=["date", "magnitude", "place", "lon", "lat", "depth_km", "tsunami", "url"])


@source(id="global.metaculus", name="예측 질문 목록 (Metaculus)", group="sentiment", region="global", level="market", freq="수시", start="2015",
        provider="Metaculus", url="https://www.metaculus.com/api/", lag="실시간", verified="2026-12-09", note="search에 낱말을 넣어 찾는다. date는 공개된 날(한국 시간).",
        params={"search": ("", "찾을 낱말"), "count": (50, "받을 건수")})
def metaculus(search, count):
    params = {"limit": min(int(count), 100)}
    if search:
        params["search"] = search
    j = get_json("https://www.metaculus.com/api/posts/", host="metaculus", interval=1.0, params=params)
    rows = [{"date": pd.to_datetime(r.get("published_at"), utc=True, errors="coerce"), "id": r.get("id"), "title": r.get("title"),
             "status": r.get("status"), "forecasters": r.get("nr_forecasters"), "closes": r.get("scheduled_close_time"),
             "url": f"https://www.metaculus.com/questions/{r.get('id')}/"} for r in j.get("results", [])]
    df = pd.DataFrame(rows, columns=["date", "id", "title", "status", "forecasters", "closes", "url"])
    if len(df):
        df["date"] = df["date"].dt.tz_convert("Asia/Seoul").dt.tz_localize(None)
    return df


@source(id="eu.esef", name="유럽 상장사 연간 보고서 목록 (ESEF)", group="filing", region="global", level="company", freq="연", start="2021",
        provider="filings.xbrl.org", url="https://filings.xbrl.org", lag="결산 뒤 4개월 안", verified="2026-12-09",
        note="country는 두 글자 코드(NL · DE · FR · SE). json 주소로 재무 수치를, report 주소로 원문을 받는다.",
        params={"country": ("NL", "나라 코드"), "count": (100, "받을 건수")})
def esef(country, count):
    j = get_json("https://filings.xbrl.org/api/filings", host="esef", headers={"User-Agent": "Mozilla/5.0"},   # 긴 브라우저 표시는 거부된다
                 params={"filter": '[{"name":"country","op":"eq","val":"%s"}]' % country, "page[size]": min(int(count), 200), "sort": "-date_added"})
    base = "https://filings.xbrl.org"
    rows = [{"date": a.get("date_added"), "period_end": a.get("period_end"), "country": a.get("country"), "entity": a.get("fxo_id", "").split("-")[0],
             "report": base + (a.get("report_url") or ""), "json": base + (a.get("json_url") or ""), "errors": a.get("error_count")}
            for a in (d["attributes"] for d in j.get("data", []))]
    return pd.DataFrame(rows, columns=["date", "period_end", "country", "entity", "report", "json", "errors"])


@source(id="tw.tpex.revenue", name="대만 장외(TPEx) 상장사 월 매출 (가장 최근 달)", group="company", region="global", level="company", freq="월",
        start="최신 달만", provider="대만 TPEx OpenAPI", url="https://www.tpex.org.tw/openapi/", lag="매월 10일까지", verified="2026-12-09",
        note="대만 중소형 반도체 · 부품사. 거래소 상장사는 tw.twse.revenue.", params={})
def tpex_revenue():
    df = pd.DataFrame(get_json("https://www.tpex.org.tw/openapi/v1/mopsfin_t187ap05_O", host="tpex"))
    ym = df["資料年月"].astype(str)
    return pd.DataFrame({"date": pd.to_datetime((ym.str[:-2].astype(int) + 1911).astype(str) + "-" + ym.str[-2:] + "-01"),
                         "code": df["公司代號"], "name": df["公司名稱"], "industry": df["產業別"],
                         "revenue": pd.to_numeric(df["營業收入-當月營收"], errors="coerce") * 1000,
                         "mom_pct": pd.to_numeric(df["營業收入-上月比較增減(%)"], errors="coerce"),
                         "yoy_pct": pd.to_numeric(df["營業收入-去年同月增減(%)"], errors="coerce")})


@source(id="crypto.binance", name="가상자산 일봉 (바이낸스, 달러 기준)", group="price", region="global", level="market", freq="일", start="2017-08",
        provider="Binance", url="https://developers.binance.com/docs/binance-spot-api-docs/rest-api", lag="실시간", verified="2026-12-09",
        note="업비트 · 빗썸 원화 가격과 견주면 김치 프리미엄을 계산할 수 있다.", params={"symbol": ("BTCUSDT", "종목"), "days": (1000, "받을 날 수 (최대 1000)")})
def binance(symbol, days):
    j = get_json("https://api.binance.com/api/v3/klines", host="binance", params={"symbol": symbol, "interval": "1d", "limit": min(int(days), 1000)})
    df = pd.DataFrame(j).iloc[:, :8]
    df.columns = ["t", "open", "high", "low", "close", "volume", "t2", "value_usd"]
    out = df[["open", "high", "low", "close", "volume", "value_usd"]].apply(pd.to_numeric, errors="coerce")
    out.insert(0, "symbol", symbol)
    out.insert(0, "date", pd.to_datetime(df["t"], unit="ms"))
    return out
