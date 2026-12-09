"""출처 목록에서 설명서(docs/collect-sources.md)를 만든다. `uv run kit collect docs`."""

from ..paths import ROOT
from .registry import GROUPS, LEVELS, REGIONS, all_sources, endpoint_of, example_of


def _cell(text):
    return str(text).replace("|", "/").replace("\n", " ")


def write_sources_doc(path=None):
    from .kr_macro import DATAGO_PRESETS
    path = path or ROOT / "docs" / "collect-sources.md"
    src = all_sources()
    ready = [s for s in src if s.fetch is not None]
    out = ["# 출처별 받는 방법", "",
           "이 문서는 `uv run kit collect docs`가 출처 목록에서 만든 것입니다. 직접 고치지 말고 `kit/collect/` 안의 등록 내용을 고친 뒤 다시 만듭니다.",
           "", f"출처 {len(src)}개 (명령 한 줄로 받는 것 {len(ready)}개 · 받는 곳과 순서만 적어 둔 것 {len(src) - len(ready)}개).",
           "", "- **요청 주소**: 실제로 부르는 주소. `<...>`는 바꿔 넣는 자리, `{...}`는 선택값이 들어가는 자리입니다.",
           "- **상태**: 확인 = 적힌 날에 실제로 받아 봄 · 미확인 = 키가 없어 문서 기준 · 목록만 = 받는 함수 없이 안내만.",
           "- 키 발급 순서는 [키 준비](collect-keys.md), 조사하며 알게 된 주의점은 [조사 기록](collect-notes.md).", ""]
    out += ["## 차례", ""]
    for g, label in GROUPS.items():
        n = sum(1 for s in src if s.group == g)
        if n:
            out.append(f"- [{label}](#{g}) ({n}개)")
    out += ["- [공공데이터포털 준비 목록](#datago)", ""]
    for g, label in GROUPS.items():
        rows = sorted([s for s in src if s.group == g], key=lambda s: (s.fetch is None, s.region, s.id))
        if not rows:
            continue
        out += [f'<a id="{g}"></a>', "", f"## {label}", ""]
        for s in rows:
            out += [f"### `{s.id}` {s.name}", ""]
            out.append(f"- 상태: **{s.status}**{' (' + s.verified + ')' if s.verified else ''} · {REGIONS[s.region]} · {LEVELS[s.level]} 단위 · 주기 {s.freq} · 시작 {s.start or '-'}")
            out.append(f"- 제공: {s.provider}{'' if s.official else ' (비공식 주소)'} · 안내: <{s.url}>")
            out.append(f"- 키: {'`' + s.key + '`' if s.key else '없음'}")
            if endpoint_of(s):
                out.append(f"- 요청 주소: `{endpoint_of(s)}`")
            if s.lag:
                out.append(f"- 발표 시차: {s.lag}{' · 과거 값이 나중에 고쳐짐' if s.revises else ''}")
            elif s.revises:
                out.append("- 과거 값이 나중에 고쳐짐")
            if s.how:
                out.append(f"- 받는 순서: {s.how}")
            if example_of(s):
                out.append(f"- 바로 실행: `{example_of(s)}`")
            if s.params:
                out.append("- 선택값: " + " · ".join(f"`{k}`({_cell(v[1])}, 기본 {v[0]!r})" for k, v in s.params.items()))
            if s.terms:
                out.append(f"- 이용 조건: {s.terms}")
            if s.note:
                out.append(f"- 메모: {s.note}")
            out.append("")
    out += ['<a id="datago"></a>', "", "## 공공데이터포털 준비 목록", "",
            "`DATA_GO_KR_KEY` 하나로 받습니다. 포털에서 쓸 API마다 [활용신청]을 먼저 합니다(자료 번호로 `https://www.data.go.kr/data/<번호>/openapi.do` 를 엽니다).",
            "요청 주소는 2026-12-09 포털 상세 화면에서 읽었고, 키 없이 불러 '등록되지 않은 키' 응답이 오는 것까지 확인했습니다. 키를 넣은 실제 호출은 해 보지 못했습니다.",
            "", "```bash", "uv run kit collect get kr.datago preset=관세청_품목별국가별", 'uv run kit collect get kr.datago preset=금융위_주식시세 "query=likeSrtnCd=000660&beginBasDt=20240101"', "```", "",
            "| 이름 (preset) | 내용 | 자료 번호 | 기본 요청 변수 | 요청 주소 |", "|---|---|---|---|---|"]
    for name, (url, page, query, date_col, desc) in DATAGO_PRESETS.items():
        out.append(f"| `{name}` | {_cell(desc)} | {page} | `{query or '(상세 화면 참고)'}` | `{url}` |")
    out.append("")
    path.write_text("\n".join(out), encoding="utf-8", newline="\n")
    return path
