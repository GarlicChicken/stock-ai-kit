"""대체 데이터: 관심도 · 커뮤니티 · 뉴스 제목 · 게임 · 날씨."""

import html as _html
import re
import xml.etree.ElementTree as ET
from urllib.parse import quote

import pandas as pd

from .registry import source
from .util import get_json, http, ymd


@source(id="alt.wiki.views", name="위키백과 문서 조회수", group="sentiment", region="global", level="company", freq="일",
        start="2015-07", provider="Wikimedia", url="https://wikimedia.org/api/rest_v1/", lag="하루",
        verified="2026-12-09", note="관심도 대용. 대형주만 의미가 있다. project 예: ko.wikipedia · en.wikipedia, article은 문서 제목(삼성전자 · SK_Hynix).",
        params={"article": ("삼성전자", "문서 제목"), "project": ("ko.wikipedia", "위키 종류"), "start": ("2015-07-01", "시작일"), "end": ("", "끝일")})
def wiki_views(article, project, start, end):
    s, e = ymd(start).strftime("%Y%m%d"), ymd(end, pd.Timestamp.today()).strftime("%Y%m%d")
    j = get_json(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{project}/all-access/user/{quote(article, safe='')}/daily/{s}/{e}",
                 host="wikimedia", headers={"User-Agent": "stock-ai-kit research tool"})
    df = pd.DataFrame(j.get("items") or [])
    if df.empty:
        return pd.DataFrame(columns=["date", "article", "views"])
    return pd.DataFrame({"date": pd.to_datetime(df["timestamp"].str[:8], format="%Y%m%d"), "article": article, "views": df["views"]})


@source(id="alt.steam.players", name="스팀 게임 동시접속자 추이", group="company", region="global", level="company", freq="월 (최근은 더 촘촘)",
        start="게임 출시일", provider="SteamCharts", url="https://steamcharts.com", official=False, lag="당일",
        verified="2026-12-09", note="게임사 흥행 확인. appid는 스팀 상점 주소의 숫자 (578080 배틀그라운드 · 1599340 로스트아크 · 582660 검은사막).",
        params={"appid": ("578080", "스팀 게임 번호")})
def steam_players(appid):
    rows = get_json(f"https://steamcharts.com/app/{appid}/chart-data.json", host="steamcharts")
    df = pd.DataFrame(rows, columns=["ts", "players"])
    return pd.DataFrame({"date": pd.to_datetime(df["ts"], unit="ms"), "appid": str(appid), "players": df["players"]})


@source(id="alt.steam.reviews", name="스팀 게임 리뷰 추이 (추천 · 비추천)", group="company", region="global", level="company", freq="월",
        start="게임 출시일", provider="Steam", url="https://store.steampowered.com", official=False, lag="당일",
        verified="2026-12-09", note="신작 평판을 숫자로. up은 추천, down은 비추천 수.", params={"appid": ("578080", "스팀 게임 번호")})
def steam_reviews(appid):
    j = get_json(f"https://store.steampowered.com/appreviewhistogram/{appid}", host="steam", params={"l": "english"})
    df = pd.DataFrame((j.get("results") or {}).get("rollups") or [])
    if df.empty:
        return pd.DataFrame(columns=["date", "appid", "up", "down"])
    return pd.DataFrame({"date": pd.to_datetime(df["date"], unit="s"), "appid": str(appid),
                         "up": df["recommendations_up"], "down": df["recommendations_down"]})


@source(id="alt.reddit", name="레딧 과거 글 (게시판 · 기간)", group="text", region="us", level="market", freq="수시",
        start="게시판 개설일 (wallstreetbets 2012)", provider="Arctic Shift (레딧 보관소)", url="https://arctic-shift.photon-reddit.com",
        official=False, lag="수일", verified="2026-12-09", note="제목 · 점수 · 댓글 수만 받는다. 한 번에 100건, 기간을 좁혀 여러 번 받는다. 작성자 이름은 받지 않는다.",
        params={"subreddit": ("wallstreetbets", "게시판 이름"), "start": ("2021-01-27", "시작일"), "end": ("2021-01-28", "끝일"), "query": ("", "제목에 들어 있는 말 (선택)")})
def reddit(subreddit, start, end, query):
    params = {"subreddit": subreddit, "after": str(ymd(start).date()), "before": str(ymd(end).date()), "limit": 100,
              "fields": "created_utc,title,score,num_comments,id", "sort": "asc"}
    if query:
        params["title"] = query
    j = get_json("https://arctic-shift.photon-reddit.com/api/posts/search", host="arcticshift", params=params, interval=1.0)
    df = pd.DataFrame(j.get("data") or [])
    if df.empty:
        return pd.DataFrame(columns=["date", "title", "score", "num_comments", "id"])
    df.insert(0, "date", pd.to_datetime(df.pop("created_utc"), unit="s"))
    return df


@source(id="alt.hn", name="해커뉴스 글 검색", group="text", region="global", level="company", freq="수시", start="2007",
        provider="Hacker News (Algolia)", url="https://hn.algolia.com/api", lag="실시간", verified="2026-12-09",
        note="기술 업계의 관심도. 제목 · 점수 · 댓글 수.", params={"query": ("SK Hynix", "검색어"), "pages": (3, "받을 쪽 수 (1쪽 = 100건)")})
def hacker_news(query, pages):
    rows = []
    for page in range(int(pages)):
        j = get_json("https://hn.algolia.com/api/v1/search_by_date", host="hn",
                     params={"query": query, "tags": "story", "hitsPerPage": 100, "page": page})
        hits = j.get("hits") or []
        rows += [{"date": h.get("created_at"), "title": h.get("title"), "points": h.get("points"),
                  "comments": h.get("num_comments"), "url": h.get("url")} for h in hits]
        if len(hits) < 100:
            break
    df = pd.DataFrame(rows, columns=["date", "title", "points", "comments", "url"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.tz_localize(None)
    return df


@source(id="alt.news.google", name="뉴스 제목 (기간 지정 검색)", group="text", region="kr", level="company", freq="수시",
        start="2015 전후까지 확인", provider="구글 뉴스 검색", url="https://news.google.com", official=False, lag="실시간",
        verified="2026-12-09", note="제목 · 언론사 · 시각만 나온다(본문 없음). 한 번에 약 100건이라 기간을 주 · 월로 잘라 받는다. 자동 수집을 반기지 않는 곳이니 소량만.",
        params={"query": ("삼성전자", "검색어"), "start": ("2020-01-01", "시작일"), "end": ("2020-01-08", "끝일 (이날은 빼고)"), "lang": ("ko", "ko 또는 en")})
def google_news(query, start, end, lang):
    q = f"{query} after:{ymd(start).date()} before:{ymd(end).date()}"
    loc = {"hl": "ko", "gl": "KR", "ceid": "KR:ko"} if lang == "ko" else {"hl": "en-US", "gl": "US", "ceid": "US:en"}
    r = http("https://news.google.com/rss/search", host="googlenews", interval=2.0, params={"q": q, **loc})
    root = ET.fromstring(r.content)
    rows = []
    for item in root.iter("item"):
        src = item.find("source")
        rows.append({"date": item.findtext("pubDate"), "title": item.findtext("title"),
                     "source": src.text if src is not None else None, "link": item.findtext("link")})
    df = pd.DataFrame(rows, columns=["date", "title", "source", "link"])
    df["date"] = pd.to_datetime(df["date"], errors="coerce", utc=True).dt.tz_convert("Asia/Seoul").dt.tz_localize(None)
    return df


NAVER_SECTIONS = {  # 이름: (대분류, 소분류)
    "증권": (101, 258), "금융": (101, 259), "부동산": (101, 260), "산업": (101, 261), "글로벌경제": (101, 262),
    "경제일반": (101, 263), "생활경제": (101, 310), "중기벤처": (101, 771),
    "대통령실": (100, 264), "국회정당": (100, 265), "행정": (100, 266), "국방외교": (100, 267), "북한": (100, 268), "정치일반": (100, 269),
    "사건사고": (102, 249), "교육": (102, 250), "노동": (102, 251), "환경": (102, 252), "사회일반": (102, 257),
    "생활문화일반": (103, 245), "건강": (103, 241), "자동차": (103, 239),
    "아시아": (104, 231), "미국중남미": (104, 232), "유럽": (104, 233), "중동아프리카": (104, 234), "세계일반": (104, 322),
    "모바일": (105, 731), "인터넷": (105, 226), "통신": (105, 227), "IT일반": (105, 230), "보안": (105, 732), "게임": (105, 229), "과학일반": (105, 228),
}
_NEWS_ITEM = re.compile(r'<a href="(https://n\.news\.naver\.com/(?:mnews/)?article/(\d+)/(\d+))[^"]*" class="sa_text_title[^"]*"[^>]*>\s*'
                        r'<strong class="sa_text_strong">(.*?)</strong>.*?(?:<div class="sa_text_lede">(.*?)</div>)?\s*'
                        r'<div class="sa_text_info">.*?<div class="sa_text_press">(.*?)</div>', re.S)


def _news_items(text):
    out = []
    for url, oid, aid, title, lede, press in _NEWS_ITEM.findall(text):
        out.append({"title": _html.unescape(title).strip(), "lede": _html.unescape(lede or "").strip(),
                    "press": _html.unescape(press).strip(), "url": url, "oid": oid, "aid": aid})
    return out


@source(id="kr.news.naver_section", endpoint="https://news.naver.com/breakingnews/section/101/258?date=20160415",
        name="날짜별 뉴스 목록 (발행일 기준, 경제 · 정치 · 사회 · 세계 · IT · 생활, 제목 · 첫 문장 · 언론사)", group="text", region="kr", level="market", freq="일",
        start="2008 전후까지 확인", provider="네이버 뉴스", url="https://news.naver.com", official=False, lag="실시간",
        verified="2026-12-11",
        note="검색이 아니라 그날 실제로 발행된 기사 목록이다(2016-04-15 표본 12건의 입력 시각이 모두 그날). 한 쪽 36건, 하루 증권 섹션은 수백~천 건(2016-04-15 944건, 27쪽). "
             "section: 증권 · 금융 · 부동산 · 산업 · 글로벌경제 · 경제일반 · 대통령실 · 국회정당 · 북한 · 정치일반 · 사건사고 · 사회일반 · 세계일반 · 미국중남미 · 아시아 · IT일반 · 생활문화일반 등 (kit.collect.alt.NAVER_SECTIONS). 연예는 kr.news.naver_entertain. 본문은 받지 않는다. 비공식 주소라 소량만.",
        params={"date": ("2016-04-15", "날짜 (하루)"), "section": ("증권", "섹션 이름"), "pages": (3, "받을 쪽 수 (0이면 그날 전부)")})
def naver_news_section(date, section, pages):
    day = ymd(date).strftime("%Y%m%d")
    sid1, sid2 = NAVER_SECTIONS.get(section, (101, section))
    t = http(f"https://news.naver.com/breakingnews/section/{sid1}/{sid2}", host="naver-news", interval=0.3, params={"date": day}).text
    rows = [dict(r, page=1) for r in _news_items(t)]
    cur = re.findall(r'data-cursor="(\d+)"', t)
    has_next = re.findall(r'data-has-next="(\w+)"', t)
    page, limit = 2, int(pages) if int(pages) > 0 else 200
    while cur and page <= limit and (not has_next or has_next[0] == "true"):
        j = get_json("https://news.naver.com/section/template/SECTION_ARTICLE_LIST_FOR_LATEST", host="naver-news", interval=0.3,
                     params={"sid": sid1, "sid2": sid2, "cluid": "", "pageNo": page, "date": day, "next": cur[0]})
        h = (j.get("renderedComponent") or {}).get("SECTION_ARTICLE_LIST_FOR_LATEST", "")
        items = _news_items(h)
        if not items:
            break
        rows += [dict(r, page=page) for r in items]
        cur = re.findall(r'data-cursor="(\d+)"', h)
        has_next = re.findall(r'data-has-next="(\w+)"', h)
        page += 1
    df = pd.DataFrame(rows, columns=["title", "lede", "press", "url", "oid", "aid", "page"]).drop_duplicates("url")
    df.insert(0, "section", section)
    df.insert(0, "date", pd.Timestamp(ymd(date).date()))
    return df.reset_index(drop=True)


@source(id="kr.news.naver_entertain", endpoint="https://api-gw.entertain.naver.com/news/articles?date=20160415&page=1&pageSize=50&sid=106",
        name="날짜별 연예 뉴스 목록 (발행일 · 시각, 제목 · 요약 · 언론사)", group="text", region="kr", level="market", freq="일",
        start="2016 확인", provider="네이버 연예", url="https://entertain.naver.com", official=False, lag="실시간",
        verified="2026-12-11", note="그날 발행된 연예 기사 목록. 기사마다 입력 시각(articleDateTime)이 온다. 하루 수천 건(2016-04-15 5,108건)이라 pages로 앞쪽만 받는다. 비공식 주소라 소량만.",
        params={"date": ("2016-04-15", "날짜 (하루)"), "pages": (1, "받을 쪽 수 (한 쪽 50건)")})
def naver_entertain(date, pages):
    day = ymd(date).strftime("%Y%m%d")
    rows = []
    for page in range(1, int(pages) + 1):
        j = get_json("https://api-gw.entertain.naver.com/news/articles", host="naver-news", interval=0.3,
                     params={"date": day, "page": page, "pageSize": 50, "sid": 106})
        items = ((j or {}).get("result") or {}).get("newsList") or []
        rows += items
        if len(items) < 50:
            break
    df = pd.DataFrame(rows)
    cols = ["date", "section", "time", "title", "lede", "press", "url", "oid", "aid", "page"]
    if df.empty:
        return pd.DataFrame(columns=cols)
    out = pd.DataFrame({
        "date": pd.Timestamp(ymd(date).date()), "section": "연예",
        "time": pd.to_datetime(df.get("articleDateTime"), errors="coerce"),
        "title": df["title"].map(lambda x: _html.unescape(str(x))),
        "lede": df.get("subContent", "").map(lambda x: _html.unescape(str(x or ""))[:200]),
        "press": df.get("officeName"), "url": df.get("url"), "oid": df.get("oid"), "aid": df.get("aid"), "page": 1,
    })
    return out[cols].drop_duplicates("url").reset_index(drop=True)


@source(id="alt.telegram", name="텔레그램 공개 채널 글", group="text", region="kr", level="market", freq="수시",
        start="채널 개설일", provider="텔레그램 웹 미리보기", url="https://t.me", official=False, lag="실시간",
        verified="2026-12-09", note="공개 채널만. 한 쪽에 약 20건, before에 글 번호를 넣어 과거로 거슬러 간다. 시각은 한국 시간.",
        params={"channel": ("FastStockNews", "채널 이름 (t.me/ 뒤의 글자)"), "pages": (3, "거슬러 받을 쪽 수"), "before": ("", "이 글 번호보다 앞의 글부터 (비우면 최신)")})
def telegram(channel, pages, before):
    rows, cursor = [], str(before or "")
    for _ in range(int(pages)):
        params = {"before": cursor} if cursor else {}
        html = http(f"https://t.me/s/{channel}", host="telegram", interval=1.5, params=params).text
        blocks = re.split(r'(?=<div class="tgme_widget_message_wrap)', html)[1:]
        got = []
        for b in blocks:
            post = re.search(r'data-post="[^"/]+/(\d+)"', b)
            when = re.search(r'<time[^>]*datetime="([^"]+)"', b)
            text = re.search(r'<div class="tgme_widget_message_text[^"]*"[^>]*>(.*?)</div>', b, flags=re.S)
            views = re.search(r'tgme_widget_message_views">([^<]+)<', b)
            if not post or not when:
                continue
            body = re.sub(r"<br\s*/?>", "\n", text.group(1)) if text else ""
            body = re.sub(r"<[^>]+>", "", body)
            got.append({"date": when.group(1), "post": int(post.group(1)), "text": body.strip(), "views": views.group(1) if views else None})
        if not got:
            break
        rows += got
        cursor = str(min(g["post"] for g in got))
    df = pd.DataFrame(rows, columns=["date", "post", "text", "views"]).drop_duplicates("post")
    df["date"] = pd.to_datetime(df["date"], errors="coerce", utc=True).dt.tz_convert("Asia/Seoul").dt.tz_localize(None)
    return df


@source(id="alt.weather", name="과거 날씨 (지점 하나, 일별)", group="event", region="global", level="market", freq="일",
        start="1940", provider="Open-Meteo", url="https://open-meteo.com/en/docs/historical-weather-api", lag="5일",
        verified="2026-12-09", note="음료 · 의류 · 가스 · 전력 수요와 견줘 볼 때. 기본은 서울.",
        params={"lat": (37.57, "위도"), "lon": (126.98, "경도"), "start": ("2015-01-01", "시작일"), "end": ("", "끝일")})
def weather(lat, lon, start, end):
    e = ymd(end, pd.Timestamp.today() - pd.Timedelta(days=6))
    j = get_json("https://archive-api.open-meteo.com/v1/archive", host="openmeteo", params={
        "latitude": lat, "longitude": lon, "start_date": str(ymd(start).date()), "end_date": str(e.date()),
        "daily": "temperature_2m_mean,temperature_2m_max,temperature_2m_min,precipitation_sum", "timezone": "Asia/Seoul"})
    d = j.get("daily") or {}
    return pd.DataFrame({"date": pd.to_datetime(d.get("time", [])), "temp_mean": d.get("temperature_2m_mean", []),
                         "temp_max": d.get("temperature_2m_max", []), "temp_min": d.get("temperature_2m_min", []),
                         "rain_mm": d.get("precipitation_sum", [])})
