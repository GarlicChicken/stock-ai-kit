"""받은 자료를 `data/collected/<출처 id>/`에 저장한다.

- 자료: `<이름>.parquet` (열 이름은 출처마다 다르지만 날짜 열은 항상 `date`)
- 기록: `_log.jsonl` 한 줄에 한 번 받은 내용 (받은 시각 · 행 수 · 기간 · 주소)
  받은 시각을 남겨 두면, 나중에 값이 고쳐지는 통계도 '그때 받은 값'을 구분할 수 있다.
"""

import json
import re
from datetime import datetime, timezone

import pandas as pd

from ..paths import DATA

COLLECTED = DATA / "collected"


def _slug(params):
    if not params:
        return "all"
    text = "_".join(f"{k}-{v}" for k, v in sorted(params.items()) if v not in (None, ""))
    return re.sub(r"[^0-9A-Za-z가-힣._-]+", "-", text).strip("-")[:120] or "all"


def save(source_id, df, params=None, url=""):
    folder = COLLECTED / source_id
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{_slug(params)}.parquet"
    out = df.copy()
    for col in out.columns:  # 섞인 형이 있으면 글자로 맞춘다 (parquet 저장 오류 방지)
        if out[col].dtype == object:
            out[col] = out[col].map(lambda v: None if v is None or (isinstance(v, float) and pd.isna(v)) else str(v))
    out.to_parquet(path, index=False)
    info = {"fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "file": path.name,
            "rows": int(len(df)), "params": {k: str(v) for k, v in (params or {}).items()}, "url": url}
    if "date" in df.columns and len(df):
        dates = pd.to_datetime(df["date"], errors="coerce").dropna()
        if len(dates):
            info["date_min"], info["date_max"] = str(dates.min().date()), str(dates.max().date())
    with open(folder / "_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(info, ensure_ascii=False) + "\n")
    return path, info


def load(source_id, params=None):
    path = COLLECTED / source_id / f"{_slug(params)}.parquet"
    return pd.read_parquet(path) if path.exists() else None


def log(source_id):
    path = COLLECTED / source_id / "_log.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
