"""수집 공통 도구: 요청(브라우저 표시 · 간격 · 재시도), 날짜 다듬기."""

import io

import pandas as pd

from ..connectors.base import request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}


def http(url, *, host, method="GET", interval=0.5, headers=None, timeout=60, **kwargs):
    h = dict(UA)
    h.update(headers or {})
    return request(method, url, host_key=host, min_interval=interval, timeout=timeout, headers=h, **kwargs)


def get_json(url, *, host, **kwargs):
    return http(url, host=host, **kwargs).json()


def get_csv(url, *, host, read=None, **kwargs):
    r = http(url, host=host, **kwargs)
    return pd.read_csv(io.StringIO(r.content.decode("utf-8-sig", errors="replace")), **(read or {}))


def get_excel(url, *, host, read=None, **kwargs):
    r = http(url, host=host, **kwargs)
    return pd.read_excel(io.BytesIO(r.content), **(read or {}))


def ymd(value, default=None):
    """'2024-01-02' · '20240102' · 날짜 → Timestamp (없으면 default)."""
    if value in (None, ""):
        return pd.Timestamp(default) if default is not None else None
    return pd.Timestamp(str(value))


def clip(df, start=None, end=None):
    if start not in (None, ""):
        df = df[df["date"] >= ymd(start)]
    if end not in (None, ""):
        df = df[df["date"] <= ymd(end)]
    return df.reset_index(drop=True)
