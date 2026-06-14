"""Unit tests for Backend company CRUD endpoints."""

import pytest
from unittest.mock import MagicMock, AsyncMock
from fastapi import HTTPException
from api.routes.companies import get_my_company, save_company, CompanyCreateUpdate
from core.models import Company, Profile
from uuid import uuid4


@pytest.mark.asyncio
async def test_get_my_company_not_found():
    """Verify that get_my_company raises a 404 if no company is found."""
    mock_db = MagicMock()
    # Mock database session execute to return an empty result
    mock_execute_res = MagicMock()
    mock_execute_res.scalar_one_or_none.return_value = None
    mock_db.execute = AsyncMock(return_value=mock_execute_res)

    mock_user = MagicMock(spec=Profile)
    mock_user.id = uuid4()

    with pytest.raises(HTTPException) as exc_info:
        await get_my_company(db=mock_db, current_user=mock_user)

    assert exc_info.value.status_code == 404
    assert "Company profile not found" in exc_info.value.detail


@pytest.mark.asyncio
async def test_get_my_company_success():
    """Verify that get_my_company returns the company details successfully."""
    mock_db = MagicMock()
    
    mock_company = Company(
        id=uuid4(),
        user_id=uuid4(),
        name="ByteFlow Technologies",
        industry="SaaS",
        city="Lahore",
        whatsapp_number="+92 300 1234567",
        currency="PKR",
        integrations={"quickbooks": True},
        permitted_actions={"whatsapp_alerts": True}
    )

    mock_execute_res = MagicMock()
    mock_execute_res.scalar_one_or_none.return_value = mock_company
    mock_db.execute = AsyncMock(return_value=mock_execute_res)

    mock_user = MagicMock(spec=Profile)
    mock_user.id = mock_company.user_id

    res = await get_my_company(db=mock_db, current_user=mock_user)

    assert res["name"] == "ByteFlow Technologies"
    assert res["industry"] == "SaaS"
    assert res["city"] == "Lahore"
    assert res["whatsapp_number"] == "+92 300 1234567"
    assert res["integrations"]["quickbooks"] is True


@pytest.mark.asyncio
async def test_save_company_new():
    """Verify that save_company creates a new record if none exists."""
    mock_db = MagicMock()
    
    # 1. First execute (lookup existing) returns None
    mock_execute_res = MagicMock()
    mock_execute_res.scalar_one_or_none.return_value = None
    mock_db.execute = AsyncMock(return_value=mock_execute_res)
    mock_db.flush = AsyncMock()
    mock_db.commit = AsyncMock()

    mock_user = MagicMock(spec=Profile)
    mock_user.id = uuid4()

    input_data = CompanyCreateUpdate(
        name="New Company",
        industry="Retail",
        city="Karachi",
        whatsapp_number="+92 300 7654321",
        currency="PKR",
        integrations={"xero": True},
        permitted_actions={"board_pdf": True}
    )

    res = await save_company(input_data=input_data, db=mock_db, current_user=mock_user)

    assert res["name"] == "New Company"
    assert res["industry"] == "Retail"
    assert res["city"] == "Karachi"
    assert res["whatsapp_number"] == "+92 300 7654321"
    assert res["integrations"]["xero"] is True
    assert res["permitted_actions"]["board_pdf"] is True
    
    # Verify company was added to db session
    mock_db.add.assert_called_once()
    mock_db.commit.assert_called_once()
