"""해외 · 국제기구: 대만 월 매출, 원자재, 환율, 운임 대용, 유럽 · 일본 통계."""

import io
import re

import pandas as pd

from ..console import KitError
from .registry import source
from .util import clip, get_csv, get_json, http, ymd

P_RANGE = {"start": ("", "시작일 (비우면 처음부터)"), "end": ("", "끝일 (비우면 최신까지)")}


@source(id="tw.revenue", name="대만 상장사 월 매출 (TSMC 등)", group="company", region="global", level="company", freq="월",
        start="2002", provider="FinMind (대만 증권거래소 공시 정리)", url="https://finmindtrade.com", official=False,
        lag="다음 달 10일경 (announced 열이 실제 공시일)", verified="2026-12-09",
        note="국내 반도체 실적보다 먼저 나온다. date는 공시한 달의 1일, revenue_year/month가 실제 매출 연월. 단위는 대만달러. 2330 TSMC · 2454 미디어텍 · 2317 폭스콘 · 3711 ASE.",
        params={"code": ("2330", "대만 종목 번호"), "start": ("2015-01-01", "시작일")})
def tw_revenue(code, start):
    j = get_json("https://api.finmindtrade.com/api/v4/data", host="finmind",
                 params={"dataset": "TaiwanStockMonthRevenue", "data_id": code, "start_date": str(ymd(start).date())})
    df = pd.DataFrame(j.get("data") or [])
    if df.empty:
        return pd.DataFrame(columns=["date", "code", "revenue", "revenue_year", "revenue_month", "announced"])
    return pd.DataFrame({"date": pd.to_datetime(df["date"]), "code": df["stock_id"], "revenue": df["revenue"],
                         "revenue_year": df["revenue_year"], "revenue_month": df["revenue_month"],
                         "announced": df.get("create_time")})


@source(id="global.imf.commodity", name="원자재 가격 (IMF, 리튬 · 니켈 · 코발트 등)", group="commodity", region="global",
        level="market", freq="월", start="품목마다 다름 (리튬 2012-06)", provider="IMF Primary Commodity Prices",
        url="https://data.imf.org", lag="다음 달 초 · 중순", verified="2026-12-09",
        note="item 예: PLITH(리튬) · PNICK(니켈) · PCOBA(코발트) · PCOPP(구리) · PIORECR(철광석) · POILBRE(브렌트유) · PALUM(알루미늄) · PCOALAU(석탄). 달러 가격.",
        params={"item": ("PLITH", "품목 코드"), "start": ("2012-01", "시작 연월")})
def imf_commodity(item, start):
    r = http(f"https://api.imf.org/external/sdmx/2.1/data/IMF.RES,PCPS/G001.{item}.USD.M", host="imf",
             params={"startPeriod": str(start)[:7]}, ok_status=(200, 404))
    obs = re.findall(r'TIME_PERIOD="(\d{4})-M(\d{2})"[^>]*OBS_VALUE="([^"]+)"', r.text)
    if not obs:
        obs = [(y, m, v) for v, y, m in re.findall(r'OBS_VALUE="([^"]+)"[^>]*TIME_PERIOD="(\d{4})-M(\d{2})"', r.text)]
    if not obs:
        raise KitError(f"IMF 원자재 자료에 없는 품목이거나 응답 모양이 바뀌었습니다: {item}")
    df = pd.DataFrame({"date": [pd.Timestamp(int(y), int(m), 1) for y, m, _ in obs], "item": item,
                       "value": [float(v) for _, _, v in obs]})
    return df


@source(id="global.fx", name="환율 (유럽중앙은행 기준, 통화 쌍)", group="commodity", region="global", level="market", freq="일",
        start="1999-01", provider="Frankfurter (ECB 기준환율)", url="https://frankfurter.dev", lag="당일 저녁",
        verified="2026-12-09", params={"base": ("USD", "기준 통화"), "symbols": ("KRW,JPY,CNY,TWD", "상대 통화들"), "start": ("2015-01-01", "시작일")})
def fx(base, symbols, start):
    j = get_json(f"https://api.frankfurter.dev/v1/{ymd(start).date()}..", host="frankfurter", params={"base": base, "symbols": symbols})
    rows = [{"date": d, **v} for d, v in j.get("rates", {}).items()]
    df = pd.DataFrame(rows)
    if not df.empty:
        df["date"] = pd.to_datetime(df["date"])
    return df


@source(id="global.chokepoint", name="해협 · 운하 통과 선박 수 (수에즈 · 파나마 등)", group="commodity", region="global",
        level="industry", freq="일", start="2019-01", provider="IMF PortWatch", url="https://portwatch.imf.org",
        lag="약 3일", verified="2026-12-09", note="해운 운임 · 조선 발주와 견줘 볼 때. name 예: Suez Canal · Panama Canal · Bab el-Mandeb Strait · Malacca Strait · Strait of Hormuz",
        params={"name": ("Suez Canal", "해협 · 운하 이름 (영문)"), "start": ("2019-01-01", "시작일")})
def chokepoint(name, start):
    url = "https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query"
    rows, offset = [], 0
    while True:
        j = get_json(url, host="portwatch", params={
            "where": f"portname='{name}' AND date >= DATE '{ymd(start).date()}'", "outFields": "date,portname,n_total,n_container,n_tanker,n_dry_bulk,capacity",
            "orderByFields": "date", "resultOffset": offset, "resultRecordCount": 2000, "f": "json"})
        feats = j.get("features") or []
        rows += [f["attributes"] for f in feats]
        if len(feats) < 2000:
            break
        offset += len(feats)
    df = pd.DataFrame(rows, columns=["date", "portname", "n_total", "n_container", "n_tanker", "n_dry_bulk", "capacity"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


@source(id="global.worldbank", name="세계은행 국가 지표", group="macro", region="global", level="market", freq="연",
        start="1960", provider="World Bank", url="https://data.worldbank.org", lag="수개월 ~ 1년", revises=True,
        verified="2026-12-09", note="indicator 예: NY.GDP.MKTP.KD.ZG(성장률) · NE.EXP.GNFS.ZS(수출 비중) · SP.POP.TOTL(인구)",
        params={"country": ("KOR", "국가 코드 (KOR · USA · CHN ...)"), "indicator": ("NY.GDP.MKTP.KD.ZG", "지표 코드")})
def worldbank(country, indicator):
    j = get_json(f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}", host="worldbank",
                 params={"format": "json", "per_page": 500})
    rows = j[1] if isinstance(j, list) and len(j) > 1 and j[1] else []
    df = pd.DataFrame([{"date": pd.Timestamp(int(r["date"]), 12, 31), "country": country, "indicator": indicator, "value": r["value"]}
                       for r in rows if str(r.get("date", "")).isdigit()], columns=["date", "country", "indicator", "value"])
    return df


@source(id="eu.eurostat", name="유럽 통계 (Eurostat 계열 하나)", group="macro", region="global", level="industry", freq="월~분기",
        start="표마다 다름", provider="Eurostat", url="https://ec.europa.eu/eurostat/web/main/data/database", lag="1~2개월",
        revises=True, verified="2026-12-09", note="flow는 표 코드, key는 점으로 이은 조건. 예: sts_inpr_m / M.PRD.C.SCA.I21.DE (독일 제조업 생산)",
        params={"flow": ("sts_inpr_m", "표 코드"), "key": ("M.PRD.C.SCA.I21.DE", "조건"), "start": ("2015-01", "시작 연월")})
def eurostat(flow, key, start):
    df = get_csv(f"https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{flow}/{key}", host="eurostat",
                 params={"format": "SDMX-CSV", "startPeriod": str(start)[:7]})
    df = df.rename(columns={"TIME_PERIOD": "date", "OBS_VALUE": "value"})
    df["date"] = pd.to_datetime(df["date"].astype(str).str.replace("-Q1", "-01").str.replace("-Q2", "-04")
                                .str.replace("-Q3", "-07").str.replace("-Q4", "-10"), errors="coerce")
    return df.drop(columns=[c for c in ("DATAFLOW", "LAST UPDATE", "OBS_FLAG", "CONF_STATUS") if c in df.columns])


@source(id="jp.boj", name="일본은행 시계열 (환율 · 단칸 등 계열 하나)", group="macro", region="global", level="market", freq="일~분기",
        start="계열마다 다름", provider="일본은행", url="https://www.stat-search.boj.or.jp", lag="계열마다 다름", verified="2026-12-09",
        note="db와 code는 일본은행 시계열 검색 화면에서 확인. 예: FM08 / FXERD01 (도쿄 달러 · 엔 9시)",
        params={"db": ("FM08", "자료 묶음 코드"), "code": ("FXERD01", "계열 코드"), "start": ("202001", "시작 연월 YYYYMM"), "end": ("", "끝 연월")})
def boj(db, code, start, end):
    params = {"db": db, "code": code, "startDate": str(start), "format": "json"}
    params["endDate"] = str(end) if end else pd.Timestamp.today().strftime("%Y%m")
    j = get_json("https://www.stat-search.boj.or.jp/api/v1/getDataCode", host="boj", params=params)
    res = (j.get("RESULTSET") or [{}])[0]
    vals = res.get("VALUES") or {}
    dates = [str(d) for d in vals.get("SURVEY_DATES", [])]
    fmt = "%Y%m%d" if dates and len(dates[0]) == 8 else "%Y%m"
    df = pd.DataFrame({"date": pd.to_datetime(dates, format=fmt, errors="coerce"), "code": code,
                       "value": pd.to_numeric(pd.Series(vals.get("VALUES", [])), errors="coerce")})
    return df.dropna(subset=["value"])


@source(id="global.semi.wsts", name="세계 반도체 매출 (WSTS 월별)", group="industry", region="global", level="industry", freq="월",
        start="1986", provider="WSTS", url="https://www.wsts.org/67/Historical-Billings-Report", lag="5~6주",
        verified="2026-12-09", note="엑셀 주소가 매달 바뀌어 안내 쪽에서 찾아 받는다. 지역별 월 매출(천 달러). sheet 0 = 그달 실제 값, 1 = 3개월 이동평균.",
        params={"sheet": (0, "시트 번호 (0부터)")})
def wsts(sheet):
    page = http("https://www.wsts.org/67/Historical-Billings-Report", host="wsts").text
    links = re.findall(r'href="([^"]+Historical-Billings-Report[^"]*\.xlsx)"', page)
    if not links:
        raise KitError("WSTS 안내 쪽에서 엑셀 주소를 찾지 못했습니다. 쪽 모양이 바뀐 것 같습니다.")
    r = http(links[0], host="wsts")
    raw = pd.read_excel(io.BytesIO(r.content), sheet_name=int(sheet), header=None)
    rows, year = [], None
    for rec in raw.itertuples(index=False):
        head = rec[0]
        if isinstance(head, (int, float)) and not pd.isna(head) and 1980 <= int(head) <= 2100:
            year = int(head)
            continue
        if year is None or not isinstance(head, str):
            continue
        for month in range(1, 13):
            value = pd.to_numeric(rec[month], errors="coerce") if len(rec) > month else None
            if value is not None and not pd.isna(value) and value != 0:
                rows.append({"date": pd.Timestamp(year, month, 1), "region": head.strip(), "billings_kusd": float(value)})
    if not rows:
        raise KitError("WSTS 엑셀에서 월별 값을 읽지 못했습니다. 표 모양이 바뀐 것 같습니다.")
    df = pd.DataFrame(rows)
    df["file"] = links[0].rsplit("/", 1)[-1]
    return df


@source(id="global.comtrade", name="국가별 품목 수출입 (UN Comtrade 미리보기)", group="industry", region="global", level="industry",
        freq="월", start="2010 전후", provider="UN Comtrade", url="https://comtradeplus.un.org", lag="2~3개월", revises=True,
        verified="2026-12-09", note="키 없는 미리보기라 한 달씩 받는다. reporter 410 = 한국, 842 = 미국, 156 = 중국. HS 8542 반도체 · 8703 승용차 · 3304 화장품.",
        params={"reporter": (410, "보고 국가 번호"), "hs": ("8542", "HS 코드"), "flow": ("X", "X 수출 · M 수입"), "period": ("202501,202502,202503", "연월들 (쉼표)")})
def comtrade(reporter, hs, flow, period):
    data = []
    for one in [p.strip() for p in str(period).split(",") if p.strip()]:   # 미리보기는 한 번에 한 달만 된다
        j = get_json("https://comtradeapi.un.org/public/v1/preview/C/M/HS", host="comtrade", interval=1.5,
                     params={"reporterCode": reporter, "period": one, "cmdCode": hs, "flowCode": flow, "partnerCode": 0})
        data += j.get("data") or []
    df = pd.DataFrame(data)
    if df.empty:
        return pd.DataFrame(columns=["date", "reporter", "hs", "flow", "value_usd", "net_weight"])
    return pd.DataFrame({"date": pd.to_datetime(df["period"].astype(str), format="%Y%m"), "reporter": df["reporterCode"],
                         "hs": df["cmdCode"], "flow": df["flowCode"], "value_usd": df.get("primaryValue"), "net_weight": df.get("netWgt")})
