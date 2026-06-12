"""FamilyWMInsightAgent — 가족 자산/연금/부동산을 통합 요약하고 가족 단위 리스크를 계산한다."""
from src.core.trace import add_trace
from src.tools.financial_tools import family_wm_overview


def family_wm_agent(data, trace, requester_id):
    overview = family_wm_overview(data)
    add_trace(
        trace,
        "FamilyWMInsightAgent",
        "integrate_asset_pension_real_estate",
        {"requester_id": requester_id, "data_sources": ["assets", "transactions", "consents"]},
        overview,
    )
    return overview
