"""Pydantic models for SWB API JSON (snake_case, matches backend)."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, computed_field, field_validator


class Customer(BaseModel):
    """`GET /api/customer/` result row."""

    model_config = ConfigDict(extra="ignore")

    id: int
    email: str = ""
    name: str = ""
    stripe_customer_id: str | None = None


class CustomerListResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    results: list[Customer] = Field(default_factory=list)

    @field_validator("results", mode="before")
    @classmethod
    def _none_results_c(cls, v: object) -> object:
        return v if v is not None else []


class PurchaseHistoryItem(BaseModel):
    """Line item on a sale; license string is `code` when present."""

    model_config = ConfigDict(extra="ignore")

    id: int = 0
    created: datetime | None = None
    product_name: str = ""
    code: str = ""
    type: int = 0
    reference: str = ""


class PaddleSubscription(BaseModel):
    """Embedded Paddle metadata from SWB (not from Paddle vendor API)."""

    model_config = ConfigDict(extra="ignore")

    id: str = ""
    created_at: datetime | None = None
    updated_at: datetime | None = None
    cancel_url: str = ""
    checkout_id: str = ""
    currency: str = ""
    email: str = ""
    event_time: datetime | None = None
    marketing_consent: bool = False
    next_bill_date: datetime | None = None
    quantity: float = 0
    source: str = ""
    status: str = ""
    update_url: str = ""
    paused_at: datetime | None = None
    paused_from: datetime | None = None
    paused_reason: str = ""
    is_deleted: bool = False


class PurchaseHistory(BaseModel):
    """`GET /api/sales/` result row."""

    model_config = ConfigDict(extra="ignore")

    id: int = 0
    created: datetime | None = None
    product_description: str = ""
    txn_id: str = ""
    type: int = 0
    quantity: int = 0
    source: str = ""
    earnings: float = 0
    tax: float = 0
    fee: float = 0
    gross: float = 0
    subscription_status: str = ""
    subscription_next_bill_date: datetime | None = None
    subscription_payment_id: str | None = None
    is_managed_trial: bool = False
    is_trial_expired: bool = False
    trial_start: datetime | None = None
    trial_end: datetime | None = None
    is_refunded: bool = False
    items: list[PurchaseHistoryItem] = Field(default_factory=list)
    paddle_subscription: PaddleSubscription | None = None

    @field_validator("items", mode="before")
    @classmethod
    def _none_items(cls, v: object) -> object:
        return v if v is not None else []

    @computed_field  # type: ignore[prop-decorator]
    @property
    def is_active_subscription(self) -> bool:
        ps = self.paddle_subscription
        if ps is None or not ps.id:
            return False
        return ps.status == "active" and not self.is_refunded


class SalesListResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    results: list[PurchaseHistory] = Field(default_factory=list)

    @field_validator("results", mode="before")
    @classmethod
    def _none_results_s(cls, v: object) -> object:
        return v if v is not None else []
