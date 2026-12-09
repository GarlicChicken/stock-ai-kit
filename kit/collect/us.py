"""미국: 거시 · 심리 · 공시 · 정책."""

import io

import pandas as pd

from ..console import KitError
from .registry import source
from .util import clip, get_csv, get_json, http, ymd

P_RANGE = {"start": ("", "시작일 (비우면 처음부터)"), "end": ("", "끝일 (비우면 최신까지)")}

# 자주 쓰는 FRED 계열: 이름 → (코드, 설명)
FRED_POPULAR = {
    "미국10년금리": ("DGS10", "미 국채 10년 수익률 (일)"),
    "장단기금리차": ("T10Y2Y", "10년 - 2년 (일)"),
    "하이일드스프레드": ("BAMLH0A0HYM2", "미국 하이일드 채권 스프레드 (일)"),
    "원달러": ("DEXKOUS", "원/달러 환율 (일)"),
    "달러인덱스": ("DTWEXBGS", "무역가중 달러지수 (일)"),
    "WTI": ("DCOILWTICO", "WTI 원유 현물 (일)"),
    "구리": ("PCOPPUSDM", "구리 가격 (월)"),
    "VIX": ("VIXCLS", "변동성 지수 (일)"),
    "금융여건": ("NFCI", "시카고 연준 금융여건지수 (주)"),
    "실업수당청구": ("ICSA", "주간 신규 실업수당 청구 (주)"),
    "비농업고용": ("PAYEMS", "비농업 취업자 수 (월)"),
    "실업률": ("UNRATE", "실업률 (월)"),
    "소비자물가": ("CPIAUCSL", "소비자물가지수 (월)"),
    "산업생산": ("INDPRO", "산업생산지수 (월)"),
    "반도체생산": ("IPG3344S", "반도체 · 전자부품 생산지수 (월)"),
    "소매판매": ("RSAFS", "소매판매 (월)"),
    "자동차판매": ("TOTALSA", "자동차 판매 연율 (월)"),
    "소비자심리": ("UMCSENT", "미시간대 소비자심리 (월)"),
    "GDPNow": ("GDPNOW", "애틀랜타 연준 GDP 실시간 추정 (수시)"),
    "한국선행지수": ("KORLOLITOAASTSAM", "OECD 한국 경기선행지수 (월)"),
    "연준자산": ("WALCL", "연준 총자산 (주)"),
}


@source(id="us.fred", name="미국 경제지표 (FRED 계열 하나)", group="macro", region="us", level="market",
        freq="일~월", start="계열마다 다름 (10년 금리는 1962)", provider="세인트루이스 연준 FRED",
        url="https://fred.stlouisfed.org", lag="계열마다 다름", revises=True, verified="2026-12-09",
        note="series에 FRED 코드나 자주 쓰는 이름(kit collect info us.fred 참고)을 넣는다. 값은 지금 기준 최신값이라 발표 당시 값과 다를 수 있다.",
        params={"series": ("미국10년금리", "FRED 코드 또는 이름: " + " · ".join(FRED_POPULAR)), **P_RANGE})
def fred(series, start, end):
    code = FRED_POPULAR.get(series, (series,))[0]
    r = http("https://fred.stlouisfed.org/graph/fredgraph.csv", host="fred", params={"id": code},
             headers={"User-Agent": "curl/8.5.0"})
    df = pd.read_csv(io.StringIO(r.text))
    if df.shape[1] != 2:
        raise KitError(f"FRED에 없는 계열입니다: {code}")
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df.insert(1, "series", code)
    return clip(df.dropna(subset=["date"]), start, end)


@source(id="us.vix", name="VIX 변동성 지수", group="sentiment", region="us", level="market", freq="일", start="1990-01",
        provider="CBOE", url="https://www.cboe.com/tradable_products/vix/vix_historical_data/", lag="미국 장 마감 뒤",
        verified="2026-12-09", note="한국 t일 결정에는 미국 t-1일 값까지만 쓴다.", params=dict(P_RANGE))
def vix(start, end):
    df = get_csv("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv", host="cboe")
    df.columns = [c.lower() for c in df.columns]
    df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y")
    return clip(df, start, end)


@source(id="us.feargreed", name="CNN 공포 · 탐욕 지수", group="sentiment", region="us", level="market", freq="일",
        start="2020-09", provider="CNN", url="https://edition.cnn.com/markets/fear-and-greed", official=False,
        lag="당일", verified="2026-12-09", note="0(공포) ~ 100(탐욕). 비공식 주소.", params={"start": ("2020-09-01", "시작일")})
def fear_greed(start):
    j = get_json(f"https://production.dataviz.cnn.io/index/fearandgreed/graphdata/{ymd(start).date()}", host="cnn",
                 headers={"Referer": "https://edition.cnn.com/"})
    rows = j.get("fear_and_greed_historical", {}).get("data", [])
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "score", "rating"])
    return pd.DataFrame({"date": pd.to_datetime(df["x"], unit="ms").dt.normalize(), "score": df["y"], "rating": df.get("rating")})


@source(id="us.cot", name="선물 포지션 (CFTC COT, 투기 · 상업)", group="flow", region="us", level="market", freq="주",
        start="1986-01", provider="CFTC", url="https://publicreporting.cftc.gov", lag="화요일 기준, 금요일 발표",
        verified="2026-12-09", note="market에 시장 이름 일부를 넣는다. 예: E-MINI S&P 500, COPPER, CRUDE OIL, KOREAN WON",
        params={"market": ("E-MINI S&P 500", "시장 이름에 들어 있는 글자 (영문 대문자)"), "start": ("2015-01-01", "시작일")})
def cot(market, start):
    where = f"upper(market_and_exchange_names) like '%{market.upper()}%' AND report_date_as_yyyy_mm_dd >= '{ymd(start).date()}'"
    rows = get_json("https://publicreporting.cftc.gov/resource/6dca-aqww.json", host="cftc",
                    params={"$where": where, "$limit": 50000, "$order": "report_date_as_yyyy_mm_dd"})
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "market", "open_interest", "spec_long", "spec_short", "comm_long", "comm_short"])
    out = pd.DataFrame({
        "date": pd.to_datetime(df["report_date_as_yyyy_mm_dd"]), "market": df["market_and_exchange_names"],
        "open_interest": df["open_interest_all"], "spec_long": df["noncomm_positions_long_all"],
        "spec_short": df["noncomm_positions_short_all"], "comm_long": df["comm_positions_long_all"],
        "comm_short": df["comm_positions_short_all"]})
    for c in out.columns[2:]:
        out[c] = pd.to_numeric(out[c], errors="coerce")
    return out


@source(id="us.bls", name="미국 고용 · 물가 (노동통계국 계열 하나)", group="macro", region="us", level="market", freq="월",
        start="계열마다 다름", provider="BLS", url="https://www.bls.gov/developers/", lag="다음 달 1~2주", revises=True,
        verified="2026-12-09", note="키 없이 한 번에 10년까지. 예: CES0000000001(비농업 고용) · LNS14000000(실업률) · CUUR0000SA0(CPI) · JTS000000000000000JOL(구인)",
        params={"series": ("CES0000000001", "BLS 계열 코드"), "start_year": (2017, "시작 연도"), "end_year": (2026, "끝 연도")})
def bls(series, start_year, end_year):
    j = get_json("https://api.bls.gov/publicAPI/v1/timeseries/data/", host="bls", method="POST",
                 json={"seriesid": [series], "startyear": str(start_year), "endyear": str(end_year)})
    if j.get("status") != "REQUEST_SUCCEEDED":
        raise KitError(f"BLS 오류: {j.get('message')}")
    rows = j["Results"]["series"][0]["data"]
    rows = [r for r in rows if r["period"].startswith("M") and r["period"] != "M13"]
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "series", "value"])
    return pd.DataFrame({"date": pd.to_datetime(df["year"] + df["period"].str[1:], format="%Y%m"), "series": series,
                         "value": pd.to_numeric(df["value"], errors="coerce")})


@source(id="us.g17", name="미국 산업생산 세부 업종 (연준 G.17)", group="industry", region="us", level="industry", freq="월",
        start="1919 (세부 업종은 1972)", provider="연방준비제도", url="https://www.federalreserve.gov/releases/g17/",
        lag="다음 달 중순", revises=True, verified="2026-12-09",
        note="code 예: G3344(반도체 · 전자부품) · B50001(전체) · G3361T3(자동차) · HITEK2(하이테크)",
        params={"code": ("G3344", "업종 코드"), **P_RANGE})
def g17(code, start, end):
    text = http("https://www.federalreserve.gov/releases/g17/ipdisk/ip_sa.txt", host="frb").text
    rows = []
    for line in text.splitlines():
        if not line.startswith(f'"{code}"'):
            continue
        parts = line.split()
        year = int(parts[1])
        for m, v in enumerate(parts[2:14], 1):
            try:
                rows.append((pd.Timestamp(year, m, 1), float(v)))
            except ValueError:
                pass
    if not rows:
        raise KitError(f"G.17에 없는 코드입니다: {code}")
    df = pd.DataFrame(rows, columns=["date", "value"])
    df.insert(1, "code", code)
    return clip(df, start, end)


def _fed_survey(url, host):
    df = get_csv(url, host=host)
    first = df.columns[0]
    df = df.rename(columns={first: "date"})
    raw = df["date"].astype(str)
    dates = pd.to_datetime(raw, format="%b-%y", errors="coerce")          # 예: May-68
    if dates.notna().mean() > 0.9:
        future = dates > pd.Timestamp.today()                             # 두 자리 연도라 1968이 2068로 읽힌다
        dates = dates.where(~future, dates - pd.DateOffset(years=100))
    else:
        dates = pd.to_datetime(raw, format="%Y-%m-%d", errors="coerce")
    df["date"] = dates
    return df.dropna(subset=["date"])


@source(id="us.philly", name="필라델피아 연준 제조업 지수", group="sentiment", region="us", level="industry", freq="월",
        start="1968-05", provider="필라델피아 연준", url="https://www.philadelphiafed.org/surveys-and-data/regional-economic-analysis/manufacturing-business-outlook-survey",
        lag="그달 셋째 주", verified="2026-12-09", note="ISM보다 2주쯤 먼저 나온다. 열이 많다(gac = 전반 활동).", params=dict(P_RANGE))
def philly(start, end):
    df = _fed_survey("https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/mbos/historical-data/diffusion-indexes/bos_dif.csv", "phillyfed")
    return clip(df, start, end)


@source(id="us.empire", name="뉴욕 연준 엠파이어 제조업 지수", group="sentiment", region="us", level="industry", freq="월",
        start="2001-07", provider="뉴욕 연준", url="https://www.newyorkfed.org/survey/empire/empiresurvey_overview",
        lag="그달 15일경", verified="2026-12-09", params=dict(P_RANGE))
def empire(start, end):
    df = _fed_survey("https://www.newyorkfed.org/medialibrary/media/survey/empire/data/esms_seasonallyadjusted_diffusion.csv", "nyfed")
    return clip(df, start, end)


@source(id="us.sec.concept", name="미국 상장사 재무 항목 (SEC XBRL)", group="filing", region="us", level="company",
        freq="분기", start="2009", provider="SEC EDGAR", url="https://www.sec.gov/search-filings/edgar-application-programming-interfaces",
        lag="filed 열이 실제 제출일", verified="2026-12-09",
        note="해외 경쟁사 비교용. cik는 회사 번호(애플 320193 · 엔비디아 1045810 · 마이크론 723125 · 테슬라 1318605). filed(제출일) 이후에만 알 수 있는 값이다.",
        params={"cik": ("320193", "SEC 회사 번호"), "concept": ("Revenues", "us-gaap 항목 (Revenues · NetIncomeLoss · Assets ...)")})
def sec_concept(cik, concept):
    j = get_json(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{int(cik):010d}/us-gaap/{concept}.json", host="sec",
                 interval=0.3, headers={"User-Agent": "stock-ai-kit research tool"})
    rows = []
    for unit, items in j.get("units", {}).items():
        for it in items:
            rows.append({"date": it.get("end"), "start": it.get("start"), "value": it.get("val"), "unit": unit,
                         "form": it.get("form"), "fy": it.get("fy"), "fp": it.get("fp"), "filed": it.get("filed")})
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date", "start", "value", "unit", "form", "fy", "fp", "filed"])
    df.insert(1, "entity", j.get("entityName"))
    return df


@source(id="us.spending", name="미 정부 계약 지출 (수혜 업체 이름으로)", group="company", region="us", level="company",
        freq="월", start="2007-10", provider="USAspending.gov", url="https://api.usaspending.gov", lag="수 주",
        verified="2026-12-09", note="한국 방산 · 조선 업체의 미 정부 수주를 볼 때. 금액 단위는 달러.",
        params={"recipient": ("Hanwha", "업체 이름 (영문)"), "start": ("2015-10-01", "시작일")})
def usaspending(recipient, start):
    body = {"group": "month", "filters": {"recipient_search_text": [recipient], "time_period": [
        {"start_date": str(ymd(start).date()), "end_date": str(pd.Timestamp.today().date())}]}}
    j = get_json("https://api.usaspending.gov/api/v2/search/spending_over_time/", host="usaspending", method="POST", json=body)
    rows = []
    for r in j.get("results", []):
        fy, m = int(r["time_period"]["fiscal_year"]), int(r["time_period"]["month"])
        year = fy - 1 if m <= 3 else fy            # 회계연도는 10월에 시작한다 (회계월 1 = 10월)
        month = m + 9 if m <= 3 else m - 3
        rows.append({"date": pd.Timestamp(year, month, 1), "recipient": recipient, "obligations": r.get("aggregated_amount"),
                     "contracts": r.get("Contract_Obligations")})
    return pd.DataFrame(rows, columns=["date", "recipient", "obligations", "contracts"])


@source(id="us.fedreg", name="미 연방 관보 (관세 · 규제 고시 검색)", group="event", region="us", level="market", freq="수시",
        start="1994", provider="Federal Register", url="https://www.federalregister.gov/developers/documentation/api/v1",
        lag="게재일", verified="2026-12-09", note="관세 · 수출 통제 같은 사건의 날짜를 확정할 때.",
        params={"term": ("tariff semiconductor", "검색어 (영문)"), "pages": (2, "받을 쪽 수 (1쪽 = 100건)")})
def federal_register(term, pages):
    rows = []
    for page in range(1, int(pages) + 1):
        j = get_json("https://www.federalregister.gov/api/v1/documents.json", host="fedreg",
                     params={"conditions[term]": term, "per_page": 100, "page": page, "order": "newest"})
        for d in j.get("results", []):
            rows.append({"date": d.get("publication_date"), "title": d.get("title"), "type": d.get("type"),
                         "agencies": ", ".join(a.get("name", "") for a in d.get("agencies", [])), "url": d.get("html_url")})
        if not j.get("next_page_url"):
            break
    return pd.DataFrame(rows, columns=["date", "title", "type", "agencies", "url"])


@source(id="us.trials", name="임상시험 등록 (의뢰 회사 이름으로)", group="company", region="us", level="company", freq="수시",
        start="2000", provider="ClinicalTrials.gov", url="https://clinicaltrials.gov/data-api/api", lag="등록 · 수정일",
        verified="2026-12-09", note="바이오 회사의 임상 단계와 시작 · 종료 예정일. date는 처음 등록한 날.",
        params={"sponsor": ("Celltrion", "의뢰 회사 이름 (영문)"), "max_rows": (200, "최대 건수")})
def trials(sponsor, max_rows):
    rows, token = [], None
    while len(rows) < int(max_rows):
        params = {"query.spons": sponsor, "pageSize": 100}
        if token:
            params["pageToken"] = token
        j = get_json("https://clinicaltrials.gov/api/v2/studies", host="clinicaltrials", params=params)
        for s in j.get("studies", []):
            p = s.get("protocolSection", {})
            ident, status, design = p.get("identificationModule", {}), p.get("statusModule", {}), p.get("designModule", {})
            rows.append({"date": status.get("studyFirstSubmitDate"), "nct_id": ident.get("nctId"), "title": ident.get("briefTitle"),
                         "status": status.get("overallStatus"), "phase": ", ".join(design.get("phases", []) or []),
                         "start": (status.get("startDateStruct") or {}).get("date"),
                         "completion": (status.get("completionDateStruct") or {}).get("date"),
                         "updated": status.get("lastUpdateSubmitDate"),
                         "sponsor": (p.get("sponsorCollaboratorsModule", {}).get("leadSponsor") or {}).get("name")})
        token = j.get("nextPageToken")
        if not token:
            break
    return pd.DataFrame(rows[: int(max_rows)], columns=["date", "nct_id", "title", "status", "phase", "start", "completion", "updated", "sponsor"])


@source(id="us.fda", name="FDA 의약품 승인 (신청 회사 이름으로)", group="company", region="us", level="company", freq="주",
        start="1939", provider="openFDA", url="https://open.fda.gov/apis/drug/drugsfda/", lag="승인 뒤 수 주",
        verified="2026-12-09", note="date는 각 제출 건의 처리일.",
        params={"sponsor": ("CELLTRION", "신청 회사 이름 (영문 대문자)")})
def fda(sponsor):
    j = get_json("https://api.fda.gov/drug/drugsfda.json", host="openfda",
                 params={"search": f'sponsor_name:"{sponsor}"', "limit": 100}, ok_status=(200, 404))
    rows = []
    for app in j.get("results", []) or []:
        brand = ", ".join(sorted({p.get("brand_name", "") for p in app.get("products", [])}))
        for sub in app.get("submissions", []) or []:
            rows.append({"date": pd.to_datetime(sub.get("submission_status_date"), format="%Y%m%d", errors="coerce"),
                         "application": app.get("application_number"), "brand": brand, "type": sub.get("submission_type"),
                         "status": sub.get("submission_status"), "sponsor": app.get("sponsor_name")})
    return pd.DataFrame(rows, columns=["date", "application", "brand", "type", "status", "sponsor"])
