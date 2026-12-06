import json
import pathlib
import pytest

from whatif_protocol import (
    DecisionBeat,
    OutcomeBranch,
    ScenarioContract,
    ZhihuCitation,
    ZhihuOAuthConfig,
    build_authorize_url,
    generate_pkce_pair,
    normalize_outcome_weights,
    normalize_zhihu_member,
    validate_scenario_contract,
    verify_oauth_state,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load_samples():
    raw = json.loads((REPO_ROOT / "samples" / "featured_spotlights_sample.json").read_text(encoding="utf-8"))
    out = []
    for item in raw:
        citations = [ZhihuCitation(**c) for c in item["citations"]]
        beats = [
            DecisionBeat(
                beat_index=b["beat_index"],
                prompt=b["prompt"],
                choice_a_label=b["choice_a_label"],
                choice_b_label=b["choice_b_label"],
                outcomes_a=[OutcomeBranch(**o) for o in b["outcomes_a"]],
                outcomes_b=[OutcomeBranch(**o) for o in b["outcomes_b"]],
            )
            for b in item["beats"]
        ]
        out.append(
            ScenarioContract(
                slug=item["slug"],
                domain=item["domain"],
                title_zh=item["title_zh"],
                title_en=item["title_en"],
                dilemma_summary=item["dilemma_summary"],
                citations=citations,
                beats=beats,
            )
        )
    return out


def test_sample_scenarios_pass_all_invariants():
    scenarios = _load_samples()
    assert len(scenarios) == 2
    for sc in scenarios:
        validate_scenario_contract(sc)


def test_normalize_outcome_weights_exact_100():
    pcts = normalize_outcome_weights([1.0, 1.0, 1.0])
    assert sum(pcts) == 100
    assert sorted(pcts) == [33, 33, 34]


def test_rejects_non_zhihu_citation_host():
    bad = ZhihuCitation(
        citation_id="c1",
        question_title="Q",
        author_label="A",
        excerpt="E",
        url="https://example.com/post/1",
        stance="pro_a",
    )
    with pytest.raises(ValueError, match="zhihu.com"):
        bad.validate()


def test_zhihu_oauth_pkce_and_state_guard():
    verifier, challenge = generate_pkce_pair()
    assert len(verifier) >= 43
    assert len(challenge) >= 40
    cfg = ZhihuOAuthConfig(client_id="demo_client_id", redirect_uri="https://getunfoldia.com/whatif/")
    state = "state_token_1234567890"
    auth_url = build_authorize_url(cfg, state=state, code_challenge=challenge)
    assert "code_challenge_method=S256" in auth_url
    assert verify_oauth_state(state, state) is True
    assert verify_oauth_state(state, "tampered_state_token") is False


def test_normalize_zhihu_member_profile():
    member = normalize_zhihu_member({"id": "90236", "url_token": "bryan--42", "name": "Ming En"})
    assert member.uid == "90236"
    assert member.url_token == "bryan--42"


def test_zero_em_dashes_in_public_repo():
    for fp in REPO_ROOT.rglob("*"):
        if fp.is_file() and fp.suffix in {".md", ".py", ".json"} and ".git" not in fp.parts:
            txt = fp.read_text(encoding="utf-8")
            assert "\u2014" not in txt, f"Found em-dash in {fp.relative_to(REPO_ROOT)}"
