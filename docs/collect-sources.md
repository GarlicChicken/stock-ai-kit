# 출처별 받는 방법

이 문서는 `uv run kit collect docs`가 출처 목록에서 만든 것입니다. 직접 고치지 말고 `kit/collect/` 안의 등록 내용을 고친 뒤 다시 만듭니다.

출처 231개 (명령 한 줄로 받는 것 91개 · 받는 곳과 순서만 적어 둔 것 140개).

- **요청 주소**: 실제로 부르는 주소. `<...>`는 바꿔 넣는 자리, `{...}`는 선택값이 들어가는 자리입니다.
- **상태**: 확인 = 적힌 날에 실제로 받아 봄 · 미확인 = 키가 없어 문서 기준 · 목록만 = 받는 함수 없이 안내만.
- 키 발급 순서는 [키 준비](collect-keys.md), 조사하며 알게 된 주의점은 [조사 기록](collect-notes.md).

## 차례

- [시세 · 지수](#price) (14개)
- [수급 · 자금](#flow) (15개)
- [공시 · 재무](#filing) (12개)
- [회사 단위 (재무 밖)](#company) (31개)
- [거시 · 고용 · 물가](#macro) (42개)
- [심리 · 관심도](#sentiment) (25개)
- [산업 · 실물](#industry) (32개)
- [원자재 · 운임 · 환율](#commodity) (15개)
- [뉴스 · 커뮤니티 · 문서](#text) (23개)
- [사건 · 정책](#event) (22개)
- [공공데이터포털 준비 목록](#datago)

<a id="price"></a>

## 시세 · 지수

### `crypto.binance` 가상자산 일봉 (바이낸스, 달러 기준)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 2017-08
- 제공: Binance · 안내: <https://developers.binance.com/docs/binance-spot-api-docs/rest-api>
- 키: 없음
- 요청 주소: `https://api.binance.com/api/v3/klines`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get crypto.binance symbol=BTCUSDT days=1000`
- 선택값: `symbol`(종목, 기본 'BTCUSDT') · `days`(받을 날 수 (최대 1000), 기본 1000)
- 메모: 업비트 · 빗썸 원화 가격과 견주면 김치 프리미엄을 계산할 수 있다.

### `kr.crypto.bithumb` 가상자산 일봉 · 거래대금 (빗썸)

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 일 · 시작 2013-12
- 제공: 빗썸 · 안내: <https://apidocs.bithumb.com>
- 키: 없음
- 요청 주소: `https://api.bithumb.com/v1/candles/days`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get kr.crypto.bithumb market=KRW-BTC days=400`
- 선택값: `market`(마켓 코드, 기본 'KRW-BTC') · `days`(받을 날 수, 기본 400)
- 메모: 업비트와 응답 모양이 같다.

### `kr.crypto.upbit` 가상자산 일봉 · 거래대금

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 일 · 시작 2017-10
- 제공: 업비트 · 안내: <https://docs.upbit.com>
- 키: 없음
- 요청 주소: `https://api.upbit.com/v1/candles/days`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get kr.crypto.upbit market=KRW-BTC days=400`
- 선택값: `market`(마켓 코드 (KRW-BTC, KRW-ETH ...), 기본 'KRW-BTC') · `days`(받을 날 수, 기본 400)
- 메모: 거래대금(value)은 원. 가상자산 관련주 · 개인 투자 열기와 견줘 볼 때 쓴다. days 200개씩 나눠 받는다.

### `kr.index.naver` 국내 지수 일봉 (코스피 · 코스닥)

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 일 · 시작 1990-01
- 제공: 네이버 증권 (비공식 주소) · 안내: <https://stock.naver.com>
- 키: 없음
- 요청 주소: `https://api.stock.naver.com/chart/domestic/index/KOSPI/day?startDateTime=199001010000&endDateTime=202612310000`
- 발표 시차: 당일 장 마감 뒤
- 바로 실행: `uv run kit collect get kr.index.naver code=KOSPI`
- 선택값: `code`(KOSPI · KOSDAQ · KPI200, 기본 'KOSPI') · `start`(시작일 (예: 2020-01-01, 비우면 처음부터), 기본 '') · `end`(끝일 (비우면 오늘까지), 기본 '')

### `kr.price.fsc` 전 종목 일별 시세 · 시가총액 (금융위원회)

- 상태: **미확인** · 국내 · 회사 단위 · 주기 일 · 시작 2020-01
- 제공: 금융위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15094808/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V2/getStockPriceInfo_V2?serviceKey=<키>&resultType=json&likeSrtnCd=005930&beginBasDt=20240101`
- 발표 시차: 다음 영업일 오후 1시 이후
- 바로 실행: `uv run kit collect get kr.price.fsc`
- 선택값: `date`(하루 (예: 2024-06-28), 기본 '') · `code`(종목코드, 기본 '') · `start`(시작일, 기본 '') · `end`(끝일, 기본 '')
- 메모: date를 넣으면 그날 전 종목, code를 넣으면 그 종목의 기간. 수정주가가 아니다(액면분할 등은 직접 보정). 받은 자료를 다시 나눠 주는 것은 이용 조건을 확인한다.

### `kr.price.marcap` 전 종목 일별 시세 + 시가총액 (한 해 치)

- 상태: **확인** (2026-12-11) · 국내 · 회사 단위 · 주기 일 · 시작 1995-05
- 제공: FinanceData/marcap (개인 저장소, 한국거래소 자료) (비공식 주소) · 안내: <https://github.com/FinanceData/marcap>
- 키: 없음
- 요청 주소: `https://github.com/FinanceData/marcap/raw/master/data/marcap-{int(year`
- 발표 시차: 1~2 거래일 (올해 파일은 수시로 갱신)
- 바로 실행: `uv run kit collect get kr.price.marcap year=2025`
- 선택값: `year`(연도 (1995 ~ 올해), 기본 2025)
- 메모: 수정주가가 아니다(분할 구간 주의). 상장폐지 종목이 들어 있다. 키트의 kit data download 와 같은 원천. 2026-12-11 확인: 1995-05-02 ~ 2026-12-10. 재배포 조건이 적혀 있지 않다.

### `kr.price.naver` 종목 일봉 (수정주가 · 외국인 보유율)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 일 · 시작 1990-01
- 제공: 네이버 증권 (비공식 주소) · 안내: <https://stock.naver.com>
- 키: 없음
- 요청 주소: `https://api.stock.naver.com/chart/domestic/item/<종목코드>/day?startDateTime=199001010000&endDateTime=202612310000`
- 발표 시차: 당일 장 마감 뒤
- 바로 실행: `uv run kit collect get kr.price.naver code=005930`
- 선택값: `code`(종목코드 6자리, 기본 '005930') · `start`(시작일 (예: 2020-01-01, 비우면 처음부터), 기본 '') · `end`(끝일 (비우면 오늘까지), 기본 '')
- 메모: 수정주가. 상장폐지 종목도 코드로 받을 수 있다. foreign_rate는 외국인 보유율(%). 시가총액은 없다.

### `kr.fsc.price` 금융위 주식 · 지수 · ETF 시세

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2020-01
- 제공: 금융위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15094808/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V2/getStockPriceInfo_V2`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=금융위_주식시세' (지수: 금융위_지수시세, ETF: 금융위_ETF시세)
- 이용 조건: 개발 계정 하루 1만 건. 공공누리 4유형: 제3자 제공 · 재배포 금지.
- 메모: 다음 영업일 오후 1시 이후 갱신. 수정주가가 아니다. 주식은 kr.price.fsc 로도 받는다.

### `kr.krx.openapi` KRX 공식 일별 시세 · 지수 · ETF (31종)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2010-01
- 제공: 한국거래소 · 안내: <https://openapi.krx.co.kr>
- 키: `KRX_AUTH_KEY`
- 요청 주소: `https://data-dbg.krx.co.kr/svc/apis/sto/stk_bydd_trd?basDd=20241230 (머리말 AUTH_KEY)`
- 받는 순서: 1) openapi.krx.co.kr 가입 2) 인증키 신청 (승인 대기) 3) 쓸 API마다 [이용 신청] (또 승인) 4) 키트의 kit.connectors.krx.daily('2024-12-30') 로 받는다
- 이용 조건: 키당 하루 1만 건. 비상업 용도만, 받은 자료를 다른 사람에게 주면 안 된다. 출처 표시 의무.
- 메모: 코넥스 2013-07, ETN 2014-11부터. 투자자별 매매 · 공매도는 없다.

### `kr.price.daum` 종목 일봉 (다음 금융)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2006-08
- 제공: 다음 금융 · 안내: <https://finance.daum.net>
- 키: 없음
- 요청 주소: `https://finance.daum.net/api/charts/A005930/days?limit=5000&adjusted=true (머리말 Referer: https://finance.daum.net/)`
- 이용 조건: 비공식 주소.
- 메모: 한 번에 5000줄. 상장폐지 종목은 403. kr.price.naver 가 더 길고 상장폐지 종목도 준다.

### `kr.price.fdr_cache` 전 종목 시세 · 시가총액 묶음과 상장폐지 목록 (FinanceDataReader 캐시)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2026-03 (지수는 1990~)
- 제공: FinanceData (개인 저장소) · 안내: <https://github.com/FinanceData/fdr_krx_data_cache>
- 키: 없음
- 받는 순서: 저장소의 CSV를 그대로 받거나, 파이썬에서 FinanceDataReader 로 fdr.StockListing('KRX') · fdr.StockListing('KRX-DELISTING') 을 부른다(키트에 설치돼 있다).
- 이용 조건: 라이선스 표기가 없다. 원천이 KRX라 재배포는 하지 않는다.
- 메모: 평일 10분마다 갱신된다. 상장폐지 목록 4천여 건(1956~)이 들어 있다.

### `kr.price.yahoo` 야후 일봉 (.KS · .KQ, 해외 지수)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2000-01
- 제공: Yahoo Finance · 안내: <https://finance.yahoo.com>
- 키: 없음
- 받는 순서: 키트의 kit.connectors.world.prices('^SOX', start='2015-01-01') 로 받는다.
- 이용 조건: 비공식. 호출이 잦으면 429. 약관은 개인 용도.
- 메모: 상장폐지 종목은 404라 과거 검증에 쓰면 살아남은 종목만 남는다. 해외 지수(^SOX 1994~ 등)에 쓴다.

### `us.price.others` 그 밖의 주가 API (무료 구간 비교)

- 상태: **목록만** · 미국 · 회사 단위 · 주기 일 · 시작 -
- 제공: 여러 곳 · 안내: <https://www.alphavantage.co>
- 키: 없음
- 받는 순서: 키 없이 길게 받으려면 kit.connectors.world.prices (야후).
- 메모: Alpha Vantage: 하루 25회 · 최근 100일. Massive(옛 Polygon): 분당 5회 · 2년. Twelve Data: 하루 800회(한국 종목 없음). EODHD: 하루 20회 · 1년. Stooq: 2026-03부터 키 필요. Nasdaq Data Link: 대부분 유료.

### `us.tiingo` 미국 주식 일봉 (30년 이상)

- 상태: **목록만** · 미국 · 회사 단위 · 주기 일 · 시작 1962
- 제공: Tiingo · 안내: <https://www.tiingo.com/documentation/end-of-day>
- 키: `TIINGO_API_KEY`
- 요청 주소: `https://api.tiingo.com/tiingo/daily/AAPL/prices?startDate=2015-01-01&token=<키>`
- 이용 조건: 무료: 시간당 50회 · 하루 1,000회 · 달에 500종목. 받은 자료는 혼자만 쓴다.

<a id="flow"></a>

## 수급 · 자금

### `crypto.defillama.tvl` 디파이 예치금 (TVL, 전체 또는 체인별)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 2017
- 제공: DefiLlama · 안내: <https://defillama.com/docs/api>
- 키: 없음
- 요청 주소: `https://api.llama.fi/v2/historicalChainTvl`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get crypto.defillama.tvl`
- 선택값: `chain`(체인 이름 (예: Ethereum, 비우면 전체), 기본 '')
- 메모: 단위는 달러.

### `crypto.stablecoin` 스테이블코인 발행 잔액

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 2017-11
- 제공: DefiLlama · 안내: <https://defillama.com/docs/api>
- 키: 없음
- 요청 주소: `https://stablecoins.llama.fi/stablecoincharts/all`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get crypto.stablecoin`
- 메모: 가상자산 시장으로 들어온 돈의 대용 지표. 단위는 달러.

### `kr.flow.credit` 신용공여 잔고 (신용융자 · 대주)

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 일 · 시작 2000-01
- 제공: 금융투자협회 종합통계 · 안내: <https://freesis.kofia.or.kr>
- 키: 없음
- 요청 주소: `POST https://freesis.kofia.or.kr/meta/getMetaDataList.do (본문 JSON, OBJ_NM=STATSCU0100000070BO)`
- 발표 시차: 2영업일 뒤
- 바로 실행: `uv run kit collect get kr.flow.credit`
- 선택값: `start`(시작일 (예: 2020-01-01, 비우면 처음부터), 기본 '') · `end`(끝일 (비우면 오늘까지), 기본 '')
- 메모: 금액 단위는 백만 원. 열 이름은 원본 순서 그대로(v2부터)이며 첫 열이 신용융자 전체.

### `kr.flow.daum` 종목별 외국인 · 기관 순매수

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 일 · 시작 2022-01
- 제공: 다음 금융 (비공식 주소) · 안내: <https://finance.daum.net>
- 키: 없음
- 요청 주소: `https://finance.daum.net/api/investor/days`
- 발표 시차: 당일 저녁
- 바로 실행: `uv run kit collect get kr.flow.daum code=005930 pages=3`
- 선택값: `code`(종목코드 6자리, 기본 '005930') · `pages`(받을 쪽 수 (1쪽 = 100거래일), 기본 3)
- 메모: 순매수는 주식 수. 약 5년치만 남아 있다. pages 1개가 100거래일.

### `kr.flow.deposit` 증시 자금 (고객예탁금 · 미수금 · 반대매매)

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 일 · 시작 2000-01
- 제공: 금융투자협회 종합통계 · 안내: <https://freesis.kofia.or.kr>
- 키: 없음
- 요청 주소: `POST https://freesis.kofia.or.kr/meta/getMetaDataList.do (본문 JSON, OBJ_NM=STATSCU0100000060BO)`
- 발표 시차: 2영업일 뒤
- 바로 실행: `uv run kit collect get kr.flow.deposit`
- 선택값: `start`(시작일 (예: 2020-01-01, 비우면 처음부터), 기본 '') · `end`(끝일 (비우면 오늘까지), 기본 '')
- 메모: 금액 단위는 백만 원.

### `kr.flow.naver` 종목별 외국인 · 기관 · 개인 순매수 (과거 날짜 지정)

- 상태: **확인** (2026-12-11) · 국내 · 회사 단위 · 주기 일 · 시작 2005-01
- 제공: 네이버 증권 (비공식 주소) · 안내: <https://m.stock.naver.com>
- 키: 없음
- 요청 주소: `https://m.stock.naver.com/api/stock/005930/trend?pageSize=60&bizdate=20160415`
- 발표 시차: 당일 저녁
- 바로 실행: `uv run kit collect get kr.flow.naver code=005930`
- 선택값: `code`(종목코드 6자리, 기본 '005930') · `start`(시작일 (예: 2020-01-01, 비우면 처음부터), 기본 '') · `end`(끝일 (비우면 오늘까지), 기본 '')
- 메모: 순매수는 주식 수. 2005년 초부터 날짜를 지정해 거슬러 받는다(한 번에 60거래일). kr.flow.daum 은 2022년부터라 그 앞은 이것을 쓴다. 비공식 주소라 소량만.

### `kr.flow.naver_market` 코스피 · 코스닥 투자자별 순매수 (하루씩, 과거 날짜 지정)

- 상태: **확인** (2026-12-11) · 국내 · 시장 단위 · 주기 일 · 시작 2005-01
- 제공: 네이버 증권 (비공식 주소) · 안내: <https://m.stock.naver.com>
- 키: 없음
- 요청 주소: `https://m.stock.naver.com/api/index/KOSPI/trend?bizdate=20160415`
- 발표 시차: 당일 저녁
- 바로 실행: `uv run kit collect get kr.flow.naver_market market=KOSPI start=2016-01-01`
- 선택값: `market`(KOSPI · KOSDAQ, 기본 'KOSPI') · `start`(시작일, 기본 '2016-01-01') · `end`(끝일, 기본 '2016-01-31')
- 메모: 개인 · 외국인 · 기관 순매수(억 원). 하루에 한 번 부르므로 1년이면 약 250번이다. 쉬는 날은 0이라 뺀다. 비공식 주소라 소량만.

### `us.cot` 선물 포지션 (CFTC COT, 투기 · 상업)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 주 · 시작 1986-01
- 제공: CFTC · 안내: <https://publicreporting.cftc.gov>
- 키: 없음
- 요청 주소: `https://publicreporting.cftc.gov/resource/6dca-aqww.json`
- 발표 시차: 화요일 기준, 금요일 발표
- 바로 실행: `uv run kit collect get us.cot start=2015-01-01`
- 선택값: `market`(시장 이름에 들어 있는 글자 (영문 대문자), 기본 'E-MINI S&P 500') · `start`(시작일, 기본 '2015-01-01')
- 메모: market에 시장 이름 일부를 넣는다. 예: E-MINI S&P 500, COPPER, CRUDE OIL, KOREAN WON

### `global.etf.holdings` 해외 ETF 구성 종목 (EWY 등)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 -
- 제공: iShares · 안내: <https://www.ishares.com/us/products/239681/ishares-msci-south-korea-etf>
- 키: 없음
- 받는 순서: 상품 쪽의 'Detailed Holdings and Analytics' 를 눌러 받는다.
- 메모: 외국인이 한국을 사는 창구. 알려진 CSV 주소는 HTML 을 돌려줘 자동 수집 방법을 확인하지 못했다.

### `kr.fsc.lockup` 주식 발행 · 의무보유(보호예수) 반환 일정

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2020
- 제공: 금융위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15043423/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1160100/GetStocIssuInfoService_V3/getLockUpRetuInfo_V3`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=금융위_의무보유반환'
- 메모: 보호예수가 풀리는 날은 매도 물량이 나올 수 있는 날이다.

### `kr.krx.data` KRX 정보데이터시스템 (공매도 · 투자자별 매매 · ETF 구성 종목 · 시가총액)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 항목마다 다름
- 제공: 한국거래소 · 안내: <https://data.krx.co.kr>
- 키: 없음
- 받는 순서: 1) data.krx.co.kr 회원 가입 · 로그인 2) 통계 화면에서 조건을 넣고 조회 3) 오른쪽 위 내려받기(엑셀 · CSV). 2024-12-27부터 로그인 없이 직접 호출하면 400(LOGOUT)이 온다. 파이썬 도구 pykrx 는 KRX_ID · KRX_PW 환경 변수로 로그인해 받는다.
- 이용 조건: 자동 수집은 로그인 계정으로만 된다. 계정 약관을 따른다.
- 메모: 종목별 공매도 · 투자자별 매매 · ETF 구성 종목은 무료로는 여기에만 있다.

### `kr.nps.holdings` 국민연금 국내주식 보유 내역 (종목별 · 연말 기준)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 연 · 시작 2010년대
- 제공: 국민연금공단 (공공데이터포털) · 안내: <https://www.data.go.kr/data/3070507/fileData.do>
- 키: 없음
- 받는 순서: 주소를 열고 [다운로드] (로그인 없이 CSV).
- 메모: 한 해에 한 번, 약 9개월 늦게 나온다. 5% 넘게 가진 종목의 분기 내역은 자료 번호 15106890.

### `kr.seibro` 증권 발행 · 예탁 · 대차 · 의무보유 해제

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 항목마다 다름
- 제공: 한국예탁결제원 SEIBRO · 안내: <https://seibro.or.kr>
- 키: `DATA_GO_KR_KEY`
- 받는 순서: 화면 조회 뒤 엑셀. 예탁결제원 자료 약 30종은 data.go.kr 에서 '한국예탁결제원'으로 찾아 kr.datago url=... 로 받는다.
- 메모: 대차잔고는 공매도에 앞서 움직인다.

### `us.sec.13f` 기관 보유 종목 (13F) 분기 묶음

- 상태: **목록만** · 미국 · 회사 단위 · 주기 분기 · 시작 2013-2분기
- 제공: SEC · 안내: <https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets>
- 키: 없음
- 받는 순서: 목록 쪽에서 분기 zip을 받는다.
- 메모: 미국 상장 종목만 나온다(한국 회사는 ADR · 쿠팡). 분기 끝난 뒤 45일까지 제출.

### `us.sec.insider` 내부자 거래 (Form 3 · 4 · 5) 분기 묶음

- 상태: **목록만** · 미국 · 회사 단위 · 주기 분기 · 시작 2006-1분기
- 제공: SEC · 안내: <https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets>
- 키: 없음
- 받는 순서: 목록 쪽에서 분기 zip을 받는다.

<a id="filing"></a>

## 공시 · 재무

### `eu.esef` 유럽 상장사 연간 보고서 목록 (ESEF)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 연 · 시작 2021
- 제공: filings.xbrl.org · 안내: <https://filings.xbrl.org>
- 키: 없음
- 요청 주소: `https://filings.xbrl.org/api/filings`
- 발표 시차: 결산 뒤 4개월 안
- 바로 실행: `uv run kit collect get eu.esef country=NL count=100`
- 선택값: `country`(나라 코드, 기본 'NL') · `count`(받을 건수, 기본 100)
- 메모: country는 두 글자 코드(NL · DE · FR · SE). json 주소로 재무 수치를, report 주소로 원문을 받는다.

### `kr.dart.accounts` 재무제표 주요 계정 (여러 해)

- 상태: **확인** (2026-12-11) · 국내 · 회사 단위 · 주기 분기 · 시작 2015
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/fnlttSinglAcntAll.json?crtfc_key=<키>&corp_code=<고유번호>&bsns_year=2024&reprt_code=11011&fs_div=CFS`
- 발표 시차: available_date(정정 전 원본 접수일) 이후에만 쓴다 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get kr.dart.accounts code=005930 start_year=2015`
- 선택값: `code`(종목코드, 기본 '005930') · `start_year`(시작 연도, 기본 2015) · `end_year`(끝 연도, 기본 2025) · `report`(annual · half · q1 · q3, 기본 'annual')
- 메모: 정정이 반영된 최신 숫자다. date는 사업연도 말일, available_date는 보고서가 처음 공시된 날(정정 전 원본), revised_date는 숫자가 온 정정본의 접수일. 금융업(은행 · 보험 · 증권 · 금융지주)은 2023 사업연도부터만 있다. 2014 이전은 없어서 2015 보고서의 prev_term · prev2_term로 본다.

### `kr.dart.filings` 공시 목록 (회사 하나 또는 전체)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 수시 · 시작 1999-04
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/list.json?crtfc_key=<키>&corp_code=<고유번호>&bgn_de=20240101&end_de=20241231&pblntf_ty=A&page_count=100`
- 발표 시차: 접수일 장 마감 뒤로 본다
- 바로 실행: `uv run kit collect get kr.dart.filings code=005930 start=2024-01-01`
- 선택값: `code`(종목코드 (비우면 전체, 기간은 짧게), 기본 '005930') · `start`(시작일, 기본 '2024-01-01') · `end`(끝일, 기본 '') · `kind`(공시 유형 한 글자, 기본 '') · `title`(보고서 이름에 들어 있는 글자, 기본 '')
- 메모: date는 접수일. kind: A 정기 · B 주요사항 · C 발행 · D 지분 · I 거래소 공시(공급계약 등). title에 글자를 넣으면 보고서 이름으로 거른다(예: 단일판매).

### `us.sec.concept` 미국 상장사 재무 항목 (SEC XBRL)

- 상태: **확인** (2026-12-09) · 미국 · 회사 단위 · 주기 분기 · 시작 2009
- 제공: SEC EDGAR · 안내: <https://www.sec.gov/search-filings/edgar-application-programming-interfaces>
- 키: 없음
- 요청 주소: `https://data.sec.gov/api/xbrl/companyconcept/CIK{int(cik`
- 발표 시차: filed 열이 실제 제출일
- 바로 실행: `uv run kit collect get us.sec.concept cik=320193 concept=Revenues`
- 선택값: `cik`(SEC 회사 번호, 기본 '320193') · `concept`(us-gaap 항목 (Revenues · NetIncomeLoss · Assets ...), 기본 'Revenues')
- 메모: 해외 경쟁사 비교용. cik는 회사 번호(애플 320193 · 엔비디아 1045810 · 마이크론 723125 · 테슬라 1318605). filed(제출일) 이후에만 알 수 있는 값이다.

### `us.sec.search` 미국 공시 전문 검색 (글귀가 들어간 공시 찾기)

- 상태: **확인** (2026-12-09) · 미국 · 회사 단위 · 주기 수시 · 시작 2001
- 제공: SEC EDGAR · 안내: <https://efts.sec.gov/LATEST/search-index?q=>
- 키: 없음
- 요청 주소: `https://efts.sec.gov/LATEST/search-index`
- 발표 시차: 제출 즉시
- 바로 실행: `uv run kit collect get us.sec.search forms=10-K start=2024-01-01`
- 선택값: `query`(찾을 글귀 (따옴표로 묶으면 그대로 일치), 기본 '"Samsung Electronics"') · `forms`(공시 종류 (쉼표로 여러 개), 기본 '10-K') · `start`(시작일, 기본 '2024-01-01') · `end`(끝일, 기본 '') · `pages`(받을 쪽 수, 기본 1)
- 메모: 미국 회사의 10-K에서 한국 회사가 고객 · 공급사로 언급된 곳을 찾는다. 예: query="Samsung Electronics" forms=10-K. 한 쪽 100건.

### `jp.edinet` 일본 공시 · 재무 (EDINET · J-Quants)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 수시 · 시작 2008
- 제공: 일본 금융청 · JPX · 안내: <https://disclosure2dl.edinet-fsa.go.jp/guide/static/disclosure/WZEK0110.html>
- 키: `EDINET_API_KEY`
- 요청 주소: `https://api.edinet-fsa.go.jp/api/v2/documents.json?date=2024-12-20&type=2&Subscription-Key=<키>`
- 받는 순서: EDINET 에서 무료 키를 신청한다. J-Quants 무료 구간은 12주 늦은 자료 · 2년 · 분당 5회.
- 메모: 일본 경쟁사.

### `kr.dart.bulk` 재무제표 일괄 파일 (전 상장사, 분기별 txt)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 분기 · 시작 2015
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr/disclosureinfo/fnltt/dwld/main.do>
- 키: 없음
- 받는 순서: 1) 주소를 연다 2) 연도 · 보고서 · 재무제표 종류를 선택하고 내려받기(zip 안에 탭으로 나뉜 txt, cp949) 3) pandas.read_csv(sep='\t', encoding='cp949')
- 이용 조건: 정정이 반영된 최신본으로 덮어쓴다(2015년 파일도 나중에 다시 만들어짐). 그때 실제 발표된 숫자가 필요하면 kr.dart.filings 로 원 공시를 찾아 원문을 받는다.
- 메모: 재무상태표 · 손익계산서 · 현금흐름표 · 자본변동표가 분기마다 한 묶음. 키 없이 전 종목을 한 번에 받는 가장 쉬운 길이다.

### `kr.dart.hf` DART 재무 · 본문 묶음 (허깅페이스 dartlab-data)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 미확인
- 제공: eddmpython (개인) · 안내: <https://huggingface.co/datasets/eddmpython/dartlab-data>
- 키: 없음
- 받는 순서: 허깅페이스에서 파일을 받는다.
- 이용 조건: 태그는 CC-BY-4.0. 시작 연도와 정정 처리 방식은 확인하지 못했다.
- 메모: 약 2,700개 회사의 재무 · 사업보고서 본문을 묶어 둔 공개 자료. 본문에 접수번호가 있다.

### `kr.dart.index` 주요 재무지표 (수익성 · 안정성 · 성장성 · 활동성)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 분기 · 시작 2023-3분기
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS003>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/fnlttSinglIndx.json?crtfc_key=<키>&corp_code=<고유번호>&bsns_year=2024&reprt_code=11011&idx_cl_code=M210000`
- 메모: 2023년 3분기 이후만 있어 과거 검증에는 못 쓴다. 과거 비율은 kr.dart.accounts 로 직접 계산한다.

### `kr.dart.registration` 증권신고서 (지분 · 채무 증권, 합병, 분할)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2015 전후
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS006>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/estkRs.json?crtfc_key=<키>&corp_code=<고유번호>&bgn_de=20200101&end_de=20241231 (채무 bdRs · 합병 mgRs · 분할 dvRs)`
- 메모: 새로 찍는 주식 · 채권의 조건(발행가 · 금리 · 자금 사용 목적).

### `us.sec.bulk` 전 미국 상장사 재무제표 분기 묶음 (zip)

- 상태: **목록만** · 미국 · 회사 단위 · 주기 분기 · 시작 2009-1분기
- 제공: SEC · 안내: <https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets>
- 키: 없음
- 요청 주소: `https://www.sec.gov/files/dera/data/financial-statement-data-sets/2024q4.zip`
- 받는 순서: zip 안의 num.txt(숫자) · sub.txt(제출 정보) · tag.txt 를 탭 구분으로 읽는다.
- 이용 조건: 머리말 User-Agent 에 연락처를 적는다. 초당 10건.
- 메모: 회사 하나의 계정 하나는 us.sec.concept.

### `us.sec.edgar` EDGAR 공시 목록 · 원문 (10-K · 8-K · 20-F)

- 상태: **목록만** · 미국 · 회사 단위 · 주기 수시 · 시작 1993
- 제공: SEC · 안내: <https://www.sec.gov/search-filings/edgar-application-programming-interfaces>
- 키: 없음
- 요청 주소: `https://data.sec.gov/submissions/CIK0000320193.json`
- 받는 순서: CIK 열 자리로 회사의 제출 목록을 받고, 목록의 문서 주소로 원문을 받는다. 글귀 검색은 us.sec.search.
- 이용 조건: 머리말 User-Agent 에 연락처. 초당 10건.
- 메모: 20-F 를 내는 한국 회사(POSCO · KB · SKT 등)와 해외 경쟁사. IFRS 로 내는 회사의 숫자는 2025년 제출분에서 멈춰 있었다(2026-12 확인).

<a id="company"></a>

## 회사 단위 (재무 밖)

### `alt.steam.players` 스팀 게임 동시접속자 추이

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 월 (최근은 더 촘촘) · 시작 게임 출시일
- 제공: SteamCharts (비공식 주소) · 안내: <https://steamcharts.com>
- 키: 없음
- 요청 주소: `https://steamcharts.com/app/{appid}/chart-data.json`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get alt.steam.players appid=578080`
- 선택값: `appid`(스팀 게임 번호, 기본 '578080')
- 메모: 게임사 흥행 확인. appid는 스팀 상점 주소의 숫자 (578080 배틀그라운드 · 1599340 로스트아크 · 582660 검은사막).

### `alt.steam.reviews` 스팀 게임 리뷰 추이 (추천 · 비추천)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 월 · 시작 게임 출시일
- 제공: Steam (비공식 주소) · 안내: <https://store.steampowered.com>
- 키: 없음
- 요청 주소: `https://store.steampowered.com/appreviewhistogram/{appid}`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get alt.steam.reviews appid=578080`
- 선택값: `appid`(스팀 게임 번호, 기본 '578080')
- 메모: 신작 평판을 숫자로. up은 추천, down은 비추천 수.

### `tw.revenue` 대만 상장사 월 매출 (TSMC 등)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 월 · 시작 2002
- 제공: FinMind (대만 증권거래소 공시 정리) (비공식 주소) · 안내: <https://finmindtrade.com>
- 키: 없음
- 요청 주소: `https://api.finmindtrade.com/api/v4/data`
- 발표 시차: 다음 달 10일경 (announced 열이 실제 공시일)
- 바로 실행: `uv run kit collect get tw.revenue code=2330 start=2015-01-01`
- 선택값: `code`(대만 종목 번호, 기본 '2330') · `start`(시작일, 기본 '2015-01-01')
- 메모: 국내 반도체 실적보다 먼저 나온다. date는 공시한 달의 1일, revenue_year/month가 실제 매출 연월. 단위는 대만달러. 2330 TSMC · 2454 미디어텍 · 2317 폭스콘 · 3711 ASE.

### `tw.tpex.revenue` 대만 장외(TPEx) 상장사 월 매출 (가장 최근 달)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 월 · 시작 최신 달만
- 제공: 대만 TPEx OpenAPI · 안내: <https://www.tpex.org.tw/openapi/>
- 키: 없음
- 요청 주소: `https://www.tpex.org.tw/openapi/v1/mopsfin_t187ap05_O`
- 발표 시차: 매월 10일까지
- 바로 실행: `uv run kit collect get tw.tpex.revenue`
- 메모: 대만 중소형 반도체 · 부품사. 거래소 상장사는 tw.twse.revenue.

### `tw.twse.revenue` 대만 상장사 월 매출 (가장 최근 달, 전 종목)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 월 · 시작 최신 달만
- 제공: 대만증권거래소 OpenAPI · 안내: <https://openapi.twse.com.tw>
- 키: 없음
- 요청 주소: `https://openapi.twse.com.tw/v1/opendata/t187ap05_L`
- 발표 시차: 매월 10일까지
- 바로 실행: `uv run kit collect get tw.twse.revenue`
- 메모: 전 종목의 이번 달 매출 · 전월 대비 · 전년 대비. 한 회사의 과거는 tw.revenue.

### `kr.dart.event` 주요사항보고서 (증자 · 전환사채 · 자사주 · 합병 · 소송 등 19종)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 수시 · 시작 2015
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS005>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/<항목 API 이름>.json?crtfc_key=<키>&corp_code=<고유번호>&bgn_de=20150101&end_de=20241231 (예: piicDecsn 유상증자 · cvbdIsDecsn 전환사채)`
- 발표 시차: 접수일 장 마감 뒤로 본다
- 바로 실행: `uv run kit collect get kr.dart.event code=005930 item=자기주식취득`
- 선택값: `code`(종목코드, 기본 '005930') · `item`(항목 이름, 기본 '자기주식취득') · `start`(시작일, 기본 '2015-01-01') · `end`(끝일, 기본 '')
- 메모: item: 유상증자 · 무상증자 · 감자 · 전환사채 · 신주인수권부사채 · 교환사채 · 자기주식취득 · 자기주식처분 · 자기주식신탁체결 · 합병 · 분할 · 영업양수 · 영업양도 · 타법인주식양수 · 유형자산양수 · 소송 · 영업정지 · 부도 · 회생절차. 열 이름은 DART 원본 그대로. date는 접수번호 앞 8자리(접수일).

### `kr.dart.report` 사업보고서 주요정보 (직원 · 배당 · 최대주주 · 보수 등 20종)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 분기 · 시작 2015
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS002>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/<항목 API 이름>.json?crtfc_key=<키>&corp_code=<고유번호>&bsns_year=2024&reprt_code=11011 (예: empSttus 직원 · alotMatter 배당)`
- 발표 시차: 보고서 접수일 이후 (사업보고서는 결산 뒤 90일 안)
- 바로 실행: `uv run kit collect get kr.dart.report code=005930 item=직원`
- 선택값: `code`(종목코드, 기본 '005930') · `item`(항목 이름, 기본 '직원') · `start_year`(시작 연도, 기본 2015) · `end_year`(끝 연도, 기본 2025) · `report`(annual · half · q1 · q3, 기본 'annual')
- 메모: item: 직원 · 임원 · 배당 · 자기주식 · 최대주주 · 최대주주변동 · 소액주주 · 주식총수 · 증자감자 · 타법인출자 · 이사감사보수 · 개인별보수 · 미등기임원보수 · 감사의견 · 회사채미상환 · 단기사채미상환 · 기업어음미상환 · 채무증권발행 · 공모자금사용 · 사모자금사용. 열 이름은 DART 원본 그대로(영문 약어). date는 사업연도 말일이므로 접수일만큼 미뤄 쓴다.

### `kr.nps.months` 국민연금 사업장 자료: 받을 수 있는 달 목록

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 월 · 시작 2015-12
- 제공: 국민연금공단 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15083277/fileData.do>
- 키: 없음
- 요청 주소: `https://infuser.odcloud.kr/oas/docs?namespace=15083277/v1`
- 발표 시차: 다음 달 20일경
- 바로 실행: `uv run kit collect get kr.nps.months`

### `kr.nps.workplace` 회사별 직원 수 · 입퇴사자 (국민연금 가입 사업장)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 월 · 시작 2015-12
- 제공: 국민연금공단 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15083277/fileData.do>
- 키: 없음
- 요청 주소: `1) https://www.data.go.kr/tcs/dss/selectFileDataDownload.do?publicDataPk=15083277&publicDataDetailPk=<uddi>&fileDetailSn=1 → atchFileId 2) https://www.data.go.kr/cmm/cmm/fileDownload.do?atchFileId=<번호>&fileDetailSn=1 (머리말 Referer 필요, CSV cp949)`
- 발표 시차: 다음 달 20일경
- 바로 실행: `uv run kit collect get kr.nps.workplace name=삼성전자`
- 선택값: `name`(사업장 이름에 들어 있는 글자, 기본 '삼성전자') · `month`(연월 (예: 2024-06, 비우면 가장 최근 달), 기본 '')
- 메모: 한 달 파일이 100MB를 넘어 이름에 name이 들어간 사업장만 걸러 받는다(1~2분). 사업자번호는 앞 6자리만 있어 같은 이름의 다른 회사가 섞일 수 있으니 주소 · 업종으로 확인한다. members = 가입자 수, joined = 그달 새로 들어온 사람, left = 나간 사람, billed = 그달 고지 금액(원).

### `us.fda` FDA 의약품 승인 (신청 회사 이름으로)

- 상태: **확인** (2026-12-09) · 미국 · 회사 단위 · 주기 주 · 시작 1939
- 제공: openFDA · 안내: <https://open.fda.gov/apis/drug/drugsfda/>
- 키: 없음
- 요청 주소: `https://api.fda.gov/drug/drugsfda.json`
- 발표 시차: 승인 뒤 수 주
- 바로 실행: `uv run kit collect get us.fda sponsor=CELLTRION`
- 선택값: `sponsor`(신청 회사 이름 (영문 대문자), 기본 'CELLTRION')
- 메모: date는 각 제출 건의 처리일.

### `us.spending` 미 정부 계약 지출 (수혜 업체 이름으로)

- 상태: **확인** (2026-12-09) · 미국 · 회사 단위 · 주기 월 · 시작 2007-10
- 제공: USAspending.gov · 안내: <https://api.usaspending.gov>
- 키: 없음
- 요청 주소: `https://api.usaspending.gov/api/v2/search/spending_over_time/`
- 발표 시차: 수 주
- 바로 실행: `uv run kit collect get us.spending recipient=Hanwha start=2015-10-01`
- 선택값: `recipient`(업체 이름 (영문), 기본 'Hanwha') · `start`(시작일, 기본 '2015-10-01')
- 메모: 한국 방산 · 조선 업체의 미 정부 수주를 볼 때. 금액 단위는 달러.

### `us.trials` 임상시험 등록 (의뢰 회사 이름으로)

- 상태: **확인** (2026-12-09) · 미국 · 회사 단위 · 주기 수시 · 시작 2000
- 제공: ClinicalTrials.gov · 안내: <https://clinicaltrials.gov/data-api/api>
- 키: 없음
- 요청 주소: `https://clinicaltrials.gov/api/v2/studies`
- 발표 시차: 등록 · 수정일
- 바로 실행: `uv run kit collect get us.trials sponsor=Celltrion max_rows=200`
- 선택값: `sponsor`(의뢰 회사 이름 (영문), 기본 'Celltrion') · `max_rows`(최대 건수, 기본 200)
- 메모: 바이오 회사의 임상 단계와 시작 · 종료 예정일. date는 처음 등록한 날.

### `tw.finmind` 대만 재무 · 주가 (FinMind)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 일 · 분기 · 시작 2002 전후
- 제공: FinMind · 안내: <https://finmind.github.io>
- 키: 없음
- 요청 주소: `https://api.finmindtrade.com/api/v4/data?dataset=TaiwanStockFinancialStatements&data_id=2330&start_date=2015-01-01`
- 이용 조건: 키 없이 시간당 300회, 무료 토큰으로 600회.
- 메모: 월 매출은 tw.revenue 로 받는다. 손익계산서 · 재무상태표는 dataset 이름만 바꾼다.

### `kr.alio` 공공기관 경영 공시

- 상태: **목록만** · 국내 · 회사 단위 · 주기 분기 · 시작 2005
- 제공: 재정경제부 ALIO · 안내: <https://www.alio.go.kr>
- 키: 없음
- 받는 순서: 화면에서 기관을 검색해 항목별로 본다.
- 메모: 한전 · 가스공사 · 강원랜드 같은 상장 공기업의 인원 · 부채 · 사업.

### `kr.consensus.fnguide` 실적 추정치 (지금의 컨센서스)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 지금 값만
- 제공: FnGuide · 안내: <https://wcomp.fnguide.com>
- 키: 없음
- 받는 순서: 화면에서 종목을 검색한다.
- 이용 조건: 비공식.
- 메모: 과거 어느 날의 추정치는 주지 않는다. 그때 시장이 기대하던 숫자는 그 무렵 리포트(kr.report.hankyung)에서 찾는다.

### `kr.dart.ownership` 임원 · 주요주주 소유 보고, 대량보유(5%) 보고

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2015 전후
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS004>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/elestock.json?crtfc_key=<키>&corp_code=<회사 고유번호> (대량보유는 majorstock.json)`
- 받는 순서: 회사 고유번호는 kit.connectors.dart.corp_code('005930') 로 얻는다.
- 메모: 내부자가 사고판 기록. 회사별로만 조회되고 기간 지정은 없다.

### `kr.esg` ESG 등급

- 상태: **목록만** · 국내 · 회사 단위 · 주기 연 (10~11월) · 시작 2011
- 제공: 한국ESG기준원 · 안내: <https://www.cgs.or.kr>
- 키: 없음
- 받는 순서: 화면에서 회사 이름 · 종목코드로 조회한다. KRX ESG 포털(esg.krx.co.kr)은 robots.txt가 수집을 막는다.

### `kr.factory` 전국 등록 공장 현황 (회사 이름 · 종업원 수 · 업종)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 분기 · 시작 -
- 제공: 한국산업단지공단 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15106170/fileData.do>
- 키: 없음
- 받는 순서: 주소를 열고 파일을 받는다(로그인 없음). API는 자료 번호 15100060.
- 메모: 사업자번호는 없어 회사 이름으로 잇는다. 생산 거점과 인원을 본다.

### `kr.fisis` 금융회사별 재무 · 경영 통계

- 상태: **목록만** · 국내 · 회사 단위 · 주기 분기 · 시작 1999
- 제공: 금융감독원 금융통계정보시스템 · 안내: <https://fisis.fss.or.kr>
- 키: `FISIS_API_KEY`
- 요청 주소: `http://fisis.fss.or.kr/openapi/statisticsInfoSearch.json?auth=<키>&financeCd=<회사 코드>&listNo=<통계표>&term=Q&startBaseMm=202001&endBaseMm=202412`
- 받는 순서: fisis.fss.or.kr 에서 OpenAPI 인증키를 신청한다.
- 메모: 은행 · 보험 · 증권사를 서로 견줄 때 쓴다(자본 비율 · 연체율 · 손해율).

### `kr.fsc.corp` 기업 기본정보 · 계열회사 · 요약 재무 (금융위)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2020
- 제공: 금융위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15043184/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1160100/service/GetCorpBasicInfoService_V2/getCorpOutline_V2`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=금융위_기업개요' (계열회사: 금융위_계열회사, 재무: 금융위_요약재무)

### `kr.fsc.dividend` 배당 내역 (금융위)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2020
- 제공: 금융위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15043284/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1160100/GetStocDiviInfoService_V2/getDiviInfo_V2`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=금융위_배당'
- 이용 조건: 상업적 이용 금지 표시.

### `kr.fsc.listed` 그날의 상장 종목 목록 (법인등록번호 포함)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2020
- 제공: 금융위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15094775/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1160100/GetKrxListedInfoService_V2/getItemInfo_V2`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=금융위_상장종목'
- 메모: 종목코드와 법인등록번호를 잇는 표로 쓴다(기업집단 · 조달 자료와 연결).

### `kr.ftc.franchise` 가맹사업 정보 (브랜드별 가맹점 · 직영점 수, 평균 매출)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 연 · 시작 2010년대
- 제공: 공정거래위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15143710/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.
- 메모: 프랜차이즈 본사의 점포 수와 점포당 매출. 개점 · 폐점 15143697, 본부 재무 15143701, 창업 비용 15110265.

### `kr.ftc.group` 대기업집단 지정 · 소속 회사 · 임원 · 주주 · 내부 지분

- 상태: **목록만** · 국내 · 회사 단위 · 주기 연 (5월 1일 기준) · 시작 2009
- 제공: 공정거래위원회 기업집단포털 · 안내: <https://www.egroup.go.kr>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1130000/appnGroupSttusList/appnGroupSttusListApi`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=공정위_기업집단'. 소속 회사 · 재무 · 주주는 자료 번호 15091890 ~ 15091910 의 상세 화면에서 주소를 본다.
- 메모: 계열 구조와 총수 일가 지분. 회사는 법인등록번호로 식별한다(kr.fsc.listed 로 종목코드와 잇는다).

### `kr.g2b` 나라장터 계약 · 낙찰 · 입찰 공고

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2002
- 제공: 조달청 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15129427/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1230000/ao/CntrctInfoService/getCntrctInfoListThng`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=조달청_계약_물품' (낙찰: 조달청_낙찰_물품). 기간을 7일씩 옮겨 가며 받는다.
- 메모: 방산 · 건설 · IT 서비스 회사의 정부 매출. 계약 조회는 2026-11-10부터 한 번에 7일 이내로 줄었다. 입찰 공고는 자료 번호 15129394.

### `kr.ghg` 온실가스 배출량 · 에너지 사용량 (업체별)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 연 · 시작 2011
- 제공: 온실가스종합정보센터 · 안내: <https://www.gir.go.kr>
- 키: 없음
- 받는 순서: 명세서 주요 정보 공개 메뉴에서 엑셀을 받는다.
- 이용 조건: robots.txt가 AI 봇을 막는다. 손으로 받는다.
- 메모: 탄소 비용의 크기. 업체 이름으로만 식별된다.

### `kr.jobs.saramin` 채용 공고 수 (회사별)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 지금 올라 있는 공고만
- 제공: 사람인 · 안내: <https://oapi.saramin.co.kr>
- 키: `SARAMIN_API_KEY`
- 요청 주소: `https://oapi.saramin.co.kr/job-search?access-key=<키>&keywords=<회사 이름>&count=110`
- 받는 순서: oapi.saramin.co.kr 에서 키를 신청한다.
- 이용 조건: 하루 500회.
- 메모: 채용이 늘면 회사가 커지는 중이다. 지난 공고는 남지 않아 지금부터 매일 쌓아야 한다. 과거까지 보려면 kr.nps.workplace(입사자 수).

### `kr.kind.listed` 상장 법인 목록 (업종 · 상장일 · 결산월)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 현재
- 제공: 한국거래소 KIND · 안내: <https://kind.krx.co.kr/corpgeneral/corpList.do?method=loadInitPage>
- 키: 없음
- 요청 주소: `https://kind.krx.co.kr/corpgeneral/corpList.do?method=download&searchType=13`
- 받는 순서: 주소를 열면 xls 이름의 HTML 표가 내려온다. pandas.read_html 로 읽는다(글자 표는 euc-kr).
- 메모: 로그인 없이 엑셀로 받는다.

### `kr.kipris` 특허 · 상표 · 디자인 출원 (출원인별)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 1948
- 제공: 지식재산처 KIPRIS Plus · 안내: <https://plus.kipris.or.kr>
- 키: `KIPRIS_API_KEY`
- 요청 주소: `http://plus.kipris.or.kr/kipo-api/kipi/patUtiModInfoSearchSevice/getAdvancedSearch?applicant=<출원인>&ServiceKey=<키>`
- 받는 순서: plus.kipris.or.kr 가입 뒤 API 신청.
- 이용 조건: 월 1,000건 무료(일부 API 기준).
- 메모: 출원에서 공개까지 약 18개월 걸린다. 과거 검증에는 출원일이 아니라 공개일 기준으로 쓴다.

### `kr.ntis` 국가 연구개발 과제 (수행 기관별)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 연 · 시작 2008
- 제공: NTIS · 안내: <https://www.ntis.go.kr>
- 키: `NTIS_API_KEY`
- 받는 순서: NTIS 누리집에서 OpenAPI 키를 따로 신청한다(승인제).
- 메모: 정부 과제 수주. 누리집은 robots.txt가 막아 API로만 받는다.

### `us.patents` 미국 특허 (출원인별)

- 상태: **목록만** · 미국 · 회사 단위 · 주기 수시 · 시작 1976
- 제공: USPTO Open Data Portal · 안내: <https://data.uspto.gov>
- 키: `USPTO_API_KEY`
- 메모: PatentsView 가 2026-03-20에 이리로 옮겼고 키가 필요하다.

<a id="macro"></a>

## 거시 · 고용 · 물가

### `eu.eurostat` 유럽 통계 (Eurostat 계열 하나)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 업종 단위 · 주기 월~분기 · 시작 표마다 다름
- 제공: Eurostat · 안내: <https://ec.europa.eu/eurostat/web/main/data/database>
- 키: 없음
- 요청 주소: `https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/{flow}/{key}`
- 발표 시차: 1~2개월 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get eu.eurostat flow=sts_inpr_m key=M.PRD.C.SCA.I21.DE`
- 선택값: `flow`(표 코드, 기본 'sts_inpr_m') · `key`(조건, 기본 'M.PRD.C.SCA.I21.DE') · `start`(시작 연월, 기본 '2015-01')
- 메모: flow는 표 코드, key는 점으로 이은 조건. 예: sts_inpr_m / M.PRD.C.SCA.I21.DE (독일 제조업 생산)

### `global.bis.rate` 각국 중앙은행 정책금리 (일별)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 1946 (나라마다 다름)
- 제공: BIS · 안내: <https://data.bis.org/topics/CBPOL>
- 키: 없음
- 요청 주소: `https://stats.bis.org/api/v2/data/dataflow/BIS/WS_CBPOL/1.0/D.{country}`
- 발표 시차: 며칠
- 바로 실행: `uv run kit collect get global.bis.rate country=KR start=2000-01-01`
- 선택값: `country`(나라 코드, 기본 'KR') · `start`(시작일, 기본 '2000-01-01') · `end`(끝일, 기본 '')
- 메모: country는 두 글자 코드(KR · US · JP · XM 유로 · CN).

### `global.oecd.cli` OECD 경기선행지수 (나라별)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 월 · 시작 1960년대
- 제공: OECD · 안내: <https://data-explorer.oecd.org>
- 키: 없음
- 요청 주소: `https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI/{country}.M.LI...AA...H`
- 발표 시차: 다음 달 둘째 주 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get global.oecd.cli country=KOR start=2000-01`
- 선택값: `country`(나라 코드, 기본 'KOR') · `start`(시작 연월, 기본 '2000-01')
- 메모: 100보다 크면 추세 위. 매달 과거 값까지 다시 계산되므로 과거 검증에는 조심해서 쓴다. country는 세 글자 코드(KOR · USA · CHN · JPN · G20).

### `global.worldbank` 세계은행 국가 지표

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 연 · 시작 1960
- 제공: World Bank · 안내: <https://data.worldbank.org>
- 키: 없음
- 요청 주소: `https://api.worldbank.org/v2/country/{country}/indicator/{indicator}`
- 발표 시차: 수개월 ~ 1년 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get global.worldbank country=KOR indicator=NY.GDP.MKTP.KD.ZG`
- 선택값: `country`(국가 코드 (KOR · USA · CHN ...), 기본 'KOR') · `indicator`(지표 코드, 기본 'NY.GDP.MKTP.KD.ZG')
- 메모: indicator 예: NY.GDP.MKTP.KD.ZG(성장률) · NE.EXP.GNFS.ZS(수출 비중) · SP.POP.TOTL(인구)

### `jp.boj` 일본은행 시계열 (환율 · 단칸 등 계열 하나)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일~분기 · 시작 계열마다 다름
- 제공: 일본은행 · 안내: <https://www.stat-search.boj.or.jp>
- 키: 없음
- 요청 주소: `https://www.stat-search.boj.or.jp/api/v1/getDataCode`
- 발표 시차: 계열마다 다름
- 바로 실행: `uv run kit collect get jp.boj db=FM08 code=FXERD01`
- 선택값: `db`(자료 묶음 코드, 기본 'FM08') · `code`(계열 코드, 기본 'FXERD01') · `start`(시작 연월 YYYYMM, 기본 '202001') · `end`(끝 연월, 기본 '')
- 메모: db와 code는 일본은행 시계열 검색 화면에서 확인. 예: FM08 / FXERD01 (도쿄 달러 · 엔 9시)

### `kr.datago` 공공데이터포털 API (미리 준비한 24종 또는 주소 직접 입력)

- 상태: **미확인** · 국내 · 업종 단위 · 주기 API마다 다름 · 시작 API마다 다름
- 제공: 공공데이터포털 · 안내: <https://www.data.go.kr>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/<기관 번호>/<서비스>/<기능>?serviceKey=<키>&numOfRows=1000&pageNo=1&...`
- 받는 순서: 1) data.go.kr 가입 2) 쓸 API 상세 화면에서 [활용신청] (대부분 바로 승인) 3) 마이페이지의 일반 인증키(Decoding)를 'uv run kit keys set DATA_GO_KR_KEY'로 저장 4) 'uv run kit collect get kr.datago preset=이름'
- 바로 실행: `uv run kit collect get kr.datago rows=1000 pages=1`
- 선택값: `preset`(미리 준비한 이름 (예: 관세청_품목별국가별), 기본 '') · `url`(요청 주소 (preset 대신 직접 넣을 때), 기본 '') · `query`(요청 변수 (이름=값&이름=값, 비우면 준비된 기본값), 기본 '') · `date_col`(날짜로 쓸 열 이름 (선택), 기본 '') · `rows`(한 번에 받을 줄 수, 기본 1000) · `pages`(받을 쪽 수, 기본 1)
- 이용 조건: 개발 계정은 API마다 하루 1만 건 안팎. 재배포 조건은 API마다 다르다(금융위 시세는 제3자 제공 금지).
- 메모: preset에 준비된 이름을 넣거나, 포털에서 [활용신청]한 API의 요청 주소를 url에 넣는다. 요청 변수는 query에 '이름=값&이름=값' 꼴. 준비된 이름: 금융위_주식시세 · 금융위_지수시세 · 금융위_ETF시세 · 금융위_배당 · 금융위_상장종목 · 금융위_주식발행 · 금융위_의무보유반환 · 금융위_채권기본 · 금융위_기업개요 · 금융위_계열회사 · 금융위_요약재무 · 금투협_신용공여 · 금투협_증시자금 · 관세청_품목별국가별 · 기상청_일자료 · 교통안전공단_신규등록 · 국토부_아파트실거래 · 조달청_계약_물품 · 조달청_낙찰_물품 · 식약처_의약품허가 · 식약처_임상시험 · 공정위_기업집단 · 해수부_컨테이너 · 전력거래소_수급. 이름별 설명과 기본 요청 변수는 docs/collect-sources.md 의 '공공데이터포털 준비 목록'.

### `kr.ecos` 한국은행 통계 (금리 · 환율 · 물가 · 통화량 · 심리 · 수출입 등)

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 일 · 월 · 분기 · 연 · 시작 표마다 다름 (1960년대~)
- 제공: 한국은행 ECOS · 안내: <https://ecos.bok.or.kr/api>
- 키: `ECOS_API_KEY`
- 요청 주소: `https://ecos.bok.or.kr/api/StatisticSearch/<키>/json/kr/1/100000/<통계표>/<주기>/<시작>/<끝>/<항목>`
- 발표 시차: 월간은 다음 달, 분기는 다음 분기에 발표. 기준일 그대로 쓰지 말고 한 주기 미뤄 쓴다 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get kr.ecos name=기준금리 start=2015-01-01`
- 선택값: `name`(자주 쓰는 이름 (코드를 직접 넣을 때는 비움), 기본 '기준금리') · `stat`(통계표 코드, 기본 '') · `freq`(D · M · Q · A, 기본 '') · `item`(항목 코드 (여러 개면 / 로 구분), 기본 '') · `start`(시작일, 기본 '2015-01-01') · `end`(끝일, 기본 '')
- 메모: name에 자주 쓰는 이름(기준금리 · 국고채3년 · 국고채10년 · 원달러환율 · 소비자물가 · M2 · 뉴스심리지수)을 넣거나, stat · freq · item 코드를 직접 넣는다. 코드는 kr.ecos.tables · kr.ecos.items 로 찾는다. 키가 없으면 시험용 키로 10건만 온다.

### `kr.ecos.items` 한국은행 통계표의 항목 코드

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 목록 · 시작 -
- 제공: 한국은행 ECOS · 안내: <https://ecos.bok.or.kr/api>
- 키: `ECOS_API_KEY`
- 요청 주소: `https://ecos.bok.or.kr/api/StatisticItemList/<키>/json/kr/1/10000/<통계표>`
- 바로 실행: `uv run kit collect get kr.ecos.items stat=722Y001`
- 선택값: `stat`(통계표 코드, 기본 '722Y001')
- 메모: 항목마다 자료가 있는 기간(START_TIME ~ END_TIME)이 같이 나온다.

### `kr.ecos.keystats` 한국은행 100대 통계지표 (최근 값)

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 수시 · 시작 최근 값만
- 제공: 한국은행 ECOS · 안내: <https://ecos.bok.or.kr/api>
- 키: `ECOS_API_KEY`
- 요청 주소: `https://ecos.bok.or.kr/api/KeyStatisticList/<키>/json/kr/1/100`
- 바로 실행: `uv run kit collect get kr.ecos.keystats`
- 메모: 과거 값이 아니라 지금 값이다. 매일 받아 쌓으면 그날 알 수 있던 값의 기록이 된다.

### `kr.ecos.tables` 한국은행 통계표 찾기

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 목록 · 시작 -
- 제공: 한국은행 ECOS · 안내: <https://ecos.bok.or.kr/api>
- 키: `ECOS_API_KEY`
- 요청 주소: `https://ecos.bok.or.kr/api/StatisticTableList/<키>/json/kr/1/10000`
- 바로 실행: `uv run kit collect get kr.ecos.tables keyword=심리`
- 선택값: `keyword`(통계표 이름에 들어 있는 글자, 기본 '심리')
- 메모: 이름에 keyword가 들어간 통계표 코드를 돌려준다. 내 키가 있어야 전체 목록에서 찾는다.

### `kr.kosis` 국가통계포털 통계표 (고용 · 산업활동 · 인구 · 소매판매 등)

- 상태: **미확인** · 국내 · 업종 단위 · 주기 표마다 다름 · 시작 표마다 다름
- 제공: 국가데이터처 KOSIS · 안내: <https://kosis.kr/openapi>
- 키: `KOSIS_API_KEY`
- 요청 주소: `https://kosis.kr/openapi/Param/statisticsParameterData.do?method=getList&apiKey=<키>&format=json&jsonVD=Y&orgId=<기관>&tblId=<표>&...`
- 발표 시차: 월간은 다음 달 말, 분기는 다음 분기 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get kr.kosis`
- 선택값: `url`(URL 생성 화면에서 만든 주소, 기본 '') · `start`(시작일 (선택), 기본 '') · `end`(끝일 (선택), 기본 '')
- 메모: KOSIS 누리집 [개발가이드 > 통계자료 > URL 생성]에서 표를 선택해 만든 주소를 url에 넣는다(주소 안의 apiKey 값은 지워도 된다). 표 ID와 항목 코드는 사람이 화면에서 선택하는 편이 빠르다.

### `us.bls` 미국 고용 · 물가 (노동통계국 계열 하나)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 월 · 시작 계열마다 다름
- 제공: BLS · 안내: <https://www.bls.gov/developers/>
- 키: 없음
- 요청 주소: `https://api.bls.gov/publicAPI/v1/timeseries/data/`
- 발표 시차: 다음 달 1~2주 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get us.bls series=CES0000000001 start_year=2017`
- 선택값: `series`(BLS 계열 코드, 기본 'CES0000000001') · `start_year`(시작 연도, 기본 2017) · `end_year`(끝 연도, 기본 2026)
- 메모: 키 없이 한 번에 10년까지. 예: CES0000000001(비농업 고용) · LNS14000000(실업률) · CUUR0000SA0(CPI) · JTS000000000000000JOL(구인)

### `us.claims` 미국 주간 실업수당 청구 (전국 합계)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 주 · 시작 1986-02
- 제공: U.S. Department of Labor · 안내: <https://oui.doleta.gov/unemploy/claims.asp>
- 키: 없음
- 요청 주소: `https://oui.doleta.gov/unemploy/csv/ar539.csv`
- 발표 시차: 약 2주 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get us.claims start=2015-01-01`
- 선택값: `start`(시작일, 기본 '2015-01-01') · `end`(끝일, 기본 '')
- 메모: 주별 원자료(13MB)를 받아 전국 합계를 낸다. 계절조정 전 값이다. 계절조정 값은 us.fred series=ICSA.

### `us.fred` 미국 경제지표 (FRED 계열 하나)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 일~월 · 시작 계열마다 다름 (10년 금리는 1962)
- 제공: 세인트루이스 연준 FRED · 안내: <https://fred.stlouisfed.org>
- 키: 없음
- 요청 주소: `https://fred.stlouisfed.org/graph/fredgraph.csv`
- 발표 시차: 계열마다 다름 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get us.fred series=미국10년금리`
- 선택값: `series`(FRED 코드 또는 이름: 미국10년금리 · 장단기금리차 · 하이일드스프레드 · 원달러 · 달러인덱스 · WTI · 구리 · VIX · 금융여건 · 실업수당청구 · 비농업고용 · 실업률 · 소비자물가 · 산업생산 · 반도체생산 · 소매판매 · 자동차판매 · 소비자심리 · GDPNow · 한국선행지수 · 연준자산, 기본 '미국10년금리') · `start`(시작일 (비우면 처음부터), 기본 '') · `end`(끝일 (비우면 최신까지), 기본 '')
- 메모: series에 FRED 코드나 자주 쓰는 이름(kit collect info us.fred 참고)을 넣는다. 값은 지금 기준 최신값이라 발표 당시 값과 다를 수 있다.

### `us.fred.vintage` 미국 지표의 '그때 발표된 값' (ALFRED)

- 상태: **미확인** · 미국 · 시장 단위 · 주기 계열마다 다름 · 시작 계열마다 다름
- 제공: 세인트루이스 연준 FRED API · 안내: <https://fred.stlouisfed.org/docs/api/fred/series_observations.html>
- 키: `FRED_API_KEY`
- 요청 주소: `https://api.stlouisfed.org/fred/series/observations`
- 발표 시차: 발표 즉시
- 바로 실행: `uv run kit collect get us.fred.vintage series=GDP start=2015-01-01`
- 선택값: `series`(계열 코드, 기본 'GDP') · `asof`(기준일 (비우면 오늘 알려진 값), 기본 '') · `start`(시작일, 기본 '2015-01-01')
- 메모: asof 날짜에 알려져 있던 값을 준다. 나중에 고쳐진 값으로 과거를 검증하는 잘못을 피한다. 키는 가입 뒤 바로 나온다.

### `us.nfci` 미국 금융여건지수 (NFCI)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 주 · 시작 1971-01
- 제공: 시카고 연준 · 안내: <https://www.chicagofed.org/research/data/nfci/current-data>
- 키: 없음
- 요청 주소: `https://www.chicagofed.org/-/media/publications/nfci/nfci-data-series-csv.csv`
- 발표 시차: 다음 주 수요일 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get us.nfci`
- 선택값: `start`(시작일, 기본 '') · `end`(끝일, 기본 '')
- 메모: 0보다 크면 평균보다 빡빡한 금융 여건. 값이 매주 전체 다시 계산된다. 이 CSV 는 2026-04 에서 멈춰 있었다(2026-12 확인). 최신 값은 us.fred series=NFCI.

### `us.treasury.cash` 미국 재무부 현금 잔고 (TGA)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 일 · 시작 2005-10
- 제공: U.S. Treasury Fiscal Data · 안내: <https://fiscaldata.treasury.gov/datasets/daily-treasury-statement/>
- 키: 없음
- 요청 주소: `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/operating_cash_balance`
- 발표 시차: 다음 영업일
- 바로 실행: `uv run kit collect get us.treasury.cash start=2022-01-01`
- 선택값: `start`(시작일, 기본 '2022-01-01') · `end`(끝일, 기본 '')
- 메모: 시중 유동성을 볼 때 쓴다. account 열에 기초 잔고 · 마감 잔고 · 입금 · 출금이 줄로 나뉘어 있다. 단위는 백만 달러.

### `cn.nbs` 중국 PMI · 산업생산 · 소매판매 · 수출입

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 1990년대
- 제공: 중국 국가통계국 · 해관 · 안내: <https://data.stats.gov.cn>
- 키: 없음
- 받는 순서: 파이썬 도구 akshare 로 받는다(uv add akshare). 예: ak.macro_china_pmi(). 거의 매일 새 판이 나오니 버전을 고정한다. 함수별 동작은 받아 보지 않았다.
- 이용 조건: akshare 는 MIT. 원 출처의 조건은 따로다.
- 메모: 원 누리집은 해외에서 403이다. 화학 · 철강 · 화장품 · 2차전지와 엮는다.

### `global.cds` 국가 부도 위험 (CDS 프리미엄)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 -
- 제공: 여러 곳 · 안내: <https://www.worldgovernmentbonds.com/cds-historical-data/south-korea/5-years/>
- 키: 없음
- 받는 순서: 화면을 참고한다(약관은 확인하지 못했다).
- 메모: 공식 무료 출처가 없다.

### `global.dbnomics` DBnomics (80여 기관 통계를 한 형식으로)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 계열마다 다름 · 시작 계열마다 다름
- 제공: DBnomics · 안내: <https://db.nomics.world>
- 키: 없음
- 요청 주소: `https://api.db.nomics.world/v22/series/<기관>/<자료>/<계열>?observations=1`
- 이용 조건: API 쪽 robots.txt는 '크롤 대상이 아닌 데이터 서비스'라고 적고 전체를 막아 두었다.
- 메모: 기관마다 갱신이 멈춘 곳이 있다(ISM 2025-12, IMF 원자재 2025-06, 중국 통계 2026-06). 최신값은 원 출처에서 받는다.

### `global.imf` IMF 통계 (새 주소)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 월 · 분기 · 시작 계열마다 다름
- 제공: IMF · 안내: <https://data.imf.org>
- 키: 없음
- 요청 주소: `https://api.imf.org/external/sdmx/2.1/data/IMF.RES,PCPS/<계열 키> (응답 XML)`
- 메모: 옛 주소(dataservices.imf.org)는 없어졌다. 원자재 가격은 global.imf.commodity 로 받는다.

### `global.wto` WTO 무역 통계 · 무역구제 조치

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 연 · 분기 · 시작 -
- 제공: WTO · 안내: <https://apiportal.wto.org>
- 키: `WTO_API_KEY`
- 받는 순서: 포털에서 무료 키를 신청한다.
- 메모: 반덤핑 · 상계관세 같은 조치의 날짜.

### `jp.estat` 일본 정부 통계 · 무역 통계

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 -
- 제공: e-Stat · 안내: <https://www.e-stat.go.jp/api/>
- 키: `ESTAT_APP_ID`
- 받는 순서: e-Stat 에서 무료 appId 를 신청한다.
- 메모: 소재 · 장비의 대일 무역.

### `tw.exports` 대만 수출 주문

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 1980년대
- 제공: 대만 경제부 통계처 · 안내: <https://www.moea.gov.tw/Mns/dos/>
- 키: 없음
- 받는 순서: 통계처 화면에서 엑셀을 받는다.
- 메모: IT 전반을 앞서 보여 준다(다음 달 20일쯤).

### `kr.crefia` 카드 승인 실적

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 분기 · 시작 -
- 제공: 여신금융협회 · 안내: <https://www.crefia.or.kr>
- 키: 없음
- 받는 순서: 보도자료 첨부를 본다. 빠른 대안은 kr.nowcast 의 주간 카드 이용 금액.
- 메모: 업종별 카드 승인액. 소비 흐름.

### `kr.customs.prelim` 수출입 현황 잠정치 (1~10일 · 1~20일 · 월간)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 3회 · 시작 게시판에 있는 만큼
- 제공: 관세청 보도자료 · 안내: <https://www.customs.go.kr/kcs/na/ntt/selectNttList.do?mi=2891&bbsId=1362>
- 키: 없음
- 받는 순서: 게시판에서 '수출입 현황' 글을 열어 첨부(hwpx · pdf)의 품목별 표를 읽는다. 글이 올라온 날이 곧 '알 수 있게 된 날'이다.
- 메모: 한 달에 세 번(11일 · 21일 · 다음 달 1일) 나와 반도체 주가와 바로 맞대 볼 수 있다. API · 파일은 없고 보도자료 첨부뿐이다.

### `kr.customs.trade` 수출입 실적 (HS 품목 · 나라별, 월)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2000 (API 예시는 2016~)
- 제공: 관세청 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15100475/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1220000/nitemtrade/getNitemtradeList?strtYymm=202401&endYymm=202412&hsSgn=8542&cntyCd=US`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=관세청_품목별국가별 "query=strtYymm=202401&endYymm=202412&hsSgn=8542"' (& 가 들어가면 큰따옴표로 묶는다)
- 이용 조건: 하루 1만 건. 응답은 XML(키트가 표로 바꾼다).
- 메모: HS 8542 반도체 · 8703 승용차 · 3304 화장품 · 1902 라면 · 8507 축전지. 한 번에 1년 이내. 해외 쪽 통계는 global.comtrade.

### `kr.ecos.codes` ECOS 주요 통계표 번호 모음

- 상태: **목록만** · 국내 · 시장 단위 · 주기 일 · 월 · 시작 표마다 다름
- 제공: 한국은행 ECOS · 안내: <https://ecos.bok.or.kr/api>
- 키: `ECOS_API_KEY`
- 받는 순서: 'uv run kit collect get kr.ecos.tables keyword=물가' 로 표를 찾고 'kr.ecos.items stat=<번호>' 로 항목 코드를 본 뒤 'kr.ecos stat=... freq=M item=...' 로 받는다. 통계표는 모두 844개.
- 메모: 받아 본 것: 시장금리 817Y002 · 기준금리 722Y001 · 환율 731Y001 · 소비자물가 901Y009 · M2 161Y005 · 뉴스심리 523Y001. 받아 보지 않은 것(다시 찾을 것): 생산자물가 404Y014 · 수출물가 402Y014 · 수입물가 401Y015 · 소비자심리 511Y002 · 기업경기 512Y · 경제심리 513Y001 · 본원통화 102Y004 · 외환보유액 732Y001 · 경상수지 301Y013.

### `kr.fsc.bond` 채권 기본정보 · 발행 통계

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2020
- 제공: 금융위원회 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15059592/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1160100/GetBondIssuInfoService_V2/getBondBasiInfo_V2`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=금융위_채권기본'
- 이용 조건: 채권발행정보는 상업적 이용 금지 표시.
- 메모: 회사가 돈을 빌리는 금리(조달 비용)를 본다.

### `kr.kofia.bond` 채권 금리 · 신용 스프레드 · CD · CP

- 상태: **목록만** · 국내 · 시장 단위 · 주기 일 · 시작 1990년대
- 제공: 금융투자협회 채권정보센터 · 안내: <https://www.kofiabond.or.kr>
- 키: 없음
- 받는 순서: 화면에서 기간을 넣고 엑셀로 받는다. 국고채 · 회사채 금리는 kr.ecos (통계표 817Y002)로도 받는다.
- 메모: 회사채 AA- 와 국고채의 차이(신용 스프레드)는 위험 선호의 온도계다.

### `kr.kosis.tables` KOSIS 주요 통계표 번호 모음

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 분기 · 시작 표마다 다름
- 제공: 국가데이터처 KOSIS · 안내: <https://kosis.kr/openapi/index/index.jsp>
- 키: `KOSIS_API_KEY`
- 요청 주소: `https://kosis.kr/openapi/Param/statisticsParameterData.do?method=getList&apiKey=<키>&format=json&jsonVD=Y&orgId=101&tblId=DT_1DA7001S&itmId=ALL&objL1=ALL&prdSe=M&newEstPrdCnt=12`
- 받는 순서: 1) kosis.kr/openapi 에서 활용신청 2) 통계표 화면에서 [OpenAPI] > URL 생성 3) 'uv run kit collect get kr.kosis url=<만든 주소>'. 표 번호나 분류 코드를 짐작으로 넣으면 자주 막히니 화면에서 만든 주소를 쓴다.
- 이용 조건: 분당 200회, 한 번에 4만 칸.
- 메모: 기관 101. 경제활동인구(취업자 · 실업률) DT_1DA7001S · 소비자물가 품목별 DT_1J22112 · 광공업 생산 DT_1JH20201 · 선행종합지수 DT_1C8015 · 동행종합지수 DT_1C8016 · 인구동향 DT_1B8000F. 번호는 화면에서 다시 확인한다(개편 때 바뀐다).

### `kr.moel.employ` 고용보험 가입자 · 구직급여 · 구인배수

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2000년대
- 제공: 고용노동부 고용행정통계 · 안내: <https://eis.work24.go.kr>
- 키: 없음
- 받는 순서: EIS 누리집에서 엑셀을 받거나, 고용노동부 보도자료 '고용행정 통계로 본 노동시장 동향' 첨부를 본다.
- 메모: 다음 달 9일쯤 나와 고용 통계 가운데 가장 빠르다. 업종별 가입자 증감으로 제조업 · 건설 경기를 확인한다.

### `kr.motie.trade` 월간 수출입 동향 (품목 · 지역별)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2016-01
- 제공: 산업통상부 보도자료 · 안내: <https://www.motir.go.kr/kor/article/ATCL3f49a5a8c>
- 키: 없음
- 받는 순서: 게시판에서 글을 열어 첨부(pdf · hwpx)를 받는다. 옛 주소 motie.go.kr 에서 옮겨 왔다.
- 메모: 매월 1일. 15대 품목 수출 증감이 한 표에 있다. 같은 게시판에 '자동차산업 동향'(월 중순), '주요 유통업체 매출 동향'(월 하순)도 올라온다.

### `kr.nowcast` 나우캐스트 (주간 카드 이용 금액 · 배달 지출 · 온라인 채용 · 인구 이동)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 주 · 시작 2020
- 제공: 국가데이터처 · 안내: <https://data.kostat.go.kr/nowcast/bigmain.do>
- 키: 없음
- 받는 순서: 주소를 열고 지표를 선택한 뒤 [원자료 다운로드].
- 메모: 월간 소매판매보다 1~2주 만에 먼저 나온다.

### `us.bea` GDP · 개인소비 · 산업별 부가가치

- 상태: **목록만** · 미국 · 업종 단위 · 주기 분기 · 월 · 시작 1947
- 제공: BEA · 안내: <https://apps.bea.gov/api/signup/>
- 키: `BEA_API_KEY`
- 요청 주소: `https://apps.bea.gov/api/data?UserID=<키>&method=GetData&datasetname=NIPA&TableName=T10101&Frequency=Q&Year=2024&ResultFormat=JSON`
- 받는 순서: 주요 계열은 us.fred 로 키 없이 받는다(GDP · PCE).

### `us.census` 소매판매 · 내구재 주문 · 주택 착공 · HS 품목별 수입

- 상태: **목록만** · 미국 · 업종 단위 · 주기 월 · 시작 1992 (무역 2013)
- 제공: U.S. Census Bureau · 안내: <https://www.census.gov/data/developers.html>
- 키: `CENSUS_API_KEY`
- 요청 주소: `https://api.census.gov/data/timeseries/intltrade/imports/hs?get=GEN_VAL_MO,CTY_NAME&COMM_LVL=HS4&I_COMMODITY=8542&CTY_CODE=5800&time=2024-12&key=<키>`
- 받는 순서: census.gov 에서 키를 신청한다(메일로 바로 옴). 주요 계열은 us.fred 로도 받는다.
- 메모: 2026-05-12부터 모든 조회에 키가 필요하다(무료). 미국이 한국에서 사 간 반도체 · 자동차 · 화장품 금액을 본다.

### `us.dallas` 댈러스 연준 제조업 조사

- 상태: **목록만** · 미국 · 업종 단위 · 주기 월 · 시작 2004
- 제공: 댈러스 연준 · 안내: <https://www.dallasfed.org/research/surveys/tmos>
- 키: 없음
- 요청 주소: `https://www.dallasfed.org/~/media/Documents/research/surveys/tmos/documents/index_sa.xls`
- 메모: 에너지 · 화학 지역의 제조업 심리.

### `us.gdpnow` GDPNow (실시간 성장률 추정)

- 상태: **목록만** · 미국 · 시장 단위 · 주기 수시 · 시작 2011
- 제공: 애틀랜타 연준 · 안내: <https://www.atlantafed.org/research-and-data/data/gdpnow>
- 키: 없음
- 받는 순서: 'uv run kit collect get us.fred series=GDPNOW' 로 받는다.
- 메모: 알려진 엑셀 주소는 모두 404가 됐다.

### `us.ism` ISM 제조업 PMI

- 상태: **목록만** · 미국 · 업종 단위 · 주기 월 · 시작 1948
- 제공: ISM · 안내: <https://www.ismworld.org>
- 키: 없음
- 받는 순서: 매달 첫 영업일 보도자료를 본다. 2주 빠른 대용: us.empire · us.philly.
- 메모: 무료로 기계가 읽을 수 있는 공식 과거 자료가 없다. DBnomics 복사본은 2025-12에서 멈췄다.

### `us.nyfed.gscpi` 공급망 압력 지수 (GSCPI)

- 상태: **목록만** · 미국 · 시장 단위 · 주기 월 · 시작 1998
- 제공: 뉴욕 연준 · 안내: <https://www.newyorkfed.org/research/policy/gscpi>
- 키: 없음
- 요청 주소: `https://www.newyorkfed.org/medialibrary/research/interactives/gscpi/downloads/gscpi_data.xlsx`
- 받는 순서: 엑셀을 받는다(이름은 xlsx 지만 옛 형식이라 읽으려면 xlrd 필요).
- 메모: 해운 · 자동차.

### `us.realtime` 미국 지표의 발표 시점별 값 묶음 (필라델피아 연준)

- 상태: **목록만** · 미국 · 시장 단위 · 주기 분기 · 시작 1965
- 제공: 필라델피아 연준 Real-Time Data Set · 안내: <https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/real-time-data-set-for-macroeconomists>
- 키: 없음
- 요청 주소: `https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/real-time-data/data-files/xlsx/routputmvqd.xlsx`
- 메모: 지표 하나가 발표 때마다 어떻게 고쳐졌는지 한 파일에 있다. 계열 하나씩은 us.fred.vintage.

### `us.treasury.fiscal` 미국 재정 자료 (국채 평균 금리 · 입찰 · 부채)

- 상태: **목록만** · 미국 · 시장 단위 · 주기 일 · 월 · 시작 1990
- 제공: U.S. Treasury Fiscal Data · 안내: <https://fiscaldata.treasury.gov/api-documentation>
- 키: 없음
- 요청 주소: `https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/avg_interest_rates?sort=-record_date`
- 메모: 현금 잔고는 us.treasury.cash.

<a id="sentiment"></a>

## 심리 · 관심도

### `alt.app.rank` 앱스토어 순위 (지금 순위)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 지금 값만 (쌓아야 이어짐)
- 제공: Apple RSS · 안내: <https://rss.marketingtools.apple.com>
- 키: 없음
- 요청 주소: `https://rss.marketingtools.apple.com/api/v2/{country}/apps/{chart}/{int(count`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get alt.app.rank country=kr chart=top-free`
- 선택값: `country`(나라 코드, 기본 'kr') · `chart`(top-free · top-paid, 기본 'top-free') · `count`(받을 개수 (최대 100), 기본 100)
- 메모: 게임 · 서비스 신작의 반응을 본다. 과거 순위는 받을 수 없어 매일 받아 쌓는다.

### `alt.github` GitHub 저장소 관심도 (별 · 포크 · 이슈, 지금 값)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 수시 · 시작 지금 값만 (쌓아야 이어짐)
- 제공: GitHub · 안내: <https://docs.github.com/rest>
- 키: 없음
- 요청 주소: `https://api.github.com/repos/{repo}`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get alt.github repo=pytorch/pytorch`
- 선택값: `repo`(소유자/저장소, 기본 'pytorch/pytorch')
- 메모: 키 없이 시간당 60회.

### `alt.npm` npm 패키지 다운로드 수

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 2015-01
- 제공: npm · 안내: <https://github.com/npm/registry/blob/main/docs/download-counts.md>
- 키: 없음
- 요청 주소: `https://api.npmjs.org/downloads/range/{s.date(`
- 발표 시차: 다음 날
- 바로 실행: `uv run kit collect get alt.npm package=react`
- 선택값: `package`(패키지 이름, 기본 'react') · `start`(시작일 (비우면 1년 전), 기본 '') · `end`(끝일, 기본 '')
- 메모: 한 번에 최대 18개월.

### `alt.pypi` 파이썬 패키지 다운로드 수

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 최근 180일
- 제공: pypistats.org · 안내: <https://pypistats.org/api>
- 키: 없음
- 요청 주소: `https://pypistats.org/api/packages/{package}/overall`
- 발표 시차: 다음 날
- 바로 실행: `uv run kit collect get alt.pypi package=torch`
- 선택값: `package`(패키지 이름, 기본 'torch')
- 메모: 개발자 도구 · AI 라이브러리의 쓰임새를 본다(예: torch, openai).

### `alt.tranco` 웹사이트 순위 추이 (도메인별)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 최근 30일 (쌓아야 이어짐)
- 제공: Tranco · 안내: <https://tranco-list.eu>
- 키: 없음
- 요청 주소: `https://tranco-list.eu/api/ranks/domain/{domain}`
- 발표 시차: 다음 날
- 바로 실행: `uv run kit collect get alt.tranco domain=naver.com`
- 선택값: `domain`(도메인, 기본 'naver.com')
- 메모: 순위가 작을수록 방문이 많다.

### `alt.wiki.views` 위키백과 문서 조회수

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 2015-07
- 제공: Wikimedia · 안내: <https://wikimedia.org/api/rest_v1/>
- 키: 없음
- 요청 주소: `https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{project}/all-access/user/{quote(article,`
- 발표 시차: 하루
- 바로 실행: `uv run kit collect get alt.wiki.views article=삼성전자 project=ko.wikipedia`
- 선택값: `article`(문서 제목, 기본 '삼성전자') · `project`(위키 종류, 기본 'ko.wikipedia') · `start`(시작일, 기본 '2015-07-01') · `end`(끝일, 기본 '')
- 메모: 관심도 대용. 대형주만 의미가 있다. project 예: ko.wikipedia · en.wikipedia, article은 문서 제목(삼성전자 · SK_Hynix).

### `crypto.blockchain` 비트코인 온체인 지표 (해시레이트 · 거래 수 · 수수료 등)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 2009
- 제공: Blockchain.com · 안내: <https://www.blockchain.com/explorer/charts>
- 키: 없음
- 요청 주소: `https://api.blockchain.info/charts/{chart}`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get crypto.blockchain chart=hash-rate`
- 선택값: `chart`(지표 이름, 기본 'hash-rate') · `start`(시작일, 기본 '') · `end`(끝일, 기본 '')
- 메모: chart: hash-rate · n-transactions · transaction-fees-usd · miners-revenue · market-price · n-unique-addresses 등.

### `global.metaculus` 예측 질문 목록 (Metaculus)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 수시 · 시작 2015
- 제공: Metaculus · 안내: <https://www.metaculus.com/api/>
- 키: 없음
- 요청 주소: `https://www.metaculus.com/api/posts/`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get global.metaculus count=50`
- 선택값: `search`(찾을 낱말, 기본 '') · `count`(받을 건수, 기본 50)
- 메모: search에 낱말을 넣어 찾는다. date는 공개된 날(한국 시간).

### `alt.kalshi` 예측 시장 (Kalshi: 금리 결정 · 물가 · 선거 확률)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 수시 · 시작 2021
- 제공: Kalshi · 안내: <https://trading-api.readme.io>
- 키: 없음
- 요청 주소: `https://api.elections.kalshi.com/trade-api/v2/markets`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get alt.kalshi series=KXFED status=open`
- 선택값: `series`(묶음 코드 (비우면 전체에서 앞쪽), 기본 'KXFED') · `status`(open · closed · settled, 기본 'open') · `pages`(받을 쪽 수 (쪽당 200건), 기본 2)
- 메모: series에 묶음 코드를 넣는다(예: KXFED 연준 금리). 가격은 센트 = 확률(%). date는 마감 시각.

### `us.empire` 뉴욕 연준 엠파이어 제조업 지수

- 상태: **확인** (2026-12-09) · 미국 · 업종 단위 · 주기 월 · 시작 2001-07
- 제공: 뉴욕 연준 · 안내: <https://www.newyorkfed.org/survey/empire/empiresurvey_overview>
- 키: 없음
- 요청 주소: `https://www.newyorkfed.org/medialibrary/media/survey/empire/data/esms_seasonallyadjusted_diffusion.csv`
- 발표 시차: 그달 15일경
- 바로 실행: `uv run kit collect get us.empire`
- 선택값: `start`(시작일 (비우면 처음부터), 기본 '') · `end`(끝일 (비우면 최신까지), 기본 '')

### `us.feargreed` CNN 공포 · 탐욕 지수

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 일 · 시작 2020-09
- 제공: CNN (비공식 주소) · 안내: <https://edition.cnn.com/markets/fear-and-greed>
- 키: 없음
- 요청 주소: `https://production.dataviz.cnn.io/index/fearandgreed/graphdata/{ymd(start`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get us.feargreed start=2020-09-01`
- 선택값: `start`(시작일, 기본 '2020-09-01')
- 메모: 0(공포) ~ 100(탐욕). 비공식 주소.

### `us.philly` 필라델피아 연준 제조업 지수

- 상태: **확인** (2026-12-09) · 미국 · 업종 단위 · 주기 월 · 시작 1968-05
- 제공: 필라델피아 연준 · 안내: <https://www.philadelphiafed.org/surveys-and-data/regional-economic-analysis/manufacturing-business-outlook-survey>
- 키: 없음
- 요청 주소: `https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/mbos/historical-data/diffusion-indexes/bos_dif.csv`
- 발표 시차: 그달 셋째 주
- 바로 실행: `uv run kit collect get us.philly`
- 선택값: `start`(시작일 (비우면 처음부터), 기본 '') · `end`(끝일 (비우면 최신까지), 기본 '')
- 메모: ISM보다 2주쯤 먼저 나온다. 열이 많다(gac = 전반 활동).

### `us.umich` 미시간대 소비자심리지수

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 월 · 시작 1952-11
- 제공: University of Michigan · 안내: <http://www.sca.isr.umich.edu/tables.html>
- 키: 없음
- 요청 주소: `http://www.sca.isr.umich.edu/files/tbmics.csv`
- 발표 시차: 당월 중순 잠정, 월말 확정 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get us.umich`
- 선택값: `start`(시작일, 기본 '') · `end`(끝일, 기본 '')

### `us.vix` VIX 변동성 지수

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 일 · 시작 1990-01
- 제공: CBOE · 안내: <https://www.cboe.com/tradable_products/vix/vix_historical_data/>
- 키: 없음
- 요청 주소: `https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv`
- 발표 시차: 미국 장 마감 뒤
- 바로 실행: `uv run kit collect get us.vix`
- 선택값: `start`(시작일 (비우면 처음부터), 기본 '') · `end`(끝일 (비우면 최신까지), 기본 '')
- 메모: 한국 t일 결정에는 미국 t-1일 값까지만 쓴다.

### `global.cloudflare` 나라 · 도메인별 인터넷 트래픽 순위

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 2022
- 제공: Cloudflare Radar · 안내: <https://developers.cloudflare.com/radar/>
- 키: `CLOUDFLARE_API_TOKEN`
- 받는 순서: 무료 토큰을 만든다. 키 없는 대안: alt.tranco.

### `global.downloads` 소프트웨어 내려받기 수 (도커 허브 · 허깅페이스)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 수시 · 시작 지금 값만
- 제공: Docker Hub · Hugging Face · 안내: <https://huggingface.co/docs/hub/api>
- 키: 없음
- 요청 주소: `https://hub.docker.com/v2/repositories/library/redis · https://huggingface.co/api/models/<모델 이름>`
- 받는 순서: 주소를 그대로 부르면 JSON 이 온다(pull_count · downloads). 과거 값이 없어 받아 쌓는다.
- 메모: AI 모델 · 개발 도구의 쓰임새. 파이썬 · npm 은 alt.pypi · alt.npm.

### `global.epu` 경제정책 불확실성 지수 (한국 포함)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 월 · 시작 1990
- 제공: policyuncertainty.com · 안내: <https://www.policyuncertainty.com/korea_monthly.html>
- 키: 없음
- 요청 주소: `https://www.policyuncertainty.com/media/Korea_Policy_Uncertainty_Data.xlsx · 미국: https://www.policyuncertainty.com/media/US_Policy_Uncertainty_Data.xlsx`
- 받는 순서: 엑셀을 받아 pandas.read_excel 로 읽는다.

### `global.gharchive` GitHub 공개 활동 기록 (시간별 묶음)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 시간 · 시작 2011-02
- 제공: GH Archive · 안내: <https://www.gharchive.org>
- 키: 없음
- 요청 주소: `https://data.gharchive.org/2024-12-01-15.json.gz`
- 이용 조건: 파일이 크다.
- 메모: 저장소 하나의 지금 값은 alt.github.

### `global.gpr` 지정학 위험 지수 (GPR)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 일 · 월 · 시작 1985 (월간 1900)
- 제공: Caldara · Iacoviello · 안내: <https://www.matteoiacoviello.com/gpr.htm>
- 키: 없음
- 요청 주소: `https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls`
- 받는 순서: 엑셀(.xls)을 받는다. 읽으려면 xlrd 가 필요하다(uv add xlrd).
- 메모: 방산 · 정유주의 테마 세기를 숫자로 본다. 한국 지수(GPRC_KOR)도 들어 있다.

### `global.polymarket` 예측 시장 확률 (Polymarket)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 수시 · 시작 2020
- 제공: Polymarket · 안내: <https://docs.polymarket.com>
- 키: 없음
- 요청 주소: `https://gamma-api.polymarket.com/markets?limit=100&closed=false`
- 메모: 질문 목록은 받아지지만 과거 가격 주소는 한국에서 451(지역 차단)이 온다. 대안: alt.kalshi.

### `global.steam.now` 스팀 지금 동시 접속자

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 실시간 · 시작 지금 값만
- 제공: Steam · 안내: <https://partner.steamgames.com/doc/webapi/ISteamUserStats>
- 키: 없음
- 요청 주소: `https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid=578080`
- 메모: 과거 추이는 alt.steam.players.

### `kr.datalab` 네이버 검색어 트렌드 · 쇼핑 인사이트

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 2016-01 (쇼핑 2017-08)
- 제공: 네이버 데이터랩 · 안내: <https://api.ncloud-docs.com/docs/naver-api-hub-search-trend>
- 키: `NAVER_HUB_CLIENT_ID`
- 요청 주소: `POST https://openapi.naver.com/v1/datalab/search (본문 JSON: startDate · endDate · timeUnit · keywordGroups)`
- 이용 조건: 주제어 5묶음, 묶음마다 검색어 20개.
- 메모: 기간 안 최댓값을 100으로 둔 상대값이라 기간을 바꾸면 숫자가 달라진다. 서로 다른 기간을 이어 붙이면 안 된다.

### `kr.trends.google` 구글 트렌드

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 주 · 시작 2004
- 제공: Google · 안내: <https://trends.google.com>
- 키: 없음
- 받는 순서: 화면에서 낱말과 기간을 넣고 CSV로 받는다.
- 이용 조건: 익명 자동 호출은 429.
- 메모: 공식 API는 승인받은 개발자만 쓰는 시험판(최근 5년). 예전 도구 pytrends 는 2025-04에 멈췄다.

### `us.aaii` 개인투자자 심리 조사 (낙관 · 비관 비율)

- 상태: **목록만** · 미국 · 시장 단위 · 주기 주 · 시작 1987
- 제공: AAII · 안내: <https://www.aaii.com/sentimentsurvey>
- 키: 없음
- 요청 주소: `https://www.aaii.com/files/surveys/sentiment.xls`
- 받는 순서: 엑셀(.xls, 약 1.3MB)을 받는다.

### `us.cboe.putcall` 풋콜 비율

- 상태: **목록만** · 미국 · 시장 단위 · 주기 일 · 시작 2003 ~ 2019-10
- 제공: CBOE · 안내: <https://www.cboe.com/us/options/market_statistics/daily/>
- 키: 없음
- 요청 주소: `https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/totalpc.csv`
- 메모: 공개 CSV는 2019-10-04에서 끝난다. 그 뒤는 화면에서 하루씩 본다.

<a id="industry"></a>

## 산업 · 실물

### `global.comtrade` 국가별 품목 수출입 (UN Comtrade 미리보기)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 2010 전후
- 제공: UN Comtrade · 안내: <https://comtradeplus.un.org>
- 키: 없음
- 요청 주소: `https://comtradeapi.un.org/public/v1/preview/C/M/HS`
- 발표 시차: 2~3개월 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get global.comtrade reporter=410 hs=8542`
- 선택값: `reporter`(보고 국가 번호, 기본 410) · `hs`(HS 코드, 기본 '8542') · `flow`(X 수출 · M 수입, 기본 'X') · `period`(연월들 (쉼표), 기본 '202501,202502,202503')
- 메모: 키 없는 미리보기라 한 달씩 받는다. reporter 410 = 한국, 842 = 미국, 156 = 중국. HS 8542 반도체 · 8703 승용차 · 3304 화장품.

### `global.semi.wsts` 세계 반도체 매출 (WSTS 월별)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 1986
- 제공: WSTS · 안내: <https://www.wsts.org/67/Historical-Billings-Report>
- 키: 없음
- 요청 주소: `https://www.wsts.org/67/Historical-Billings-Report`
- 발표 시차: 5~6주
- 바로 실행: `uv run kit collect get global.semi.wsts sheet=0`
- 선택값: `sheet`(시트 번호 (0부터), 기본 0)
- 메모: 엑셀 주소가 매달 바뀌어 안내 쪽에서 찾아 받는다. 지역별 월 매출(천 달러). sheet 0 = 그달 실제 값, 1 = 3개월 이동평균.

### `kr.kobis` 영화 일별 박스오피스 (관객 · 매출)

- 상태: **미확인** · 국내 · 회사 단위 · 주기 일 · 시작 2003-11
- 제공: 영화진흥위원회 KOBIS · 안내: <https://www.kobis.or.kr/kobisopenapi/homepg/apiservice/searchServiceInfo.do>
- 키: `KOBIS_API_KEY`
- 요청 주소: `https://www.kobis.or.kr/kobisopenapi/webservice/rest/boxoffice/searchDailyBoxOfficeList.json`
- 발표 시차: 다음 날
- 바로 실행: `uv run kit collect get kr.kobis`
- 선택값: `date`(하루 (비우면 어제), 기본 '')
- 메모: 하루에 상위 10편. 배급사 · 제작사 · 극장 주식과 엮는다. 키는 가입 뒤 바로 나온다(하루 3000회).

### `kr.reb` 부동산 통계 (매매 · 전세 가격지수, 지가, 거래량)

- 상태: **확인** (2026-12-09) · 국내 · 업종 단위 · 주기 주 · 월 · 시작 2003-11
- 제공: 한국부동산원 R-ONE · 안내: <https://www.reb.or.kr/r-one/portal/openapi/openApiDevPage.do>
- 키: `REB_API_KEY`
- 요청 주소: `https://www.reb.or.kr/r-one/openapi/SttsApiTblData.do`
- 발표 시차: 주간은 목요일, 월간은 다음 달 15일경
- 바로 실행: `uv run kit collect get kr.reb table=A_2024_00045 cycle=MM`
- 선택값: `table`(통계표 번호, 기본 'A_2024_00045') · `cycle`(MM 월 · WK 주 · YY 연, 기본 'MM') · `area`(지역 이름에 들어 있는 글자, 기본 '') · `start`(시작 (예: 202001), 기본 '') · `pages`(받을 쪽 수 (쪽당 1000건), 기본 1)
- 메모: 키가 없어도 한 번에 10건 안팎은 온다. table은 R-ONE 통계표 번호(누리집의 통계표 목록에서 확인). A_2024_00045 = 아파트 매매가격지수(월).

### `kr.seoul.subway` 서울 지하철 역별 승하차 인원

- 상태: **확인** (2026-12-09) · 국내 · 업종 단위 · 주기 일 · 시작 2015-01
- 제공: 서울 열린데이터광장 · 안내: <https://data.seoul.go.kr/dataList/OA-12914/S/1/datasetView.do>
- 키: `SEOUL_API_KEY`
- 요청 주소: `http://openapi.seoul.go.kr:8088/{key}/json/CardSubwayStatsNew/1/{end}/{d:%Y%m%d}`
- 발표 시차: 3일 뒤
- 바로 실행: `uv run kit collect get kr.seoul.subway`
- 선택값: `date`(하루 (비우면 4일 전), 기본 '') · `station`(역 이름에 들어 있는 글자 (선택), 기본 '')
- 메모: 키가 없으면 시험용 키(sample)로 하루에 5줄만 온다. 성수 · 홍대입구 같은 상권의 유동 인구를 본다.

### `us.g17` 미국 산업생산 세부 업종 (연준 G.17)

- 상태: **확인** (2026-12-09) · 미국 · 업종 단위 · 주기 월 · 시작 1919 (세부 업종은 1972)
- 제공: 연방준비제도 · 안내: <https://www.federalreserve.gov/releases/g17/>
- 키: 없음
- 요청 주소: `https://www.federalreserve.gov/releases/g17/ipdisk/ip_sa.txt`
- 발표 시차: 다음 달 중순 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get us.g17 code=G3344`
- 선택값: `code`(업종 코드, 기본 'G3344') · `start`(시작일 (비우면 처음부터), 기본 '') · `end`(끝일 (비우면 최신까지), 기본 '')
- 메모: code 예: G3344(반도체 · 전자부품) · B50001(전체) · G3361T3(자동차) · HITEK2(하이테크)

### `us.zillow` 미국 주택 가격 지수 (도시권별, Zillow)

- 상태: **확인** (2026-12-09) · 미국 · 업종 단위 · 주기 월 · 시작 2000-01
- 제공: Zillow Research · 안내: <https://www.zillow.com/research/data/>
- 키: 없음
- 요청 주소: `https://files.zillowstatic.com/research/public_csvs/zhvi/Metro_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv`
- 발표 시차: 다음 달 중순 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get us.zillow`
- 선택값: `region`(지역 이름에 들어 있는 글자, 기본 'United States')
- 메모: 가전 · 건자재 수출과 엮는다. region에 도시권 이름 일부를 넣는다(United States = 전국).

### `cn.auto` 중국 승용차 판매 · 배터리 탑재량

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 2010년대
- 제공: CPCA · CAAM (akshare 경유) · 안내: <https://akshare.akfamily.xyz>
- 키: 없음
- 받는 순서: akshare 의 자동차 · 배터리 함수로 받는다(함수 이름은 akshare 문서에서 확인).
- 메모: 2차전지 · 자동차 부품.

### `global.boxoffice` 세계 영화 흥행

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 일 · 시작 1980년대
- 제공: Box Office Mojo · 안내: <https://www.boxofficemojo.com>
- 키: 없음
- 이용 조건: robots.txt가 전체를 막는다. 화면으로만 본다. 국내는 kr.kobis.

### `global.flight` 항공기 · 선박 위치

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 실시간 · 시작 지금 값 위주
- 제공: OpenSky · aisstream · 안내: <https://opensky-network.org>
- 키: 없음
- 받는 순서: 대용: global.chokepoint (해협 통과 선박 수, 2019~).
- 메모: OpenSky 익명은 지금 상태만(하루 400 크레딧), 가입해도 1시간 전까지. 선박(aisstream.io)은 무료 키로 실시간만. 과거를 길게 무료로 주는 곳은 없다.

### `global.music` 음악 차트 (빌보드 · 스포티파이)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 주 · 일 · 시작 1958
- 제공: Billboard · Spotify · 안내: <https://github.com/mhollingshead/billboard-hot-100>
- 키: 없음
- 요청 주소: `https://raw.githubusercontent.com/mhollingshead/billboard-hot-100/main/recent.json`
- 받는 순서: 빌보드는 깃허브 묶음을 받는다. 스포티파이 차트는 로그인이 필요하다.
- 메모: 엔터주의 해외 성적.

### `global.netflix` 넷플릭스 주간 Top 10

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 주 · 시작 2021-07
- 제공: Netflix · 안내: <https://www.netflix.com/tudum/top10>
- 키: 없음
- 받는 순서: 화면 아래의 엑셀 · TSV 를 받는다.
- 이용 조건: robots.txt가 자동 수집을 막는다. 손으로 받는다.
- 메모: 콘텐츠 제작사.

### `global.steel` 세계 조강 생산

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 -
- 제공: 세계철강협회 · 안내: <https://worldsteel.org/data/>
- 키: 없음
- 받는 순서: 달마다 나오는 보도자료의 표를 본다.
- 메모: 무료는 화면 보기와 보도자료뿐이고 전체 자료는 유료다.

### `jp.jmtba` 일본 공작기계 수주

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 2000년대
- 제공: 일본공작기계공업회 · 안내: <https://www.jmtba.or.jp/statistics/>
- 키: 없음
- 받는 순서: 통계 쪽에서 속보 PDF(예: sokuhou2611.pdf)를 받는다. 표로 된 파일은 없다.
- 메모: 세계 설비 투자를 앞서 보여 준다(기계 · 로봇). 다음 달 10일쯤 속보.

### `kr.airportal` 항공 여객 · 화물 (항공사 · 노선 · 공항별)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 월 · 시작 2009
- 제공: 국토교통부 에어포털 · 안내: <https://www.airportal.go.kr/stats/transport/chartDetail.do>
- 키: 없음
- 받는 순서: 조건을 넣어 조회한 뒤 엑셀로 받는다.
- 메모: 항공사별 여객 수로 점유율을 본다.

### `kr.car.motie` 자동차산업 동향 (생산 · 내수 · 수출)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2010년대
- 제공: 산업통상부 보도자료 · 안내: <https://www.motir.go.kr/kor/article/ATCL3f49a5a8c>
- 키: 없음
- 받는 순서: 게시판에서 '자동차산업 동향' 글의 첨부를 받는다.
- 메모: 다음 달 중순. 자동차협회(KAMA) 통계는 유료 회원 전용이라 이 자료로 대신한다.

### `kr.car.newreg` 자동차 신규 등록 (연료 · 제작사 · 차종별)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 월 · 시작 -
- 제공: 한국교통안전공단 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15059401/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/B553881/newRegistlnfoService_02/getnewRegistlnfoService02`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=교통안전공단_신규등록 query=<상세 화면의 요청 변수>'
- 메모: 전기차가 전체의 몇 %인지(침투율), 제작사별 판매 대수. 다음 달 2일쯤 나온다.

### `kr.circle` 음반 판매량 · 음원 차트

- 상태: **목록만** · 국내 · 회사 단위 · 주기 주 · 월 · 시작 2010
- 제공: 써클차트 · 안내: <https://circlechart.kr/page_chart/album.circle>
- 키: 없음
- 받는 순서: 화면의 표를 본다.
- 이용 조건: 비공식. robots.txt는 /page_chart 만 허용한다.
- 메모: 엔터 4사의 컴백 성적표.

### `kr.container` 수출입 컨테이너 처리 실적

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 -
- 제공: 해양수산부 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15059131/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1192000/SsopCargContnImxprt2/Ym`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=해수부_컨테이너 query=<상세 화면의 요청 변수>'
- 메모: 항만 물동량.

### `kr.dutyfree` 면세점 매출 · 구매 인원 (내국인 · 외국인)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2010년대
- 제공: 한국면세점협회 · 안내: <https://www.kdfa.or.kr>
- 키: 없음
- 받는 순서: 산업 동향 메뉴의 표를 본다.
- 메모: 외국인 1인당 매출이 화장품주와 같이 움직인다.

### `kr.epsis` 전력 수요 · 발전량 · 계통한계가격(SMP)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 시간 · 일 · 월 · 시작 2001
- 제공: 전력거래소 EPSIS · 안내: <https://epsis.kpx.or.kr/epsisnew/selectEkmaSmpShdChart.do?menuId=040202>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/B552115/sukub5mMaxDatetime2/getSukub5mMaxDatetime2`
- 받는 순서: 화면에서 기간을 넣어 표를 받는다. 지금 수급은 'kr.datago preset=전력거래소_수급'.
- 메모: SMP는 발전 · 가스 회사의 판매 단가다. 화면에서 과거 전체를 본다. API는 지금 값 위주.

### `kr.highway` 고속도로 통행량

- 상태: **목록만** · 국내 · 업종 단위 · 주기 일 · 시작 -
- 제공: 한국도로공사 · 안내: <https://data.ex.co.kr>
- 키: `EX_API_KEY`
- 받는 순서: data.ex.co.kr 에서 무료 키를 신청한다.
- 메모: 정유 · 레저 수요.

### `kr.hira.drug` 의약품 사용량 (성분 · 지역별)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 -
- 제공: 건강보험심사평가원 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15047819/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.
- 메모: 제약사의 처방 추세.

### `kr.kopis` 공연 예매 통계

- 상태: **목록만** · 국내 · 업종 단위 · 주기 일 · 시작 2019
- 제공: 예술경영지원센터 KOPIS · 안내: <https://www.kopis.or.kr/por/cs/openapi/openApiInfo.do>
- 키: `KOPIS_API_KEY`
- 요청 주소: `http://www.kopis.or.kr/openApi/restful/boxoffice?service=<키>&ststype=day&date=20241201`
- 받는 순서: KOPIS 누리집에서 키를 신청한다. 응답은 XML.

### `kr.logistics.parcel` 택배 물동량

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2020
- 제공: 국가물류통합정보센터 · 안내: <https://www.nlic.go.kr/nlic/monthParcelFrght.action>
- 키: 없음
- 받는 순서: 주소를 열고 [엑셀] 버튼.
- 메모: 이커머스의 체력이 상자 수로 보인다.

### `kr.molit.car` 자동차 등록 대수 (시도 · 차종별)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2011-01
- 제공: 국토교통부 통계누리 · 안내: <https://stat.molit.go.kr/portal/cate/statView.do?hRsId=58>
- 키: 없음
- 받는 순서: 주소를 열고 조회한 뒤 엑셀로 받는다.

### `kr.molit.realdeal` 아파트 매매 실거래가

- 상태: **목록만** · 국내 · 업종 단위 · 주기 수시 · 시작 2006
- 제공: 국토교통부 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15126469/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade?LAWD_CD=11680&DEAL_YMD=202412`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=국토부_아파트실거래 "query=LAWD_CD=11680&DEAL_YMD=202412"' (LAWD_CD = 시군구 다섯 자리)
- 이용 조건: 응답은 XML.

### `kr.molit.unsold` 미분양 주택 (시군구 · 준공 후)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2000-12
- 제공: 국토교통부 통계누리 · 안내: <https://stat.molit.go.kr/portal/cate/statView.do?hRsId=32>
- 키: 없음
- 받는 순서: 주소를 열고 기간을 넣어 조회한 뒤 엑셀로 받는다.
- 메모: 2000년부터 있어 건설주 사이클 전체를 볼 수 있다. 준공 후 미분양이 늘면 건설사 현금이 묶인다.

### `kr.retail.motie` 주요 유통업체 매출 동향 (백화점 · 마트 · 편의점 · 온라인)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 2010년대
- 제공: 산업통상부 보도자료 · 안내: <https://www.motir.go.kr/kor/article/ATCL3f49a5a8c>
- 키: 없음
- 받는 순서: 게시판에서 '주요 유통업체 매출 동향' 글의 첨부를 받는다.
- 메모: 다음 달 25일쯤. 업태별 증감이 한 표에 있다.

### `kr.telecom` 유무선 통신 가입자 · 데이터 트래픽

- 상태: **목록만** · 국내 · 회사 단위 · 주기 월 · 시작 2010년대
- 제공: 과학기술정보통신부 · 안내: <https://www.msit.go.kr/bbs/list.do?sCode=user&mPid=74&mId=99>
- 키: 없음
- 받는 순서: 게시판에서 달마다 올라오는 엑셀을 받는다.
- 메모: 통신사별 가입자 · 5G 전환 속도.

### `kr.tour` 방한 외래 관광객 (국적 · 목적별)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 월 · 시작 1975-01
- 제공: 한국관광공사 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15105718/fileData.do>
- 키: 없음
- 받는 순서: 주소를 열고 파일을 받는다(로그인 없음). 최신 달은 datalab.visitkorea.or.kr 화면.
- 메모: 중국 · 일본 입국자는 화장품 · 카지노 · 면세 · 항공과 엮는다.

### `us.tsa` 공항 검색대 통과 인원

- 상태: **목록만** · 미국 · 업종 단위 · 주기 일 · 시작 2019
- 제공: TSA · 안내: <https://www.tsa.gov/travel/passenger-volumes>
- 키: 없음
- 요청 주소: `https://www.tsa.gov/travel/passenger-volumes (지난 해는 주소 뒤에 /2024)`
- 받는 순서: 화면의 표를 읽는다(pandas.read_html).
- 메모: 항공 · 여행 수요를 하루 단위로 본다.

<a id="commodity"></a>

## 원자재 · 운임 · 환율

### `eu.ecb.fx` ECB 기준 환율 (유로 대비)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 1999-01
- 제공: ECB · 안내: <https://data.ecb.europa.eu/help/api/overview>
- 키: 없음
- 요청 주소: `https://data-api.ecb.europa.eu/service/data/EXR/D.{currency}.EUR.SP00.A`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get eu.ecb.fx currency=KRW start=2015-01-01`
- 선택값: `currency`(통화 코드, 기본 'KRW') · `start`(시작일, 기본 '2015-01-01') · `end`(끝일, 기본 '')

### `global.chokepoint` 해협 · 운하 통과 선박 수 (수에즈 · 파나마 등)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 업종 단위 · 주기 일 · 시작 2019-01
- 제공: IMF PortWatch · 안내: <https://portwatch.imf.org>
- 키: 없음
- 요청 주소: `https://services9.arcgis.com/weJ1QsnbMYJlCHdG/arcgis/rest/services/Daily_Chokepoints_Data/FeatureServer/0/query`
- 발표 시차: 약 3일
- 바로 실행: `uv run kit collect get global.chokepoint start=2019-01-01`
- 선택값: `name`(해협 · 운하 이름 (영문), 기본 'Suez Canal') · `start`(시작일, 기본 '2019-01-01')
- 메모: 해운 운임 · 조선 발주와 견줘 볼 때. name 예: Suez Canal · Panama Canal · Bab el-Mandeb Strait · Malacca Strait · Strait of Hormuz

### `global.fx` 환율 (유럽중앙은행 기준, 통화 쌍)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 1999-01
- 제공: Frankfurter (ECB 기준환율) · 안내: <https://frankfurter.dev>
- 키: 없음
- 요청 주소: `https://api.frankfurter.dev/v1/{ymd(start`
- 발표 시차: 당일 저녁
- 바로 실행: `uv run kit collect get global.fx base=USD symbols=KRW,JPY,CNY,TWD`
- 선택값: `base`(기준 통화, 기본 'USD') · `symbols`(상대 통화들, 기본 'KRW,JPY,CNY,TWD') · `start`(시작일, 기본 '2015-01-01')

### `global.imf.commodity` 원자재 가격 (IMF, 리튬 · 니켈 · 코발트 등)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 월 · 시작 품목마다 다름 (리튬 2012-06)
- 제공: IMF Primary Commodity Prices · 안내: <https://data.imf.org>
- 키: 없음
- 요청 주소: `https://api.imf.org/external/sdmx/2.1/data/IMF.RES,PCPS/G001.{item}.USD.M`
- 발표 시차: 다음 달 초 · 중순
- 바로 실행: `uv run kit collect get global.imf.commodity item=PLITH start=2012-01`
- 선택값: `item`(품목 코드, 기본 'PLITH') · `start`(시작 연월, 기본 '2012-01')
- 메모: item 예: PLITH(리튬) · PNICK(니켈) · PCOBA(코발트) · PCOPP(구리) · PIORECR(철광석) · POILBRE(브렌트유) · PALUM(알루미늄) · PCOALAU(석탄). 달러 가격.

### `global.oni` 엘니뇨 · 라니냐 지수 (ONI)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 월 · 시작 1950
- 제공: NOAA · 안내: <https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt>
- 키: 없음
- 요청 주소: `https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt`
- 발표 시차: 다음 달 초 · 과거 값이 나중에 고쳐짐
- 바로 실행: `uv run kit collect get global.oni`
- 메모: +0.5 이상이 이어지면 엘니뇨, -0.5 이하면 라니냐. 곡물 · 식품 · 에너지 수요와 엮어 본다. date는 석 달 구간의 가운데 달.

### `kr.freight.kcci` 컨테이너 운임지수 KCCI (이번 주 · 지난주)

- 상태: **확인** (2026-12-09) · 국내 · 업종 단위 · 주기 주 · 시작 2022-11 (쌓아야 이어짐)
- 제공: 한국해양진흥공사 · 안내: <https://www.kobc.or.kr/ebz/shippinginfo/kcci/gridList.do?mId=0304000000>
- 키: 없음
- 요청 주소: `https://www.kobc.or.kr/ebz/shippinginfo/kcci/gridList.do?mId=0304000000`
- 발표 시차: 매주 월요일 오후
- 바로 실행: `uv run kit collect get kr.freight.kcci`
- 메모: 화면에는 이번 주와 지난주 값만 나온다. 매주 받아 쌓거나, 과거 전체는 공공데이터포털 파일(15131881)을 받는다.

### `kr.kamis` 농축산물 도소매 가격 (품목별 일별)

- 상태: **확인** (2026-12-09) · 국내 · 업종 단위 · 주기 일 · 시작 1996
- 제공: 한국농수산식품유통공사 KAMIS · 안내: <https://www.kamis.or.kr/customer/reference/openapi_list.do>
- 키: `KAMIS_API_KEY`
- 요청 주소: `https://www.kamis.or.kr/service/price/xml.do`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get kr.kamis item=111 category=100`
- 선택값: `item`(품목 코드, 기본 '111') · `category`(분류 코드, 기본 '100') · `kind`(품종 코드, 기본 '01') · `rank`(등급 코드 (04 상품), 기본 '04') · `retail`(01 소매 · 02 도매, 기본 '02') · `start`(시작일 (비우면 한 달 전), 기본 '') · `end`(끝일, 기본 '')
- 메모: 키가 없으면 시험용 키(test)로 최근 1년만 온다. 키는 KAMIS_API_KEY, 신청 때 쓴 아이디는 KAMIS_API_ID에 넣는다. 품목 코드: 111 쌀 · 211 배추 · 245 양파 · 411 사과 · 4301 돼지 · 9901 닭. 분류 코드는 품목 코드 앞자리 + 00 (100 식량 · 200 채소 · 400 과일 · 500 축산).

### `us.drought` 미국 가뭄 면적 비율 (주간)

- 상태: **확인** (2026-12-09) · 미국 · 업종 단위 · 주기 주 · 시작 2000-01
- 제공: U.S. Drought Monitor · 안내: <https://droughtmonitor.unl.edu/DmData/DataDownload.aspx>
- 키: 없음
- 요청 주소: `https://usdmdataservices.unl.edu/api/USStatistics/GetDroughtSeverityStatisticsByAreaPercent`
- 발표 시차: 매주 목요일
- 바로 실행: `uv run kit collect get us.drought start=2020-01-01`
- 선택값: `start`(시작일, 기본 '2020-01-01') · `end`(끝일, 기본 '')
- 메모: d0 ~ d4 는 가뭄 단계별 면적 비율(%). 곡물 가격 · 식품 원가와 엮는다.

### `global.freight` 해상 운임 (발틱 · SCFI · FBX · WCI)

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 일 · 주 · 시작 -
- 제공: 여러 곳 · 안내: <https://www.kobc.or.kr>
- 키: 없음
- 받는 순서: 대용: kr.freight.kcci (국내 지수, 주간) · 건화물 ETF BDRY (kit.connectors.world.prices('BDRY'), 2018-03~).
- 메모: 무료로 기계가 읽을 수 있는 공식 과거 자료를 찾지 못했다.

### `global.memory` D램 · 낸드 가격

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 수시 · 시작 -
- 제공: DRAMeXchange 등 · 안내: <https://www.dramexchange.com>
- 키: 없음
- 받는 순서: 대용: global.semi.wsts (월 매출) · tw.revenue (대만 메모리 회사 월 매출) · 한국 수출(kr.customs.trade).
- 메모: 현물 · 고정 거래가의 과거 자료는 유료다. 소비자가 기준 장기 자료는 dam.stanford.edu/memory-prices.html (1957~).

### `global.pinksheet` 원자재 월간 가격 (70여 종)

- 상태: **목록만** · 해외 · 국제 · 업종 단위 · 주기 월 · 시작 1960
- 제공: World Bank · 안내: <https://www.worldbank.org/en/research/commodity-markets>
- 키: 없음
- 받는 순서: 안내 쪽의 'Monthly prices' 엑셀(CMO-Historical-Data-Monthly.xlsx)을 받는다. 파일 주소가 달마다 바뀌어 옛 주소는 묵은 파일을 준다. 키 없는 대안: global.imf.commodity.
- 메모: 철광석 · 석탄 · 원유 · 천연가스 · 곡물. 철강 · 화학의 원가.

### `kr.kcci.history` 컨테이너 운임지수 KCCI 과거 전체

- 상태: **목록만** · 국내 · 업종 단위 · 주기 주 · 시작 2022-11
- 제공: 한국해양진흥공사 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15131881/fileData.do>
- 키: 없음
- 받는 순서: 주소를 열고 파일을 받는다.
- 메모: kr.freight.kcci 는 이번 주 · 지난주만 준다. 과거 전체는 이 파일.

### `kr.komis` 광물 가격 (리튬 · 니켈 · 코발트 · 구리)

- 상태: **목록만** · 국내 · 업종 단위 · 주기 일 · 주 · 월 · 시작 -
- 제공: 한국광해광업공단 KOMIS · 안내: <https://www.komis.or.kr>
- 키: 없음
- 받는 순서: 화면에서 광종을 선택하고 엑셀로 받는다(화면이 스크립트로 그려져 자동 수집은 어렵다). 키 없는 대안: global.imf.commodity.
- 메모: 2차전지 소재 회사의 판매 가격 · 재고 평가와 엮는다.

### `kr.opinet` 주유소 판매 가격 · 국제 유가 · 제품 가격

- 상태: **목록만** · 국내 · 업종 단위 · 주기 일 · 시작 2008-04
- 제공: 한국석유공사 오피넷 · 안내: <https://www.opinet.co.kr/user/custapi/openApiInfo.do>
- 키: `OPINET_API_KEY`
- 요청 주소: `https://www.opinet.co.kr/api/avgRecentPrice.do?out=json&code=<키>`
- 받는 순서: 오피넷 누리집에서 무료 API 키를 신청한다.
- 메모: API는 최근 값 위주라 과거 전체는 화면에서 엑셀로 받는다. 정유 · 화학 · 항공.

### `us.eia` 원유 · 가스 재고 · 생산 · 전력

- 상태: **목록만** · 미국 · 업종 단위 · 주기 주 · 월 · 시작 1982
- 제공: EIA · 안내: <https://www.eia.gov/opendata>
- 키: `EIA_API_KEY`
- 요청 주소: `https://www.eia.gov/dnav/pet/hist_xls/WCESTUS1w.xls (키 없음) · https://api.eia.gov/v2/petroleum/stoc/wstk/data/?api_key=<키>`
- 받는 순서: 엑셀은 그대로 받고(.xls 라 읽으려면 xlrd 필요), API는 eia.gov 에서 키를 신청한다.
- 메모: 주간 원유 재고는 키 없이 엑셀로도 받는다.

<a id="text"></a>

## 뉴스 · 커뮤니티 · 문서

### `alt.hn` 해커뉴스 글 검색

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 회사 단위 · 주기 수시 · 시작 2007
- 제공: Hacker News (Algolia) · 안내: <https://hn.algolia.com/api>
- 키: 없음
- 요청 주소: `https://hn.algolia.com/api/v1/search_by_date`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get alt.hn pages=3`
- 선택값: `query`(검색어, 기본 'SK Hynix') · `pages`(받을 쪽 수 (1쪽 = 100건), 기본 3)
- 메모: 기술 업계의 관심도. 제목 · 점수 · 댓글 수.

### `alt.news.google` 뉴스 제목 (기간 지정 검색)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 수시 · 시작 2015 전후까지 확인
- 제공: 구글 뉴스 검색 (비공식 주소) · 안내: <https://news.google.com>
- 키: 없음
- 요청 주소: `https://news.google.com/rss/search`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get alt.news.google query=삼성전자 start=2020-01-01`
- 선택값: `query`(검색어, 기본 '삼성전자') · `start`(시작일, 기본 '2020-01-01') · `end`(끝일 (이날은 빼고), 기본 '2020-01-08') · `lang`(ko 또는 en, 기본 'ko')
- 메모: 제목 · 언론사 · 시각만 나온다(본문 없음). 한 번에 약 100건이라 기간을 주 · 월로 잘라 받는다. 자동 수집을 반기지 않는 곳이니 소량만.

### `alt.telegram` 텔레그램 공개 채널 글

- 상태: **확인** (2026-12-09) · 국내 · 시장 단위 · 주기 수시 · 시작 채널 개설일
- 제공: 텔레그램 웹 미리보기 (비공식 주소) · 안내: <https://t.me>
- 키: 없음
- 요청 주소: `https://t.me/s/{channel}`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get alt.telegram channel=FastStockNews pages=3`
- 선택값: `channel`(채널 이름 (t.me/ 뒤의 글자), 기본 'FastStockNews') · `pages`(거슬러 받을 쪽 수, 기본 3) · `before`(이 글 번호보다 앞의 글부터 (비우면 최신), 기본 '')
- 메모: 공개 채널만. 한 쪽에 약 20건, before에 글 번호를 넣어 과거로 거슬러 간다. 시각은 한국 시간.

### `kr.dart.document` 공시 원문 글 (사업의 내용 · 주석 · 소집공고 등)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 수시 · 시작 1999-04
- 제공: 금융감독원 OpenDART · 안내: <https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019003>
- 키: `DART_API_KEY`
- 요청 주소: `https://opendart.fss.or.kr/api/document.xml?crtfc_key=<키>&rcept_no=<접수번호 14자리>`
- 발표 시차: 접수일 장 마감 뒤로 본다
- 받는 순서: 1) 'uv run kit collect get kr.dart.filings code=005930 kind=A' 로 접수번호(rcept_no)를 찾는다 2) 'uv run kit collect get kr.dart.document rcept_no=<번호>'
- 바로 실행: `uv run kit collect get kr.dart.document`
- 선택값: `rcept_no`(접수번호 14자리, 기본 '') · `keep`(이 글자가 들어 있는 줄만 남긴다 (선택, 예: 수주), 기본 '')
- 메모: AI에게 읽힐 본문. 문서 안의 파일마다 한 줄씩, 태그를 지운 글(text)과 글자 수가 온다. 사업보고서는 수십만 자다. date는 접수일.

### `kr.news.naver_section` 날짜별 경제 뉴스 목록 (발행일 기준, 제목 · 첫 문장 · 언론사)

- 상태: **확인** (2026-12-11) · 국내 · 시장 단위 · 주기 일 · 시작 2008 전후까지 확인
- 제공: 네이버 뉴스 (비공식 주소) · 안내: <https://news.naver.com>
- 키: 없음
- 요청 주소: `https://news.naver.com/breakingnews/section/101/258?date=20160415`
- 발표 시차: 실시간
- 바로 실행: `uv run kit collect get kr.news.naver_section date=2016-04-15 section=증권`
- 선택값: `date`(날짜 (하루), 기본 '2016-04-15') · `section`(섹션 이름, 기본 '증권') · `pages`(받을 쪽 수 (0이면 그날 전부), 기본 3)
- 메모: 검색이 아니라 그날 실제로 발행된 기사 목록이다(2016-04-15 표본 12건의 입력 시각이 모두 그날). 한 쪽 36건, 하루 증권 섹션은 수백~천 건(2016-04-15 944건, 27쪽). section: 증권 · 금융 · 부동산 · 산업 · 글로벌경제 · 경제일반 · 생활경제 · 중기벤처. 본문은 받지 않는다. 비공식 주소라 소량만.

### `kr.report.hankyung` 증권사 리포트 목록 (목표주가 · 의견 · PDF 주소)

- 상태: **확인** (2026-12-09) · 국내 · 회사 단위 · 주기 수시 · 시작 2003
- 제공: 한경 컨센서스 (비공식 주소) · 안내: <https://consensus.hankyung.com>
- 키: 없음
- 요청 주소: `https://consensus.hankyung.com/analysis/list`
- 발표 시차: 발간일
- 바로 실행: `uv run kit collect get kr.report.hankyung pages=2`
- 선택값: `start`(시작일 (비우면 최근 30일), 기본 '') · `end`(끝일, 기본 '') · `search`(종목 이름 · 코드 (선택), 기본 '') · `pages`(받을 쪽 수, 기본 2)
- 메모: date는 발간일. pdf 주소로 원문을 받아 AI에게 읽힐 수 있다. 한 쪽 80건.

### `alt.reddit` 레딧 과거 글 (게시판 · 기간)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 수시 · 시작 게시판 개설일 (wallstreetbets 2012)
- 제공: Arctic Shift (레딧 보관소) (비공식 주소) · 안내: <https://arctic-shift.photon-reddit.com>
- 키: 없음
- 요청 주소: `https://arctic-shift.photon-reddit.com/api/posts/search`
- 발표 시차: 수일
- 바로 실행: `uv run kit collect get alt.reddit subreddit=wallstreetbets start=2021-01-27`
- 선택값: `subreddit`(게시판 이름, 기본 'wallstreetbets') · `start`(시작일, 기본 '2021-01-27') · `end`(끝일, 기본 '2021-01-28') · `query`(제목에 들어 있는 말 (선택), 기본 '')
- 메모: 제목 · 점수 · 댓글 수만 받는다. 한 번에 100건, 기간을 좁혀 여러 번 받는다. 작성자 이름은 받지 않는다.

### `global.app.reviews` 앱 리뷰 (앱스토어 · 구글 플레이)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 수시 · 시작 최근 글
- 제공: Apple · Google · 안내: <https://apps.apple.com>
- 키: 없음
- 요청 주소: `https://itunes.apple.com/kr/rss/customerreviews/page=1/id=<앱 번호>/sortby=mostrecent/json`
- 받는 순서: 구글 플레이는 파이썬 도구 google-play-scraper 로 받는다(uv add google-play-scraper).
- 메모: 애플 리뷰 RSS는 응답은 오지만 리뷰가 0건이다(2026-12 확인). 구글 플레이는 공식 피드가 없다.

### `global.gdelt` 전 세계 뉴스 사건 · 논조

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 15분 · 시작 2015 (검색 API 2017)
- 제공: GDELT · 안내: <https://www.gdeltproject.org>
- 키: 없음
- 요청 주소: `https://api.gdeltproject.org/api/v2/doc/doc?query=<낱말>&mode=timelinevol&format=json&startdatetime=20240101000000&enddatetime=20241231000000 · 묶음 파일: http://data.gdeltproject.org/gdeltv2/lastupdate.txt`
- 이용 조건: 5초에 한 번. 더 잦으면 429.
- 메모: 한국어 낱말은 따옴표로 묶으면 '너무 짧다'는 오류가 난다. 목록 모드는 넣은 기간의 최근 3개월만 본다.

### `global.guardian` 가디언 기사 (기간을 정해 과거 검색, 본문 포함)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 수시 · 시작 1999
- 제공: The Guardian Open Platform · 안내: <https://open-platform.theguardian.com/access/>
- 키: `GUARDIAN_API_KEY`
- 요청 주소: `https://content.guardianapis.com/search?q=<낱말>&from-date=2020-01-01&to-date=2020-12-31&show-fields=bodyText&api-key=<키>`
- 받는 순서: 누리집에서 개발자 키를 신청한다(바로 나옴).
- 이용 조건: 하루 500회. 비상업.

### `global.news.others` 그 밖의 뉴스 API (무료 구간 비교)

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 수시 · 시작 -
- 제공: 여러 곳 · 안내: <https://newsapi.org>
- 키: 없음
- 메모: NewsAPI: 최근 1개월 · 하루 100회 · 24시간 늦음 · 개발 용도만. Marketaux: 하루 25회 · 한 번에 3건. Finnhub: 회사 뉴스 1년. Common Crawl News: 2016-08~ 원본 묶음(무겁다).

### `global.social.others` 그 밖의 SNS (X · 블루스카이 · 마스토돈)

- 상태: **목록만** · 해외 · 국제 · 회사 단위 · 주기 수시 · 시작 -
- 제공: 여러 곳 · 안내: <https://docs.bsky.app>
- 키: 없음
- 요청 주소: `https://api.bsky.app/xrpc/app.bsky.feed.searchPosts?q=<낱말>&limit=25`
- 메모: X 는 무료 구간이 없다(글 한 건 읽기 0.005달러). 블루스카이 검색은 키 없이 된다. 마스토돈 태그는 최근 글만.

### `kr.community.naver` 네이버 종목토론방

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2018-03
- 제공: 네이버 증권 · 안내: <https://stock.naver.com/domestic/stock/005930/discussion>
- 키: 없음
- 요청 주소: `https://m.stock.naver.com/front-api/discussion/list?discussionType=domesticStock&itemCode=005930&pageSize=20&offset=-<글 번호>`
- 이용 조건: robots.txt가 전체 수집을 금지하고 응답에 닉네임 · 프로필 번호가 들어 있다. 긁어 모으지 않는다.
- 메모: 글 번호가 전 종목 공통으로 시간순이다(8천만 = 2018-03, 1.2억 = 2020-03, 2억 = 2021-09, 4.3억 = 2026-12). 받는 함수는 만들지 않았다.

### `kr.community.others` 그 밖의 주식 커뮤니티 (디시 · 에펨코리아 · 팍스넷 · 토스)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 미확인
- 제공: 여러 곳 · 안내: <https://www.paxnet.co.kr>
- 키: 없음
- 이용 조건: 자동 수집은 권하지 않는다. 대안: alt.telegram(공개 채널) · alt.wiki.views(관심도).
- 메모: 디시 · 에펨코리아는 robots.txt가 AI 봇을 막고, 뽐뿌는 403, 토스 웹 화면에는 글이 없다. 팍스넷만 robots.txt가 허용한다.

### `kr.hf.news` 한국어 뉴스 공개 묶음 (허깅페이스)

- 상태: **목록만** · 국내 · 시장 단위 · 주기 한 번 · 시작 2022-07
- 제공: 여러 사람 · 안내: <https://huggingface.co/datasets/daekeun-ml/naver-news-summarization-ko>
- 키: 없음
- 받는 순서: 허깅페이스에서 파일을 받는다.
- 메모: 날짜가 있는 것은 이것(약 2.7만 건)뿐이다. 2015~2025 종목 · 날짜별 뉴스 묶음은 공개된 것을 찾지 못했다.

### `kr.news.bigkinds` 빅카인즈 뉴스 (기간을 정해 과거 기사 검색)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 일 · 시작 1990
- 제공: 한국언론진흥재단 · 안내: <https://www.bigkinds.or.kr>
- 키: 없음
- 받는 순서: 1) 가입 · 로그인 2) 낱말과 기간을 넣어 검색 3) [분석 결과 및 시각화] > [엑셀 다운로드]
- 이용 조건: 검색 결과 2만 건까지(2020년 안내 기준). 손으로 받는다.
- 메모: 과거 뉴스를 가장 길게, 본문 일부까지 받을 수 있는 무료 창구.

### `kr.news.naver` 네이버 뉴스 검색 (최신 1000건)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 최신만
- 제공: 네이버 · 안내: <https://api.ncloud-docs.com/docs/naver-api-hub-search-news>
- 키: `NAVER_HUB_CLIENT_ID`
- 요청 주소: `https://naverapihub.apigw.ntruss.com/search/v1/news?query=<낱말>&display=100&start=1&sort=date`
- 받는 순서: 1) 네이버 클라우드 콘솔 > NAVER API HUB > Application 등록(검색) 2) 'uv run kit keys set NAVER_HUB_CLIENT_ID' · 'NAVER_HUB_CLIENT_SECRET' 3) kit.connectors.naver_news.search('삼성전자')
- 이용 조건: 하루 25,000회. 옛 개발자센터 키는 2027-06-30까지.
- 메모: 날짜를 지정해 과거를 받을 수 없다(최신순 1000건). 과거 제목은 alt.news.google, 과거 본문은 kr.news.bigkinds.

### `kr.report.naver` 증권사 리포트 목록 (종목 · 산업 · 시황 · 경제)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2008-01
- 제공: 네이버 증권 · 안내: <https://stock.naver.com/research/company>
- 키: 없음
- 받는 순서: 화면에서 본다. 목록 · PDF를 긴 기간 받으려면 kr.report.hankyung 을 쓴다(2003~).
- 이용 조건: 비공식.
- 메모: 종목 분석만 약 9만 건. 옛 주소(finance.naver.com/research)는 새 주소로 넘어간다.

### `kr.youtube` 유튜브 채널 · 영상 통계

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 채널 개설일
- 제공: YouTube Data API · 안내: <https://developers.google.com/youtube/v3>
- 키: `YOUTUBE_API_KEY`
- 요청 주소: `https://www.googleapis.com/youtube/v3/search?part=snippet&channelId=<채널>&publishedAfter=2024-01-01T00:00:00Z&key=<키>`
- 받는 순서: 구글 클라우드 콘솔에서 YouTube Data API v3 를 켜고 API 키를 만든다.
- 이용 조건: 하루 1만 단위(검색 1회 = 100 단위). 받은 자료를 30일 넘게 보관하면 정책 위반 소지.
- 메모: 조회수는 지금 누적값만 준다(그날의 조회수는 없음).

### `us.earnings.hf` 실적 발표 원고 · 뉴스 묶음 (허깅페이스)

- 상태: **목록만** · 미국 · 회사 단위 · 주기 한 번 · 시작 -
- 제공: 여러 사람 · 안내: <https://huggingface.co/datasets/kurry/sp500_earnings_transcripts>
- 키: 없음
- 이용 조건: 쓰기 전에 자료마다 라이선스를 확인한다.
- 메모: 미국 회사 위주. 출처와 라이선스가 분명하지 않은 것이 많다. 뉴스 묶음은 FNSPID(1999~2023, Zihan1004/FNSPID).

### `us.fed.text` 연준 베이지북 · FOMC 의사록

- 상태: **목록만** · 미국 · 시장 단위 · 주기 연 8회 · 시작 1996 (의사록 1936)
- 제공: Federal Reserve · 안내: <https://www.federalreserve.gov/monetarypolicy/beige-book-default.htm>
- 키: 없음
- 받는 순서: 목록 쪽에서 회차별 HTML · PDF 를 받는다.
- 메모: AI에게 읽힐 경기 서술. 지역 · 업종별 분위기가 글로 나온다.

### `us.reddit.official` 레딧 공식 API

- 상태: **목록만** · 미국 · 회사 단위 · 주기 수시 · 시작 -
- 제공: Reddit · 안내: <https://www.reddit.com/dev/api>
- 키: 없음
- 받는 순서: 과거 글은 alt.reddit (Arctic Shift 보관소)로 받는다.
- 메모: 새 신청은 2026-10-31에 마감됐고 2027-03에 공개 접근이 끝난다고 보도됐다. RSS 는 2026-11-13에 끝났다.

### `us.stocktwits` 스톡트윗 종목 글

- 상태: **목록만** · 미국 · 회사 단위 · 주기 수시 · 시작 최신만
- 제공: StockTwits · 안내: <https://api.stocktwits.com/api/2/streams/symbol/AAPL.json>
- 키: 없음
- 이용 조건: 약관(2026-07 개정)이 자동 수집을 금지한다. 받는 함수는 만들지 않았다.
- 메모: 키 없이 최신 글만 온다.

<a id="event"></a>

## 사건 · 정책

### `alt.calendar` 이번 주 경제 지표 일정 (예상치 · 이전치)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 주 · 시작 이번 주만 (쌓아야 이어짐)
- 제공: Forex Factory (비공식 주소) · 안내: <https://www.forexfactory.com/calendar>
- 키: 없음
- 요청 주소: `https://nfs.faireconomy.media/ff_calendar_thisweek.json`
- 발표 시차: 발표 전
- 바로 실행: `uv run kit collect get alt.calendar`
- 메모: 발표 전 예상치를 남겨 두려면 매주 받아 쌓는다. date는 한국 시간.

### `alt.weather` 과거 날씨 (지점 하나, 일별)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 일 · 시작 1940
- 제공: Open-Meteo · 안내: <https://open-meteo.com/en/docs/historical-weather-api>
- 키: 없음
- 요청 주소: `https://archive-api.open-meteo.com/v1/archive`
- 발표 시차: 5일
- 바로 실행: `uv run kit collect get alt.weather lat=37.57 lon=126.98`
- 선택값: `lat`(위도, 기본 37.57) · `lon`(경도, 기본 126.98) · `start`(시작일, 기본 '2015-01-01') · `end`(끝일, 기본 '')
- 메모: 음료 · 의류 · 가스 · 전력 수요와 견줘 볼 때. 기본은 서울.

### `global.quake` 세계 지진 (규모 · 위치)

- 상태: **확인** (2026-12-09) · 해외 · 국제 · 시장 단위 · 주기 수시 · 시작 1900
- 제공: USGS · 안내: <https://earthquake.usgs.gov/fdsnws/event/1/>
- 키: 없음
- 요청 주소: `https://earthquake.usgs.gov/fdsnws/event/1/query`
- 발표 시차: 수 분
- 바로 실행: `uv run kit collect get global.quake min_magnitude=6.5 start=2020-01-01`
- 선택값: `min_magnitude`(최소 규모, 기본 '6.5') · `start`(시작일, 기본 '2020-01-01') · `end`(끝일, 기본 '')
- 메모: 대만 · 일본 지진은 반도체 공급망 사건의 날짜를 잡는 데 쓴다. date는 한국 시간.

### `kr.assembly.bills` 국회 의안 (발의 법률안 목록)

- 상태: **확인** (2026-12-09) · 국내 · 업종 단위 · 주기 수시 · 시작 2004 (17대)
- 제공: 열린국회정보 · 안내: <https://open.assembly.go.kr/portal/openapi/openApiDevPage.do>
- 키: `ASSEMBLY_API_KEY`
- 요청 주소: `https://open.assembly.go.kr/portal/openapi/nzmimeepazxkubdpn`
- 발표 시차: 발의 당일
- 바로 실행: `uv run kit collect get kr.assembly.bills age=22 pages=1`
- 선택값: `age`(국회 대수, 기본 22) · `name`(의안 이름에 들어 있는 글자, 기본 '') · `pages`(받을 쪽 수 (쪽당 100건, 키 없으면 5건), 기본 1)
- 메모: 키가 없어도 한 번에 5건까지는 온다. name에 법 이름을 넣어 업종 관련 법안을 찾는다(예: 반도체, 전자금융).

### `us.congress.bills` 미국 의회 법안 목록

- 상태: **확인** (2026-12-09) · 미국 · 업종 단위 · 주기 수시 · 시작 1973
- 제공: Congress.gov · 안내: <https://api.congress.gov>
- 키: `CONGRESS_API_KEY`
- 요청 주소: `https://api.congress.gov/v3/bill/{int(congress`
- 발표 시차: 당일
- 바로 실행: `uv run kit collect get us.congress.bills congress=119 count=100`
- 선택값: `congress`(의회 대수, 기본 119) · `count`(받을 건수 (최대 250), 기본 100)
- 메모: 키가 없으면 공개 시험 키(DEMO_KEY)로 받는다(시간당 호출이 적다). 최근에 바뀐 순서로 온다. date는 발의일.

### `us.fedreg` 미 연방 관보 (관세 · 규제 고시 검색)

- 상태: **확인** (2026-12-09) · 미국 · 시장 단위 · 주기 수시 · 시작 1994
- 제공: Federal Register · 안내: <https://www.federalregister.gov/developers/documentation/api/v1>
- 키: 없음
- 요청 주소: `https://www.federalregister.gov/api/v1/documents.json`
- 발표 시차: 게재일
- 바로 실행: `uv run kit collect get us.fedreg pages=2`
- 선택값: `term`(검색어 (영문), 기본 'tariff semiconductor') · `pages`(받을 쪽 수 (1쪽 = 100건), 기본 2)
- 메모: 관세 · 수출 통제 같은 사건의 날짜를 확정할 때.

### `global.acled` 분쟁 사건 자료

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 주 · 시작 1997
- 제공: ACLED · 안내: <https://acleddata.com/api-documentation/getting-started>
- 키: `ACLED_ACCOUNT`
- 받는 순서: 무료 계정을 만든다(공용 메일은 Open 등급).

### `global.weather.us` 미국 기상 경보 · 허리케인 경로

- 상태: **목록만** · 해외 · 국제 · 시장 단위 · 주기 수시 · 시작 1851 (허리케인)
- 제공: NOAA · 안내: <https://www.weather.gov/documentation/services-web-api>
- 키: 없음
- 요청 주소: `https://api.weather.gov/alerts/active · https://www.nhc.noaa.gov/data/hurdat/`
- 메모: 정유 · 화학 설비가 몰린 멕시코만의 허리케인.

### `kr.bok.calendar` 통계 공표 일정 (한국은행 · 국가통계)

- 상태: **목록만** · 국내 · 시장 단위 · 주기 연 · 시작 올해
- 제공: 한국은행 · KOSIS · 안내: <https://www.bok.or.kr/portal/stats/statsPublictSchdul/listCldr.do>
- 키: 없음
- 받는 순서: 화면에서 달력을 본다. KOSIS 쪽은 엑셀 저장이 된다.
- 메모: 어떤 통계가 며칠에 나오는지. 발표 시차를 정할 때 근거로 쓴다. 국가통계 전체 일정(1,380건)은 kosis.kr/serviceInfo/statisPublicationList.do.

### `kr.disaster` 긴급재난문자

- 상태: **목록만** · 국내 · 시장 단위 · 주기 수시 · 시작 2023-03 (등록 기준)
- 제공: 행정안전부 재난안전데이터공유플랫폼 · 안내: <https://www.safetydata.go.kr/disaster-data/view?dataSn=228>
- 키: `SAFETYDATA_API_KEY`
- 받는 순서: 플랫폼에서 키를 신청한다. 화면에서는 100건까지 본다.
- 메모: 산불 · 폭염 · 전염병 같은 사건의 시각.

### `kr.foodsafety` 건강기능식품 원료 인정 · 품목 제조 신고 · 행정처분

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 -
- 제공: 식품안전나라 · 안내: <https://www.foodsafetykorea.go.kr/api/main.do>
- 키: `FOODSAFETY_API_KEY`
- 요청 주소: `http://openapi.foodsafetykorea.go.kr/api/<키>/I-0040/json/1/100`
- 받는 순서: 식품안전나라 누리집에서 인증키를 신청한다(바로 나옴).
- 메모: 식품 · 건기식 회사의 신제품 수와 처분 이력. 서비스 번호: I-0040 기능성 원료 인정, C003 품목 제조 신고, I0580 HACCP.

### `kr.fss.sanction` 금융감독원 검사 결과 제재 공시

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2000년대
- 제공: 금융감독원 · 안내: <https://www.fss.or.kr/fss/job/openInfo/list.do?menuNo=200476>
- 키: 없음
- 요청 주소: `https://www.fss.or.kr/fss/job/openInfo/list.do?menuNo=200476&pageIndex=1`
- 받는 순서: 쪽 번호(pageIndex)를 올려 가며 표를 읽는다(pandas.read_html).
- 메모: 열: 제재 대상 기관 · 조치 요구일 · 내용 · 부서. 은행 · 증권 · 보험주의 사건 날짜를 잡는다.

### `kr.ftc.case` 공정거래위원회 의결서

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 -
- 제공: 공정거래위원회 · 안내: <https://case.ftc.go.kr>
- 키: 없음
- 받는 순서: 화면에서 검색하고 PDF를 받는다.
- 메모: 과징금 · 시정명령. 피심인 이름으로 찾는다.

### `kr.gov.brief` 부처 보도자료 (재정경제부 등)

- 상태: **목록만** · 국내 · 시장 단위 · 주기 수시 · 시작 -
- 제공: 각 부처 (공공데이터포털) · 안내: <https://www.data.go.kr>
- 키: `DATA_GO_KR_KEY`
- 받는 순서: data.go.kr 에서 '보도자료'로 찾아 [활용신청]하고 상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.
- 메모: 정책브리핑(korea.kr) RSS는 2026-07-01에 끝났다(저작권 사유). 부처별 보도자료 API로 받는다.

### `kr.ipo.38` 공모주 일정 · 수요예측 · 청약 경쟁률

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2000년대
- 제공: 38커뮤니케이션 · 안내: <https://www.38.co.kr/html/fund/index.htm?o=k>
- 키: 없음
- 받는 순서: 화면의 표를 읽는다(pandas.read_html, euc-kr). 수요예측 결과는 o=r1, 청약 일정은 o=k.
- 이용 조건: 비공식. robots.txt는 전체 허용.
- 메모: 새로 상장하는 물량과 열기를 본다.

### `kr.kind.delisting` 상장폐지 현황 (폐지일 · 사유)

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 1991-06
- 제공: 한국거래소 KIND · 안내: <https://kind.krx.co.kr/investwarn/delcompany.do?method=searchDelCompanyMain>
- 키: 없음
- 받는 순서: 1) 주소를 브라우저로 연다 2) 기간을 넣고 검색 3) [EXCEL] 버튼. 자동 호출은 방화벽이 막는다.
- 이용 조건: 자동 수집 부적합(방화벽이 robots 요청까지 막음).
- 메모: 상장폐지 종목을 빼고 검증하면 수익이 부풀려진다(생존 편향). 관리종목 · 불성실공시 · 투자경고도 같은 누리집 메뉴에 있다.

### `kr.law` 법령 · 입법예고

- 상태: **목록만** · 국내 · 업종 단위 · 주기 수시 · 시작 -
- 제공: 법제처 국가법령정보 · 안내: <https://open.law.go.kr>
- 키: `LAW_OC`
- 요청 주소: `https://www.law.go.kr/DRF/lawSearch.do?OC=<아이디>&target=law&type=JSON&query=<낱말>`
- 받는 순서: open.law.go.kr 에서 OPEN API 신청.
- 메모: 가입할 때 쓴 메일 아이디가 키 역할을 한다.

### `kr.mfds` 의약품 허가 · 임상시험 계획 승인

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 2000년대
- 제공: 식품의약품안전처 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15095677/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService08/getDrugPrdtPrmsnInq08`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=식약처_의약품허가' (임상: 식약처_임상시험)
- 메모: 허가 일자 · 업체 이름이 들어 있다. 미국 임상 · 허가는 us.trials · us.fda.

### `kr.recall.car` 자동차 리콜

- 상태: **목록만** · 국내 · 회사 단위 · 주기 수시 · 시작 -
- 제공: 국토교통부 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15089863/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.
- 메모: 품질 비용의 신호. 긴급 리콜은 자료 번호 15150243.

### `kr.weather.asos` 기상 관측 일자료 (지점별 기온 · 강수)

- 상태: **목록만** · 국내 · 시장 단위 · 주기 일 · 시작 1904-04
- 제공: 기상청 (공공데이터포털) · 안내: <https://www.data.go.kr/data/15059093/openapi.do>
- 키: `DATA_GO_KR_KEY`
- 요청 주소: `https://apis.data.go.kr/1360000/AsosDalyInfoService/getWthrDataList?dataType=JSON&dataCd=ASOS&dateCd=DAY&startDt=20240101&endDt=20241231&stnIds=108`
- 받는 순서: data.go.kr 에서 이 API를 [활용신청]한 뒤 'uv run kit collect get kr.datago preset=기상청_일자료'
- 이용 조건: 공공누리 1유형(출처 표시만 하면 자유 이용).
- 메모: 음료 · 빙과 · 의류 · 도시가스 수요. 키 없는 대안: alt.weather.

### `us.house.trades` 하원 의원 주식 거래 신고

- 상태: **목록만** · 미국 · 회사 단위 · 주기 수시 · 시작 2008
- 제공: House Clerk · 안내: <https://disclosures-clerk.house.gov/FinancialDisclosure>
- 키: 없음
- 요청 주소: `https://disclosures-clerk.house.gov/public_disc/financial-pdfs/2026FD.zip`
- 메모: 목록만 기계가 읽을 수 있고 본문은 PDF다. 민간 집계(House Stock Watcher)는 문을 닫았다.

### `us.ofac` 제재 대상 목록 (SDN)

- 상태: **목록만** · 미국 · 회사 단위 · 주기 수시 · 시작 지금 목록만
- 제공: U.S. Treasury OFAC · 안내: <https://sanctionssearch.ofac.treas.gov>
- 키: 없음
- 요청 주소: `https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV`
- 메모: 바뀐 이력은 주지 않아 받아 쌓아야 한다.

<a id="datago"></a>

## 공공데이터포털 준비 목록

`DATA_GO_KR_KEY` 하나로 받습니다. 포털에서 쓸 API마다 [활용신청]을 먼저 합니다(자료 번호로 `https://www.data.go.kr/data/<번호>/openapi.do` 를 엽니다).
요청 주소는 2026-12-09 포털 상세 화면에서 읽었고, 키 없이 불러 '등록되지 않은 키' 응답이 오는 것까지 확인했습니다. 키를 넣은 실제 호출은 해 보지 못했습니다.

```bash
uv run kit collect get kr.datago preset=관세청_품목별국가별
uv run kit collect get kr.datago preset=금융위_주식시세 "query=likeSrtnCd=000660&beginBasDt=20240101"
```

| 이름 (preset) | 내용 | 자료 번호 | 기본 요청 변수 | 요청 주소 |
|---|---|---|---|---|
| `금융위_주식시세` | 전 종목 일별 시세 · 시가총액 (2020~) | 15094808 | `likeSrtnCd=005930&beginBasDt=20240101` | `https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V2/getStockPriceInfo_V2` |
| `금융위_지수시세` | 지수 일별 시세 (2020~) | 15094807 | `idxNm=코스피&beginBasDt=20240101` | `https://apis.data.go.kr/1160100/GetMarketIndexInfoService_V2/getStockMarketIndex_V2` |
| `금융위_ETF시세` | ETF 일별 시세 · 순자산 | 15094806 | `beginBasDt=20241201` | `https://apis.data.go.kr/1160100/GetSecuritiesProductInfoService_V2/getETFPriceInfo_V2` |
| `금융위_배당` | 주식 배당 내역 | 15043284 | `stckIssuCmpyNm=삼성전자` | `https://apis.data.go.kr/1160100/GetStocDiviInfoService_V2/getDiviInfo_V2` |
| `금융위_상장종목` | 그날의 상장 종목 목록 (법인등록번호 포함) | 15094775 | `basDt=20241230` | `https://apis.data.go.kr/1160100/GetKrxListedInfoService_V2/getItemInfo_V2` |
| `금융위_주식발행` | 주식 발행 내역 (법인등록번호 기준) | 15043423 | `(상세 화면 참고)` | `https://apis.data.go.kr/1160100/GetStocIssuInfoService_V3/getStocIssuInfo_V3` |
| `금융위_의무보유반환` | 의무보유(보호예수) 반환 일정 | 15043423 | `(상세 화면 참고)` | `https://apis.data.go.kr/1160100/GetStocIssuInfoService_V3/getLockUpRetuInfo_V3` |
| `금융위_채권기본` | 채권 종목 기본 정보 (금리 · 만기) | 15059592 | `basDt=20241230` | `https://apis.data.go.kr/1160100/GetBondIssuInfoService_V2/getBondBasiInfo_V2` |
| `금융위_기업개요` | 기업 기본 정보 | 15043184 | `corpNm=삼성전자` | `https://apis.data.go.kr/1160100/service/GetCorpBasicInfoService_V2/getCorpOutline_V2` |
| `금융위_계열회사` | 계열회사 | 15043184 | `(상세 화면 참고)` | `https://apis.data.go.kr/1160100/service/GetCorpBasicInfoService_V2/getAffiliate_V2` |
| `금융위_요약재무` | 요약 재무제표 (법인등록번호 crno 로 조회) | 15043459 | `bizYear=2023` | `https://apis.data.go.kr/1160100/service/GetFinaStatInfoService_V2/getSummFinaStat_V2` |
| `금투협_신용공여` | 신용공여 잔고 (키 없는 대안: kr.flow.credit) | 15094809 | `beginBasDt=20240101` | `https://apis.data.go.kr/1160100/service/GetKofiaStatisticsInfoService/getGrantingOfCreditBalanceInfo` |
| `금투협_증시자금` | 투자자예탁금 등 (키 없는 대안: kr.flow.deposit) | 15094809 | `beginBasDt=20240101` | `https://apis.data.go.kr/1160100/service/GetKofiaStatisticsInfoService/getSecuritiesMarketTotalCapitalInfo` |
| `관세청_품목별국가별` | HS 코드 · 나라별 월 수출입 (한 번에 1년 이내) | 15100475 | `strtYymm=202401&endYymm=202412&hsSgn=8542` | `https://apis.data.go.kr/1220000/nitemtrade/getNitemtradeList` |
| `기상청_일자료` | 지점별 일 기온 · 강수 (108 = 서울, 1904~) | 15059093 | `dataType=JSON&dataCd=ASOS&dateCd=DAY&startDt=20240101&endDt=20241231&stnIds=108` | `https://apis.data.go.kr/1360000/AsosDalyInfoService/getWthrDataList` |
| `교통안전공단_신규등록` | 자동차 신규 등록 (연료 · 차종별) | 15059401 | `(상세 화면 참고)` | `https://apis.data.go.kr/B553881/newRegistlnfoService_02/getnewRegistlnfoService02` |
| `국토부_아파트실거래` | 아파트 매매 실거래가 (시군구 5자리 · 계약 연월) | 15126469 | `LAWD_CD=11680&DEAL_YMD=202412` | `https://apis.data.go.kr/1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade` |
| `조달청_계약_물품` | 나라장터 물품 계약 (한 번에 7일 이내) | 15129427 | `inqryDiv=1&inqryBgnDt=202412010000&inqryEndDt=202412072359` | `https://apis.data.go.kr/1230000/ao/CntrctInfoService/getCntrctInfoListThng` |
| `조달청_낙찰_물품` | 나라장터 물품 낙찰 현황 | 15129397 | `inqryDiv=1&inqryBgnDt=202412010000&inqryEndDt=202412072359` | `https://apis.data.go.kr/1230000/as/ScsbidInfoService/getScsbidListSttusThng` |
| `식약처_의약품허가` | 의약품 제품 허가 (업체 이름 · 허가일) | 15095677 | `entp_name=셀트리온` | `https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService08/getDrugPrdtPrmsnInq08` |
| `식약처_임상시험` | 임상시험 계획 승인 | 15090589 | `(상세 화면 참고)` | `https://apis.data.go.kr/1471000/ClncExamPlanDtlService03/getClncExamPlanDtlInq03` |
| `공정위_기업집단` | 지정된 대규모기업집단 | 15091886 | `presentnYear=2025` | `https://apis.data.go.kr/1130000/appnGroupSttusList/appnGroupSttusListApi` |
| `해수부_컨테이너` | 수출입 컨테이너 처리 실적 (월) | 15059131 | `(상세 화면 참고)` | `https://apis.data.go.kr/1192000/SsopCargContnImxprt2/Ym` |
| `전력거래소_수급` | 현재 전력 수급 (지금 값만) | 15158704 | `(상세 화면 참고)` | `https://apis.data.go.kr/B552115/sukub5mMaxDatetime2/getSukub5mMaxDatetime2` |
