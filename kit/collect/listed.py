"""목록에만 올린 국내 출처: 받는 함수는 없지만 어디서 어떻게 받는지를 적어 둔다.

칸 순서: id, 이름, 분류, 지역, 단위, 주기, 시작, 제공, 안내 주소, 키, 메모, e=실제 요청 주소, h=받는 순서, t=이용 조건.
'kr.datago preset=이름'이 적힌 것은 공공데이터포털 키 하나로 바로 받는다(주소가 미리 준비돼 있다).
해외 출처는 listed_global.py.
"""

from .registry import listed

DG = "DATA_GO_KR_KEY"
DGH = "data.go.kr 에서 이 API를 [활용신청]한 뒤 "


def L(id, name, group, region, level, freq, start, provider, url, key="", note="", e="", h="", t=""):
    listed(id=id, name=name, group=group, region=region, level=level, freq=freq, start=start, provider=provider, url=url,
           key=key, note=note, endpoint=e, how=h, terms=t)


# ================================================================ 시세 · 수급
L("kr.krx.openapi", "KRX 공식 일별 시세 · 지수 · ETF (31종)", "price", "kr", "company", "일", "2010-01", "한국거래소", "https://openapi.krx.co.kr", "KRX_AUTH_KEY",
  "코넥스 2013-07, ETN 2014-11부터. 투자자별 매매 · 공매도는 없다.",
  e="https://data-dbg.krx.co.kr/svc/apis/sto/stk_bydd_trd?basDd=20241230 (머리말 AUTH_KEY)",
  h="1) openapi.krx.co.kr 가입 2) 인증키 신청 (승인 대기) 3) 쓸 API마다 [이용 신청] (또 승인) 4) 키트의 kit.connectors.krx.daily('2024-12-30') 로 받는다",
  t="키당 하루 1만 건. 비상업 용도만, 받은 자료를 다른 사람에게 주면 안 된다. 출처 표시 의무.")
L("kr.krx.data", "KRX 정보데이터시스템 (공매도 · 투자자별 매매 · ETF 구성 종목 · 시가총액)", "flow", "kr", "company", "일", "항목마다 다름", "한국거래소", "https://data.krx.co.kr", "",
  "종목별 공매도 · 투자자별 매매 · ETF 구성 종목은 무료로는 여기에만 있다.",
  h="1) data.krx.co.kr 회원 가입 · 로그인 2) 통계 화면에서 조건을 넣고 조회 3) 오른쪽 위 내려받기(엑셀 · CSV). 2024-12-27부터 로그인 없이 직접 호출하면 400(LOGOUT)이 온다. 파이썬 도구 pykrx 는 KRX_ID · KRX_PW 환경 변수로 로그인해 받는다.",
  t="자동 수집은 로그인 계정으로만 된다. 계정 약관을 따른다.")
L("kr.price.daum", "종목 일봉 (다음 금융)", "price", "kr", "company", "일", "2006-08", "다음 금융", "https://finance.daum.net", "",
  "한 번에 5000줄. 상장폐지 종목은 403. kr.price.naver 가 더 길고 상장폐지 종목도 준다.",
  e="https://finance.daum.net/api/charts/A005930/days?limit=5000&adjusted=true (머리말 Referer: https://finance.daum.net/)", t="비공식 주소.")
L("kr.price.fdr_cache", "전 종목 시세 · 시가총액 묶음과 상장폐지 목록 (FinanceDataReader 캐시)", "price", "kr", "company", "일", "2026-03 (지수는 1990~)", "FinanceData (개인 저장소)", "https://github.com/FinanceData/fdr_krx_data_cache", "",
  "평일 10분마다 갱신된다. 상장폐지 목록 4천여 건(1956~)이 들어 있다.",
  h="저장소의 CSV를 그대로 받거나, 파이썬에서 FinanceDataReader 로 fdr.StockListing('KRX') · fdr.StockListing('KRX-DELISTING') 을 부른다(키트에 설치돼 있다).",
  t="라이선스 표기가 없다. 원천이 KRX라 재배포는 하지 않는다.")
L("kr.price.yahoo", "야후 일봉 (.KS · .KQ, 해외 지수)", "price", "kr", "company", "일", "2000-01", "Yahoo Finance", "https://finance.yahoo.com", "",
  "상장폐지 종목은 404라 과거 검증에 쓰면 살아남은 종목만 남는다. 해외 지수(^SOX 1994~ 등)에 쓴다.",
  h="키트의 kit.connectors.world.prices('^SOX', start='2015-01-01') 로 받는다.", t="비공식. 호출이 잦으면 429. 약관은 개인 용도.")
L("kr.fsc.price", "금융위 주식 · 지수 · ETF 시세", "price", "kr", "company", "일", "2020-01", "금융위원회 (공공데이터포털)", "https://www.data.go.kr/data/15094808/openapi.do", DG,
  "다음 영업일 오후 1시 이후 갱신. 수정주가가 아니다. 주식은 kr.price.fsc 로도 받는다.",
  e="https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V2/getStockPriceInfo_V2",
  h=DGH + "'uv run kit collect get kr.datago preset=금융위_주식시세' (지수: 금융위_지수시세, ETF: 금융위_ETF시세)",
  t="개발 계정 하루 1만 건. 공공누리 4유형: 제3자 제공 · 재배포 금지.")
L("kr.fsc.dividend", "배당 내역 (금융위)", "company", "kr", "company", "수시", "2020", "금융위원회 (공공데이터포털)", "https://www.data.go.kr/data/15043284/openapi.do", DG, "",
  e="https://apis.data.go.kr/1160100/GetStocDiviInfoService_V2/getDiviInfo_V2", h=DGH + "'uv run kit collect get kr.datago preset=금융위_배당'", t="상업적 이용 금지 표시.")
L("kr.fsc.listed", "그날의 상장 종목 목록 (법인등록번호 포함)", "company", "kr", "company", "일", "2020", "금융위원회 (공공데이터포털)", "https://www.data.go.kr/data/15094775/openapi.do", DG,
  "종목코드와 법인등록번호를 잇는 표로 쓴다(기업집단 · 조달 자료와 연결).",
  e="https://apis.data.go.kr/1160100/GetKrxListedInfoService_V2/getItemInfo_V2", h=DGH + "'uv run kit collect get kr.datago preset=금융위_상장종목'")
L("kr.fsc.corp", "기업 기본정보 · 계열회사 · 요약 재무 (금융위)", "company", "kr", "company", "수시", "2020", "금융위원회 (공공데이터포털)", "https://www.data.go.kr/data/15043184/openapi.do", DG, "",
  e="https://apis.data.go.kr/1160100/service/GetCorpBasicInfoService_V2/getCorpOutline_V2", h=DGH + "'uv run kit collect get kr.datago preset=금융위_기업개요' (계열회사: 금융위_계열회사, 재무: 금융위_요약재무)")
L("kr.fsc.lockup", "주식 발행 · 의무보유(보호예수) 반환 일정", "flow", "kr", "company", "수시", "2020", "금융위원회 (공공데이터포털)", "https://www.data.go.kr/data/15043423/openapi.do", DG,
  "보호예수가 풀리는 날은 매도 물량이 나올 수 있는 날이다.",
  e="https://apis.data.go.kr/1160100/GetStocIssuInfoService_V3/getLockUpRetuInfo_V3", h=DGH + "'uv run kit collect get kr.datago preset=금융위_의무보유반환'")
L("kr.fsc.bond", "채권 기본정보 · 발행 통계", "macro", "kr", "company", "일", "2020", "금융위원회 (공공데이터포털)", "https://www.data.go.kr/data/15059592/openapi.do", DG,
  "회사가 돈을 빌리는 금리(조달 비용)를 본다.",
  e="https://apis.data.go.kr/1160100/GetBondIssuInfoService_V2/getBondBasiInfo_V2", h=DGH + "'uv run kit collect get kr.datago preset=금융위_채권기본'", t="채권발행정보는 상업적 이용 금지 표시.")
L("kr.kind.delisting", "상장폐지 현황 (폐지일 · 사유)", "event", "kr", "company", "수시", "1991-06", "한국거래소 KIND", "https://kind.krx.co.kr/investwarn/delcompany.do?method=searchDelCompanyMain", "",
  "상장폐지 종목을 빼고 검증하면 수익이 부풀려진다(생존 편향). 관리종목 · 불성실공시 · 투자경고도 같은 누리집 메뉴에 있다.",
  h="1) 주소를 브라우저로 연다 2) 기간을 넣고 검색 3) [EXCEL] 버튼. 자동 호출은 방화벽이 막는다.", t="자동 수집 부적합(방화벽이 robots 요청까지 막음).")
L("kr.kind.listed", "상장 법인 목록 (업종 · 상장일 · 결산월)", "company", "kr", "company", "수시", "현재", "한국거래소 KIND", "https://kind.krx.co.kr/corpgeneral/corpList.do?method=loadInitPage", "",
  "로그인 없이 엑셀로 받는다.", e="https://kind.krx.co.kr/corpgeneral/corpList.do?method=download&searchType=13", h="주소를 열면 xls 이름의 HTML 표가 내려온다. pandas.read_html 로 읽는다(글자 표는 euc-kr).")
L("kr.ipo.38", "공모주 일정 · 수요예측 · 청약 경쟁률", "event", "kr", "company", "수시", "2000년대", "38커뮤니케이션", "https://www.38.co.kr/html/fund/index.htm?o=k", "",
  "새로 상장하는 물량과 열기를 본다.", h="화면의 표를 읽는다(pandas.read_html, euc-kr). 수요예측 결과는 o=r1, 청약 일정은 o=k.", t="비공식. robots.txt는 전체 허용.")
L("kr.seibro", "증권 발행 · 예탁 · 대차 · 의무보유 해제", "flow", "kr", "company", "일", "항목마다 다름", "한국예탁결제원 SEIBRO", "https://seibro.or.kr", DG,
  "대차잔고는 공매도에 앞서 움직인다.", h="화면 조회 뒤 엑셀. 예탁결제원 자료 약 30종은 data.go.kr 에서 '한국예탁결제원'으로 찾아 kr.datago url=... 로 받는다.")
L("kr.kofia.bond", "채권 금리 · 신용 스프레드 · CD · CP", "macro", "kr", "market", "일", "1990년대", "금융투자협회 채권정보센터", "https://www.kofiabond.or.kr", "",
  "회사채 AA- 와 국고채의 차이(신용 스프레드)는 위험 선호의 온도계다.", h="화면에서 기간을 넣고 엑셀로 받는다. 국고채 · 회사채 금리는 kr.ecos (통계표 817Y002)로도 받는다.")
L("kr.nps.holdings", "국민연금 국내주식 보유 내역 (종목별 · 연말 기준)", "flow", "kr", "company", "연", "2010년대", "국민연금공단 (공공데이터포털)", "https://www.data.go.kr/data/3070507/fileData.do", "",
  "한 해에 한 번, 약 9개월 늦게 나온다. 5% 넘게 가진 종목의 분기 내역은 자료 번호 15106890.",
  h="주소를 열고 [다운로드] (로그인 없이 CSV).")

# ================================================================ 공시 · 회사
L("kr.dart.bulk", "재무제표 일괄 파일 (전 상장사, 분기별 txt)", "filing", "kr", "company", "분기", "2015", "금융감독원 OpenDART", "https://opendart.fss.or.kr/disclosureinfo/fnltt/dwld/main.do", "",
  "재무상태표 · 손익계산서 · 현금흐름표 · 자본변동표가 분기마다 한 묶음. 키 없이 전 종목을 한 번에 받는 가장 쉬운 길이다.",
  h="1) 주소를 연다 2) 연도 · 보고서 · 재무제표 종류를 선택하고 내려받기(zip 안에 탭으로 나뉜 txt, cp949) 3) pandas.read_csv(sep='\\t', encoding='cp949')",
  t="정정이 반영된 최신본으로 덮어쓴다(2015년 파일도 나중에 다시 만들어짐). 그때 실제 발표된 숫자가 필요하면 kr.dart.filings 로 원 공시를 찾아 원문을 받는다.")
L("kr.dart.ownership", "임원 · 주요주주 소유 보고, 대량보유(5%) 보고", "company", "kr", "company", "수시", "2015 전후", "금융감독원 OpenDART", "https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS004", "DART_API_KEY",
  "내부자가 사고판 기록. 회사별로만 조회되고 기간 지정은 없다.",
  e="https://opendart.fss.or.kr/api/elestock.json?crtfc_key=<키>&corp_code=<회사 고유번호> (대량보유는 majorstock.json)",
  h="회사 고유번호는 kit.connectors.dart.corp_code('005930') 로 얻는다.")
L("kr.dart.registration", "증권신고서 (지분 · 채무 증권, 합병, 분할)", "filing", "kr", "company", "수시", "2015 전후", "금융감독원 OpenDART", "https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS006", "DART_API_KEY",
  "새로 찍는 주식 · 채권의 조건(발행가 · 금리 · 자금 사용 목적).",
  e="https://opendart.fss.or.kr/api/estkRs.json?crtfc_key=<키>&corp_code=<고유번호>&bgn_de=20200101&end_de=20241231 (채무 bdRs · 합병 mgRs · 분할 dvRs)")
L("kr.dart.index", "주요 재무지표 (수익성 · 안정성 · 성장성 · 활동성)", "filing", "kr", "company", "분기", "2023-3분기", "금융감독원 OpenDART", "https://opendart.fss.or.kr/guide/main.do?apiGrpCd=DS003", "DART_API_KEY",
  "2023년 3분기 이후만 있어 과거 검증에는 못 쓴다. 과거 비율은 kr.dart.accounts 로 직접 계산한다.",
  e="https://opendart.fss.or.kr/api/fnlttSinglIndx.json?crtfc_key=<키>&corp_code=<고유번호>&bsns_year=2024&reprt_code=11011&idx_cl_code=M210000")
L("kr.dart.hf", "DART 재무 · 본문 묶음 (허깅페이스 dartlab-data)", "filing", "kr", "company", "수시", "미확인", "eddmpython (개인)", "https://huggingface.co/datasets/eddmpython/dartlab-data", "",
  "약 2,700개 회사의 재무 · 사업보고서 본문을 묶어 둔 공개 자료. 본문에 접수번호가 있다.", h="허깅페이스에서 파일을 받는다.", t="태그는 CC-BY-4.0. 시작 연도와 정정 처리 방식은 확인하지 못했다.")
L("kr.report.naver", "증권사 리포트 목록 (종목 · 산업 · 시황 · 경제)", "text", "kr", "company", "수시", "2008-01", "네이버 증권", "https://stock.naver.com/research/company", "",
  "종목 분석만 약 9만 건. 옛 주소(finance.naver.com/research)는 새 주소로 넘어간다.", h="화면에서 본다. 목록 · PDF를 긴 기간 받으려면 kr.report.hankyung 을 쓴다(2003~).", t="비공식.")
L("kr.consensus.fnguide", "실적 추정치 (지금의 컨센서스)", "company", "kr", "company", "수시", "지금 값만", "FnGuide", "https://wcomp.fnguide.com", "",
  "과거 어느 날의 추정치는 주지 않는다. 그때 시장이 기대하던 숫자는 그 무렵 리포트(kr.report.hankyung)에서 찾는다.", h="화면에서 종목을 검색한다.", t="비공식.")
L("kr.fss.sanction", "금융감독원 검사 결과 제재 공시", "event", "kr", "company", "수시", "2000년대", "금융감독원", "https://www.fss.or.kr/fss/job/openInfo/list.do?menuNo=200476", "",
  "열: 제재 대상 기관 · 조치 요구일 · 내용 · 부서. 은행 · 증권 · 보험주의 사건 날짜를 잡는다.", e="https://www.fss.or.kr/fss/job/openInfo/list.do?menuNo=200476&pageIndex=1",
  h="쪽 번호(pageIndex)를 올려 가며 표를 읽는다(pandas.read_html).")
L("kr.ftc.group", "대기업집단 지정 · 소속 회사 · 임원 · 주주 · 내부 지분", "company", "kr", "company", "연 (5월 1일 기준)", "2009", "공정거래위원회 기업집단포털", "https://www.egroup.go.kr", DG,
  "계열 구조와 총수 일가 지분. 회사는 법인등록번호로 식별한다(kr.fsc.listed 로 종목코드와 잇는다).",
  e="https://apis.data.go.kr/1130000/appnGroupSttusList/appnGroupSttusListApi", h=DGH + "'uv run kit collect get kr.datago preset=공정위_기업집단'. 소속 회사 · 재무 · 주주는 자료 번호 15091890 ~ 15091910 의 상세 화면에서 주소를 본다.")
L("kr.ftc.franchise", "가맹사업 정보 (브랜드별 가맹점 · 직영점 수, 평균 매출)", "company", "kr", "company", "연", "2010년대", "공정거래위원회 (공공데이터포털)", "https://www.data.go.kr/data/15143710/openapi.do", DG,
  "프랜차이즈 본사의 점포 수와 점포당 매출. 개점 · 폐점 15143697, 본부 재무 15143701, 창업 비용 15110265.", h=DGH + "상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.")
L("kr.ftc.case", "공정거래위원회 의결서", "event", "kr", "company", "수시", "", "공정거래위원회", "https://case.ftc.go.kr", "", "과징금 · 시정명령. 피심인 이름으로 찾는다.", h="화면에서 검색하고 PDF를 받는다.")
L("kr.kipris", "특허 · 상표 · 디자인 출원 (출원인별)", "company", "kr", "company", "수시", "1948", "지식재산처 KIPRIS Plus", "https://plus.kipris.or.kr", "KIPRIS_API_KEY",
  "출원에서 공개까지 약 18개월 걸린다. 과거 검증에는 출원일이 아니라 공개일 기준으로 쓴다.",
  e="http://plus.kipris.or.kr/kipo-api/kipi/patUtiModInfoSearchSevice/getAdvancedSearch?applicant=<출원인>&ServiceKey=<키>", h="plus.kipris.or.kr 가입 뒤 API 신청.", t="월 1,000건 무료(일부 API 기준).")
L("kr.g2b", "나라장터 계약 · 낙찰 · 입찰 공고", "company", "kr", "company", "수시", "2002", "조달청 (공공데이터포털)", "https://www.data.go.kr/data/15129427/openapi.do", DG,
  "방산 · 건설 · IT 서비스 회사의 정부 매출. 계약 조회는 2026-11-10부터 한 번에 7일 이내로 줄었다. 입찰 공고는 자료 번호 15129394.",
  e="https://apis.data.go.kr/1230000/ao/CntrctInfoService/getCntrctInfoListThng", h=DGH + "'uv run kit collect get kr.datago preset=조달청_계약_물품' (낙찰: 조달청_낙찰_물품). 기간을 7일씩 옮겨 가며 받는다.")
L("kr.mfds", "의약품 허가 · 임상시험 계획 승인", "event", "kr", "company", "수시", "2000년대", "식품의약품안전처 (공공데이터포털)", "https://www.data.go.kr/data/15095677/openapi.do", DG,
  "허가 일자 · 업체 이름이 들어 있다. 미국 임상 · 허가는 us.trials · us.fda.",
  e="https://apis.data.go.kr/1471000/DrugPrdtPrmsnInfoService08/getDrugPrdtPrmsnInq08", h=DGH + "'uv run kit collect get kr.datago preset=식약처_의약품허가' (임상: 식약처_임상시험)")
L("kr.foodsafety", "건강기능식품 원료 인정 · 품목 제조 신고 · 행정처분", "event", "kr", "company", "수시", "", "식품안전나라", "https://www.foodsafetykorea.go.kr/api/main.do", "FOODSAFETY_API_KEY",
  "식품 · 건기식 회사의 신제품 수와 처분 이력. 서비스 번호: I-0040 기능성 원료 인정, C003 품목 제조 신고, I0580 HACCP.",
  e="http://openapi.foodsafetykorea.go.kr/api/<키>/I-0040/json/1/100", h="식품안전나라 누리집에서 인증키를 신청한다(바로 나옴).")
L("kr.recall.car", "자동차 리콜", "event", "kr", "company", "수시", "", "국토교통부 (공공데이터포털)", "https://www.data.go.kr/data/15089863/openapi.do", DG, "품질 비용의 신호. 긴급 리콜은 자료 번호 15150243.", h=DGH + "상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.")
L("kr.factory", "전국 등록 공장 현황 (회사 이름 · 종업원 수 · 업종)", "company", "kr", "company", "분기", "", "한국산업단지공단 (공공데이터포털)", "https://www.data.go.kr/data/15106170/fileData.do", "",
  "사업자번호는 없어 회사 이름으로 잇는다. 생산 거점과 인원을 본다.", h="주소를 열고 파일을 받는다(로그인 없음). API는 자료 번호 15100060.")
L("kr.alio", "공공기관 경영 공시", "company", "kr", "company", "분기", "2005", "재정경제부 ALIO", "https://www.alio.go.kr", "", "한전 · 가스공사 · 강원랜드 같은 상장 공기업의 인원 · 부채 · 사업.", h="화면에서 기관을 검색해 항목별로 본다.")
L("kr.jobs.saramin", "채용 공고 수 (회사별)", "company", "kr", "company", "수시", "지금 올라 있는 공고만", "사람인", "https://oapi.saramin.co.kr", "SARAMIN_API_KEY",
  "채용이 늘면 회사가 커지는 중이다. 지난 공고는 남지 않아 지금부터 매일 쌓아야 한다. 과거까지 보려면 kr.nps.workplace(입사자 수).",
  e="https://oapi.saramin.co.kr/job-search?access-key=<키>&keywords=<회사 이름>&count=110", h="oapi.saramin.co.kr 에서 키를 신청한다.", t="하루 500회.")
L("kr.esg", "ESG 등급", "company", "kr", "company", "연 (10~11월)", "2011", "한국ESG기준원", "https://www.cgs.or.kr", "", "", h="화면에서 회사 이름 · 종목코드로 조회한다. KRX ESG 포털(esg.krx.co.kr)은 robots.txt가 수집을 막는다.")
L("kr.ghg", "온실가스 배출량 · 에너지 사용량 (업체별)", "company", "kr", "company", "연", "2011", "온실가스종합정보센터", "https://www.gir.go.kr", "", "탄소 비용의 크기. 업체 이름으로만 식별된다.", h="명세서 주요 정보 공개 메뉴에서 엑셀을 받는다.", t="robots.txt가 AI 봇을 막는다. 손으로 받는다.")
L("kr.ntis", "국가 연구개발 과제 (수행 기관별)", "company", "kr", "company", "연", "2008", "NTIS", "https://www.ntis.go.kr", "NTIS_API_KEY", "정부 과제 수주. 누리집은 robots.txt가 막아 API로만 받는다.", h="NTIS 누리집에서 OpenAPI 키를 따로 신청한다(승인제).")
L("kr.fisis", "금융회사별 재무 · 경영 통계", "company", "kr", "company", "분기", "1999", "금융감독원 금융통계정보시스템", "https://fisis.fss.or.kr", "FISIS_API_KEY", "은행 · 보험 · 증권사를 서로 견줄 때 쓴다(자본 비율 · 연체율 · 손해율).",
  e="http://fisis.fss.or.kr/openapi/statisticsInfoSearch.json?auth=<키>&financeCd=<회사 코드>&listNo=<통계표>&term=Q&startBaseMm=202001&endBaseMm=202412", h="fisis.fss.or.kr 에서 OpenAPI 인증키를 신청한다.")

# ================================================================ 거시 · 정부
L("kr.customs.trade", "수출입 실적 (HS 품목 · 나라별, 월)", "macro", "kr", "industry", "월", "2000 (API 예시는 2016~)", "관세청 (공공데이터포털)", "https://www.data.go.kr/data/15100475/openapi.do", DG,
  "HS 8542 반도체 · 8703 승용차 · 3304 화장품 · 1902 라면 · 8507 축전지. 한 번에 1년 이내. 해외 쪽 통계는 global.comtrade.",
  e="https://apis.data.go.kr/1220000/nitemtrade/getNitemtradeList?strtYymm=202401&endYymm=202412&hsSgn=8542&cntyCd=US",
  h=DGH + "'uv run kit collect get kr.datago preset=관세청_품목별국가별 \"query=strtYymm=202401&endYymm=202412&hsSgn=8542\"' (& 가 들어가면 큰따옴표로 묶는다)", t="하루 1만 건. 응답은 XML(키트가 표로 바꾼다).")
L("kr.customs.prelim", "수출입 현황 잠정치 (1~10일 · 1~20일 · 월간)", "macro", "kr", "industry", "월 3회", "게시판에 있는 만큼", "관세청 보도자료", "https://www.customs.go.kr/kcs/na/ntt/selectNttList.do?mi=2891&bbsId=1362", "",
  "한 달에 세 번(11일 · 21일 · 다음 달 1일) 나와 반도체 주가와 바로 맞대 볼 수 있다. API · 파일은 없고 보도자료 첨부뿐이다.",
  h="게시판에서 '수출입 현황' 글을 열어 첨부(hwpx · pdf)의 품목별 표를 읽는다. 글이 올라온 날이 곧 '알 수 있게 된 날'이다.")
L("kr.motie.trade", "월간 수출입 동향 (품목 · 지역별)", "macro", "kr", "industry", "월", "2016-01", "산업통상부 보도자료", "https://www.motir.go.kr/kor/article/ATCL3f49a5a8c", "",
  "매월 1일. 15대 품목 수출 증감이 한 표에 있다. 같은 게시판에 '자동차산업 동향'(월 중순), '주요 유통업체 매출 동향'(월 하순)도 올라온다.",
  h="게시판에서 글을 열어 첨부(pdf · hwpx)를 받는다. 옛 주소 motie.go.kr 에서 옮겨 왔다.")
L("kr.kosis.tables", "KOSIS 주요 통계표 번호 모음", "macro", "kr", "industry", "월 · 분기", "표마다 다름", "국가데이터처 KOSIS", "https://kosis.kr/openapi/index/index.jsp", "KOSIS_API_KEY",
  "기관 101. 경제활동인구(취업자 · 실업률) DT_1DA7001S · 소비자물가 품목별 DT_1J22112 · 광공업 생산 DT_1JH20201 · 선행종합지수 DT_1C8015 · 동행종합지수 DT_1C8016 · 인구동향 DT_1B8000F. "
  "번호는 화면에서 다시 확인한다(개편 때 바뀐다).",
  e="https://kosis.kr/openapi/Param/statisticsParameterData.do?method=getList&apiKey=<키>&format=json&jsonVD=Y&orgId=101&tblId=DT_1DA7001S&itmId=ALL&objL1=ALL&prdSe=M&newEstPrdCnt=12",
  h="1) kosis.kr/openapi 에서 활용신청 2) 통계표 화면에서 [OpenAPI] > URL 생성 3) 'uv run kit collect get kr.kosis url=<만든 주소>'. 표 번호나 분류 코드를 짐작으로 넣으면 자주 막히니 화면에서 만든 주소를 쓴다.",
  t="분당 200회, 한 번에 4만 칸.")
L("kr.ecos.codes", "ECOS 주요 통계표 번호 모음", "macro", "kr", "market", "일 · 월", "표마다 다름", "한국은행 ECOS", "https://ecos.bok.or.kr/api", "ECOS_API_KEY",
  "받아 본 것: 시장금리 817Y002 · 기준금리 722Y001 · 환율 731Y001 · 소비자물가 901Y009 · M2 161Y005 · 뉴스심리 523Y001. "
  "받아 보지 않은 것(다시 찾을 것): 생산자물가 404Y014 · 수출물가 402Y014 · 수입물가 401Y015 · 소비자심리 511Y002 · 기업경기 512Y · 경제심리 513Y001 · 본원통화 102Y004 · 외환보유액 732Y001 · 경상수지 301Y013.",
  h="'uv run kit collect get kr.ecos.tables keyword=물가' 로 표를 찾고 'kr.ecos.items stat=<번호>' 로 항목 코드를 본 뒤 'kr.ecos stat=... freq=M item=...' 로 받는다. 통계표는 모두 844개.")
L("kr.nowcast", "나우캐스트 (주간 카드 이용 금액 · 배달 지출 · 온라인 채용 · 인구 이동)", "macro", "kr", "industry", "주", "2020", "국가데이터처", "https://data.kostat.go.kr/nowcast/bigmain.do", "",
  "월간 소매판매보다 1~2주 만에 먼저 나온다.", h="주소를 열고 지표를 선택한 뒤 [원자료 다운로드].")
L("kr.moel.employ", "고용보험 가입자 · 구직급여 · 구인배수", "macro", "kr", "industry", "월", "2000년대", "고용노동부 고용행정통계", "https://eis.work24.go.kr", "",
  "다음 달 9일쯤 나와 고용 통계 가운데 가장 빠르다. 업종별 가입자 증감으로 제조업 · 건설 경기를 확인한다.", h="EIS 누리집에서 엑셀을 받거나, 고용노동부 보도자료 '고용행정 통계로 본 노동시장 동향' 첨부를 본다.")
L("kr.bok.calendar", "통계 공표 일정 (한국은행 · 국가통계)", "event", "kr", "market", "연", "올해", "한국은행 · KOSIS", "https://www.bok.or.kr/portal/stats/statsPublictSchdul/listCldr.do", "",
  "어떤 통계가 며칠에 나오는지. 발표 시차를 정할 때 근거로 쓴다. 국가통계 전체 일정(1,380건)은 kosis.kr/serviceInfo/statisPublicationList.do.", h="화면에서 달력을 본다. KOSIS 쪽은 엑셀 저장이 된다.")
L("kr.crefia", "카드 승인 실적", "macro", "kr", "industry", "월 · 분기", "", "여신금융협회", "https://www.crefia.or.kr", "", "업종별 카드 승인액. 소비 흐름.", h="보도자료 첨부를 본다. 빠른 대안은 kr.nowcast 의 주간 카드 이용 금액.")
L("kr.law", "법령 · 입법예고", "event", "kr", "industry", "수시", "", "법제처 국가법령정보", "https://open.law.go.kr", "LAW_OC", "가입할 때 쓴 메일 아이디가 키 역할을 한다.", e="https://www.law.go.kr/DRF/lawSearch.do?OC=<아이디>&target=law&type=JSON&query=<낱말>", h="open.law.go.kr 에서 OPEN API 신청.")
L("kr.gov.brief", "부처 보도자료 (재정경제부 등)", "event", "kr", "market", "수시", "", "각 부처 (공공데이터포털)", "https://www.data.go.kr", DG,
  "정책브리핑(korea.kr) RSS는 2026-07-01에 끝났다(저작권 사유). 부처별 보도자료 API로 받는다.", h="data.go.kr 에서 '보도자료'로 찾아 [활용신청]하고 상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.")

# ================================================================ 산업 · 실물
L("kr.molit.unsold", "미분양 주택 (시군구 · 준공 후)", "industry", "kr", "industry", "월", "2000-12", "국토교통부 통계누리", "https://stat.molit.go.kr/portal/cate/statView.do?hRsId=32", "",
  "2000년부터 있어 건설주 사이클 전체를 볼 수 있다. 준공 후 미분양이 늘면 건설사 현금이 묶인다.", h="주소를 열고 기간을 넣어 조회한 뒤 엑셀로 받는다.")
L("kr.molit.car", "자동차 등록 대수 (시도 · 차종별)", "industry", "kr", "industry", "월", "2011-01", "국토교통부 통계누리", "https://stat.molit.go.kr/portal/cate/statView.do?hRsId=58", "", "", h="주소를 열고 조회한 뒤 엑셀로 받는다.")
L("kr.car.newreg", "자동차 신규 등록 (연료 · 제작사 · 차종별)", "industry", "kr", "company", "월", "", "한국교통안전공단 (공공데이터포털)", "https://www.data.go.kr/data/15059401/openapi.do", DG,
  "전기차가 전체의 몇 %인지(침투율), 제작사별 판매 대수. 다음 달 2일쯤 나온다.",
  e="https://apis.data.go.kr/B553881/newRegistlnfoService_02/getnewRegistlnfoService02", h=DGH + "'uv run kit collect get kr.datago preset=교통안전공단_신규등록 query=<상세 화면의 요청 변수>'")
L("kr.car.motie", "자동차산업 동향 (생산 · 내수 · 수출)", "industry", "kr", "industry", "월", "2010년대", "산업통상부 보도자료", "https://www.motir.go.kr/kor/article/ATCL3f49a5a8c", "", "다음 달 중순. 자동차협회(KAMA) 통계는 유료 회원 전용이라 이 자료로 대신한다.", h="게시판에서 '자동차산업 동향' 글의 첨부를 받는다.")
L("kr.molit.realdeal", "아파트 매매 실거래가", "industry", "kr", "industry", "수시", "2006", "국토교통부 (공공데이터포털)", "https://www.data.go.kr/data/15126469/openapi.do", DG, "",
  e="https://apis.data.go.kr/1613000/RTMSDataSvcAptTrade/getRTMSDataSvcAptTrade?LAWD_CD=11680&DEAL_YMD=202412", h=DGH + "'uv run kit collect get kr.datago preset=국토부_아파트실거래 \"query=LAWD_CD=11680&DEAL_YMD=202412\"' (LAWD_CD = 시군구 다섯 자리)", t="응답은 XML.")
L("kr.logistics.parcel", "택배 물동량", "industry", "kr", "industry", "월", "2020", "국가물류통합정보센터", "https://www.nlic.go.kr/nlic/monthParcelFrght.action", "", "이커머스의 체력이 상자 수로 보인다.", h="주소를 열고 [엑셀] 버튼.")
L("kr.airportal", "항공 여객 · 화물 (항공사 · 노선 · 공항별)", "industry", "kr", "company", "월", "2009", "국토교통부 에어포털", "https://www.airportal.go.kr/stats/transport/chartDetail.do", "", "항공사별 여객 수로 점유율을 본다.", h="조건을 넣어 조회한 뒤 엑셀로 받는다.")
L("kr.highway", "고속도로 통행량", "industry", "kr", "industry", "일", "", "한국도로공사", "https://data.ex.co.kr", "EX_API_KEY", "정유 · 레저 수요.", h="data.ex.co.kr 에서 무료 키를 신청한다.")
L("kr.tour", "방한 외래 관광객 (국적 · 목적별)", "industry", "kr", "industry", "월", "1975-01", "한국관광공사 (공공데이터포털)", "https://www.data.go.kr/data/15105718/fileData.do", "", "중국 · 일본 입국자는 화장품 · 카지노 · 면세 · 항공과 엮는다.", h="주소를 열고 파일을 받는다(로그인 없음). 최신 달은 datalab.visitkorea.or.kr 화면.")
L("kr.dutyfree", "면세점 매출 · 구매 인원 (내국인 · 외국인)", "industry", "kr", "industry", "월", "2010년대", "한국면세점협회", "https://www.kdfa.or.kr", "", "외국인 1인당 매출이 화장품주와 같이 움직인다.", h="산업 동향 메뉴의 표를 본다.")
L("kr.retail.motie", "주요 유통업체 매출 동향 (백화점 · 마트 · 편의점 · 온라인)", "industry", "kr", "industry", "월", "2010년대", "산업통상부 보도자료", "https://www.motir.go.kr/kor/article/ATCL3f49a5a8c", "", "다음 달 25일쯤. 업태별 증감이 한 표에 있다.", h="게시판에서 '주요 유통업체 매출 동향' 글의 첨부를 받는다.")
L("kr.telecom", "유무선 통신 가입자 · 데이터 트래픽", "industry", "kr", "company", "월", "2010년대", "과학기술정보통신부", "https://www.msit.go.kr/bbs/list.do?sCode=user&mPid=74&mId=99", "", "통신사별 가입자 · 5G 전환 속도.", h="게시판에서 달마다 올라오는 엑셀을 받는다.")
L("kr.epsis", "전력 수요 · 발전량 · 계통한계가격(SMP)", "industry", "kr", "industry", "시간 · 일 · 월", "2001", "전력거래소 EPSIS", "https://epsis.kpx.or.kr/epsisnew/selectEkmaSmpShdChart.do?menuId=040202", DG,
  "SMP는 발전 · 가스 회사의 판매 단가다. 화면에서 과거 전체를 본다. API는 지금 값 위주.",
  e="https://apis.data.go.kr/B552115/sukub5mMaxDatetime2/getSukub5mMaxDatetime2", h="화면에서 기간을 넣어 표를 받는다. 지금 수급은 'kr.datago preset=전력거래소_수급'.")
L("kr.opinet", "주유소 판매 가격 · 국제 유가 · 제품 가격", "commodity", "kr", "industry", "일", "2008-04", "한국석유공사 오피넷", "https://www.opinet.co.kr/user/custapi/openApiInfo.do", "OPINET_API_KEY",
  "API는 최근 값 위주라 과거 전체는 화면에서 엑셀로 받는다. 정유 · 화학 · 항공.", e="https://www.opinet.co.kr/api/avgRecentPrice.do?out=json&code=<키>", h="오피넷 누리집에서 무료 API 키를 신청한다.")
L("kr.komis", "광물 가격 (리튬 · 니켈 · 코발트 · 구리)", "commodity", "kr", "industry", "일 · 주 · 월", "", "한국광해광업공단 KOMIS", "https://www.komis.or.kr", "", "2차전지 소재 회사의 판매 가격 · 재고 평가와 엮는다.", h="화면에서 광종을 선택하고 엑셀로 받는다(화면이 스크립트로 그려져 자동 수집은 어렵다). 키 없는 대안: global.imf.commodity.")
L("kr.kopis", "공연 예매 통계", "industry", "kr", "industry", "일", "2019", "예술경영지원센터 KOPIS", "https://www.kopis.or.kr/por/cs/openapi/openApiInfo.do", "KOPIS_API_KEY", "",
  e="http://www.kopis.or.kr/openApi/restful/boxoffice?service=<키>&ststype=day&date=20241201", h="KOPIS 누리집에서 키를 신청한다. 응답은 XML.")
L("kr.circle", "음반 판매량 · 음원 차트", "industry", "kr", "company", "주 · 월", "2010", "써클차트", "https://circlechart.kr/page_chart/album.circle", "", "엔터 4사의 컴백 성적표.", h="화면의 표를 본다.", t="비공식. robots.txt는 /page_chart 만 허용한다.")
L("kr.container", "수출입 컨테이너 처리 실적", "industry", "kr", "industry", "월", "", "해양수산부 (공공데이터포털)", "https://www.data.go.kr/data/15059131/openapi.do", DG, "항만 물동량.",
  e="https://apis.data.go.kr/1192000/SsopCargContnImxprt2/Ym", h=DGH + "'uv run kit collect get kr.datago preset=해수부_컨테이너 query=<상세 화면의 요청 변수>'")
L("kr.kcci.history", "컨테이너 운임지수 KCCI 과거 전체", "commodity", "kr", "industry", "주", "2022-11", "한국해양진흥공사 (공공데이터포털)", "https://www.data.go.kr/data/15131881/fileData.do", "", "kr.freight.kcci 는 이번 주 · 지난주만 준다. 과거 전체는 이 파일.", h="주소를 열고 파일을 받는다.")
L("kr.hira.drug", "의약품 사용량 (성분 · 지역별)", "industry", "kr", "industry", "월", "", "건강보험심사평가원 (공공데이터포털)", "https://www.data.go.kr/data/15047819/openapi.do", DG, "제약사의 처방 추세.",
  h=DGH + "상세 화면의 요청 주소를 'kr.datago url=...' 에 넣는다.")
L("kr.weather.asos", "기상 관측 일자료 (지점별 기온 · 강수)", "event", "kr", "market", "일", "1904-04", "기상청 (공공데이터포털)", "https://www.data.go.kr/data/15059093/openapi.do", DG,
  "음료 · 빙과 · 의류 · 도시가스 수요. 키 없는 대안: alt.weather.",
  e="https://apis.data.go.kr/1360000/AsosDalyInfoService/getWthrDataList?dataType=JSON&dataCd=ASOS&dateCd=DAY&startDt=20240101&endDt=20241231&stnIds=108", h=DGH + "'uv run kit collect get kr.datago preset=기상청_일자료'", t="공공누리 1유형(출처 표시만 하면 자유 이용).")
L("kr.disaster", "긴급재난문자", "event", "kr", "market", "수시", "2023-03 (등록 기준)", "행정안전부 재난안전데이터공유플랫폼", "https://www.safetydata.go.kr/disaster-data/view?dataSn=228", "SAFETYDATA_API_KEY", "산불 · 폭염 · 전염병 같은 사건의 시각.", h="플랫폼에서 키를 신청한다. 화면에서는 100건까지 본다.")

# ================================================================ 뉴스 · 커뮤니티 · 관심도
L("kr.news.naver", "네이버 뉴스 검색 (최신 1000건)", "text", "kr", "company", "수시", "최신만", "네이버", "https://api.ncloud-docs.com/docs/naver-api-hub-search-news", "NAVER_HUB_CLIENT_ID",
  "날짜를 지정해 과거를 받을 수 없다(최신순 1000건). 과거 제목은 alt.news.google, 과거 본문은 kr.news.bigkinds.",
  e="https://naverapihub.apigw.ntruss.com/search/v1/news?query=<낱말>&display=100&start=1&sort=date",
  h="1) 네이버 클라우드 콘솔 > NAVER API HUB > Application 등록(검색) 2) 'uv run kit keys set NAVER_HUB_CLIENT_ID' · 'NAVER_HUB_CLIENT_SECRET' 3) kit.connectors.naver_news.search('삼성전자')",
  t="하루 25,000회. 옛 개발자센터 키는 2027-06-30까지.")
L("kr.news.bigkinds", "빅카인즈 뉴스 (기간을 정해 과거 기사 검색)", "text", "kr", "company", "일", "1990", "한국언론진흥재단", "https://www.bigkinds.or.kr", "",
  "과거 뉴스를 가장 길게, 본문 일부까지 받을 수 있는 무료 창구.", h="1) 가입 · 로그인 2) 낱말과 기간을 넣어 검색 3) [분석 결과 및 시각화] > [엑셀 다운로드]", t="검색 결과 2만 건까지(2020년 안내 기준). 손으로 받는다.")
L("kr.datalab", "네이버 검색어 트렌드 · 쇼핑 인사이트", "sentiment", "kr", "company", "일", "2016-01 (쇼핑 2017-08)", "네이버 데이터랩", "https://api.ncloud-docs.com/docs/naver-api-hub-search-trend", "NAVER_HUB_CLIENT_ID",
  "기간 안 최댓값을 100으로 둔 상대값이라 기간을 바꾸면 숫자가 달라진다. 서로 다른 기간을 이어 붙이면 안 된다.",
  e="POST https://openapi.naver.com/v1/datalab/search (본문 JSON: startDate · endDate · timeUnit · keywordGroups)", t="주제어 5묶음, 묶음마다 검색어 20개.")
L("kr.community.naver", "네이버 종목토론방", "text", "kr", "company", "수시", "2018-03", "네이버 증권", "https://stock.naver.com/domestic/stock/005930/discussion", "",
  "글 번호가 전 종목 공통으로 시간순이다(8천만 = 2018-03, 1.2억 = 2020-03, 2억 = 2021-09, 4.3억 = 2026-12). 받는 함수는 만들지 않았다.",
  e="https://m.stock.naver.com/front-api/discussion/list?discussionType=domesticStock&itemCode=005930&pageSize=20&offset=-<글 번호>",
  t="robots.txt가 전체 수집을 금지하고 응답에 닉네임 · 프로필 번호가 들어 있다. 긁어 모으지 않는다.")
L("kr.community.others", "그 밖의 주식 커뮤니티 (디시 · 에펨코리아 · 팍스넷 · 토스)", "text", "kr", "company", "수시", "미확인", "여러 곳", "https://www.paxnet.co.kr", "",
  "디시 · 에펨코리아는 robots.txt가 AI 봇을 막고, 뽐뿌는 403, 토스 웹 화면에는 글이 없다. 팍스넷만 robots.txt가 허용한다.", t="자동 수집은 권하지 않는다. 대안: alt.telegram(공개 채널) · alt.wiki.views(관심도).")
L("kr.youtube", "유튜브 채널 · 영상 통계", "text", "kr", "company", "수시", "채널 개설일", "YouTube Data API", "https://developers.google.com/youtube/v3", "YOUTUBE_API_KEY",
  "조회수는 지금 누적값만 준다(그날의 조회수는 없음).", e="https://www.googleapis.com/youtube/v3/search?part=snippet&channelId=<채널>&publishedAfter=2024-01-01T00:00:00Z&key=<키>",
  h="구글 클라우드 콘솔에서 YouTube Data API v3 를 켜고 API 키를 만든다.", t="하루 1만 단위(검색 1회 = 100 단위). 받은 자료를 30일 넘게 보관하면 정책 위반 소지.")
L("kr.trends.google", "구글 트렌드", "sentiment", "kr", "company", "일 · 주", "2004", "Google", "https://trends.google.com", "", "공식 API는 승인받은 개발자만 쓰는 시험판(최근 5년). 예전 도구 pytrends 는 2025-04에 멈췄다.", h="화면에서 낱말과 기간을 넣고 CSV로 받는다.", t="익명 자동 호출은 429.")
L("kr.hf.news", "한국어 뉴스 공개 묶음 (허깅페이스)", "text", "kr", "market", "한 번", "2022-07", "여러 사람", "https://huggingface.co/datasets/daekeun-ml/naver-news-summarization-ko", "",
  "날짜가 있는 것은 이것(약 2.7만 건)뿐이다. 2015~2025 종목 · 날짜별 뉴스 묶음은 공개된 것을 찾지 못했다.", h="허깅페이스에서 파일을 받는다.")
