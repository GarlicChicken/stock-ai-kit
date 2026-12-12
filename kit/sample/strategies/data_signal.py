"""예시 4: 추가 데이터 (market.data)

추가 데이터 표(가상)에서 최근 4주 외국인 순매수가 많은 8종목을 담습니다.
금리가 석 달 전보다 높거나, 지표의 그때 발표값이 내려갔으면 절반만 담습니다.
공개일 다음 날부터 보이는 규칙 · 그때 발표값 · 투자 대상 종목만 보이는 규칙을 시험합니다.
"""

from kit.helpers import equal_weight, scale, top

NAME = "추가 데이터 예시"
DESCRIPTION = "최근 4주 외국인 순매수 상위 8종목. 금리가 오르거나 지표가 내려가면 절반만."
REBALANCE = "2weeks"


def decide(market):
    flow = market.data("sample/flows", days=28)
    if flow.empty:
        return {}
    score = flow.groupby("code")["foreign_net"].sum()
    score = score[score.index.isin(market.tradable())]
    weights = equal_weight(top(score, 8))
    rate = market.data("sample/rate")
    index = market.data("sample/vintage")
    risk = len(rate) > 3 and rate["value"].iloc[-1] > rate["value"].iloc[-4]
    risk = risk or (len(index) > 1 and index["value"].iloc[-1] < index["value"].iloc[-2])
    return scale(weights, 0.5) if risk else weights
