"""직접 고른 종목 (picks/<이름>.csv): 종목코드 · 비중 · 이유.

규칙 전략(strategies/*.py)과 함께 쓰는 두 번째 제출 방법이다.
- 모의투자 첫날 장 마감 뒤 결정 → 다음 거래일 시가에 사서 기간 끝까지 그대로 들고 간다.
- 종목은 그때 투자 대상(지난달 말 시가총액 상위 N) 안에서. 비중은 % (합 100 이하, 남는 만큼 현금).
- 결과는 규칙 전략과 같은 엔진 · 같은 결과 CSV 양식으로 나온다 (kit submit).
"""

import re
from pathlib import Path

import pandas as pd

from .console import KitError
from .helpers import KEEP
from .strategy import Strategy

HEADER = "종목코드,비중,이유\n"
ALIASES = {
    "code": ("종목코드", "코드", "code", "ticker", "symbol"),
    "weight": ("비중", "비중(%)", "비중%", "weight", "weight(%)"),
    "reason": ("이유", "근거", "reason", "note", "메모"),
    "name": ("종목명", "종목 이름", "이름", "name"),
}
CODE_RE = re.compile(r"^(\d{6}|\d{4}[A-Z]\d)$")


def _read_text(path):
    raw = Path(path).read_bytes()
    for enc in ("utf-8-sig", "cp949"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    raise KitError(f"{Path(path).name}: 글자 인코딩을 읽지 못했습니다. 엑셀에서 'CSV UTF-8' 로 저장해 주세요.")


def read(path):
    """CSV → DataFrame(code, weight(비율 0~1), reason, name). 형식 오류는 KitError."""
    import io

    path = Path(path)
    if not path.exists():
        raise KitError(f"파일이 없습니다: {path}")
    df = pd.read_csv(io.StringIO(_read_text(path)), dtype=str, skip_blank_lines=True).dropna(how="all")
    cols = {}
    for want, names in ALIASES.items():
        for c in df.columns:
            if str(c).strip().lower() in [n.lower() for n in names]:
                cols[want] = c
                break
    missing = [k for k in ("code", "weight") if k not in cols]
    if missing:
        label = {"code": "종목코드", "weight": "비중"}
        raise KitError(f"{path.name}: 열이 없습니다: {', '.join(label[m] for m in missing)} (첫 줄: 종목코드,비중,이유)")
    out = pd.DataFrame({
        "code": df[cols["code"]].fillna("").astype(str).str.strip().str.lstrip("A").str.upper(),
        "weight_raw": df[cols["weight"]].fillna("").astype(str).str.strip().str.rstrip("%").str.replace(",", ""),
        "reason": df[cols["reason"]].fillna("").astype(str).str.strip() if "reason" in cols else "",
        "name": df[cols["name"]].fillna("").astype(str).str.strip() if "name" in cols else "",
    })
    out["code"] = out["code"].where(~out["code"].str.fullmatch(r"\d{1,5}"), out["code"].str.zfill(6))
    out["weight"] = pd.to_numeric(out["weight_raw"], errors="coerce")
    return out.reset_index(drop=True)


def problems(df):
    """형식 점검: (오류 목록, 주의 목록). 비중을 비율로 바꿔 df['weight'] 에 다시 넣는다."""
    errors, warns = [], []
    if df.empty:
        return ["종목이 하나도 없습니다."], warns
    for i, r in df.iterrows():
        line = i + 2
        if not CODE_RE.match(r["code"]):
            errors.append(f"{line}줄: 종목코드는 6자리여야 합니다 ('{r['code']}')")
        if pd.isna(r["weight"]) or r["weight"] <= 0:
            errors.append(f"{line}줄: 비중은 0보다 큰 숫자여야 합니다 ('{r['weight_raw']}')")
    dup = df["code"][df["code"].duplicated()].unique()
    if len(dup):
        errors.append(f"같은 종목이 두 번 있습니다: {', '.join(dup)}")
    if errors:
        return errors, warns
    total = float(df["weight"].sum())
    if total <= 1.0 + 1e-9 and (df["weight"] <= 1).all():
        warns.append(f"비중 합이 {total:g} 라 비율(1 = 100%)로 읽었습니다. % 로 적으려면 30 처럼 적어 주세요.")
        frac = df["weight"]
    else:
        frac = df["weight"] / 100.0
    if frac.sum() > 1.0 + 1e-9:
        errors.append(f"비중 합이 {frac.sum() * 100:.1f}% 입니다. 100% 이하여야 합니다.")
    elif frac.sum() < 0.999:
        warns.append(f"비중 합이 {frac.sum() * 100:.1f}% 라 나머지 {100 - frac.sum() * 100:.1f}% 는 현금으로 둡니다.")
    df["weight"] = frac
    return errors, warns


def membership(df, panel, i):
    """i 번째 날 투자 대상이 아닌 종목 · 데이터에 없는 종목."""
    member = panel.member.iloc[i]
    not_in_data = [c for c in df["code"] if c not in member.index]
    not_member = [c for c in df["code"] if c in member.index and not bool(member[c])]
    return not_in_data, not_member


def as_strategy(path, df):
    """첫 결정 때 그 비중으로 사고, 그 뒤로는 그대로 둔다."""
    weights = {c: float(w) for c, w in zip(df["code"], df["weight"])}
    state = {"done": False}

    def decide(market):
        if state["done"]:
            return KEEP
        state["done"] = True
        return dict(weights)

    stem = Path(path).stem
    return Strategy(path=Path(path), name=f"{stem} (직접 고름)", description=f"직접 고른 {len(weights)}종목, 기간 끝까지 보유",
                    rebalance="monthly", decide=decide)


def check_table(df, market):
    """점검 표: 종목명 · 시장 · 업종 · 비중 · 가치 지표 · 최근 수익률 · 이유."""
    codes = list(df["code"])
    price = market.price()
    cap = market.marcap.iloc[-1]
    try:
        ratios = market.ratios(codes)
    except KitError:
        ratios = pd.DataFrame(index=codes)
    close = market.close
    ret = {}
    for n, label in ((250, "1년 수익률(%)"), (60, "3개월 수익률(%)")):
        if len(close) > n:
            r = close.iloc[-1] / close.iloc[-1 - n] - 1
            ret[label] = r
    member = set(market.universe())
    rows = []
    for _, r in df.iterrows():
        c = r["code"]
        known = c in market.codes
        row = {
            "종목코드": c,
            "종목명": market.name(c) if known else "(데이터에 없음)",
            "시장": market.market(c) if known else "",
            "업종": market.sector(c) if known else "",
            "투자 대상": "예" if c in member else "아니오",
            "비중(%)": round(float(r["weight"]) * 100, 2),
            "종가": float(price.get(c)) if known and pd.notna(price.get(c)) else None,
            "시가총액(억 원)": round(float(cap.get(c)) / 1e8, 0) if known and pd.notna(cap.get(c)) else None,
        }
        if c in ratios.index:
            q = ratios.loc[c]
            for k, label, mul in (("PER", "PER", 1), ("PBR", "PBR", 1), ("ROE", "ROE(%)", 100), ("부채비율", "부채비율(%)", 100),
                                  ("영업이익률", "영업이익률(%)", 100), ("사업연도", "재무 사업연도", 1)):
                v = q.get(k)
                row[label] = (int(v) if k == "사업연도" else round(float(v) * mul, 2)) if pd.notna(v) else None
        for label, s in ret.items():
            v = s.get(c) if known else None
            row[label] = round(float(v) * 100, 1) if v is not None and pd.notna(v) else None
        row["이유"] = r["reason"]
        rows.append(row)
    return pd.DataFrame(rows)
