"""국내 회사 단위: DART 세부 항목 · 국민연금 사업장(직원 수) · 증권사 리포트 목록."""

import io
import re

import pandas as pd

from ..console import KitError
from .registry import source
from .util import get_json, http, ymd

REPORT_CODE = {"annual": "11011", "half": "11012", "q1": "11013", "q3": "11014"}
# 사업보고서 주요정보 (이름 → API 이름). 모두 종목코드 · 사업연도 · 보고서 종류로 조회한다.
DART_REPORT_ITEMS = {
    "직원": "empSttus", "임원": "exctvSttus", "배당": "alotMatter", "자기주식": "tesstkAcqsDspsSttus",
    "최대주주": "hyslrSttus", "최대주주변동": "hyslrChgSttus", "소액주주": "mrhlSttus", "주식총수": "stockTotqySttus",
    "증자감자": "irdsSttus", "타법인출자": "otrCprInvstmntSttus", "이사감사보수": "hmvAuditAllSttus",
    "개인별보수": "hmvAuditIndvdlBySttus", "미등기임원보수": "unrstExctvMendngSttus", "감사의견": "accnutAdtorNmNdAdtOpinion",
    "회사채미상환": "cprndNrdmpBlce", "단기사채미상환": "srtpdPsndbtNrdmpBlce", "기업어음미상환": "entrprsBilScritsNrdmpBlce",
    "채무증권발행": "detScritsIsuAcmslt", "공모자금사용": "pssrpCptalUseDtls", "사모자금사용": "prvsrpCptalUseDtls",
}
# 주요사항보고서 (이름 → API 이름). 종목코드 · 기간으로 조회한다.
DART_EVENT_ITEMS = {
    "유상증자": "piicDecsn", "무상증자": "fricDecsn", "감자": "crDecsn", "전환사채": "cvbdIsDecsn", "신주인수권부사채": "bdwtIsDecsn",
    "교환사채": "exbdIsDecsn", "자기주식취득": "tsstkAqDecsn", "자기주식처분": "tsstkDpDecsn", "자기주식신탁체결": "tsstkAqTrctrCnsDecsn",
    "합병": "cmpMgDecsn", "분할": "cmpDvDecsn", "영업양수": "bsnInhDecsn", "영업양도": "bsnTrfDecsn", "타법인주식양수": "otcprStkInvscrInhDecsn",
    "유형자산양수": "tgastInhDecsn", "소송": "lwstLg", "영업정지": "bsnSp", "부도": "dfOcr", "회생절차": "ctrcvsBgrq",
}


def _dart():
    from ..connectors import dart
    return dart


@source(id="kr.dart.filings", endpoint="https://opendart.fss.or.kr/api/list.json?crtfc_key=<키>&corp_code=<고유번호>&bgn_de=20240101&end_de=20241231&pblntf_ty=A&page_count=100",
        name="공시 목록 (회사 하나 또는 전체)", group="filing", region="kr", level="company", freq="수시",
        start="1999-04", provider="금융감독원 OpenDART", url="https://opendart.fss.or.kr", key="DART_API_KEY",
        lag="접수일 장 마감 뒤로 본다", verified="2026-12-09",
        note="date는 접수일. kind: A 정기 · B 주요사항 · C 발행 · D 지분 · I 거래소 공시(공급계약 등). title에 글자를 넣으면 보고서 이름으로 거른다(예: 단일판매).",
        params={"code": ("005930", "종목코드 (비우면 전체, 기간은 짧게)"), "start": ("2024-01-01", "시작일"), "end": ("", "끝일"),
                "kind": ("", "공시 유형 한 글자"), "title": ("", "보고서 이름에 들어 있는 글자")})
def dart_filings(code, start, end, kind, title):
    df = _dart().filings(code or None, start=start, end=end or None, kind=kind or None)
    if title:
        df = df[df["report"].str.contains(title, regex=False)]
    return df.reset_index(drop=True)


@source(id="kr.dart.accounts", endpoint="https://opendart.fss.or.kr/api/fnlttSinglAcntAll.json?crtfc_key=<키>&corp_code=<고유번호>&bsns_year=2024&reprt_code=11011&fs_div=CFS",
        name="재무제표 주요 계정 (여러 해)", group="filing", region="kr", level="company", freq="분기",
        start="2015", provider="금융감독원 OpenDART", url="https://opendart.fss.or.kr", key="DART_API_KEY",
        lag="available_date(정정 전 원본 접수일) 이후에만 쓴다", revises=True, verified="2026-12-11",
        note="정정이 반영된 최신 숫자다. date는 사업연도 말일, available_date는 보고서가 처음 공시된 날(정정 전 원본), revised_date는 숫자가 온 정정본의 접수일. 금융업(은행 · 보험 · 증권 · 금융지주)은 2023 사업연도부터만 있다. 2014 이전은 없어서 2015 보고서의 prev_term · prev2_term로 본다.",
        params={"code": ("005930", "종목코드"), "start_year": (2015, "시작 연도"), "end_year": (2025, "끝 연도"),
                "report": ("annual", "annual · half · q1 · q3")})
def dart_accounts(code, start_year, end_year, report):
    dart = _dart()
    rows = []
    for year in range(int(start_year), int(end_year) + 1):
        try:
            fs = dart.financials(code, year, report=report)
        except KitError:
            continue
        if fs is None or fs.empty:
            continue
        fs = fs.copy()
        fs.insert(0, "date", pd.Timestamp(year, 12, 31))
        rows.append(fs)
    if not rows:
        return pd.DataFrame(columns=["date"])
    return pd.concat(rows, ignore_index=True)


@source(id="kr.dart.report", endpoint="https://opendart.fss.or.kr/api/<항목 API 이름>.json?crtfc_key=<키>&corp_code=<고유번호>&bsns_year=2024&reprt_code=11011 (예: empSttus 직원 · alotMatter 배당)",
        name="사업보고서 주요정보 (직원 · 배당 · 최대주주 · 보수 등 20종)", group="company", region="kr", level="company",
        freq="분기", start="2015", provider="금융감독원 OpenDART", url="https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS002",
        key="DART_API_KEY", lag="보고서 접수일 이후 (사업보고서는 결산 뒤 90일 안)", verified="2026-12-09",
        note="item: " + " · ".join(DART_REPORT_ITEMS) + ". 열 이름은 DART 원본 그대로(영문 약어). date는 사업연도 말일이므로 접수일만큼 미뤄 쓴다.",
        params={"code": ("005930", "종목코드"), "item": ("직원", "항목 이름"), "start_year": (2015, "시작 연도"),
                "end_year": (2025, "끝 연도"), "report": ("annual", "annual · half · q1 · q3")})
def dart_report(code, item, start_year, end_year, report):
    if item not in DART_REPORT_ITEMS:
        raise KitError(f"없는 항목입니다: {item}. 있는 항목: {', '.join(DART_REPORT_ITEMS)}")
    dart = _dart()
    corp = dart.corp_code(code)
    rows = []
    for year in range(int(start_year), int(end_year) + 1):
        j = dart._get(f"{DART_REPORT_ITEMS[item]}.json", corp_code=corp, bsns_year=str(year), reprt_code=REPORT_CODE[report])
        for r in (j or {}).get("list", []):
            rows.append({"date": pd.Timestamp(year, 12, 31), "year": year, **r})
    return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["date", "year"])


@source(id="kr.dart.event", endpoint="https://opendart.fss.or.kr/api/<항목 API 이름>.json?crtfc_key=<키>&corp_code=<고유번호>&bgn_de=20150101&end_de=20241231 (예: piicDecsn 유상증자 · cvbdIsDecsn 전환사채)",
        name="주요사항보고서 (증자 · 전환사채 · 자사주 · 합병 · 소송 등 19종)", group="company", region="kr",
        level="company", freq="수시", start="2015", provider="금융감독원 OpenDART", url="https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS005",
        key="DART_API_KEY", lag="접수일 장 마감 뒤로 본다", verified="2026-12-09",
        note="item: " + " · ".join(DART_EVENT_ITEMS) + ". 열 이름은 DART 원본 그대로. date는 접수번호 앞 8자리(접수일).",
        params={"code": ("005930", "종목코드"), "item": ("자기주식취득", "항목 이름"), "start": ("2015-01-01", "시작일"), "end": ("", "끝일")})
def dart_event(code, item, start, end):
    if item not in DART_EVENT_ITEMS:
        raise KitError(f"없는 항목입니다: {item}. 있는 항목: {', '.join(DART_EVENT_ITEMS)}")
    dart = _dart()
    j = dart._get(f"{DART_EVENT_ITEMS[item]}.json", corp_code=dart.corp_code(code), bgn_de=ymd(start).strftime("%Y%m%d"),
                  end_de=ymd(end, pd.Timestamp.today()).strftime("%Y%m%d"))
    rows = (j or {}).get("list", [])
    df = pd.DataFrame(rows)
    if df.empty:
        return pd.DataFrame(columns=["date"])
    df.insert(0, "date", pd.to_datetime(df["rcept_no"].str[:8], format="%Y%m%d", errors="coerce"))
    return df


@source(id="kr.dart.document", name="공시 원문 글 (사업의 내용 · 주석 · 소집공고 등)", group="text", region="kr", level="company", freq="수시",
        start="1999-04", provider="금융감독원 OpenDART", url="https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019003",
        key="DART_API_KEY", lag="접수일 장 마감 뒤로 본다", verified="2026-12-09",
        endpoint="https://opendart.fss.or.kr/api/document.xml?crtfc_key=<키>&rcept_no=<접수번호 14자리>",
        how="1) 'uv run kit collect get kr.dart.filings code=005930 kind=A' 로 접수번호(rcept_no)를 찾는다 2) 'uv run kit collect get kr.dart.document rcept_no=<번호>'",
        note="AI에게 읽힐 본문. 문서 안의 파일마다 한 줄씩, 태그를 지운 글(text)과 글자 수가 온다. 사업보고서는 수십만 자다. date는 접수일.",
        params={"rcept_no": ("", "접수번호 14자리"), "keep": ("", "이 글자가 들어 있는 줄만 남긴다 (선택, 예: 수주)")})
def dart_document(rcept_no, keep):
    import zipfile

    from ..connectors.base import get_key, request
    if not rcept_no:
        raise KitError("rcept_no가 필요합니다. kr.dart.filings 로 접수번호를 먼저 찾으세요.")
    r = request("GET", "https://opendart.fss.or.kr/api/document.xml", host_key="dart", min_interval=0.2, timeout=120,
                params={"crtfc_key": get_key("DART_API_KEY"), "rcept_no": str(rcept_no)})
    if r.content[:2] != b"PK":
        msg = re.search(r"<message>([^<]*)</message>", r.content.decode("utf-8", errors="replace"))
        raise KitError(f"DART 원문을 받지 못했습니다: {msg.group(1) if msg else '응답이 zip이 아닙니다'}")
    rows = []
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        for name in z.namelist():
            raw = z.read(name)
            text = None
            for enc in ("utf-8", "euc-kr", "cp949"):
                try:
                    text = raw.decode(enc)
                    break
                except UnicodeDecodeError:
                    continue
            text = text if text is not None else raw.decode("utf-8", errors="replace")
            text = re.sub(r"</(P|TD|TR|TITLE|TABLE|p|td|tr|div|DIV)>", "\n", text)
            text = re.sub(r"<[^>]+>", "", text).replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
            lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in text.splitlines()]
            lines = [ln for ln in lines if ln and (not keep or keep in ln)]
            body = "\n".join(lines)
            rows.append({"date": pd.to_datetime(str(rcept_no)[:8], format="%Y%m%d", errors="coerce"), "rcept_no": str(rcept_no),
                         "file": name, "chars": len(body), "text": body})
    return pd.DataFrame(rows, columns=["date", "rcept_no", "file", "chars", "text"])


# ---------------------------------------------------------------- 국민연금 사업장

_NPS_PK = "15083277"
_DATAGO = {"Referer": f"https://www.data.go.kr/data/{_NPS_PK}/fileData.do"}


def _nps_versions():
    j = get_json(f"https://infuser.odcloud.kr/oas/docs?namespace={_NPS_PK}/v1", host="odcloud")
    rows = []
    for path, spec in j.get("paths", {}).items():
        title = spec.get("get", {}).get("summary", "")
        uddi = re.search(r"uddi:[0-9a-f-]{36}", path)
        if not uddi:
            continue
        m = re.search(r"(\d{4})년\s*(\d{1,2})월", title)
        d = re.search(r"_(\d{4})(\d{2})(\d{2})", title)
        if m:
            month = pd.Timestamp(int(m.group(1)), int(m.group(2)), 1)
        elif d:  # 게시일만 적힌 판은 그 전달 자료다
            month = pd.Timestamp(int(d.group(1)), int(d.group(2)), 1) - pd.DateOffset(months=1)
        else:
            continue
        rows.append({"date": month, "title": title, "uddi": uddi.group(0)})
    return pd.DataFrame(rows).sort_values("date").drop_duplicates("date", keep="last").reset_index(drop=True)


@source(id="kr.nps.months", endpoint="https://infuser.odcloud.kr/oas/docs?namespace=15083277/v1",
        name="국민연금 사업장 자료: 받을 수 있는 달 목록", group="company", region="kr", level="company", freq="월",
        start="2015-12", provider="국민연금공단 (공공데이터포털)", url="https://www.data.go.kr/data/15083277/fileData.do",
        lag="다음 달 20일경", verified="2026-12-09", params={})
def nps_months():
    return _nps_versions()


@source(id="kr.nps.workplace", endpoint="1) https://www.data.go.kr/tcs/dss/selectFileDataDownload.do?publicDataPk=15083277&publicDataDetailPk=<uddi>&fileDetailSn=1 → atchFileId 2) https://www.data.go.kr/cmm/cmm/fileDownload.do?atchFileId=<번호>&fileDetailSn=1 (머리말 Referer 필요, CSV cp949)",
        name="회사별 직원 수 · 입퇴사자 (국민연금 가입 사업장)", group="company", region="kr", level="company",
        freq="월", start="2015-12", provider="국민연금공단 (공공데이터포털)", url="https://www.data.go.kr/data/15083277/fileData.do",
        lag="다음 달 20일경", verified="2026-12-09",
        note="한 달 파일이 100MB를 넘어 이름에 name이 들어간 사업장만 걸러 받는다(1~2분). 사업자번호는 앞 6자리만 있어 같은 이름의 다른 회사가 섞일 수 있으니 주소 · 업종으로 확인한다. "
             "members = 가입자 수, joined = 그달 새로 들어온 사람, left = 나간 사람, billed = 그달 고지 금액(원).",
        params={"name": ("삼성전자", "사업장 이름에 들어 있는 글자"), "month": ("", "연월 (예: 2024-06, 비우면 가장 최근 달)")})
def nps_workplace(name, month):
    versions = _nps_versions()
    if month:
        hit = versions[versions["date"] == ymd(str(month)[:7] + "-01")]
        if hit.empty:
            raise KitError(f"{month} 자료가 없습니다. 'kit collect get kr.nps.months'로 있는 달을 확인하세요.")
        row = hit.iloc[0]
    else:
        row = versions.iloc[-1]
    info = get_json("https://www.data.go.kr/tcs/dss/selectFileDataDownload.do", host="datagokr", headers=_DATAGO,
                    params={"publicDataPk": _NPS_PK, "publicDataDetailPk": row["uddi"], "fileDetailSn": "1"})
    file_id = (info.get("fileDataRegistVO") or {}).get("atchFileId")
    if not file_id:
        raise KitError("국민연금 사업장 파일 주소를 찾지 못했습니다. 공공데이터포털 화면이 바뀐 것 같습니다.")
    r = http("https://www.data.go.kr/cmm/cmm/fileDownload.do", host="datagokr", headers=_DATAGO, timeout=600,
             params={"atchFileId": file_id, "fileDetailSn": "1"})
    keep = []
    reader = pd.read_csv(io.BytesIO(r.content), encoding="cp949", dtype=str, chunksize=200000, encoding_errors="replace", on_bad_lines="skip")
    for chunk in reader:
        chunk.columns = [c.strip() for c in chunk.columns]
        name_col = next((c for c in chunk.columns if "사업장명" in c), chunk.columns[1])
        keep.append(chunk[chunk[name_col].fillna("").str.contains(name, regex=False)])
    df = pd.concat(keep, ignore_index=True) if keep else pd.DataFrame()
    if df.empty:
        return pd.DataFrame(columns=["date", "name", "biz_no6", "members", "joined", "left", "billed", "industry", "address"])

    def col(*words):
        for c in df.columns:
            if all(w in c for w in words):
                return df[c]
        return pd.Series([None] * len(df))

    out = pd.DataFrame({
        "date": row["date"], "name": col("사업장명"), "biz_no6": col("사업자등록번호"),
        "members": pd.to_numeric(col("가입자수"), errors="coerce"), "joined": pd.to_numeric(col("신규취득자수"), errors="coerce"),
        "left": pd.to_numeric(col("상실가입자수"), errors="coerce"), "billed": pd.to_numeric(col("고지금액"), errors="coerce"),
        "industry": col("업종코드명"), "address": col("도로명"), "status": col("가입상태"),
    })
    return out.sort_values("members", ascending=False).reset_index(drop=True)


# ---------------------------------------------------------------- 증권사 리포트

@source(id="kr.report.hankyung", name="증권사 리포트 목록 (목표주가 · 의견 · PDF 주소)", group="text", region="kr", level="company",
        freq="수시", start="2003", provider="한경 컨센서스", url="https://consensus.hankyung.com", official=False, lag="발간일",
        verified="2026-12-09", note="date는 발간일. pdf 주소로 원문을 받아 AI에게 읽힐 수 있다. 한 쪽 80건.",
        params={"start": ("", "시작일 (비우면 최근 30일)"), "end": ("", "끝일"), "search": ("", "종목 이름 · 코드 (선택)"), "pages": (2, "받을 쪽 수")})
def hankyung_reports(start, end, search, pages):
    e = ymd(end, pd.Timestamp.today())
    s = ymd(start, e - pd.Timedelta(days=30))
    rows = []
    for page in range(1, int(pages) + 1):
        r = http("https://consensus.hankyung.com/analysis/list", host="hankyung", interval=1.5, params={
            "sdate": str(s.date()), "edate": str(e.date()), "now_page": page, "search_value": "", "report_type": "CO",
            "pagenum": 80, "search_text": search, "order_type": ""})
        html = r.content.decode("utf-8", errors="replace")
        body = html[html.find("<tbody"):]
        got = 0
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", body, flags=re.S):
            date = re.search(r"(\d{4}-\d{2}-\d{2})", tr)
            link = re.search(r'href="(/analysis/downpdf\?report_idx=\d+)"[^>]*>([^<]+)</a>', tr)
            if not date or not link:
                continue
            cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, flags=re.S)]
            title = link.group(2).strip()
            code = re.search(r"\((\d{6})\)", title)
            rows.append({"date": date.group(1), "title": title, "code": code.group(1) if code else None,
                         "target_price": pd.to_numeric(cells[2].replace(",", ""), errors="coerce") if len(cells) > 2 else None,
                         "opinion": cells[3] if len(cells) > 3 else None, "analyst": cells[4] if len(cells) > 4 else None,
                         "broker": cells[5] if len(cells) > 5 else None, "pdf": "https://consensus.hankyung.com" + link.group(1)})
            got += 1
        if got < 80:
            break
    return pd.DataFrame(rows, columns=["date", "title", "code", "target_price", "opinion", "analyst", "broker", "pdf"])
