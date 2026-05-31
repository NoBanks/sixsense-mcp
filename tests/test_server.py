"""Smoke tests for sixsense-mcp."""

import os
from unittest.mock import patch

import pytest

from sixsense_mcp.schemas import (
    IdentifyVisitorInput,
    EnrichAccountInput,
    EnrichEmailInput,
    GetIntentScoreInput,
    ListBuyingStageAccountsInput,
    CheckSegmentMembershipInput,
    ListSegmentsInput,
    ListIntentTopicsInput,
)
from sixsense_mcp.server import list_tools
from sixsense_mcp.client import SixsenseClient, SixsenseAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = dict(os.environ)
    for key in list(os.environ.keys()):
        if key.startswith("SIXSENSE_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {"identify_visitor", "enrich_account", "enrich_email", "get_intent_score", "list_buying_stage_accounts", "check_segment_membership", "list_segments", "list_intent_topics"}


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    for t in await list_tools():
        assert t.description and len(t.description) > 20


def test_identify_visitor_valid():
    inp = IdentifyVisitorInput(ip_address="8.8.8.8")
    assert inp.ip_address == "8.8.8.8"


def test_enrich_account_valid():
    inp = EnrichAccountInput(domain="example.com")
    assert inp.domain == "example.com"


def test_enrich_email_valid():
    inp = EnrichEmailInput(email="ceo@example.com")
    assert inp.email == "ceo@example.com"


def test_get_intent_score_valid():
    inp = GetIntentScoreInput(domain="example.com")
    assert inp.domain == "example.com"


def test_list_buying_stage_accounts_default():
    inp = ListBuyingStageAccountsInput()
    assert inp.stage is None


def test_list_buying_stage_accounts_with_stage():
    inp = ListBuyingStageAccountsInput(stage="decision")
    assert inp.stage == "decision"


def test_check_segment_membership_valid():
    inp = CheckSegmentMembershipInput(domain="example.com")
    assert inp.domain == "example.com"


def test_list_segments_default():
    inp = ListSegmentsInput()
    assert inp.limit == 50


def test_list_intent_topics_default():
    inp = ListIntentTopicsInput()
    assert inp.limit == 50


def test_client_with_api_key():
    with patch.dict(os.environ, {"SIXSENSE_API_KEY": "test-key"}, clear=True):
        client = SixsenseClient()
        assert client is not None


def test_sixsense_api_error_carries_status_code():
    err = SixsenseAPIError(status_code=401, message="unauthorized")
    assert err.status_code == 401
    assert err.message == "unauthorized"
