"""OpenDART (금융감독원 전자공시): 공시 목록 · 기업 개황 · 재무제표.

키: DART_API_KEY (https://opendart.fss.or.kr 회원가입 > 인증키 신청, 무료)
한도: 키당 하루 약 2만 건(공식 안내 확인). 넘으면 상태 코드 020.

쓸 때 알아 둘 것
- 공시 목록의 rcept_dt는 '접수 날짜'만 있고 시각이 없다. 장 마감 뒤 접수도 많으므로(약 4건 중 1건),
  보수적으로 '접수일 장 마감 뒤에 알았다'고 보고 다음 거래일 시가에 반응한다고 가정한다 (kit.lab.calendar).
- 재무제표 숫자는 사업연도가 끝난 날이 아니라 '공시된 날'부터 쓸 수 있다. 결과의 available_date(정정 전 원본 접수일)를 쓴다.
  재무 API는 정정 반영본의 접수번호를 주므로 그대로 쓰면 원래 공시일보다 늦어진다(대상 200곳 중 1/3가량).
- 공시일은 권리락일 · 효력 발생일이 아니다.
- 보고서 이름의 가운뎃점이 'ㆍ' · '·' 두 가지로 섞여 와서 '·'로 맞춘다.
"""

import io
import xml.etree.ElementTree as ET
import zipfile

import pandas as pd

from ..console import KitError
from .base import cache_dir, get_key, request

BASE = "https://opendart.fss.or.kr/api"
STATUS = {
    "000": "정상", "010": "등록되지 않은 키", "011": "사용할 수 없는 키", "012": "접근할 수 없는 IP",
    "013": "조회된 데이터 없음", "014": "파일이 없음", "020": "하루 사용 한도 초과", "021": "조회 가능한 회사 개수 초과",
    "100": "필드 값 오류", "101": "부적절한 접근", "800": "시스템 점검 중", "900": "정의되지 않은 오류",
}
KINDS = {  # 공시 유형 (pblntf_ty)
    "A": "정기공시", "B": "주요사항보고", "C": "발행공시", "D": "지분공시", "E": "기타공시",
    "F": "외부감사관련", "G": "펀드공시", "H": "자산유동화", "I": "거래소공시", "J": "공정위공시",
}
ALIASES = {"매출액": ("영업수익", "수익")}  # 계정 이름이 회사마다 다를 때 차례로 찾는다
REPORTS = {"annual": "11011", "half": "11012", "q1": "11013", "q3": "11014"}  # 사업 · 반기 · 1분기 · 3분기 보고서


class _NotJson(KitError):
    pass


def _get(path, _tries=4, **params):
    import time

    key = get_key("DART_API_KEY")
    for attempt in range(_tries):  # 가끔 JSON이 아닌 오류 페이지가 온다. 잠깐 쉬고 다시 묻는다
        r = request("GET", f"{BASE}/{path}", params={"crtfc_key": key, **params}, host_key="dart", min_interval=0.3)
        try:
            j = r.json()
            break
        except ValueError:
            if attempt == _tries - 1:
                raise _NotJson(f"DART 응답을 읽지 못했습니다 ({path}, HTTP {r.status_code}). 잠시 뒤 다시 해 주세요.")
            time.sleep(5 * (attempt + 1))
    status = str(j.get("status", ""))
    if status == "013":
        return None
    if status != "000":
        raise KitError(f"DART 오류 {status} ({STATUS.get(status, '')}): {j.get('message', '')}")
    return j


# ---------------------------------------------------------------- 고유번호

def corp_codes(refresh=False):
    """전체 회사 고유번호 표 (corp_code, corp_name, stock_code). 상장사만 stock_code가 있다. 7일간 캐시."""
    import time

    path = cache_dir("dart") / "corpCode.zip"
    if refresh or not path.exists() or time.time() - path.stat().st_mtime > 7 * 86400:
        key = get_key("DART_API_KEY")
        r = request("GET", f"{BASE}/corpCode.xml", params={"crtfc_key": key}, host_key="dart", min_interval=0.3, timeout=60)
        if not r.content.startswith(b"PK"):
            raise KitError(f"DART 고유번호 파일을 받지 못했습니다: {r.text[:200]}")
        path.write_bytes(r.content)
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read(z.namelist()[0]))
    rows = [{k: (item.findtext(k) or "").strip() for k in ("corp_code", "corp_name", "stock_code", "modify_date")}
            for item in root.iter("list")]
    return pd.DataFrame(rows)


def corp_code(stock_code):
    """종목코드(6자리) -> DART 고유번호(8자리)."""
    df = corp_codes()
    hit = df[df["stock_code"] == str(stock_code).zfill(6)]
    if hit.empty:
        raise KitError(f"{stock_code}에 해당하는 DART 고유번호가 없습니다.")
    return hit["corp_code"].iloc[0]


# ---------------------------------------------------------------- 공시 목록

def _norm_title(s):
    return str(s or "").replace("ㆍ", "·").strip()


def filings(stock_code=None, start=None, end=None, kind=None, final_only=True, max_pages=100):
    """공시 목록. stock_code를 주면 그 회사만, 안 주면 전체(90일 단위로 나눠 조회).

    kind: 공시 유형 한 글자 (KINDS 참고, 예: "B" 주요사항보고). 기간 기본값: 최근 30일.
    돌려주는 열: date(접수일), corp_name, stock_code, report(보고서명), rcept_no, filer, remark, kind, url
    """
    end = pd.Timestamp(end) if end else pd.Timestamp.today().normalize()
    start = pd.Timestamp(start) if start else end - pd.Timedelta(days=30)
    base = {"last_reprt_at": "Y" if final_only else "N", "page_count": 100}
    if stock_code:
        base["corp_code"] = corp_code(stock_code)
    if kind:
        base["pblntf_ty"] = kind
    windows = []
    step = pd.Timedelta(days=89 if not stock_code else 3 * 365)
    s = start
    while s <= end:
        e = min(s + step, end)
        windows.append((s, e))
        s = e + pd.Timedelta(days=1)
    rows = []
    for s, e in windows:
        page = 1
        while page <= max_pages:
            j = _get("list.json", bgn_de=s.strftime("%Y%m%d"), end_de=e.strftime("%Y%m%d"), page_no=page, **base)
            if not j:
                break
            rows.extend(j.get("list", []))
            if page >= int(j.get("total_page", 1)):
                break
            page += 1
    if not rows:
        return pd.DataFrame(columns=["date", "corp_name", "stock_code", "report", "rcept_no", "filer", "remark", "kind", "url"])
    df = pd.DataFrame(rows)
    out = pd.DataFrame({
        "date": pd.to_datetime(df["rcept_dt"], format="%Y%m%d"),
        "corp_name": df["corp_name"],
        "stock_code": df.get("stock_code", "").fillna(""),
        "report": df["report_nm"].map(_norm_title),
        "rcept_no": df["rcept_no"],
        "filer": df.get("flr_nm", ""),
        "remark": df.get("rm", ""),
        "kind": kind or "",
        "url": "https://dart.fss.or.kr/dsaf001/main.do?rcpNo=" + df["rcept_no"],
    })
    return out.drop_duplicates("rcept_no").sort_values(["date", "rcept_no"]).reset_index(drop=True)


# ---------------------------------------------------------------- 기업 개황 · 재무제표

def company(stock_code):
    """기업 개황 (회사명 · 대표자 · 업종코드 · 결산월 · 설립일 등)."""
    j = _get("company.json", corp_code=corp_code(stock_code))
    return {k: v for k, v in (j or {}).items() if k not in ("status", "message")}


def _amount(s):
    s = str(s or "").replace(",", "").strip()
    if s in ("", "-"):
        return None
    try:
        return int(float(s))
    except ValueError:
        return None


def financials(stock_code, year, report="annual", consolidated=True, full=False):
    """재무제표 한 기간.

    - full=False: 주요 계정 (매출액 · 영업이익 · 당기순이익 · 자산 · 부채 · 자본 등, fnlttSinglAcnt)
    - full=True : 전체 계정 (fnlttSinglAcntAll)
    report: annual(사업보고서) · half(반기) · q1 · q3. 금액 단위: 원.
    돌려주는 열: year, report, statement, account, this_term, prev_term, prev2_term, fs, rcept_no, revised_date, available_date
    - available_date: 보고서가 처음 공시된 날 (정정 전 원본 접수일). 이 날 이후에만 쓴다.
    - revised_date: 숫자가 온 보고서(정정 반영 최신본)의 접수일. 숫자는 정정이 반영된 값이다.
    - 금융업(은행 · 보험 · 증권 · 금융지주)은 2023 사업연도부터만 온다. 2014 사업연도 이전은 없다(2015 보고서의 prev_term · prev2_term로 2014 · 2013 값을 본다).
    """
    params = {"corp_code": corp_code(stock_code), "bsns_year": str(year), "reprt_code": REPORTS[report]}
    if full:
        params["fs_div"] = "CFS" if consolidated else "OFS"
        j = _get("fnlttSinglAcntAll.json", **params)
    else:
        j = _get("fnlttSinglAcnt.json", **params)
    rows = (j or {}).get("list", [])
    if not rows:
        return pd.DataFrame()
    df = pd.DataFrame(rows)
    if not full and "fs_div" in df:
        df = df[df["fs_div"] == ("CFS" if consolidated else "OFS")]
        if df.empty:  # 연결재무제표가 없는 회사
            df = pd.DataFrame(rows)
    out = pd.DataFrame({
        "year": int(year), "report": report,
        "statement": df.get("sj_nm", df.get("sj_div", "")),
        "account": df["account_nm"].str.strip(),
        "this_term": df["thstrm_amount"].map(_amount),
        "prev_term": df.get("frmtrm_amount", pd.Series([None] * len(df), index=df.index)).map(_amount),
        "prev2_term": df.get("bfefrmtrm_amount", pd.Series([None] * len(df), index=df.index)).map(_amount),
        "fs": df.get("fs_nm", df.get("fs_div", "")),
        "rcept_no": df["rcept_no"],
    })
    out["revised_date"] = pd.to_datetime(out["rcept_no"].str[:8], format="%Y%m%d")
    first = first_filed(stock_code, year, report)
    out["available_date"] = first if first is not None and first <= out["revised_date"].iloc[0] else out["revised_date"]
    return out.reset_index(drop=True)


# ---------------------------------------------------------------- 정기보고서 원본 접수일
# 재무 API의 rcept_no는 '정정이 반영된 마지막 보고서'의 번호다. 나중에 [기재정정]이 나오면 그 날짜가 잡혀
# 원래 공시된 날보다 몇 달 ~ 몇 년 늦어진다(예: 현대차 2016~2020 사업보고서 → 2022-02-17).
# 그래서 available_date는 정정 전 원본 접수일로 잡고, 숫자가 온 보고서의 날짜는 revised_date로 따로 둔다.

_REPORT_NAMES = {"annual": "사업보고서", "half": "반기보고서", "q1": "분기보고서", "q3": "분기보고서"}
_REPORT_MONTH_OFFSET = {"annual": 0, "half": 6, "q1": 9, "q3": 3}  # 결산월 기준 보고 기간 끝 (12월 결산: 12 · 6 · 3 · 9)


def _period_tag(year, report, fiscal_month=12):
    end = pd.Timestamp(int(year), int(fiscal_month), 1) - pd.DateOffset(months=_REPORT_MONTH_OFFSET[report])
    return f"({end.year}.{end.month:02d})"


def _first_dates(df, year, report, fiscal_month=12):
    name, tag = _REPORT_NAMES[report], _period_tag(year, report, fiscal_month)
    hit = df[df["report"].str.contains(name, regex=False) & df["report"].str.contains(tag, regex=False)]
    if hit.empty:
        return pd.Series(dtype="datetime64[ns]")
    return hit.groupby("stock_code")["date"].min()


def first_filed(stock_code, year, report="annual", fiscal_month=12):
    """정기보고서가 처음 접수된 날 (정정 전 원본). 못 찾으면 None."""
    end = pd.Timestamp(int(year) + 2, 12, 31) if report == "annual" else pd.Timestamp(int(year) + 1, 12, 31)
    try:
        df = filings(stock_code, start=pd.Timestamp(int(year), 1, 1), end=end, kind="A", final_only=False)
    except KitError:
        return None
    s = _first_dates(df, year, report, fiscal_month)
    code = str(stock_code).zfill(6)
    return s.get(code) if code in s.index else (s.iloc[0] if len(s) else None)


_FIRST_CACHE = {}


def first_filed_many(year, report="annual"):
    """전체 상장사의 정기보고서 원본 접수일 (stock_code → 날짜). 12월 결산 기준, 보고 기간 끝 뒤 6달을 훑는다."""
    key = (int(year), report)
    if key not in _FIRST_CACHE:
        path = cache_dir("dart") / f"first_filed_{int(year)}_{report}.csv"
        if path.exists():
            s = pd.read_csv(path, dtype={"stock_code": str}, parse_dates=["date"]).set_index("stock_code")["date"]
        else:
            tag_end = pd.Timestamp(int(year), 12, 31) - pd.DateOffset(months=_REPORT_MONTH_OFFSET[report])
            start, end = tag_end + pd.Timedelta(days=1), tag_end + pd.DateOffset(months=6)
            parts = []
            s0 = start
            while s0 <= end:  # 목록 API는 회사 없이 부르면 쪽 수 상한이 있어 닷새씩 나눈다
                e0 = min(s0 + pd.Timedelta(days=4), end)
                parts.append(filings(None, start=s0, end=e0, kind="A", final_only=False))
                s0 = e0 + pd.Timedelta(days=1)
            parts = [p for p in parts if len(p)]
            df = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["report", "stock_code", "date"])
            s = _first_dates(df[df["stock_code"] != ""], year, report)
            if pd.Timestamp.today() > end + pd.Timedelta(days=7):  # 다 끝난 기간만 캐시
                s.rename("date").rename_axis("stock_code").reset_index().to_csv(path, index=False)
        _FIRST_CACHE[key] = s
    return _FIRST_CACHE[key]


def key_accounts(stock_code, years, report="annual", accounts=("매출액", "영업이익", "당기순이익")):
    """여러 해의 주요 계정을 표로 (행: 연도, 열: 계정). available_date도 함께."""
    rows = []
    for y in years:
        df = financials(stock_code, y, report=report)
        if df.empty:
            continue
        row = {"year": int(y), "available_date": df["available_date"].iloc[0]}
        names = df["account"].str.replace(r"\s|\(.*?\)", "", regex=True)  # '당기순이익(손실)' -> '당기순이익'
        for a in accounts:
            hit = df[names == a]
            if hit.empty:
                hit = df[names.str.contains(a, regex=False)]
            row[a] = hit["this_term"].iloc[0] if len(hit) else None
        rows.append(row)
    return pd.DataFrame(rows)


def key_accounts_many(stock_codes, year, report="annual", consolidated=True,
                      accounts=("매출액", "영업이익", "당기순이익"), term="this"):
    """여러 회사의 한 해 주요 계정을 한 번에 (다중회사 주요계정 API, 100개씩 묶어 호출).

    돌려주는 열: code, year, available_date(원본 접수일), revised_date(정정 반영본 접수일), 매출액, 영업이익, 당기순이익 (단위: 원)
    금융업은 2023 사업연도부터만 온다.
    term: this(그 해) · prev(전기) · prev2(전전기). prev · prev2는 year 보고서에 실린 앞선 해 값이고(정정 · 재작성 반영),
          available_date는 그 앞선 해 보고서의 원본 접수일이다. 예: year=2015, term=prev2 → 2013 사업연도 값.
    """
    col = {"this": "thstrm_amount", "prev": "frmtrm_amount", "prev2": "bfefrmtrm_amount"}[term]
    shift = {"this": 0, "prev": 1, "prev2": 2}[term]
    table = corp_codes().set_index("stock_code")["corp_code"]
    codes = [str(c).zfill(6) for c in stock_codes]
    pairs = [(c, table.get(c)) for c in codes if table.get(c)]
    rows, skipped = [], []

    def ask(chunk):
        # 묶음 안의 회사 하나 때문에 오류 페이지가 오는 일이 있다(2026-12 확인). 그러면 반씩 나눠 다시 묻는다.
        try:
            j = _get("fnlttMultiAcnt.json", _tries=2, corp_code=",".join(p[1] for p in chunk), bsns_year=str(year),
                     reprt_code=REPORTS[report])
            rows.extend((j or {}).get("list", []))
        except _NotJson:
            if len(chunk) == 1:
                skipped.append(chunk[0][0])
                return
            half = len(chunk) // 2
            ask(chunk[:half])
            ask(chunk[half:])

    for k in range(0, len(pairs), 100):
        ask(pairs[k:k + 100])
    if skipped:
        from ..console import warn
        warn(f"DART 다중회사 재무 {year}: 오류 페이지가 와서 뺀 종목 {', '.join(skipped)}")
    if not rows:
        return pd.DataFrame(columns=["code", "year", "available_date", *accounts])
    df = pd.DataFrame(rows)
    want = "CFS" if consolidated else "OFS"
    has_cfs = set(df.loc[df["fs_div"] == want, "stock_code"])
    df = df[(df["fs_div"] == want) | ~df["stock_code"].isin(has_cfs)]  # 연결이 없으면 별도
    df["name"] = df["account_nm"].str.replace(r"\s|\(.*?\)", "", regex=True)
    out = []
    first = first_filed_many(int(year) - shift, report)
    for code, g in df.groupby("stock_code"):
        revised = pd.to_datetime(g["rcept_no"].iloc[0][:8], format="%Y%m%d")
        orig = first.get(code)
        row = {"code": code, "year": int(year) - shift,
               "available_date": orig if orig is not None and orig <= revised else (revised if shift == 0 else None),
               "revised_date": revised}
        for a in accounts:
            row[a] = None
            for name in (a, *ALIASES.get(a, ())):  # 매출을 '영업수익'으로 적는 회사가 있다 (카카오 등)
                hit = g[g["name"] == name]
                if hit.empty:
                    hit = g[g["name"].str.contains(name, regex=False)]
                if len(hit) and col in hit and _amount(hit[col].iloc[0]) is not None:
                    row[a] = _amount(hit[col].iloc[0])
                    break
        out.append(row)
    return pd.DataFrame(out)


def ping():
    df = filings(start=pd.Timestamp.today() - pd.Timedelta(days=3))
    return f"최근 3일 공시 {len(df)}건"
