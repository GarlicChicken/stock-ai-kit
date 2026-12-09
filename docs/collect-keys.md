# 키 준비 (데이터 수집)

`kit collect`의 출처 대부분은 키 없이 받습니다. 키가 필요한 곳은 모두 무료이고, 아래 순서대로 한 번만 준비하면 됩니다.

- 키는 **터미널에서 직접** `uv run kit keys set <키 이름>`으로 넣습니다. 값은 화면에 보이지 않고 `.env`에 저장됩니다.
- `.env`는 저장소에 올라가지 않습니다. 키는 사람마다 따로 받고, AI 대화창에 붙여 넣지 않습니다.
- 넣은 뒤 `uv run kit collect check`로 실제 호출을 확인합니다.

## 먼저 받으면 좋은 순서

| 순서 | 키 이름 | 열리는 것 | 걸리는 시간 |
|---|---|---|---|
| 1 | `DART_API_KEY` | 공시 목록 · 재무제표 · 사업보고서 주요정보 20종 · 주요사항보고서 19종 · 공시 원문 | 신청 즉시 |
| 2 | `ECOS_API_KEY` | 한국은행 통계 844개 표 (없으면 시험용 키로 10건) | 신청 즉시 |
| 3 | `DATA_GO_KR_KEY` | 공공데이터포털 API 전부 (금융위 시세 · 관세청 수출입 · 조달 · 식약처 등 준비 목록 24종) | 가입 즉시, API마다 활용신청 뒤 1~2시간 |
| 4 | `KOSIS_API_KEY` | 국가통계포털 (고용 · 산업활동 · 물가 품목별 · 인구) | 신청 즉시 |
| 5 | 나머지 | 아래 표 | 대부분 즉시 |

## 키마다 받는 순서

### `DART_API_KEY` (금융감독원 OpenDART)
1. <https://opendart.fss.or.kr> 에 들어가 [인증키 신청/관리] > [인증키 신청]
2. 메일 주소를 확인하고 사용 용도를 적어 신청합니다. 키는 바로 나옵니다(40자).
3. `uv run kit keys set DART_API_KEY`
- 한도: 하루 약 2만 건. 넘으면 오류 020이 옵니다.
- 회사 고유번호(corp_code) 없이 공시 목록을 찾으면 한 번에 3개월까지만 됩니다.

### `ECOS_API_KEY` (한국은행 경제통계시스템)
1. <https://ecos.bok.or.kr/api> > [인증키 신청]
2. 가입 뒤 신청하면 바로 나옵니다.
3. `uv run kit keys set ECOS_API_KEY`
- 키가 없으면 키트가 시험용 키(`sample`)를 써서 한 번에 10건만 받습니다. 통계표 찾기(`kr.ecos.tables`)는 키가 있어야 제대로 됩니다.

### `DATA_GO_KR_KEY` (공공데이터포털)
1. <https://www.data.go.kr> 에 가입합니다.
2. 쓸 API의 상세 화면(`https://www.data.go.kr/data/<자료 번호>/openapi.do`)에서 [활용신청]을 누릅니다. **API마다 따로** 신청합니다. 대부분 바로 승인됩니다.
3. [마이페이지] > [데이터 활용] > [Open API] > [인증키 발급현황]에서 **일반 인증키(Decoding)** 를 복사합니다.
4. `uv run kit keys set DATA_GO_KR_KEY`
- 인증키는 계정에 하나이고, 활용신청한 API에서만 통합니다.
- 흔한 막힘 세 가지:
  - 신청하고 1~2시간 안에는 "등록되지 않은 서비스키"가 올 수 있습니다. 기다렸다가 다시 합니다.
  - Encoding 키를 넣으면 같은 오류가 납니다. Decoding 키를 넣습니다.
  - "해당 서비스가 없거나 폐기됨"은 요청 주소가 바뀐 것입니다. 상세 화면의 주소를 다시 봅니다(금융위 API는 2026년에 `_V2`로 바뀌었습니다).
- 한도: 개발 계정은 API마다 하루 1만 건 안팎.
- 준비된 API 이름과 자료 번호: [출처별 받는 방법](collect-sources.md#datago)

### `KOSIS_API_KEY` (국가통계포털)
1. <https://kosis.kr/openapi> > [활용신청]
2. 가입 뒤 신청하면 바로 나옵니다.
3. `uv run kit keys set KOSIS_API_KEY`
4. 받을 통계표 화면에서 [OpenAPI] > [URL 생성]으로 주소를 만든 뒤
   `uv run kit collect get kr.kosis "url=<만든 주소>"`
- 표 번호 · 분류 코드를 짐작으로 넣으면 자주 막힙니다. 화면에서 만든 주소를 그대로 씁니다.
- 한도: 분당 200회, 한 번에 4만 칸.

### 그 밖의 무료 키

| 키 이름 | 쓰는 출처 | 받는 곳 | 없을 때 |
|---|---|---|---|
| `SEOUL_API_KEY` | `kr.seoul.subway` | <https://data.seoul.go.kr> > [인증키 신청] (일반 인증키) | 시험용 키로 5줄 |
| `ASSEMBLY_API_KEY` | `kr.assembly.bills` | <https://open.assembly.go.kr> > [OPEN API] > [인증키 발급] | 5건 |
| `KAMIS_API_KEY` · `KAMIS_API_ID` | `kr.kamis` | <https://www.kamis.or.kr> > [Open-API] > [이용신청]. 키와 신청한 아이디를 둘 다 넣습니다 | 시험용 키로 최근 1년 |
| `REB_API_KEY` | `kr.reb` | <https://www.reb.or.kr/r-one> > [Open API] > [인증키 신청] | 10건 |
| `KOBIS_API_KEY` | `kr.kobis` | <https://www.kobis.or.kr/kobisopenapi> > [키 발급/관리] | 받을 수 없음 |
| `FRED_API_KEY` | `us.fred.vintage` | <https://fred.stlouisfed.org/docs/api/api_key.html> (가입 뒤 [Request API Key]) | 받을 수 없음 (`us.fred`는 키 없이 됨) |
| `CONGRESS_API_KEY` | `us.congress.bills` | <https://api.congress.gov/sign-up/> | 공개 시험 키(DEMO_KEY)로 조금 |
| `NAVER_HUB_CLIENT_ID` · `NAVER_HUB_CLIENT_SECRET` | 네이버 뉴스 검색 (`kit.connectors.naver_news`) | 네이버 클라우드 콘솔 > NAVER API HUB > Application 등록 | 받을 수 없음 |
| `KRX_AUTH_KEY` | KRX 공식 시세 (`kit.connectors.krx`) | <https://openapi.krx.co.kr> (키 승인 + API마다 이용 신청 승인) | 받을 수 없음 |

## 목록에만 있는 출처의 키

받는 함수는 아직 없지만 요청 주소를 적어 둔 곳들입니다. 키를 받으면 [출처별 받는 방법](collect-sources.md)에 적힌 주소로 바로 부를 수 있습니다.

| 키 | 출처 | 받는 곳 | 메모 |
|---|---|---|---|
| KIPRIS Plus | `kr.kipris` 특허 | <https://plus.kipris.or.kr> | 월 1,000건 무료 |
| 식품안전나라 | `kr.foodsafety` | <https://www.foodsafetykorea.go.kr/api/main.do> | 바로 나옴 |
| FISIS | `kr.fisis` 금융회사 통계 | <https://fisis.fss.or.kr> | |
| 오피넷 | `kr.opinet` 유가 | <https://www.opinet.co.kr> | API는 최근 값 위주 |
| KOPIS | `kr.kopis` 공연 | <https://www.kopis.or.kr> | 응답 XML |
| 사람인 | `kr.jobs.saramin` 채용 | <https://oapi.saramin.co.kr> | 하루 500회 |
| 법제처 | `kr.law` | <https://open.law.go.kr> | 메일 아이디가 키 |
| 유튜브 | `kr.youtube` | 구글 클라우드 콘솔 > YouTube Data API v3 | 하루 1만 단위 |
| Census | `us.census` | <https://www.census.gov/data/developers.html> | 2026-05부터 키 필수 |
| BEA · EIA | `us.bea` · `us.eia` | 각 누리집 | 주요 계열은 `us.fred`로 키 없이 |
| Guardian | `global.guardian` | <https://open-platform.theguardian.com/access/> | 하루 500회 |
| Tiingo | `us.tiingo` | <https://www.tiingo.com> | 하루 1,000회 |
| EDINET | `jp.edinet` | 일본 금융청 EDINET | |

## 키 없이 바로 되는 것부터

```bash
uv run kit collect list --ready --no-key
```

시세(1990~) · 수급 · 회사별 직원 수 · 증권사 리포트 목록 · 미국 지표 · 원자재 · 관심도까지 60여 개가 키 없이 열립니다. 키는 필요해질 때 하나씩 준비하면 됩니다.
