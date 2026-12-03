"""Holidays H1 prototype — package init."""

from .calendars import MARKETS, BursaMalaysia, NasdaqStockholm
from .philippine_stock_exchange import PhilippineStockExchange
from .engine import (
    add_business_days,
    business_days_between,
    is_business_day,
    market_status,
    next_business_day,
    previous_business_day,
    settlement_date,
    trading_day_table,
)

__all__ = [
    "MARKETS", "BursaMalaysia", "NasdaqStockholm", "PhilippineStockExchange",
    "add_business_days", "business_days_between", "is_business_day",
    "market_status", "next_business_day", "previous_business_day",
    "settlement_date", "trading_day_table",
]
__version__ = "0.1.0-prototype"
