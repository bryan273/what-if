"""Public protocol contracts & Zhihu integration interfaces for WHAT IF? (by Unfoldia)."""

from .contracts import (
    DecisionBeat,
    OutcomeBranch,
    ScenarioContract,
    ZhihuCitation,
    normalize_outcome_weights,
    validate_scenario_contract,
)
from .zhihu_oauth import (
    ZhihuMemberProfile,
    ZhihuOAuthConfig,
    build_authorize_url,
    generate_pkce_pair,
    normalize_zhihu_member,
    verify_oauth_state,
)

__all__ = [
    "ZhihuCitation",
    "OutcomeBranch",
    "DecisionBeat",
    "ScenarioContract",
    "normalize_outcome_weights",
    "validate_scenario_contract",
    "ZhihuOAuthConfig",
    "ZhihuMemberProfile",
    "generate_pkce_pair",
    "build_authorize_url",
    "verify_oauth_state",
    "normalize_zhihu_member",
]
