"""국내 산업 · 실물."""

import re

import pandas as pd

from ..console import KitError
from .registry import source
from .util import http


def _cells(row):
    return [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)]


@source(id="kr.freight.kcci", name="컨테이너 운임지수 KCCI (이번 주 · 지난주)", group="commodity", region="kr", level="industry",
        freq="주", start="2022-11 (쌓아야 이어짐)", provider="한국해양진흥공사", url="https://www.kobc.or.kr/ebz/shippinginfo/kcci/gridList.do?mId=0304000000",
        lag="매주 월요일 오후", verified="2026-12-09",
        note="화면에는 이번 주와 지난주 값만 나온다. 매주 받아 쌓거나, 과거 전체는 공공데이터포털 파일(15131881)을 받는다.", params={})
def kcci():
    html = http("https://www.kobc.or.kr/ebz/shippinginfo/kcci/gridList.do?mId=0304000000", host="kobc").text
    dates = re.findall(r"(?:Current|Previous) Index\s*(?:<[^>]+>\s*)*(\d{4}-\d{2}-\d{2})", html)
    body = html[html.find("<tbody"):]
    rows = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", body, flags=re.S):
        c = _cells(tr)
        if len(c) >= 6:
            rows.append(c[-6:])
    if not rows or len(dates) < 2:
        raise KitError("KCCI 표를 읽지 못했습니다. 화면 모양이 바뀐 것 같습니다.")
    out = []
    for code, route, weight, cur, prev, _ in rows:
        for d, v in ((dates[0], cur), (dates[1], prev)):
            out.append({"date": d, "code": code, "route": route, "weight": weight, "index": pd.to_numeric(v.replace(",", ""), errors="coerce")})
    return pd.DataFrame(out)
