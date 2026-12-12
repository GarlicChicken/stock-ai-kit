"""추가 데이터 (data/db/): 어떤 표든 같은 규칙으로 다룬다.

폴더 모양
    data/db/catalog.json            표 목록과 설명 (이름 · 내용 · 열 설명 · 공개 시차 · 기간 · 지문)
    data/db/<분류>/<이름>.parquet    표 하나 (CSV 도 된다)

표 하나의 규칙
- `date` 열: 그 값이 가리키는 날(기준일). 꼭 있어야 한다.
- `avail_date` 열: 그 값을 알 수 있게 된 날(공개일). 없으면 date 를 공개일로 본다.
- 공개일 '다음 날'부터 보인다. 전략은 장 마감 뒤 결정하므로, 오늘(today) 공개된 것은 내일 결정부터 쓴다
  (재무 표 market.fundamentals() 와 같은 규칙).
- kind = "vintage" 인 표(그때 발표값)는 행마다 known_from(발표일) · known_to(그 값이 통하던 마지막 날, 비면 아직 그 값)가 있다.
  그날 알려져 있던 판만 보인다.
- universe_only = true 인 표는 투자 대상(매달 시가총액 상위)에 한 번이라도 든 종목만 모아 받은 표다.
  그날까지 투자 대상에 든 적이 있는 종목의 행만 보인다(나중에 상위권에 들 회사가 미리 드러나지 않게).

새 표 넣기: 위 규칙대로 parquet 을 data/db/<분류>/ 에 두고 `uv run kit db index` 를 실행한다.
설명은 catalog.json 의 그 표 칸에 적는다 (title · source · lag · columns ...).

전략에서: market.data("macro/ecos_기준금리") · market.latest(...) · market.datasets()
연구에서: from kit import db;  db.table("macro/ecos_기준금리", asof="2016-04-14")
명령:     uv run kit db list · info <이름> · show <이름> · export <이름>
"""

import difflib
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .console import KitError
from .paths import DATA

FORMAT = "stock-ai-kit-db/1"
CATALOG = "catalog.json"
SUFFIXES = (".parquet", ".csv")
ONE_DAY = np.timedelta64(1, "D")
_MAX = np.datetime64("2262-04-11", "ns")

CATEGORY_TITLES = {
    "market": "시장 (지수 · 변동성 · 환율 · 증시 자금)",
    "macro": "거시 지표 (한국 · 미국 · 세계)",
    "commodity": "원자재 가격",
    "flows": "투자자별 매매 (외국인 · 기관 · 개인)",
    "industry": "산업 (반도체 · 수출 · 해외 기업 월매출 · 산업생산)",
    "events": "공시 목록",
    "reports": "증권사 리포트",
    "stocks": "종목별 자료 (배당 등)",
    "alt": "대체 데이터",
    "derived": "계산한 지표",
    "yearly": "연도 정리",
    "news": "뉴스 제목",
}


def folder_root(folder=None):
    """data 폴더 (db 의 부모)."""
    return Path(folder) if folder else DATA


def db_dir(folder=None):
    return folder_root(folder) / "db"


def has_db(folder=None):
    return (db_dir(folder) / CATALOG).exists()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- 카탈로그

def read_catalog(folder=None):
    """catalog.json. 없으면 빈 카탈로그."""
    path = db_dir(folder) / CATALOG
    if not path.exists():
        return {"format": FORMAT, "datasets": {}, "categories": {}}
    cat = json.loads(path.read_text(encoding="utf-8"))
    cat.setdefault("datasets", {})
    cat.setdefault("categories", {})
    return cat


def write_catalog(cat, folder=None):
    path = db_dir(folder) / CATALOG
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return path


def category_title(cat, category):
    return cat.get("categories", {}).get(category) or CATEGORY_TITLES.get(category, category)


def _key_of(rel):
    rel = str(rel).replace("\\", "/")
    for s in SUFFIXES:
        if rel.endswith(s):
            return rel[: -len(s)]
    return rel


def resolve(name, cat):
    """이름 → 카탈로그 키. 'macro/ecos_기준금리' · 'ecos_기준금리' · '....parquet' 모두 된다."""
    keys = list(cat.get("datasets", {}))
    if not keys:
        raise KitError("추가 데이터(data/db)가 없습니다. 라운드 묶음 zip 을 'uv run kit data unpack <zip>' 으로 풀어 주세요.")
    want = _key_of(str(name).strip().strip("/"))
    if want in cat["datasets"]:
        return want
    low = {k.lower(): k for k in keys}
    if want.lower() in low:
        return low[want.lower()]
    tail = [k for k in keys if k.split("/")[-1].lower() == want.split("/")[-1].lower()]
    if len(tail) == 1:
        return tail[0]
    if len(tail) > 1:
        raise KitError(f"'{name}' 이(가) 여러 개입니다: {', '.join(tail)} (분류/이름 으로 적어 주세요)")
    near = difflib.get_close_matches(want, keys, n=5, cutoff=0.4) or [k for k in keys if want.lower() in k.lower()][:5]
    hint = f" 비슷한 이름: {', '.join(near)}" if near else " 목록: uv run kit db list"
    raise KitError(f"'{name}' 이라는 표가 없습니다.{hint}")


def _read_file(path, code_column=None):
    if path.suffix == ".csv":
        dtype = {code_column: str} if code_column else None
        df = pd.read_csv(path, encoding="utf-8-sig", dtype=dtype)
    else:
        df = pd.read_parquet(path)
    for c in ("date", "avail_date", "known_from", "known_to"):
        if c in df.columns:
            df[c] = pd.to_datetime(df[c], errors="coerce")
    if code_column and code_column in df.columns and df[code_column].dtype != object:
        col = df[code_column]
        df[code_column] = col.where(col.isna(), col.astype(str)).astype(object)
    return df


def _find_file(key, entry, folder=None):
    base = db_dir(folder)
    if entry.get("file"):
        return base / entry["file"]
    for s in SUFFIXES:
        if (base / f"{key}{s}").exists():
            return base / f"{key}{s}"
    return base / f"{key}.parquet"


def _guess_code_column(df):
    for c in ("code", "stock_code"):
        if c in df.columns and df[c].dropna().astype(str).str.fullmatch(r"\d{6}|\d{4}[A-Z]\d").mean() > 0.5:
            return c
    return None


def stats(df):
    """행 수 · 기간 · 공개일 끝."""
    d = pd.to_datetime(df["date"], errors="coerce") if "date" in df.columns else pd.Series(dtype="datetime64[ns]")
    a = pd.to_datetime(df["avail_date"], errors="coerce") if "avail_date" in df.columns else d
    fmt = lambda x: None if pd.isna(x) else f"{pd.Timestamp(x):%Y-%m-%d}"  # noqa: E731
    return {"rows": int(len(df)), "from": fmt(d.min()), "to": fmt(d.max()), "avail_to": fmt(a.max())}


def _light(path, code_column=None):
    """카탈로그용으로 가볍게 읽기: (열 이름, 날짜 열만 든 DataFrame, 종목 열 앞부분)."""
    if path.suffix == ".parquet":
        import pyarrow.parquet as pq

        names = pq.ParquetFile(path).schema_arrow.names
        need = [c for c in ("date", "avail_date", "known_from", "known_to") if c in names]
        df = pd.read_parquet(path, columns=need) if need else pd.DataFrame()
        for c in need:
            df[c] = pd.to_datetime(df[c], errors="coerce")
        codes = None
        cc = code_column or next((c for c in ("code", "stock_code") if c in names), None)
        if cc:
            codes = pd.read_parquet(path, columns=[cc])[cc].head(5000).to_frame()
        return names, df, codes
    df = _read_file(path, code_column)
    cc = code_column or next((c for c in ("code", "stock_code") if c in df.columns), None)
    return list(df.columns), df, (df[[cc]].head(5000) if cc else None)


def index(folder=None, hashes=True, log=print):
    """data/db 를 훑어 카탈로그를 새로 맞춘다: 새 파일은 넣고(설명은 비워 둠), 없어진 파일은 빼고, 행 수 · 기간 · 지문을 다시 잰다."""
    base = db_dir(folder)
    if not base.exists():
        raise KitError(f"{base} 폴더가 없습니다.")
    cat = read_catalog(folder)
    found = {}
    for p in sorted(base.rglob("*")):
        rel = p.relative_to(base).as_posix()
        if p.suffix not in SUFFIXES or rel == CATALOG or any(part.startswith(("_", ".")) for part in rel.split("/")):
            continue
        found[_key_of(rel)] = rel
    datasets = {}
    for key, rel in found.items():
        entry = dict(cat["datasets"].get(key, {}))
        names, df, codes = _light(base / rel, entry.get("code_column"))
        if "date" not in names:
            log(f"  건너뜀 (date 열 없음): {rel}")
            continue
        if not entry:
            log(f"  새 표: {key} (설명은 catalog.json 에 적어 주세요)")
            entry = {"title": key.split("/")[-1], "source": "", "lag": "", "note": ""}
        entry["file"] = rel
        entry.setdefault("category", key.split("/")[0] if "/" in key else "etc")
        entry.setdefault("kind", "vintage" if {"known_from", "known_to"} <= set(names) else "table")
        if "code_column" not in entry:
            entry["code_column"] = _guess_code_column(codes) if codes is not None else None
        entry.setdefault("universe_only", False)
        cols = entry.get("columns") or {}
        entry["columns"] = {c: cols.get(c, "") for c in names}
        entry.update(stats(df))
        if hashes:
            entry["sha256"] = sha256_file(base / rel)
        datasets[key] = entry
    gone = sorted(set(cat["datasets"]) - set(datasets))
    for key in gone:
        log(f"  목록에서 뺌 (파일 없음): {key}")
    cat["format"] = FORMAT
    cat["datasets"] = dict(sorted(datasets.items()))
    write_catalog(cat, folder)
    return cat


def verify(folder=None):
    """카탈로그의 지문과 파일이 같은지. (통과 여부, 문제 목록)."""
    cat = read_catalog(folder)
    bad = []
    for key, e in cat["datasets"].items():
        p = _find_file(key, e, folder)
        if not p.exists():
            bad.append(f"{key}: 파일이 없습니다")
        elif e.get("sha256") and sha256_file(p) != e["sha256"]:
            bad.append(f"{key}: 받았을 때와 다릅니다 (수정되었거나 손상됨)")
    return not bad, bad


def catalog_fingerprint(cat):
    """추가 데이터 전체의 지문 (카탈로그에 적힌 파일 지문들로 계산). 표가 없으면 None."""
    if not cat or not cat.get("datasets"):
        return None
    h = hashlib.sha256()
    for key in sorted(cat["datasets"]):
        h.update(f"{key}:{cat['datasets'][key].get('sha256', '')}\n".encode())
    return h.hexdigest()[:12]


def fingerprint(folder=None):
    return catalog_fingerprint(read_catalog(folder))


# ---------------------------------------------------------------- 그날 기준으로 보기

def _freeze(df):
    """받은 표를 고쳐도 원본(다음 날 쓸 데이터)이 바뀌지 않게 읽기 전용으로 둔다."""
    for blk in df._mgr.blocks:
        arr = getattr(blk.values, "_ndarray", blk.values)
        if isinstance(arr, np.ndarray):
            arr.flags.writeable = False
    return df


@dataclass
class _Entry:
    key: str
    meta: dict
    df: pd.DataFrame            # 공개일 순서로 정렬 · 읽기 전용
    avail: np.ndarray           # datetime64[ns], 정렬됨
    known_to: np.ndarray | None  # vintage 만
    first: np.ndarray | None     # universe_only 만: 그 행 종목이 처음 투자 대상이 된 날 (없으면 아주 먼 날)
    code_col: str | None


class Store:
    """한 데이터 폴더의 추가 데이터. 표는 처음 쓸 때 한 번만 읽어 둔다."""

    def __init__(self, folder=None, universe=None):
        self.folder = folder_root(folder)
        self._universe = universe
        self._catalog = None
        self._entries = {}

    @property
    def catalog(self):
        if self._catalog is None:
            self._catalog = read_catalog(self.folder)
        return self._catalog

    def names(self):
        return list(self.catalog["datasets"])

    def resolve(self, name):
        return resolve(name, self.catalog)

    def info(self, name):
        key = self.resolve(name)
        return {"name": key, **self.catalog["datasets"][key]}

    def _first_member(self):
        u = self._universe
        if u is None:
            path = self.folder / "universe.csv"
            if not path.exists():
                return {}
            u = pd.read_csv(path, dtype={"code": str}, encoding="utf-8-sig")
        u = u.assign(date=pd.to_datetime(u["date"]), code=u["code"].astype(str))
        return u.groupby("code")["date"].min().to_dict()

    def entry(self, name):
        key = self.resolve(name)
        if key in self._entries:
            return self._entries[key]
        meta = self.catalog["datasets"][key]
        path = _find_file(key, meta, self.folder)
        if not path.exists():
            raise KitError(f"{key} 파일이 없습니다: {path}. 데이터를 다시 풀어 주세요 (uv run kit data unpack <zip>).")
        code_col = meta.get("code_column")
        df = _read_file(path, code_col)
        if "date" not in df.columns:
            raise KitError(f"{key} 에 date 열이 없습니다.")
        vintage = meta.get("kind") == "vintage" and "known_from" in df.columns
        avail_col = "known_from" if vintage else ("avail_date" if "avail_date" in df.columns else "date")
        df = df[df[avail_col].notna()].sort_values([avail_col, "date"], kind="mergesort").reset_index(drop=True)
        avail = df[avail_col].to_numpy("datetime64[ns]")
        known_to = df["known_to"].to_numpy("datetime64[ns]") if vintage and "known_to" in df.columns else None
        first = None
        if meta.get("universe_only") and code_col in df.columns:
            fm = pd.Series(self._first_member(), dtype="datetime64[ns]")
            first = df[code_col].astype(str).map(fm).fillna(pd.Timestamp(_MAX)).to_numpy("datetime64[ns]")
        e = _Entry(key, meta, _freeze(df), avail, known_to, first, code_col)
        self._entries[key] = e
        return e

    def view(self, name, day, days=None, codes=None):
        """day 에 결정하는 전략이 볼 수 있는 행 (공개일이 day 보다 앞선 행)."""
        e = self.entry(name)
        day = np.datetime64(pd.Timestamp(day), "ns")
        k = int(np.searchsorted(e.avail, day, side="left"))
        out = e.df.iloc[:k]
        mask = None
        if e.known_to is not None:
            kt = e.known_to[:k]
            mask = np.isnat(kt) | (kt >= day - ONE_DAY)
        if e.first is not None:
            m = e.first[:k] <= day
            mask = m if mask is None else mask & m
        if days is not None:
            m = out["date"].to_numpy("datetime64[ns]") > day - np.timedelta64(int(days), "D")
            mask = m if mask is None else mask & m
        if codes is not None and e.code_col:
            want = {str(codes)} if isinstance(codes, str) else {str(c) for c in codes}
            m = out[e.code_col].isin(want).to_numpy()
            mask = m if mask is None else mask & m
        if mask is not None:
            out = out[mask]
        if e.known_to is not None:
            out = out.sort_values(["date"], kind="mergesort")
        out._is_copy = None  # 새 열을 붙여도 경고가 나지 않게 (값은 읽기 전용이라 원본은 안 바뀐다)
        return out

    def latest(self, name, day, by=None):
        """day 기준 가장 최근 행. 종목 표면 종목마다 한 줄(index=종목코드), 아니면 마지막 한 줄(Series)."""
        df = self.view(name, day)
        e = self._entries[self.resolve(name)]
        by = by or e.code_col
        if by:
            return df.sort_values("date", kind="mergesort").groupby(by).tail(1).set_index(by)
        if df.empty:
            return pd.Series(dtype="object")
        return df.sort_values("date", kind="mergesort").iloc[-1]


def table(name, asof=None, folder=None, start=None, end=None, codes=None):
    """연구용: 표 하나를 DataFrame 으로.

    asof: 그날 결정하는 전략이 볼 수 있던 행만 (공개일이 그날보다 앞선 행 · 그때 발표값 · 그때 투자 대상).
          비우면 파일에 든 행 전부 (공개일 열로 직접 거를 수 있다).
    start · end: 기준일(date) 범위.  codes: 종목코드 하나 또는 목록.
    """
    store = Store(folder)
    if asof is not None:
        df = store.view(name, pd.Timestamp(asof), codes=codes)
    else:
        e = store.entry(name)
        df = e.df
        if codes is not None and e.code_col:
            want = {str(codes)} if isinstance(codes, str) else {str(c) for c in codes}
            df = df[df[e.code_col].isin(want)]
    if start is not None:
        df = df[df["date"] >= pd.Timestamp(start)]
    if end is not None:
        df = df[df["date"] <= pd.Timestamp(end)]
    return df.copy()


def datasets(folder=None):
    """표 목록 (DataFrame): 이름 · 분류 · 제목 · 행 수 · 기간 · 공개 시차 · 나중에 고쳐짐."""
    cat = read_catalog(folder)
    rows = []
    for key, e in cat["datasets"].items():
        rows.append({"name": key, "category": e.get("category", key.split("/")[0]), "title": e.get("title", ""),
                     "rows": e.get("rows"), "from": e.get("from"), "to": e.get("to"), "lag": e.get("lag", ""),
                     "revised_later": bool(e.get("revised_later")), "kind": e.get("kind", "table"),
                     "code_column": e.get("code_column"), "source": e.get("source", "")})
    return pd.DataFrame(rows)


def info(name, folder=None):
    return Store(folder).info(name)


# ---------------------------------------------------------------- 자르기 (진행자: 라운드 묶음)

def cut_frame(df, meta, end, universe=None):
    """end(자르는 날, 그날 포함)까지 공개된 행만. 그때 발표값은 그 뒤 정정 날짜를 지운다."""
    end = pd.Timestamp(end)
    if meta.get("kind") == "vintage" and "known_from" in df.columns:
        out = df[pd.to_datetime(df["known_from"]) <= end].copy()
        if "known_to" in out.columns:
            kt = pd.to_datetime(out["known_to"])
            out["known_to"] = kt.where(kt < end)  # end 에 아직 통하던 값은 '아직 그 값'으로 (다음 정정일은 그때 몰랐다)
    else:
        col = "avail_date" if "avail_date" in df.columns else "date"
        out = df[pd.to_datetime(df[col]) <= end]
        out = out[pd.to_datetime(out["date"]) <= end]
    code_col = meta.get("code_column")
    if meta.get("universe_only") and universe is not None and code_col in out.columns:
        u = universe[pd.to_datetime(universe["date"]) <= end]
        out = out[out[code_col].astype(str).isin(set(u["code"].astype(str)))]
    return out.reset_index(drop=True)


def _cut_arrow(src, dest, end):
    """parquet 을 pyarrow 로 걸러 쓴다: 공개일(없으면 기준일)과 기준일이 end 이하인 행. (행 수, 통계)."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq

    t = pq.read_table(src)
    end = pd.Timestamp(end)
    mask = None
    for col in ("avail_date", "date"):
        if col not in t.column_names:
            continue
        arr = t[col]
        if not pa.types.is_timestamp(arr.type):
            arr = pc.cast(arr, pa.timestamp("ns"))
        limit = pa.scalar(end.to_datetime64().astype(f"datetime64[{arr.type.unit}]"), type=arr.type)
        m = pc.less_equal(arr, limit)
        mask = m if mask is None else pc.and_(mask, m)
    if mask is not None:
        t = t.filter(mask)
    if t.num_rows == 0:
        return 0, {}
    pq.write_table(t, dest, compression="snappy")
    fmt = lambda x: None if x is None else f"{pd.Timestamp(x):%Y-%m-%d}"  # noqa: E731
    d = pc.min_max(t["date"]).as_py() if "date" in t.column_names else {"min": None, "max": None}
    a = pc.max(t["avail_date"]).as_py() if "avail_date" in t.column_names else d["max"]
    return t.num_rows, {"rows": int(t.num_rows), "from": fmt(d["min"]), "to": fmt(d["max"]), "avail_to": fmt(a)}


def cut_all(src_folder, end, universe, dest_dir, log=print):
    """src 의 data/db 전체를 end 까지 잘라 dest_dir(db 폴더)에 쓴다. 새 카탈로그를 돌려준다."""
    src_cat = read_catalog(src_folder)
    if not src_cat["datasets"]:
        return None
    dest_dir = Path(dest_dir)
    out_cat = {k: v for k, v in src_cat.items() if k != "datasets"}
    out_cat["format"] = FORMAT
    out_cat["end"] = f"{pd.Timestamp(end):%Y-%m-%d}"
    out_cat["datasets"] = {}
    skipped = []
    for key, meta in src_cat["datasets"].items():
        path = _find_file(key, meta, src_folder)
        rel = f"{key}.parquet"
        (dest_dir / rel).parent.mkdir(parents=True, exist_ok=True)
        plain = path.suffix == ".parquet" and meta.get("kind") != "vintage" and not meta.get("universe_only")
        if plain:  # 큰 표(뉴스 등)는 판다스로 올리지 않고 바로 거른다
            n, st = _cut_arrow(path, dest_dir / rel, end)
        else:
            part = cut_frame(_read_file(path, meta.get("code_column")), meta, end, universe)
            n, st = len(part), stats(part)
            if n:
                part.to_parquet(dest_dir / rel, index=False)
        if not n:
            (dest_dir / rel).unlink(missing_ok=True)
            skipped.append(key)
            continue
        m = dict(meta)
        m["file"] = rel
        m.update(st)
        m["sha256"] = sha256_file(dest_dir / rel)
        out_cat["datasets"][key] = m
    if skipped:
        log(f"  그 날 전 자료가 없어 뺀 표: {', '.join(skipped)}")
    (dest_dir / CATALOG).write_text(json.dumps(out_cat, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out_cat
