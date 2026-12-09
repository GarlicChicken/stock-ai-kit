"""수집 출처 목록(카탈로그)과 등록 도구.

출처 하나는 Source 한 개다. 받는 함수가 붙어 있으면 `kit collect get <id>`로 받을 수 있고,
함수 없이 목록에만 올린 출처(status="목록만")는 어디서 어떻게 받는지 안내만 한다.
"""

from dataclasses import dataclass, field

GROUPS = {
    "price": "시세 · 지수",
    "flow": "수급 · 자금",
    "filing": "공시 · 재무",
    "company": "회사 단위 (재무 밖)",
    "macro": "거시 · 고용 · 물가",
    "sentiment": "심리 · 관심도",
    "industry": "산업 · 실물",
    "commodity": "원자재 · 운임 · 환율",
    "text": "뉴스 · 커뮤니티 · 문서",
    "event": "사건 · 정책",
}
REGIONS = {"kr": "국내", "us": "미국", "global": "해외 · 국제"}
LEVELS = {"market": "시장", "industry": "업종", "company": "회사"}


@dataclass
class Source:
    id: str
    name: str
    group: str
    region: str
    level: str
    freq: str                 # 일 · 주 · 월 · 분기 · 연 · 수시
    start: str                # 가장 이른 자료 (알려진 범위)
    provider: str             # 제공 기관
    url: str                  # 사람이 볼 안내 주소
    key: str = ""             # 필요한 키 이름 ("" = 키 없음)
    lag: str = ""             # 발표 시차 (기준일 뒤 언제 알 수 있나)
    revises: bool = False     # 과거 값이 나중에 수정되는가
    official: bool = True     # 기관이 공식 제공하는 방식인가 (False = 비공식 주소, 예고 없이 막힐 수 있음)
    verified: str = ""        # 마지막으로 실제로 받아 본 날 (YYYY-MM-DD). ""이면 문서로만 확인
    note: str = ""
    endpoint: str = ""        # 실제 요청 주소 (비우면 받는 함수에서 찾아 보여 준다)
    how: str = ""             # 받는 순서 (목록만 있는 출처에서 특히 중요)
    terms: str = ""           # 이용 조건 · 한도 · 수집 제한
    params: dict = field(default_factory=dict)   # {이름: (기본값, 설명)}
    fetch: object = None      # 받는 함수 (없으면 목록만)

    @property
    def status(self):
        if self.fetch is None:
            return "목록만"
        return "확인" if self.verified else "미확인"


_SOURCES = {}


def source(**meta):
    """받는 함수를 출처로 등록한다."""
    def wrap(fn):
        s = Source(fetch=fn, **meta)
        _add(s)
        return fn
    return wrap


def listed(**meta):
    """받는 함수 없이 목록에만 올린다."""
    _add(Source(**meta))


def _add(s):
    if s.id in _SOURCES:
        raise ValueError(f"출처 id가 겹칩니다: {s.id}")
    for value, table, label in ((s.group, GROUPS, "group"), (s.region, REGIONS, "region"), (s.level, LEVELS, "level")):
        if value not in table:
            raise ValueError(f"{s.id}: {label} 값이 잘못됐습니다: {value}")
    _SOURCES[s.id] = s


def all_sources():
    _load()
    return list(_SOURCES.values())


def find(source_id):
    _load()
    return _SOURCES.get(source_id)


_loaded = False


def _load():
    """출처 모듈을 한 번만 불러 등록시킨다."""
    global _loaded
    if _loaded:
        return
    _loaded = True
    import importlib

    for name in ("kr_market", "kr_company", "kr_macro", "kr_industry", "us", "world", "alt", "extra", "more", "listed", "listed_global"):
        importlib.import_module(f"kit.collect.{name}")


def endpoint_of(s):
    """실제 요청 주소. 적어 둔 것이 없으면 받는 함수 안의 첫 주소를 찾는다."""
    if s.endpoint:
        return s.endpoint
    if s.fetch is None:
        return ""
    import inspect
    import re
    try:
        text = inspect.getsource(s.fetch)
    except (OSError, TypeError):
        return ""
    m = re.search(r"https?://[^\s\"')]+", text[text.find("def "):])
    return m.group(0) if m else ""


def example_of(s):
    """바로 실행할 수 있는 명령 한 줄."""
    if s.fetch is None:
        return ""
    shown = [f"{k}={v[0]}" for k, v in s.params.items() if v[0] not in ("", None) and " " not in str(v[0])][:2]
    return " ".join(["uv run kit collect get", s.id, *shown])
