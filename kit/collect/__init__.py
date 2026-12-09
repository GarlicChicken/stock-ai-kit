"""데이터 수집: 기업 가치 평가에 쓸 공개 데이터를 한곳에서 받는다.

    from kit import collect
    collect.catalog()                              # 출처 목록 (표)
    df = collect.get("us.vix")                     # 받아서 data/collected/ 에 저장하고 표로 돌려준다
    df = collect.get("kr.price.naver", code="005930")

명령: `uv run kit collect list` · `info <id>` · `get <id> [이름=값 ...]` · `check`
출처마다 '언제 알 수 있는 값인가(발표 시차)'와 '나중에 고쳐지는가'가 적혀 있다. 과거를 검증할 때는 그 시차만큼 미뤄서 쓴다.
"""

import pandas as pd

from ..console import KitError
from . import store
from .registry import GROUPS, LEVELS, REGIONS, all_sources, find


def catalog():
    rows = [{"id": s.id, "이름": s.name, "분류": GROUPS[s.group], "지역": REGIONS[s.region], "단위": LEVELS[s.level],
             "주기": s.freq, "시작": s.start, "키": s.key or "없음", "상태": s.status, "제공": s.provider}
            for s in all_sources()]
    return pd.DataFrame(rows)


def get(source_id, save=True, **params):
    """출처 하나를 받는다. params는 그 출처의 선택값 (kit collect info <id> 로 확인)."""
    s = find(source_id)
    if s is None:
        raise KitError(f"없는 출처입니다: {source_id}. 'uv run kit collect list'로 목록을 확인하세요.")
    if s.fetch is None:
        raise KitError(f"{source_id}({s.name})는 목록에만 있는 출처입니다. 받는 곳: {s.url}\n     {s.note}")
    unknown = set(params) - set(s.params)
    if unknown:
        raise KitError(f"{source_id}에 없는 선택값입니다: {', '.join(sorted(unknown))}. 쓸 수 있는 값: {', '.join(s.params) or '없음'}")
    merged = {k: v[0] for k, v in s.params.items()}
    merged.update({k: v for k, v in params.items() if v is not None})
    df = s.fetch(**merged)
    if not isinstance(df, pd.DataFrame):
        raise KitError(f"{source_id}: 받은 결과가 표가 아닙니다.")
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.sort_values("date").reset_index(drop=True)
    if save:
        store.save(source_id, df, merged, s.url)
    return df
