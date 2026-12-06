"""Zhihu OAuth 2.0 + PKCE authorization helper & profile normalizer (zero embedded secrets)."""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import secrets
from dataclasses import dataclass
from typing import Any, Dict, Tuple
from urllib.parse import urlencode


@dataclass(frozen=True)
class ZhihuOAuthConfig:
    client_id: str
    redirect_uri: str
    authorize_endpoint: str = "https://www.zhihu.com/oauth2/authorize"
    scope: str = "read:profile"

    @classmethod
    def from_env(cls) -> "ZhihuOAuthConfig":
        cid = os.environ.get("ZHIHU_CLIENT_ID", "").strip()
        redir = os.environ.get("ZHIHU_REDIRECT_URI", "https://getunfoldia.com/whatif/").strip()
        if not cid:
            raise RuntimeError("ZHIHU_CLIENT_ID environment variable is required")
        return cls(client_id=cid, redirect_uri=redir)


@dataclass(frozen=True)
class ZhihuMemberProfile:
    uid: str
    url_token: str
    display_name: str
    avatar_url: str
    headline: str


def generate_pkce_pair() -> Tuple[str, str]:
    """Generate RFC 7636 PKCE (code_verifier, S256 code_challenge)."""
    verifier = secrets.token_urlsafe(48)
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    challenge = base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")
    return verifier, challenge


def build_authorize_url(cfg: ZhihuOAuthConfig, state: str, code_challenge: str) -> str:
    if len(state) < 16:
        raise ValueError("OAuth state token must be at least 16 characters")
    params = {
        "response_type": "code",
        "client_id": cfg.client_id,
        "redirect_uri": cfg.redirect_uri,
        "scope": cfg.scope,
        "state": state,
        "code_challenge": code_challenge,
        "code_challenge_method": "S256",
    }
    return f"{cfg.authorize_endpoint}?{urlencode(params)}"


def verify_oauth_state(expected_state: str, returned_state: str) -> bool:
    if not expected_state or not returned_state:
        return False
    return hmac.compare_digest(expected_state.encode("utf-8"), returned_state.encode("utf-8"))


def normalize_zhihu_member(payload: Dict[str, Any]) -> ZhihuMemberProfile:
    uid = str(payload.get("id") or payload.get("uid") or "").strip()
    if not uid:
        raise ValueError("Zhihu profile payload missing member id")
    return ZhihuMemberProfile(
        uid=uid,
        url_token=str(payload.get("url_token") or "").strip(),
        display_name=str(payload.get("name") or "知乎用户").strip(),
        avatar_url=str(payload.get("avatar_url") or "").strip(),
        headline=str(payload.get("headline") or "").strip(),
    )
