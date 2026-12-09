"""대체 데이터: 관심도 · 커뮤니티 · 뉴스 제목 · 게임 · 날씨."""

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
