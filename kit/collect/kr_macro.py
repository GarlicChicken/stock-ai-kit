"""국내 거시 · 정부 통계: 한국은행 ECOS · 국가통계포털 KOSIS · 공공데이터포털."""

import re

import pandas as pd

from ..connectors.base import get_key
from ..console import KitError
from .registry import source
from .util import clip, get_json, ymd


def _ecos():
    from ..connectors import ecos
    return ecos


def _ecos_date(ts, freq):
    if freq == "D":
        return ts.strftime("%Y%m%d")
    if freq == "M":
        return ts.strftime("%Y%m")
    if freq == "Q":
        return f"{ts.year}Q{ts.quarter}"
    return str(ts.year)


@source(id="kr.ecos", endpoint="https://ecos.bok.or.kr/api/StatisticSearch/<키>/json/kr/1/100000/<통계표>/<주기>/<시작>/<끝>/<항목>",
        name="한국은행 통계 (금리 · 환율 · 물가 · 통화량 · 심리 · 수출입 등)", group="macro", region="kr", level="market",
        freq="일 · 월 · 분기 · 연", start="표마다 다름 (1960년대~)", provider="한국은행 ECOS", url="https://ecos.bok.or.kr/api",
        key="ECOS_API_KEY", lag="월간은 다음 달, 분기는 다음 분기에 발표. 기준일 그대로 쓰지 말고 한 주기 미뤄 쓴다", revises=True,
        verified="2026-12-09",
        note="name에 자주 쓰는 이름(기준금리 · 국고채3년 · 국고채10년 · 원달러환율 · 소비자물가 · M2 · 뉴스심리지수)을 넣거나, stat · freq · item 코드를 직접 넣는다. "
             "코드는 kr.ecos.tables · kr.ecos.items 로 찾는다. 키가 없으면 시험용 키로 10건만 온다.",
        params={"name": ("기준금리", "자주 쓰는 이름 (코드를 직접 넣을 때는 비움)"), "stat": ("", "통계표 코드"), "freq": ("", "D · M · Q · A"),
                "item": ("", "항목 코드 (여러 개면 / 로 구분)"), "start": ("2015-01-01", "시작일"), "end": ("", "끝일")})
def ecos_series(name, stat, freq, item, start, end):
    ecos = _ecos()
    if stat:
        if not freq:
            raise KitError("stat을 넣을 때는 freq(D · M · Q · A)도 넣어야 합니다.")
        items = [i for i in str(item).split("/") if i]
    else:
        if name not in ecos.POPULAR:
            raise KitError(f"없는 이름입니다: {name}. 있는 이름: {', '.join(ecos.POPULAR)}")
        stat, freq, one, _ = ecos.POPULAR[name]
        items = [one]
    s, e = ymd(start), ymd(end, pd.Timestamp.today())
    return ecos.series(stat, freq, _ecos_date(s, freq), _ecos_date(e, freq), *items)


@source(id="kr.ecos.tables", endpoint="https://ecos.bok.or.kr/api/StatisticTableList/<키>/json/kr/1/10000",
        name="한국은행 통계표 찾기", group="macro", region="kr", level="market", freq="목록", start="",
        provider="한국은행 ECOS", url="https://ecos.bok.or.kr/api", key="ECOS_API_KEY", verified="2026-12-09",
        note="이름에 keyword가 들어간 통계표 코드를 돌려준다. 내 키가 있어야 전체 목록에서 찾는다.",
        params={"keyword": ("심리", "통계표 이름에 들어 있는 글자")})
def ecos_tables(keyword):
    return _ecos().search_tables(keyword)


@source(id="kr.ecos.items", endpoint="https://ecos.bok.or.kr/api/StatisticItemList/<키>/json/kr/1/10000/<통계표>",
        name="한국은행 통계표의 항목 코드", group="macro", region="kr", level="market", freq="목록", start="",
        provider="한국은행 ECOS", url="https://ecos.bok.or.kr/api", key="ECOS_API_KEY", verified="2026-12-09",
        note="항목마다 자료가 있는 기간(START_TIME ~ END_TIME)이 같이 나온다.", params={"stat": ("722Y001", "통계표 코드")})
def ecos_items(stat):
    return _ecos().items(stat)


@source(id="kr.ecos.keystats", endpoint="https://ecos.bok.or.kr/api/KeyStatisticList/<키>/json/kr/1/100",
        name="한국은행 100대 통계지표 (최근 값)", group="macro", region="kr", level="market", freq="수시", start="최근 값만",
        provider="한국은행 ECOS", url="https://ecos.bok.or.kr/api", key="ECOS_API_KEY", verified="2026-12-09",
        note="과거 값이 아니라 지금 값이다. 매일 받아 쌓으면 그날 알 수 있던 값의 기록이 된다.", params={})
def ecos_keystats():
    return _ecos().key_stats()


@source(id="kr.kosis", endpoint="https://kosis.kr/openapi/Param/statisticsParameterData.do?method=getList&apiKey=<키>&format=json&jsonVD=Y&orgId=<기관>&tblId=<표>&...",
        name="국가통계포털 통계표 (고용 · 산업활동 · 인구 · 소매판매 등)", group="macro", region="kr", level="industry",
        freq="표마다 다름", start="표마다 다름", provider="국가데이터처 KOSIS", url="https://kosis.kr/openapi", key="KOSIS_API_KEY",
        lag="월간은 다음 달 말, 분기는 다음 분기", revises=True,
        note="KOSIS 누리집 [개발가이드 > 통계자료 > URL 생성]에서 표를 선택해 만든 주소를 url에 넣는다(주소 안의 apiKey 값은 지워도 된다). "
             "표 ID와 항목 코드는 사람이 화면에서 선택하는 편이 빠르다.",
        params={"url": ("", "URL 생성 화면에서 만든 주소"), "start": ("", "시작일 (선택)"), "end": ("", "끝일 (선택)")})
def kosis(url, start, end):
    if not url:
        raise KitError("url이 필요합니다. KOSIS 누리집 [개발가이드 > 통계자료 > URL 생성]에서 만든 주소를 넣으세요.")
    key = get_key("KOSIS_API_KEY")
    url = re.sub(r"apiKey=[^&]*", "apiKey=" + key, url) if "apiKey=" in url else url + ("&" if "?" in url else "?") + "apiKey=" + key
    if "format=" not in url:
        url += "&format=json&jsonVD=Y"
    j = get_json(url, host="kosis", interval=0.3)
    if isinstance(j, dict):
        raise KitError(f"KOSIS 오류: {j.get('err', '')} {j.get('errMsg', '')}")
    df = pd.DataFrame(j)
    if df.empty:
        return pd.DataFrame(columns=["date", "value"])
    p = df["PRD_DE"].astype(str)
    date = pd.to_datetime(p.str[:4] + "-" + p.str[4:6].where(p.str.len() >= 6, "01").replace("", "01") + "-01", errors="coerce")
    quarter = p.str.len().eq(6) & df.get("PRD_SE", pd.Series("", index=df.index)).eq("Q")
    date = date.where(~quarter, pd.to_datetime(p.str[:4] + "-" + (p.str[4:6].astype(float).fillna(1) * 3 - 2).astype(int).astype(str) + "-01", errors="coerce"))
    out = pd.DataFrame({"date": date, "value": pd.to_numeric(df["DT"], errors="coerce"), "table": df.get("TBL_NM"),
                        "item": df.get("ITM_NM"), "class1": df.get("C1_NM"), "class2": df.get("C2_NM"), "unit": df.get("UNIT_NM"),
                        "period": p})
    return clip(out.dropna(axis=1, how="all"), start, end)


G = "https://apis.data.go.kr/"
# 미리 준비한 공공데이터포털 API. 이름: (요청 주소, 포털 자료 번호, 기본 요청 변수, 날짜 열, 설명)
# 주소는 2026-12-09 포털 상세 화면에서 읽은 것이다. 요청 변수는 상세 화면의 '요청변수' 표를 따른다.
DATAGO_PRESETS = {
    "금융위_주식시세": (G + "1160100/GetStockSecuritiesInfoService_V2/getStockPriceInfo_V2", 15094808, "likeSrtnCd=005930&beginBasDt=20240101", "basDt", "전 종목 일별 시세 · 시가총액 (2020~)"),
    "금융위_지수시세": (G + "1160100/GetMarketIndexInfoService_V2/getStockMarketIndex_V2", 15094807, "idxNm=코스피&beginBasDt=20240101", "basDt", "지수 일별 시세 (2020~)"),
    "금융위_ETF시세": (G + "1160100/GetSecuritiesProductInfoService_V2/getETFPriceInfo_V2", 15094806, "beginBasDt=20241201", "basDt", "ETF 일별 시세 · 순자산"),
    "금융위_배당": (G + "1160100/GetStocDiviInfoService_V2/getDiviInfo_V2", 15043284, "stckIssuCmpyNm=삼성전자", "basDt", "주식 배당 내역"),
    "금융위_상장종목": (G + "1160100/GetKrxListedInfoService_V2/getItemInfo_V2", 15094775, "basDt=20241230", "basDt", "그날의 상장 종목 목록 (법인등록번호 포함)"),
    "금융위_주식발행": (G + "1160100/GetStocIssuInfoService_V3/getStocIssuInfo_V3", 15043423, "", "basDt", "주식 발행 내역 (법인등록번호 기준)"),
    "금융위_의무보유반환": (G + "1160100/GetStocIssuInfoService_V3/getLockUpRetuInfo_V3", 15043423, "", "basDt", "의무보유(보호예수) 반환 일정"),
    "금융위_채권기본": (G + "1160100/GetBondIssuInfoService_V2/getBondBasiInfo_V2", 15059592, "basDt=20241230", "basDt", "채권 종목 기본 정보 (금리 · 만기)"),
    "금융위_기업개요": (G + "1160100/service/GetCorpBasicInfoService_V2/getCorpOutline_V2", 15043184, "corpNm=삼성전자", "", "기업 기본 정보"),
    "금융위_계열회사": (G + "1160100/service/GetCorpBasicInfoService_V2/getAffiliate_V2", 15043184, "", "", "계열회사"),
    "금융위_요약재무": (G + "1160100/service/GetFinaStatInfoService_V2/getSummFinaStat_V2", 15043459, "bizYear=2023", "", "요약 재무제표 (법인등록번호 crno 로 조회)"),
    "금투협_신용공여": (G + "1160100/service/GetKofiaStatisticsInfoService/getGrantingOfCreditBalanceInfo", 15094809, "beginBasDt=20240101", "basDt", "신용공여 잔고 (키 없는 대안: kr.flow.credit)"),
    "금투협_증시자금": (G + "1160100/service/GetKofiaStatisticsInfoService/getSecuritiesMarketTotalCapitalInfo", 15094809, "beginBasDt=20240101", "basDt", "투자자예탁금 등 (키 없는 대안: kr.flow.deposit)"),
    "관세청_품목별국가별": (G + "1220000/nitemtrade/getNitemtradeList", 15100475, "strtYymm=202401&endYymm=202412&hsSgn=8542", "year", "HS 코드 · 나라별 월 수출입 (한 번에 1년 이내)"),
    "기상청_일자료": (G + "1360000/AsosDalyInfoService/getWthrDataList", 15059093, "dataType=JSON&dataCd=ASOS&dateCd=DAY&startDt=20240101&endDt=20241231&stnIds=108", "tm", "지점별 일 기온 · 강수 (108 = 서울, 1904~)"),
    "교통안전공단_신규등록": (G + "B553881/newRegistlnfoService_02/getnewRegistlnfoService02", 15059401, "", "", "자동차 신규 등록 (연료 · 차종별)"),
    "국토부_아파트실거래": (G + "1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade", 15126469, "LAWD_CD=11680&DEAL_YMD=202412", "", "아파트 매매 실거래가 (시군구 5자리 · 계약 연월)"),
    "조달청_계약_물품": (G + "1230000/ao/CntrctInfoService/getCntrctInfoListThng", 15129427, "inqryDiv=1&inqryBgnDt=202412010000&inqryEndDt=202412072359", "", "나라장터 물품 계약 (한 번에 7일 이내)"),
    "조달청_낙찰_물품": (G + "1230000/as/ScsbidInfoService/getScsbidListSttusThng", 15129397, "inqryDiv=1&inqryBgnDt=202412010000&inqryEndDt=202412072359", "", "나라장터 물품 낙찰 현황"),
    "식약처_의약품허가": (G + "1471000/DrugPrdtPrmsnInfoService08/getDrugPrdtPrmsnInq08", 15095677, "entp_name=셀트리온", "", "의약품 제품 허가 (업체 이름 · 허가일)"),
    "식약처_임상시험": (G + "1471000/ClncExamPlanDtlService03/getClncExamPlanDtlInq03", 15090589, "", "", "임상시험 계획 승인"),
    "공정위_기업집단": (G + "1130000/appnGroupSttusList/appnGroupSttusListApi", 15091886, "presentnYear=2025", "", "지정된 대규모기업집단"),
    "해수부_컨테이너": (G + "1192000/SsopCargContnImxprt2/Ym", 15059131, "", "", "수출입 컨테이너 처리 실적 (월)"),
    "전력거래소_수급": (G + "B552115/sukub5mMaxDatetime2/getSukub5mMaxDatetime2", 15158704, "", "", "현재 전력 수급 (지금 값만)"),
}


def _xml_items(text):
    """XML 응답에서 <item> 줄들을 꺼낸다 (관세청 · 국토부 등은 XML만 준다)."""
    rows = []
    for block in re.findall(r"<item>(.*?)</item>", text, flags=re.S):
        rows.append({k: v.strip() for k, v in re.findall(r"<([A-Za-z0-9_]+)>([^<]*)</\1>", block)})
    total = re.search(r"<totalCount>(\d+)</totalCount>", text)
    return rows, int(total.group(1)) if total else len(rows)


def _datago(url, **params):
    from .util import http
    params = {"serviceKey": get_key("DATA_GO_KR_KEY"), "resultType": "json", "_type": "json", "type": "json", **params}
    r = http(url, host="datago", interval=0.3, ok_status=(200, 400, 401, 403), params=params)
    text = r.content.decode("utf-8", errors="replace")
    fault = re.search(r"<returnAuthMsg>([^<]*)</returnAuthMsg>|\"returnAuthMsg\"\s*:\s*\"([^\"]*)\"", text)
    if fault:
        msg = fault.group(1) or fault.group(2)
        hint = {"SERVICE_KEY_IS_NOT_REGISTERED_ERROR": "이 API를 [활용신청]했는지, 인증키(Decoding)를 넣었는지 확인하세요. 신청 뒤 반영까지 1~2시간 걸릴 수 있습니다.",
                "NO_OPENAPI_SERVICE_ERROR": "요청 주소가 바뀌었거나 없어졌습니다. 포털 상세 화면의 요청 주소를 다시 확인하세요."}
        code = re.search(r"SERVICE_KEY_IS_NOT_REGISTERED_ERROR|NO_OPENAPI_SERVICE_ERROR", text)
        raise KitError(f"공공데이터포털 오류: {msg}" + (f"\n     {hint[code.group(0)]}" if code else ""))
    try:
        j = r.json()
    except ValueError:
        rows, total = _xml_items(text)
        return pd.DataFrame(rows), total
    body = j.get("response", j).get("body", j) if isinstance(j, dict) else {}
    items = body.get("items", body.get("data", []))
    if isinstance(items, dict):
        items = items.get("item", [])
    if isinstance(items, dict):
        items = [items]
    return pd.DataFrame(items or []), int(body.get("totalCount", 0) or 0)


@source(id="kr.datago", endpoint="https://apis.data.go.kr/<기관 번호>/<서비스>/<기능>?serviceKey=<키>&numOfRows=1000&pageNo=1&...",
        name="공공데이터포털 API (미리 준비한 24종 또는 주소 직접 입력)", group="macro", region="kr", level="industry",
        freq="API마다 다름", start="API마다 다름", provider="공공데이터포털", url="https://www.data.go.kr", key="DATA_GO_KR_KEY",
        note="preset에 준비된 이름을 넣거나, 포털에서 [활용신청]한 API의 요청 주소를 url에 넣는다. 요청 변수는 query에 '이름=값&이름=값' 꼴. "
             "준비된 이름: " + " · ".join(DATAGO_PRESETS) + ". 이름별 설명과 기본 요청 변수는 docs/collect-sources.md 의 '공공데이터포털 준비 목록'.",
        how="1) data.go.kr 가입 2) 쓸 API 상세 화면에서 [활용신청] (대부분 바로 승인) 3) 마이페이지의 일반 인증키(Decoding)를 "
            "'uv run kit keys set DATA_GO_KR_KEY'로 저장 4) 'uv run kit collect get kr.datago preset=이름'",
        terms="개발 계정은 API마다 하루 1만 건 안팎. 재배포 조건은 API마다 다르다(금융위 시세는 제3자 제공 금지).",
        params={"preset": ("", "미리 준비한 이름 (예: 관세청_품목별국가별)"), "url": ("", "요청 주소 (preset 대신 직접 넣을 때)"),
                "query": ("", "요청 변수 (이름=값&이름=값, 비우면 준비된 기본값)"), "date_col": ("", "날짜로 쓸 열 이름 (선택)"),
                "rows": (1000, "한 번에 받을 줄 수"), "pages": (1, "받을 쪽 수")})
def datago(preset, url, query, date_col, rows, pages):
    if preset:
        if preset not in DATAGO_PRESETS:
            raise KitError(f"없는 이름입니다: {preset}. 있는 이름: {', '.join(DATAGO_PRESETS)}")
        url, _, default_query, default_date, _ = DATAGO_PRESETS[preset]
        query = query or default_query
        date_col = date_col or default_date
    if not url:
        raise KitError("preset 또는 url이 필요합니다. 준비된 이름: " + ", ".join(DATAGO_PRESETS))
    extra = dict(p.split("=", 1) for p in str(query).split("&") if "=" in p)
    frames = []
    for page in range(1, int(pages) + 1):
        df, total = _datago(url, numOfRows=rows, pageNo=page, **extra)
        frames.append(df)
        if len(df) < int(rows):
            break
    df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    if date_col and date_col in df.columns:
        df.insert(0, "date", pd.to_datetime(df[date_col].astype(str), errors="coerce"))
    return df


@source(id="kr.price.fsc", endpoint="https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V2/getStockPriceInfo_V2?serviceKey=<키>&resultType=json&likeSrtnCd=005930&beginBasDt=20240101",
        name="전 종목 일별 시세 · 시가총액 (금융위원회)", group="price", region="kr", level="company", freq="일",
        start="2020-01", provider="금융위원회 (공공데이터포털)", url="https://www.data.go.kr/data/15094808/openapi.do", key="DATA_GO_KR_KEY",
        lag="다음 영업일 오후 1시 이후",
        note="date를 넣으면 그날 전 종목, code를 넣으면 그 종목의 기간. 수정주가가 아니다(액면분할 등은 직접 보정). 받은 자료를 다시 나눠 주는 것은 이용 조건을 확인한다.",
        params={"date": ("", "하루 (예: 2024-06-28)"), "code": ("", "종목코드"), "start": ("", "시작일"), "end": ("", "끝일")})
def fsc_price(date, code, start, end):
    q = {}
    if date:
        q["basDt"] = ymd(date).strftime("%Y%m%d")
    if code:
        q["likeSrtnCd"] = code
    if start:
        q["beginBasDt"] = ymd(start).strftime("%Y%m%d")
    if end:
        q["endBasDt"] = ymd(end).strftime("%Y%m%d")
    if not q:
        raise KitError("date 또는 code 가운데 하나는 넣어야 합니다.")
    frames, page = [], 1
    while True:
        df, total = _datago(DATAGO_PRESETS["금융위_주식시세"][0], numOfRows=5000, pageNo=page, **q)
        frames.append(df)
        if df.empty or page * 5000 >= total:
            break
        page += 1
    df = pd.concat(frames, ignore_index=True)
    if df.empty:
        return pd.DataFrame(columns=["date", "code", "name", "close"])
    if "basDt" not in df.columns or "srtnCd" not in df.columns:   # 열 이름이 바뀌었으면 받은 그대로 돌려준다
        return df
    num = {"clpr": "close", "mkp": "open", "hipr": "high", "lopr": "low", "trqu": "volume", "trPrc": "value", "lstgStCnt": "shares", "mrktTotAmt": "market_cap"}
    out = pd.DataFrame({"date": pd.to_datetime(df["basDt"], format="%Y%m%d"), "code": df["srtnCd"], "name": df["itmsNm"], "market": df.get("mrktCtg")})
    for src, dst in num.items():
        out[dst] = pd.to_numeric(df.get(src), errors="coerce")
    return out
