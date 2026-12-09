"""목록에만 올린 미국 · 해외 출처. 칸 순서와 쓰는 법은 listed.py 와 같다."""

from .listed import L

# ================================================================ 미국
L("us.sec.bulk", "전 미국 상장사 재무제표 분기 묶음 (zip)", "filing", "us", "company", "분기", "2009-1분기", "SEC", "https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets", "",
  "회사 하나의 계정 하나는 us.sec.concept.", e="https://www.sec.gov/files/dera/data/financial-statement-data-sets/2024q4.zip", h="zip 안의 num.txt(숫자) · sub.txt(제출 정보) · tag.txt 를 탭 구분으로 읽는다.", t="머리말 User-Agent 에 연락처를 적는다. 초당 10건.")
L("us.sec.insider", "내부자 거래 (Form 3 · 4 · 5) 분기 묶음", "flow", "us", "company", "분기", "2006-1분기", "SEC", "https://www.sec.gov/data-research/sec-markets-data/insider-transactions-data-sets", "", "", h="목록 쪽에서 분기 zip을 받는다.")
L("us.sec.13f", "기관 보유 종목 (13F) 분기 묶음", "flow", "us", "company", "분기", "2013-2분기", "SEC", "https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets", "", "미국 상장 종목만 나온다(한국 회사는 ADR · 쿠팡). 분기 끝난 뒤 45일까지 제출.", h="목록 쪽에서 분기 zip을 받는다.")
L("us.sec.edgar", "EDGAR 공시 목록 · 원문 (10-K · 8-K · 20-F)", "filing", "us", "company", "수시", "1993", "SEC", "https://www.sec.gov/search-filings/edgar-application-programming-interfaces", "",
  "20-F 를 내는 한국 회사(POSCO · KB · SKT 등)와 해외 경쟁사. IFRS 로 내는 회사의 숫자는 2025년 제출분에서 멈춰 있었다(2026-12 확인).",
  e="https://data.sec.gov/submissions/CIK0000320193.json", h="CIK 열 자리로 회사의 제출 목록을 받고, 목록의 문서 주소로 원문을 받는다. 글귀 검색은 us.sec.search.", t="머리말 User-Agent 에 연락처. 초당 10건.")
L("us.census", "소매판매 · 내구재 주문 · 주택 착공 · HS 품목별 수입", "macro", "us", "industry", "월", "1992 (무역 2013)", "U.S. Census Bureau", "https://www.census.gov/data/developers.html", "CENSUS_API_KEY",
  "2026-05-12부터 모든 조회에 키가 필요하다(무료). 미국이 한국에서 사 간 반도체 · 자동차 · 화장품 금액을 본다.",
  e="https://api.census.gov/data/timeseries/intltrade/imports/hs?get=GEN_VAL_MO,CTY_NAME&COMM_LVL=HS4&I_COMMODITY=8542&CTY_CODE=5800&time=2024-12&key=<키>", h="census.gov 에서 키를 신청한다(메일로 바로 옴). 주요 계열은 us.fred 로도 받는다.")
L("us.bea", "GDP · 개인소비 · 산업별 부가가치", "macro", "us", "industry", "분기 · 월", "1947", "BEA", "https://apps.bea.gov/api/signup/", "BEA_API_KEY", "",
  e="https://apps.bea.gov/api/data?UserID=<키>&method=GetData&datasetname=NIPA&TableName=T10101&Frequency=Q&Year=2024&ResultFormat=JSON", h="주요 계열은 us.fred 로 키 없이 받는다(GDP · PCE).")
L("us.eia", "원유 · 가스 재고 · 생산 · 전력", "commodity", "us", "industry", "주 · 월", "1982", "EIA", "https://www.eia.gov/opendata", "EIA_API_KEY",
  "주간 원유 재고는 키 없이 엑셀로도 받는다.", e="https://www.eia.gov/dnav/pet/hist_xls/WCESTUS1w.xls (키 없음) · https://api.eia.gov/v2/petroleum/stoc/wstk/data/?api_key=<키>", h="엑셀은 그대로 받고(.xls 라 읽으려면 xlrd 필요), API는 eia.gov 에서 키를 신청한다.")
L("us.treasury.fiscal", "미국 재정 자료 (국채 평균 금리 · 입찰 · 부채)", "macro", "us", "market", "일 · 월", "1990", "U.S. Treasury Fiscal Data", "https://fiscaldata.treasury.gov/api-documentation", "", "현금 잔고는 us.treasury.cash.", e="https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/avg_interest_rates?sort=-record_date")
L("us.aaii", "개인투자자 심리 조사 (낙관 · 비관 비율)", "sentiment", "us", "market", "주", "1987", "AAII", "https://www.aaii.com/sentimentsurvey", "", "", e="https://www.aaii.com/files/surveys/sentiment.xls", h="엑셀(.xls, 약 1.3MB)을 받는다.")
L("us.gdpnow", "GDPNow (실시간 성장률 추정)", "macro", "us", "market", "수시", "2011", "애틀랜타 연준", "https://www.atlantafed.org/research-and-data/data/gdpnow", "", "알려진 엑셀 주소는 모두 404가 됐다.", h="'uv run kit collect get us.fred series=GDPNOW' 로 받는다.")
L("us.nyfed.gscpi", "공급망 압력 지수 (GSCPI)", "macro", "us", "market", "월", "1998", "뉴욕 연준", "https://www.newyorkfed.org/research/policy/gscpi", "", "해운 · 자동차.", e="https://www.newyorkfed.org/medialibrary/research/interactives/gscpi/downloads/gscpi_data.xlsx", h="엑셀을 받는다(이름은 xlsx 지만 옛 형식이라 읽으려면 xlrd 필요).")
L("us.dallas", "댈러스 연준 제조업 조사", "macro", "us", "industry", "월", "2004", "댈러스 연준", "https://www.dallasfed.org/research/surveys/tmos", "", "에너지 · 화학 지역의 제조업 심리.", e="https://www.dallasfed.org/~/media/Documents/research/surveys/tmos/documents/index_sa.xls")
L("us.ism", "ISM 제조업 PMI", "macro", "us", "industry", "월", "1948", "ISM", "https://www.ismworld.org", "", "무료로 기계가 읽을 수 있는 공식 과거 자료가 없다. DBnomics 복사본은 2025-12에서 멈췄다.", h="매달 첫 영업일 보도자료를 본다. 2주 빠른 대용: us.empire · us.philly.")
L("us.realtime", "미국 지표의 발표 시점별 값 묶음 (필라델피아 연준)", "macro", "us", "market", "분기", "1965", "필라델피아 연준 Real-Time Data Set", "https://www.philadelphiafed.org/surveys-and-data/real-time-data-research/real-time-data-set-for-macroeconomists", "",
  "지표 하나가 발표 때마다 어떻게 고쳐졌는지 한 파일에 있다. 계열 하나씩은 us.fred.vintage.", e="https://www.philadelphiafed.org/-/media/frbp/assets/surveys-and-data/real-time-data/data-files/xlsx/routputmvqd.xlsx")
L("us.tsa", "공항 검색대 통과 인원", "industry", "us", "industry", "일", "2019", "TSA", "https://www.tsa.gov/travel/passenger-volumes", "", "항공 · 여행 수요를 하루 단위로 본다.", e="https://www.tsa.gov/travel/passenger-volumes (지난 해는 주소 뒤에 /2024)", h="화면의 표를 읽는다(pandas.read_html).")
L("us.ofac", "제재 대상 목록 (SDN)", "event", "us", "company", "수시", "지금 목록만", "U.S. Treasury OFAC", "https://sanctionssearch.ofac.treas.gov", "", "바뀐 이력은 주지 않아 받아 쌓아야 한다.", e="https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV")
L("us.house.trades", "하원 의원 주식 거래 신고", "event", "us", "company", "수시", "2008", "House Clerk", "https://disclosures-clerk.house.gov/FinancialDisclosure", "", "목록만 기계가 읽을 수 있고 본문은 PDF다. 민간 집계(House Stock Watcher)는 문을 닫았다.", e="https://disclosures-clerk.house.gov/public_disc/financial-pdfs/2026FD.zip")
L("us.patents", "미국 특허 (출원인별)", "company", "us", "company", "수시", "1976", "USPTO Open Data Portal", "https://data.uspto.gov", "USPTO_API_KEY", "PatentsView 가 2026-03-20에 이리로 옮겼고 키가 필요하다.")
L("us.tiingo", "미국 주식 일봉 (30년 이상)", "price", "us", "company", "일", "1962", "Tiingo", "https://www.tiingo.com/documentation/end-of-day", "TIINGO_API_KEY", "", e="https://api.tiingo.com/tiingo/daily/AAPL/prices?startDate=2015-01-01&token=<키>", t="무료: 시간당 50회 · 하루 1,000회 · 달에 500종목. 받은 자료는 혼자만 쓴다.")
L("us.price.others", "그 밖의 주가 API (무료 구간 비교)", "price", "us", "company", "일", "", "여러 곳", "https://www.alphavantage.co", "",
  "Alpha Vantage: 하루 25회 · 최근 100일. Massive(옛 Polygon): 분당 5회 · 2년. Twelve Data: 하루 800회(한국 종목 없음). EODHD: 하루 20회 · 1년. Stooq: 2026-03부터 키 필요. Nasdaq Data Link: 대부분 유료.",
  h="키 없이 길게 받으려면 kit.connectors.world.prices (야후).")
L("us.fed.text", "연준 베이지북 · FOMC 의사록", "text", "us", "market", "연 8회", "1996 (의사록 1936)", "Federal Reserve", "https://www.federalreserve.gov/monetarypolicy/beige-book-default.htm", "", "AI에게 읽힐 경기 서술. 지역 · 업종별 분위기가 글로 나온다.", h="목록 쪽에서 회차별 HTML · PDF 를 받는다.")
L("us.earnings.hf", "실적 발표 원고 · 뉴스 묶음 (허깅페이스)", "text", "us", "company", "한 번", "", "여러 사람", "https://huggingface.co/datasets/kurry/sp500_earnings_transcripts", "", "미국 회사 위주. 출처와 라이선스가 분명하지 않은 것이 많다. 뉴스 묶음은 FNSPID(1999~2023, Zihan1004/FNSPID).", t="쓰기 전에 자료마다 라이선스를 확인한다.")
L("us.cboe.putcall", "풋콜 비율", "sentiment", "us", "market", "일", "2003 ~ 2019-10", "CBOE", "https://www.cboe.com/us/options/market_statistics/daily/", "", "공개 CSV는 2019-10-04에서 끝난다. 그 뒤는 화면에서 하루씩 본다.", e="https://cdn.cboe.com/resources/options/volume_and_call_put_ratios/totalpc.csv")
L("us.stocktwits", "스톡트윗 종목 글", "text", "us", "company", "수시", "최신만", "StockTwits", "https://api.stocktwits.com/api/2/streams/symbol/AAPL.json", "", "키 없이 최신 글만 온다.", t="약관(2026-07 개정)이 자동 수집을 금지한다. 받는 함수는 만들지 않았다.")
L("us.reddit.official", "레딧 공식 API", "text", "us", "company", "수시", "", "Reddit", "https://www.reddit.com/dev/api", "", "새 신청은 2026-10-31에 마감됐고 2027-03에 공개 접근이 끝난다고 보도됐다. RSS 는 2026-11-13에 끝났다.", h="과거 글은 alt.reddit (Arctic Shift 보관소)로 받는다.")

# ================================================================ 해외 · 국제
L("global.gdelt", "전 세계 뉴스 사건 · 논조", "text", "global", "market", "15분", "2015 (검색 API 2017)", "GDELT", "https://www.gdeltproject.org", "",
  "한국어 낱말은 따옴표로 묶으면 '너무 짧다'는 오류가 난다. 목록 모드는 넣은 기간의 최근 3개월만 본다.",
  e="https://api.gdeltproject.org/api/v2/doc/doc?query=<낱말>&mode=timelinevol&format=json&startdatetime=20240101000000&enddatetime=20241231000000 · 묶음 파일: http://data.gdeltproject.org/gdeltv2/lastupdate.txt",
  t="5초에 한 번. 더 잦으면 429.")
L("global.guardian", "가디언 기사 (기간을 정해 과거 검색, 본문 포함)", "text", "global", "market", "수시", "1999", "The Guardian Open Platform", "https://open-platform.theguardian.com/access/", "GUARDIAN_API_KEY", "",
  e="https://content.guardianapis.com/search?q=<낱말>&from-date=2020-01-01&to-date=2020-12-31&show-fields=bodyText&api-key=<키>", h="누리집에서 개발자 키를 신청한다(바로 나옴).", t="하루 500회. 비상업.")
L("global.news.others", "그 밖의 뉴스 API (무료 구간 비교)", "text", "global", "market", "수시", "", "여러 곳", "https://newsapi.org", "",
  "NewsAPI: 최근 1개월 · 하루 100회 · 24시간 늦음 · 개발 용도만. Marketaux: 하루 25회 · 한 번에 3건. Finnhub: 회사 뉴스 1년. Common Crawl News: 2016-08~ 원본 묶음(무겁다).")
L("global.social.others", "그 밖의 SNS (X · 블루스카이 · 마스토돈)", "text", "global", "company", "수시", "", "여러 곳", "https://docs.bsky.app", "",
  "X 는 무료 구간이 없다(글 한 건 읽기 0.005달러). 블루스카이 검색은 키 없이 된다. 마스토돈 태그는 최근 글만.", e="https://api.bsky.app/xrpc/app.bsky.feed.searchPosts?q=<낱말>&limit=25")
L("global.gpr", "지정학 위험 지수 (GPR)", "sentiment", "global", "market", "일 · 월", "1985 (월간 1900)", "Caldara · Iacoviello", "https://www.matteoiacoviello.com/gpr.htm", "", "방산 · 정유주의 테마 세기를 숫자로 본다. 한국 지수(GPRC_KOR)도 들어 있다.",
  e="https://www.matteoiacoviello.com/gpr_files/data_gpr_export.xls", h="엑셀(.xls)을 받는다. 읽으려면 xlrd 가 필요하다(uv add xlrd).")
L("global.epu", "경제정책 불확실성 지수 (한국 포함)", "sentiment", "global", "market", "월", "1990", "policyuncertainty.com", "https://www.policyuncertainty.com/korea_monthly.html", "", "",
  e="https://www.policyuncertainty.com/media/Korea_Policy_Uncertainty_Data.xlsx · 미국: https://www.policyuncertainty.com/media/US_Policy_Uncertainty_Data.xlsx", h="엑셀을 받아 pandas.read_excel 로 읽는다.")
L("global.pinksheet", "원자재 월간 가격 (70여 종)", "commodity", "global", "industry", "월", "1960", "World Bank", "https://www.worldbank.org/en/research/commodity-markets", "", "철광석 · 석탄 · 원유 · 천연가스 · 곡물. 철강 · 화학의 원가.",
  h="안내 쪽의 'Monthly prices' 엑셀(CMO-Historical-Data-Monthly.xlsx)을 받는다. 파일 주소가 달마다 바뀌어 옛 주소는 묵은 파일을 준다. 키 없는 대안: global.imf.commodity.")
L("global.polymarket", "예측 시장 확률 (Polymarket)", "sentiment", "global", "market", "수시", "2020", "Polymarket", "https://docs.polymarket.com", "", "질문 목록은 받아지지만 과거 가격 주소는 한국에서 451(지역 차단)이 온다. 대안: alt.kalshi.", e="https://gamma-api.polymarket.com/markets?limit=100&closed=false")
L("global.dbnomics", "DBnomics (80여 기관 통계를 한 형식으로)", "macro", "global", "market", "계열마다 다름", "계열마다 다름", "DBnomics", "https://db.nomics.world", "",
  "기관마다 갱신이 멈춘 곳이 있다(ISM 2025-12, IMF 원자재 2025-06, 중국 통계 2026-06). 최신값은 원 출처에서 받는다.", e="https://api.db.nomics.world/v22/series/<기관>/<자료>/<계열>?observations=1", t="API 쪽 robots.txt는 '크롤 대상이 아닌 데이터 서비스'라고 적고 전체를 막아 두었다.")
L("global.imf", "IMF 통계 (새 주소)", "macro", "global", "market", "월 · 분기", "계열마다 다름", "IMF", "https://data.imf.org", "", "옛 주소(dataservices.imf.org)는 없어졌다. 원자재 가격은 global.imf.commodity 로 받는다.", e="https://api.imf.org/external/sdmx/2.1/data/IMF.RES,PCPS/<계열 키> (응답 XML)")
L("global.wto", "WTO 무역 통계 · 무역구제 조치", "macro", "global", "industry", "연 · 분기", "", "WTO", "https://apiportal.wto.org", "WTO_API_KEY", "반덤핑 · 상계관세 같은 조치의 날짜.", h="포털에서 무료 키를 신청한다.")
L("global.acled", "분쟁 사건 자료", "event", "global", "market", "주", "1997", "ACLED", "https://acleddata.com/api-documentation/getting-started", "ACLED_ACCOUNT", "", h="무료 계정을 만든다(공용 메일은 Open 등급).")
L("global.weather.us", "미국 기상 경보 · 허리케인 경로", "event", "global", "market", "수시", "1851 (허리케인)", "NOAA", "https://www.weather.gov/documentation/services-web-api", "", "정유 · 화학 설비가 몰린 멕시코만의 허리케인.", e="https://api.weather.gov/alerts/active · https://www.nhc.noaa.gov/data/hurdat/")
L("cn.nbs", "중국 PMI · 산업생산 · 소매판매 · 수출입", "macro", "global", "industry", "월", "1990년대", "중국 국가통계국 · 해관", "https://data.stats.gov.cn", "",
  "원 누리집은 해외에서 403이다. 화학 · 철강 · 화장품 · 2차전지와 엮는다.", h="파이썬 도구 akshare 로 받는다(uv add akshare). 예: ak.macro_china_pmi(). 거의 매일 새 판이 나오니 버전을 고정한다. 함수별 동작은 받아 보지 않았다.", t="akshare 는 MIT. 원 출처의 조건은 따로다.")
L("cn.auto", "중국 승용차 판매 · 배터리 탑재량", "industry", "global", "industry", "월", "2010년대", "CPCA · CAAM (akshare 경유)", "https://akshare.akfamily.xyz", "", "2차전지 · 자동차 부품.", h="akshare 의 자동차 · 배터리 함수로 받는다(함수 이름은 akshare 문서에서 확인).")
L("jp.jmtba", "일본 공작기계 수주", "industry", "global", "industry", "월", "2000년대", "일본공작기계공업회", "https://www.jmtba.or.jp/statistics/", "", "세계 설비 투자를 앞서 보여 준다(기계 · 로봇). 다음 달 10일쯤 속보.", h="통계 쪽에서 속보 PDF(예: sokuhou2611.pdf)를 받는다. 표로 된 파일은 없다.")
L("jp.edinet", "일본 공시 · 재무 (EDINET · J-Quants)", "filing", "global", "company", "수시", "2008", "일본 금융청 · JPX", "https://disclosure2dl.edinet-fsa.go.jp/guide/static/disclosure/WZEK0110.html", "EDINET_API_KEY", "일본 경쟁사.",
  e="https://api.edinet-fsa.go.jp/api/v2/documents.json?date=2024-12-20&type=2&Subscription-Key=<키>", h="EDINET 에서 무료 키를 신청한다. J-Quants 무료 구간은 12주 늦은 자료 · 2년 · 분당 5회.")
L("jp.estat", "일본 정부 통계 · 무역 통계", "macro", "global", "industry", "월", "", "e-Stat", "https://www.e-stat.go.jp/api/", "ESTAT_APP_ID", "소재 · 장비의 대일 무역.", h="e-Stat 에서 무료 appId 를 신청한다.")
L("tw.exports", "대만 수출 주문", "macro", "global", "industry", "월", "1980년대", "대만 경제부 통계처", "https://www.moea.gov.tw/Mns/dos/", "", "IT 전반을 앞서 보여 준다(다음 달 20일쯤).", h="통계처 화면에서 엑셀을 받는다.")
L("tw.finmind", "대만 재무 · 주가 (FinMind)", "company", "global", "company", "일 · 분기", "2002 전후", "FinMind", "https://finmind.github.io", "", "월 매출은 tw.revenue 로 받는다. 손익계산서 · 재무상태표는 dataset 이름만 바꾼다.",
  e="https://api.finmindtrade.com/api/v4/data?dataset=TaiwanStockFinancialStatements&data_id=2330&start_date=2015-01-01", t="키 없이 시간당 300회, 무료 토큰으로 600회.")
L("global.app.reviews", "앱 리뷰 (앱스토어 · 구글 플레이)", "text", "global", "company", "수시", "최근 글", "Apple · Google", "https://apps.apple.com", "",
  "애플 리뷰 RSS는 응답은 오지만 리뷰가 0건이다(2026-12 확인). 구글 플레이는 공식 피드가 없다.", e="https://itunes.apple.com/kr/rss/customerreviews/page=1/id=<앱 번호>/sortby=mostrecent/json", h="구글 플레이는 파이썬 도구 google-play-scraper 로 받는다(uv add google-play-scraper).")
L("global.gharchive", "GitHub 공개 활동 기록 (시간별 묶음)", "sentiment", "global", "company", "시간", "2011-02", "GH Archive", "https://www.gharchive.org", "", "저장소 하나의 지금 값은 alt.github.", e="https://data.gharchive.org/2024-12-01-15.json.gz", t="파일이 크다.")
L("global.downloads", "소프트웨어 내려받기 수 (도커 허브 · 허깅페이스)", "sentiment", "global", "company", "수시", "지금 값만", "Docker Hub · Hugging Face", "https://huggingface.co/docs/hub/api", "", "AI 모델 · 개발 도구의 쓰임새. 파이썬 · npm 은 alt.pypi · alt.npm.",
  e="https://hub.docker.com/v2/repositories/library/redis · https://huggingface.co/api/models/<모델 이름>", h="주소를 그대로 부르면 JSON 이 온다(pull_count · downloads). 과거 값이 없어 받아 쌓는다.")
L("global.steam.now", "스팀 지금 동시 접속자", "sentiment", "global", "company", "실시간", "지금 값만", "Steam", "https://partner.steamgames.com/doc/webapi/ISteamUserStats", "", "과거 추이는 alt.steam.players.", e="https://api.steampowered.com/ISteamUserStats/GetNumberOfCurrentPlayers/v1/?appid=578080")
L("global.netflix", "넷플릭스 주간 Top 10", "industry", "global", "company", "주", "2021-07", "Netflix", "https://www.netflix.com/tudum/top10", "", "콘텐츠 제작사.", h="화면 아래의 엑셀 · TSV 를 받는다.", t="robots.txt가 자동 수집을 막는다. 손으로 받는다.")
L("global.music", "음악 차트 (빌보드 · 스포티파이)", "industry", "global", "company", "주 · 일", "1958", "Billboard · Spotify", "https://github.com/mhollingshead/billboard-hot-100", "", "엔터주의 해외 성적.", e="https://raw.githubusercontent.com/mhollingshead/billboard-hot-100/main/recent.json", h="빌보드는 깃허브 묶음을 받는다. 스포티파이 차트는 로그인이 필요하다.")
L("global.boxoffice", "세계 영화 흥행", "industry", "global", "company", "일", "1980년대", "Box Office Mojo", "https://www.boxofficemojo.com", "", "", t="robots.txt가 전체를 막는다. 화면으로만 본다. 국내는 kr.kobis.")
L("global.steel", "세계 조강 생산", "industry", "global", "industry", "월", "", "세계철강협회", "https://worldsteel.org/data/", "", "무료는 화면 보기와 보도자료뿐이고 전체 자료는 유료다.", h="달마다 나오는 보도자료의 표를 본다.")
L("global.freight", "해상 운임 (발틱 · SCFI · FBX · WCI)", "commodity", "global", "industry", "일 · 주", "", "여러 곳", "https://www.kobc.or.kr", "", "무료로 기계가 읽을 수 있는 공식 과거 자료를 찾지 못했다.", h="대용: kr.freight.kcci (국내 지수, 주간) · 건화물 ETF BDRY (kit.connectors.world.prices('BDRY'), 2018-03~).")
L("global.memory", "D램 · 낸드 가격", "commodity", "global", "industry", "수시", "", "DRAMeXchange 등", "https://www.dramexchange.com", "", "현물 · 고정 거래가의 과거 자료는 유료다. 소비자가 기준 장기 자료는 dam.stanford.edu/memory-prices.html (1957~).", h="대용: global.semi.wsts (월 매출) · tw.revenue (대만 메모리 회사 월 매출) · 한국 수출(kr.customs.trade).")
L("global.cds", "국가 부도 위험 (CDS 프리미엄)", "macro", "global", "market", "일", "", "여러 곳", "https://www.worldgovernmentbonds.com/cds-historical-data/south-korea/5-years/", "", "공식 무료 출처가 없다.", h="화면을 참고한다(약관은 확인하지 못했다).")
L("global.etf.holdings", "해외 ETF 구성 종목 (EWY 등)", "flow", "global", "company", "일", "", "iShares", "https://www.ishares.com/us/products/239681/ishares-msci-south-korea-etf", "", "외국인이 한국을 사는 창구. 알려진 CSV 주소는 HTML 을 돌려줘 자동 수집 방법을 확인하지 못했다.", h="상품 쪽의 'Detailed Holdings and Analytics' 를 눌러 받는다.")
L("global.flight", "항공기 · 선박 위치", "industry", "global", "industry", "실시간", "지금 값 위주", "OpenSky · aisstream", "https://opensky-network.org", "", "OpenSky 익명은 지금 상태만(하루 400 크레딧), 가입해도 1시간 전까지. 선박(aisstream.io)은 무료 키로 실시간만. 과거를 길게 무료로 주는 곳은 없다.", h="대용: global.chokepoint (해협 통과 선박 수, 2019~).")
L("global.cloudflare", "나라 · 도메인별 인터넷 트래픽 순위", "sentiment", "global", "company", "일", "2022", "Cloudflare Radar", "https://developers.cloudflare.com/radar/", "CLOUDFLARE_API_TOKEN", "", h="무료 토큰을 만든다. 키 없는 대안: alt.tranco.")
