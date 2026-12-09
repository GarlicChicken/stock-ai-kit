# 데이터 수집 (`kit.collect`)

기업 가치를 평가할 때 쓸 공개 데이터를 한곳에서 찾고 받는 도구입니다. 출처 228개가 목록에 있고, 그 가운데 88개는 명령 한 줄로 받습니다(키 없이 되는 것 69개). 나머지 140개는 받는 함수 없이 요청 주소와 받는 순서, 이용 조건을 적어 둔 '목록만' 출처입니다.

| 문서 | 내용 |
|---|---|
| 이 문서 | 쓰는 법, 저장 위치, 질문별로 찾기 |
| [출처별 받는 방법](collect-sources.md) | 출처 228개마다 요청 주소 · 받는 순서 · 바로 실행할 명령 · 선택값 · 이용 조건 (`kit collect docs`가 만듦) |
| [키 준비](collect-keys.md) | 키마다 받는 곳과 순서, 흔한 막힘 |
| [조사 기록](collect-notes.md) | 2026년에 바뀐 것, 과거를 얼마나 받을 수 있나, 시점 맞추기, 수집해도 되는가, 업종별로 먼저 볼 것 |

## 쓰는 법

```bash
uv run kit collect list                      # 전체 목록
uv run kit collect list --group company      # 분류로 거르기 (price · flow · filing · company · macro · sentiment · industry · commodity · text · event)
uv run kit collect list --region us          # 지역으로 거르기 (kr · us · global)
uv run kit collect list --ready --no-key     # 키 없이 바로 받을 수 있는 것만
uv run kit collect list --word 반도체         # 이름 · 메모에서 찾기
uv run kit collect info kr.nps.workplace     # 출처 하나: 요청 주소 · 받는 순서 · 선택값 · 발표 시차 · 이용 조건
uv run kit collect get kr.price.naver code=005930 start=2015-01-01
uv run kit collect check                     # 받을 수 있는 출처를 한 번씩 실제로 호출
uv run kit collect docs                      # docs/collect-sources.md 다시 만들기
```

선택값에 `&`나 빈칸이 들어가면 따옴표로 감쌉니다: `uv run kit collect get kr.datago preset=관세청_품목별국가별 "query=strtYymm=202401&endYymm=202412&hsSgn=8542"`

파이썬에서는 이렇게 씁니다(research 스크립트용. 전략 파일에서는 쓸 수 없습니다).

```python
from kit import collect

collect.catalog()                                        # 출처 목록 (표)
df = collect.get("kr.dart.report", code="005930", item="직원")
df = collect.get("us.fred", save=False)                   # 저장하지 않고 표만
```

## 받은 자료가 쌓이는 곳

- `data/collected/<출처 id>/<선택값>.parquet` : 자료. 날짜 열은 항상 `date`이고, 나머지 열은 출처마다 다릅니다.
- `data/collected/<출처 id>/_log.jsonl` : 받을 때마다 한 줄(받은 시각 · 행 수 · 기간 · 선택값).
- 이 폴더는 저장소에 올라가지 않습니다.

## 과거를 검증할 때 꼭 볼 것

출처마다 `kit collect info <id>`에 아래 세 가지가 적혀 있습니다.

| 항목 | 뜻 | 쓰는 법 |
|---|---|---|
| 발표 시차 | 기준일 뒤 언제 알 수 있는 값인가 | 그 시차만큼 미뤄서 주가와 붙입니다. 10월 통계가 11월 말에 나오면 12월부터 씁니다 |
| 과거 수정 | 이미 나온 값이 나중에 고쳐지는가 | 고쳐지는 통계는 지금 받은 과거 값이 그때 발표된 값과 다릅니다. 받은 시각 기록(`_log.jsonl`)을 남기고, 가능하면 '그때 값'을 주는 출처를 씁니다 |
| 공식 여부 | 기관이 공식으로 내주는 방식인가 | 비공식 주소는 예고 없이 막히거나 모양이 바뀝니다. 중요한 자료는 받아서 쌓아 둡니다 |

'지금 값만' 주는 출처(앱 순위 · 저장소 별 수 · 이번 주 일정 등)는 과거를 받을 수 없습니다. 주기적으로 받아 쌓아야 기록이 됩니다. 자세한 규칙은 [조사 기록](collect-notes.md)의 '시점 맞추기'에 있습니다.

상태 표시: **확인** = 실제로 받아 봄(날짜는 `info`에 표시) · **미확인** = 키가 없어 문서로만 확인 · **목록만** = 받는 함수 없이 안내만.

## 키

키 없이 되는 출처가 대부분이고, 필요한 키는 모두 무료입니다. 받는 순서는 [키 준비](collect-keys.md)에 있습니다. 먼저 받으면 좋은 것은 `DART_API_KEY`(공시 · 재무), `ECOS_API_KEY`(한국은행), `DATA_GO_KR_KEY`(공공데이터포털), `KOSIS_API_KEY`(국가통계포털)입니다.

## 공공데이터포털 API는 한 함수로

공공데이터포털의 API는 수천 개라 하나씩 함수를 만들지 않고 `kr.datago` 하나로 받습니다. 자주 쓸 24종은 이름만 넣으면 되도록 주소와 기본 조건을 미리 넣어 두었습니다.

```bash
uv run kit collect info kr.datago                               # 준비된 이름 보기
uv run kit collect get kr.datago preset=금융위_주식시세 "query=likeSrtnCd=005930&beginBasDt=20240101"
uv run kit collect get kr.datago url=<상세 화면의 요청 주소> "query=이름=값&이름=값"   # 목록에 없는 API
```

쓰기 전에 그 API의 상세 화면에서 [활용신청]을 해야 합니다. 이름 · 자료 번호 · 주소는 [출처별 받는 방법](collect-sources.md#datago)의 표에 있습니다.

## 가치 평가 질문별로 찾기


| 알고 싶은 것 | 출처 |
|---|---|
| 회사가 돈을 잘 버는가 | `kr.dart.accounts` · `kr.dart.report`(배당 · 자기주식) · `us.sec.concept`(해외 경쟁사) · `tw.revenue`(대만 월 매출) |
| 회사가 커지고 있는가 | `kr.nps.workplace`(직원 수 · 입퇴사) · `kr.dart.report item=직원` · `kr.dart.filings kind=I title=단일판매`(수주) |
| 주주에게 불리한 일이 있는가 | `kr.dart.event`(유상증자 · 전환사채 · 감자) · `kr.dart.report item=최대주주변동` |
| 시장은 어떻게 보고 있는가 | `kr.report.hankyung`(목표주가 · 의견) · `kr.flow.daum`(외국인 · 기관) · `kr.price.naver`(외국인 보유율) |
| 업황은 어떤가 | `global.comtrade`(품목별 수출) · `global.imf.commodity`(원자재) · `kr.freight.kcci`(운임) · `us.g17`(미국 생산) · `global.semi.wsts`(반도체) |
| 돈이 풀려 있는가 | `kr.flow.deposit` · `kr.flow.credit` · `kr.ecos` · `us.fred` · `us.treasury.cash` |
| 사람들의 관심은 | `alt.wiki.views` · `alt.news.google`(과거 뉴스 제목) · `alt.telegram` · `alt.steam.players` · `alt.app.rank` |
| 정책 · 사건 | `us.fedreg` · `us.spending`(미국 정부 계약) · `us.trials` · `us.fda` · `alt.kalshi`(확률) |

업종별로 먼저 볼 출처는 [조사 기록](collect-notes.md)의 '업종별로 먼저 볼 것'에 있습니다.

## 출처를 추가하려면

`kit/collect/` 아래 파일에 받는 함수를 쓰고 `@source(...)`로 등록합니다. 함수는 `date` 열이 있는 표(DataFrame)를 돌려주면 됩니다.

```python
from .registry import source
from .util import get_json

@source(id="my.source", name="이름", group="industry", region="kr", level="industry", freq="월", start="2015-01",
        provider="제공 기관", url="https://...", endpoint="https://.../api?기간={start}", lag="다음 달 말", verified="",
        how="받는 순서", terms="이용 조건", params={"start": ("", "시작일")})
def my_source(start):
    ...
```

받는 함수 없이 안내만 올릴 때는 `kit/collect/listed.py`(국내)나 `listed_global.py`(해외)에 `L(...)` 한 줄을 추가합니다. 요청 주소(`e=`), 받는 순서(`h=`), 이용 조건(`t=`)을 함께 적습니다. 고친 뒤 `uv run kit collect docs`로 문서를 다시 만듭니다.

## 지킬 것

- 출처의 이용 조건과 호출 한도를 따릅니다. 키트는 같은 출처끼리 간격을 두고 호출합니다.
- 받은 자료를 다른 사람에게 다시 나눠 줘도 되는지는 출처마다 다릅니다. 개인 연구 밖으로 내보낼 때는 그 출처의 조건을 확인합니다.
- 글쓴이 이름 · 닉네임 같은 개인 정보는 받지 않습니다. 수집을 금지한 곳(robots.txt)은 받는 함수를 만들지 않고 목록에만 적어 두었습니다.
