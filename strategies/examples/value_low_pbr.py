"""
예시: 저PBR + 수익성 (가치 전략)

- 오늘 알 수 있는 가장 최근 사업보고서로 PBR · ROE 를 계산합니다 (market.ratios()).
  사업보고서는 공시된 다음 날부터 보입니다. 재무 표(data/fundamentals.parquet)가 있어야 합니다.
- 흑자이고 ROE 5% 이상인 종목 중 PBR 이 가장 낮은 20종목을 같은 비중으로 담습니다.
- 금융업(은행 · 보험 · 증권)은 2023 사업연도부터만 재무가 있어 그 전에는 자연히 빠집니다.
"""

from kit.helpers import equal_weight

NAME = "저PBR 수익성"
DESCRIPTION = "흑자 · ROE 5% 이상 중 PBR 낮은 20종목, 매달 다시 고름"
REBALANCE = "monthly"


def decide(market):
    r = market.ratios(market.tradable())
    r = r[(r["PER"] > 0) & (r["ROE"] >= 0.05) & (r["PBR"] > 0)]
    if r.empty:
        return {}
    pick = r.sort_values("PBR").head(20).index
    return equal_weight(list(pick))
