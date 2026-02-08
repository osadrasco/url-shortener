from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, HttpUrl


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    short_code: str
    short_url: str


class StatsResponse(BaseModel):
    short_code: str
    original_url: str
    created_at: datetime
    clicks: int


class RecentItem(BaseModel):
    short_code: str
    original_url: str
    short_url: str
    created_at: datetime
    clicks: int


class SummaryResponse(BaseModel):
    total_links: int
    recent: list[RecentItem]
