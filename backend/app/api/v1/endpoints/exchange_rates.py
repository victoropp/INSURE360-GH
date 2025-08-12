"""
Exchange Rate Management Module - Multi-Currency Support
Comprehensive currency management for insurance operations
"""

from fastapi import APIRouter, HTTPException, Query, Body
from typing import Dict, Any, List, Optional
from datetime import datetime, date, timedelta
from decimal import Decimal
from enum import Enum
import uuid

router = APIRouter()

class CurrencyCode(str, Enum):
    """ISO 4217 Currency Codes"""
    GHS = "GHS"  # Ghana Cedi (Base Currency)
    USD = "USD"  # US Dollar
    EUR = "EUR"  # Euro
    GBP = "GBP"  # British Pound
    NGN = "NGN"  # Nigerian Naira
    ZAR = "ZAR"  # South African Rand
    XOF = "XOF"  # West African CFA Franc
    CNY = "CNY"  # Chinese Yuan
    JPY = "JPY"  # Japanese Yen
    CHF = "CHF"  # Swiss Franc
    CAD = "CAD"  # Canadian Dollar
    AUD = "AUD"  # Australian Dollar

class RateType(str, Enum):
    SPOT = "spot"
    FORWARD = "forward"
    FIXING = "fixing"
    AVERAGE = "average"
    MONTH_END = "month_end"
    YEAR_END = "year_end"

class RateSource(str, Enum):
    BOG = "Bank of Ghana"
    REUTERS = "Reuters"
    BLOOMBERG = "Bloomberg"
    CENTRAL_BANK = "Central Bank"
    COMMERCIAL_BANK = "Commercial Bank"
    MANUAL = "Manual Entry"
    API = "External API"

# In-memory storage (replace with database in production)
exchange_rates = []  # Current/latest rates
daily_rates = {}  # Date-based rates: {date: {currency_pair: rate_info}}
currency_pairs = []
rate_history = []
currency_settings = {}
rate_calendar = {}  # Calendar view of rates
rate_cache = {}  # Cache for quick lookups

# Initialize base configuration
def init_currency_data():
    global currency_settings, exchange_rates, daily_rates, rate_calendar
    
    # Currency configuration
    currency_settings = {
        "base_currency": "GHS",
        "reporting_currency": "GHS",
        "decimal_places": {
            "GHS": 2,
            "USD": 2,
            "EUR": 2,
            "GBP": 2,
            "JPY": 0,
            "default": 2
        },
        "active_currencies": [
            {"code": "GHS", "name": "Ghana Cedi", "symbol": "₵", "is_base": True},
            {"code": "USD", "name": "US Dollar", "symbol": "$", "is_major": True},
            {"code": "EUR", "name": "Euro", "symbol": "€", "is_major": True},
            {"code": "GBP", "name": "British Pound", "symbol": "£", "is_major": True},
            {"code": "NGN", "name": "Nigerian Naira", "symbol": "₦", "is_regional": True},
            {"code": "ZAR", "name": "South African Rand", "symbol": "R", "is_regional": True},
            {"code": "XOF", "name": "West African CFA", "symbol": "CFA", "is_regional": True},
        ],
        "update_frequency": "daily",
        "auto_update_enabled": True,
        "rate_tolerance": 0.05,  # 5% tolerance for rate validation
        "triangulation_enabled": True  # Allow cross-rate calculation
    }
    
    # Initialize current exchange rates
    current_date = datetime.now().date()
    exchange_rates = [
        {
            "rate_id": str(uuid.uuid4()),
            "from_currency": "USD",
            "to_currency": "GHS",
            "rate": 15.45,
            "rate_type": RateType.SPOT,
            "source": RateSource.BOG,
            "effective_date": current_date.isoformat(),
            "expiry_date": None,
            "bid_rate": 15.43,
            "ask_rate": 15.47,
            "mid_rate": 15.45,
            "is_active": True,
            "created_date": datetime.now().isoformat(),
            "created_by": "system"
        },
        {
            "rate_id": str(uuid.uuid4()),
            "from_currency": "EUR",
            "to_currency": "GHS",
            "rate": 16.85,
            "rate_type": RateType.SPOT,
            "source": RateSource.BOG,
            "effective_date": current_date.isoformat(),
            "expiry_date": None,
            "bid_rate": 16.82,
            "ask_rate": 16.88,
            "mid_rate": 16.85,
            "is_active": True,
            "created_date": datetime.now().isoformat(),
            "created_by": "system"
        },
        {
            "rate_id": str(uuid.uuid4()),
            "from_currency": "GBP",
            "to_currency": "GHS",
            "rate": 19.65,
            "rate_type": RateType.SPOT,
            "source": RateSource.BOG,
            "effective_date": current_date.isoformat(),
            "expiry_date": None,
            "bid_rate": 19.62,
            "ask_rate": 19.68,
            "mid_rate": 19.65,
            "is_active": True,
            "created_date": datetime.now().isoformat(),
            "created_by": "system"
        },
        {
            "rate_id": str(uuid.uuid4()),
            "from_currency": "NGN",
            "to_currency": "GHS",
            "rate": 0.0097,
            "rate_type": RateType.SPOT,
            "source": RateSource.CENTRAL_BANK,
            "effective_date": current_date.isoformat(),
            "expiry_date": None,
            "bid_rate": 0.0096,
            "ask_rate": 0.0098,
            "mid_rate": 0.0097,
            "is_active": True,
            "created_date": datetime.now().isoformat(),
            "created_by": "system"
        }
    ]
    
    # Initialize historical daily rates for the last 90 days
    currencies_to_init = [("USD", 15.45), ("EUR", 16.85), ("GBP", 19.65), ("NGN", 0.0097)]
    
    for i in range(90):
        hist_date = current_date - timedelta(days=i)
        date_key = hist_date.isoformat()
        daily_rates[date_key] = {}
        
        for from_curr, base_rate in currencies_to_init:
            # Add realistic daily variations (±0.5% random walk)
            import random
            variation = 1 + (random.random() - 0.5) * 0.01
            daily_rate = round(base_rate * variation, 4)
            
            pair_key = f"{from_curr}/GHS"
            daily_rates[date_key][pair_key] = {
                "rate_id": str(uuid.uuid4()),
                "from_currency": from_curr,
                "to_currency": "GHS",
                "rate": daily_rate,
                "rate_type": RateType.FIXING,
                "source": RateSource.BOG,
                "effective_date": date_key,
                "bid_rate": round(daily_rate * 0.998, 4),
                "ask_rate": round(daily_rate * 1.002, 4),
                "mid_rate": daily_rate,
                "is_active": i == 0,  # Only today's rate is active
                "created_date": datetime.now().isoformat(),
                "created_by": "system",
                "is_holiday": hist_date.weekday() >= 5,  # Weekend
                "is_interpolated": False
            }
            
            # Also add to history
            rate_history.append(daily_rates[date_key][pair_key].copy())

init_currency_data()

@router.get("/current")
async def get_current_rates(
    from_currency: Optional[str] = Query(None, description="Source currency code"),
    to_currency: Optional[str] = Query(None, description="Target currency code"),
    rate_type: Optional[RateType] = Query(None, description="Type of rate"),
    as_of_date: Optional[str] = Query(None, description="Effective date (YYYY-MM-DD)")
):
    """Get current exchange rates"""
    
    filtered_rates = exchange_rates.copy()
    
    if from_currency:
        filtered_rates = [r for r in filtered_rates if r["from_currency"] == from_currency]
    if to_currency:
        filtered_rates = [r for r in filtered_rates if r["to_currency"] == to_currency]
    if rate_type:
        filtered_rates = [r for r in filtered_rates if r["rate_type"] == rate_type]
    if as_of_date:
        filtered_rates = [r for r in filtered_rates if r["effective_date"] <= as_of_date]
    
    # Only return active rates
    filtered_rates = [r for r in filtered_rates if r.get("is_active", True)]
    
    return {
        "rates": filtered_rates,
        "base_currency": currency_settings["base_currency"],
        "as_of": as_of_date or datetime.now().date().isoformat(),
        "total": len(filtered_rates)
    }

@router.get("/rates/date/{date}")
async def get_rates_by_date(
    date: str,
    from_currency: Optional[str] = Query(None),
    to_currency: Optional[str] = Query(None)
):
    """Get exchange rates for a specific date"""
    
    # Check if date exists in daily_rates
    if date not in daily_rates:
        # Try to find nearest date
        available_dates = sorted(daily_rates.keys())
        nearest_date = min(available_dates, key=lambda d: abs((datetime.fromisoformat(d) - datetime.fromisoformat(date)).days))
        
        # If nearest date is more than 7 days away, return error
        days_diff = abs((datetime.fromisoformat(nearest_date) - datetime.fromisoformat(date)).days)
        if days_diff > 7:
            raise HTTPException(status_code=404, detail=f"No rates available for {date}")
        
        # Use nearest date rates
        date_rates = daily_rates[nearest_date].copy()
        for pair in date_rates:
            date_rates[pair]["is_interpolated"] = True
            date_rates[pair]["original_date"] = nearest_date
    else:
        date_rates = daily_rates[date]
    
    # Filter by currencies if specified
    if from_currency or to_currency:
        filtered_rates = {}
        for pair_key, rate_info in date_rates.items():
            if from_currency and rate_info["from_currency"] != from_currency:
                continue
            if to_currency and rate_info["to_currency"] != to_currency:
                continue
            filtered_rates[pair_key] = rate_info
        date_rates = filtered_rates
    
    return {
        "date": date,
        "rates": date_rates,
        "total_pairs": len(date_rates),
        "is_weekend": datetime.fromisoformat(date).weekday() >= 5,
        "is_holiday": any(r.get("is_holiday", False) for r in date_rates.values())
    }

@router.post("/rates/date/{date}")
async def set_rates_for_date(date: str, rates: List[Dict[str, Any]]):
    """Set or update exchange rates for a specific date"""
    
    global daily_rates
    
    if date not in daily_rates:
        daily_rates[date] = {}
    
    updated_count = 0
    for rate_data in rates:
        pair_key = f"{rate_data['from_currency']}/{rate_data['to_currency']}"
        
        # Create rate entry
        daily_rates[date][pair_key] = {
            "rate_id": str(uuid.uuid4()),
            "from_currency": rate_data["from_currency"],
            "to_currency": rate_data["to_currency"],
            "rate": rate_data["rate"],
            "rate_type": rate_data.get("rate_type", RateType.FIXING),
            "source": rate_data.get("source", RateSource.MANUAL),
            "effective_date": date,
            "bid_rate": rate_data.get("bid_rate", rate_data["rate"] * 0.998),
            "ask_rate": rate_data.get("ask_rate", rate_data["rate"] * 1.002),
            "mid_rate": rate_data["rate"],
            "is_active": date == datetime.now().date().isoformat(),
            "created_date": datetime.now().isoformat(),
            "created_by": rate_data.get("created_by", "system"),
            "is_holiday": datetime.fromisoformat(date).weekday() >= 5,
            "is_interpolated": False
        }
        updated_count += 1
        
        # Also update current rates if it's today
        if date == datetime.now().date().isoformat():
            # Deactivate old rate
            for rate in exchange_rates:
                if (rate["from_currency"] == rate_data["from_currency"] and 
                    rate["to_currency"] == rate_data["to_currency"]):
                    rate["is_active"] = False
            
            # Add new current rate
            exchange_rates.append(daily_rates[date][pair_key].copy())
    
    return {
        "message": f"Updated {updated_count} rates for {date}",
        "date": date,
        "rates_updated": updated_count
    }

@router.get("/convert")
async def convert_amount(
    amount: float = Query(..., description="Amount to convert"),
    from_currency: str = Query(..., description="Source currency"),
    to_currency: str = Query(..., description="Target currency"),
    rate_date: Optional[str] = Query(None, description="Rate date (YYYY-MM-DD)"),
    rate_type: RateType = Query(RateType.SPOT, description="Rate type to use")
):
    """Convert amount between currencies using date-specific rates"""
    
    if from_currency == to_currency:
        return {
            "original_amount": amount,
            "original_currency": from_currency,
            "converted_amount": amount,
            "converted_currency": to_currency,
            "exchange_rate": 1.0,
            "rate_date": rate_date or datetime.now().date().isoformat()
        }
    
    # Handle conversion to/from base currency
    base_currency = currency_settings["base_currency"]
    rate_date = rate_date or datetime.now().date().isoformat()
    
    # Try to get rate for specific date first
    rate = None
    if rate_date in daily_rates:
        if from_currency == base_currency:
            # Converting from GHS to foreign currency
            pair_key = f"{to_currency}/{base_currency}"
            if pair_key in daily_rates[rate_date]:
                rate_info = daily_rates[rate_date][pair_key]
                exchange_rate = 1 / rate_info["rate"]
                converted_amount = amount * exchange_rate
                rate = rate_info
        elif to_currency == base_currency:
            # Converting from foreign currency to GHS
            pair_key = f"{from_currency}/{base_currency}"
            if pair_key in daily_rates[rate_date]:
                rate_info = daily_rates[rate_date][pair_key]
                exchange_rate = rate_info["rate"]
                converted_amount = amount * exchange_rate
                rate = rate_info
    
    # Fallback to current rates if date-specific rate not found
    if not rate:
        if from_currency == base_currency:
            # Converting from GHS to foreign currency
            rate = next((r for r in exchange_rates 
                        if r["from_currency"] == to_currency 
                        and r["to_currency"] == base_currency
                        and r["is_active"]), None)
            if rate:
                exchange_rate = 1 / rate["rate"]
                converted_amount = amount * exchange_rate
            else:
                raise HTTPException(status_code=404, detail=f"Exchange rate not found for {to_currency} on {rate_date}")
    
    elif to_currency == base_currency:
        # Converting from foreign currency to GHS
        rate = next((r for r in exchange_rates 
                    if r["from_currency"] == from_currency 
                    and r["to_currency"] == base_currency
                    and r["is_active"]), None)
        if rate:
            exchange_rate = rate["rate"]
            converted_amount = amount * exchange_rate
        else:
            raise HTTPException(status_code=404, detail=f"Exchange rate not found for {from_currency}")
    
    else:
        # Cross-currency conversion (triangulation through GHS)
        # First convert to GHS
        from_rate = next((r for r in exchange_rates 
                         if r["from_currency"] == from_currency 
                         and r["to_currency"] == base_currency
                         and r["is_active"]), None)
        if not from_rate:
            raise HTTPException(status_code=404, detail=f"Exchange rate not found for {from_currency}")
        
        ghs_amount = amount * from_rate["rate"]
        
        # Then convert from GHS to target currency
        to_rate = next((r for r in exchange_rates 
                       if r["from_currency"] == to_currency 
                       and r["to_currency"] == base_currency
                       and r["is_active"]), None)
        if not to_rate:
            raise HTTPException(status_code=404, detail=f"Exchange rate not found for {to_currency}")
        
        exchange_rate = from_rate["rate"] / to_rate["rate"]
        converted_amount = ghs_amount / to_rate["rate"]
    
    # Apply decimal places
    decimal_places = currency_settings["decimal_places"].get(
        to_currency, 
        currency_settings["decimal_places"]["default"]
    )
    converted_amount = round(converted_amount, decimal_places)
    
    return {
        "original_amount": amount,
        "original_currency": from_currency,
        "converted_amount": converted_amount,
        "converted_currency": to_currency,
        "exchange_rate": round(exchange_rate, 6),
        "rate_date": rate_date or datetime.now().date().isoformat(),
        "rate_type": rate_type,
        "calculation_method": "triangulation" if from_currency != base_currency and to_currency != base_currency else "direct"
    }

@router.post("/rates")
async def create_exchange_rate(rate_data: Dict[str, Any]):
    """Create or update exchange rate"""
    
    # Validate currencies
    if rate_data["from_currency"] not in [c["code"] for c in currency_settings["active_currencies"]]:
        raise HTTPException(status_code=400, detail=f"Currency {rate_data['from_currency']} is not active")
    
    if rate_data["to_currency"] not in [c["code"] for c in currency_settings["active_currencies"]]:
        raise HTTPException(status_code=400, detail=f"Currency {rate_data['to_currency']} is not active")
    
    # Deactivate existing rate for the same currency pair
    for rate in exchange_rates:
        if (rate["from_currency"] == rate_data["from_currency"] and 
            rate["to_currency"] == rate_data["to_currency"] and
            rate["rate_type"] == rate_data.get("rate_type", RateType.SPOT)):
            rate["is_active"] = False
            rate["expiry_date"] = datetime.now().isoformat()
    
    # Create new rate
    new_rate = {
        "rate_id": str(uuid.uuid4()),
        "from_currency": rate_data["from_currency"],
        "to_currency": rate_data["to_currency"],
        "rate": rate_data["rate"],
        "rate_type": rate_data.get("rate_type", RateType.SPOT),
        "source": rate_data.get("source", RateSource.MANUAL),
        "effective_date": rate_data.get("effective_date", datetime.now().date().isoformat()),
        "expiry_date": rate_data.get("expiry_date"),
        "bid_rate": rate_data.get("bid_rate", rate_data["rate"] * 0.998),
        "ask_rate": rate_data.get("ask_rate", rate_data["rate"] * 1.002),
        "mid_rate": rate_data["rate"],
        "is_active": True,
        "created_date": datetime.now().isoformat(),
        "created_by": rate_data.get("created_by", "system"),
        "notes": rate_data.get("notes")
    }
    
    exchange_rates.append(new_rate)
    
    # Add to history
    rate_history.append({**new_rate, "is_active": False})
    
    return {
        "message": "Exchange rate created successfully",
        "rate": new_rate
    }

@router.get("/history")
async def get_rate_history(
    from_currency: str = Query(..., description="Source currency"),
    to_currency: str = Query(..., description="Target currency"),
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    rate_type: Optional[RateType] = Query(None)
):
    """Get historical exchange rates"""
    
    filtered_history = rate_history.copy()
    
    filtered_history = [r for r in filtered_history 
                        if r["from_currency"] == from_currency
                        and r["to_currency"] == to_currency
                        and r["effective_date"] >= start_date
                        and r["effective_date"] <= end_date]
    
    if rate_type:
        filtered_history = [r for r in filtered_history if r.get("rate_type") == rate_type]
    
    # Sort by date
    filtered_history.sort(key=lambda x: x["effective_date"], reverse=True)
    
    # Calculate statistics
    if filtered_history:
        rates = [r["rate"] for r in filtered_history]
        stats = {
            "min_rate": min(rates),
            "max_rate": max(rates),
            "avg_rate": sum(rates) / len(rates),
            "volatility": max(rates) - min(rates),
            "trend": "increasing" if rates[0] > rates[-1] else "decreasing" if rates[0] < rates[-1] else "stable"
        }
    else:
        stats = None
    
    return {
        "history": filtered_history,
        "statistics": stats,
        "period": {
            "start": start_date,
            "end": end_date
        },
        "total_records": len(filtered_history)
    }

@router.get("/currencies")
async def get_currencies(active_only: bool = True):
    """Get configured currencies"""
    
    currencies = currency_settings["active_currencies"]
    
    if active_only:
        # In production, this would filter based on actual active status
        pass
    
    return {
        "currencies": currencies,
        "base_currency": currency_settings["base_currency"],
        "reporting_currency": currency_settings["reporting_currency"],
        "total": len(currencies)
    }

@router.put("/currencies/{currency_code}/activate")
async def activate_currency(currency_code: str):
    """Activate a currency for use"""
    
    # Check if currency exists
    currency_exists = any(c["code"] == currency_code for c in currency_settings["active_currencies"])
    
    if not currency_exists:
        # Add new currency
        currency_settings["active_currencies"].append({
            "code": currency_code,
            "name": f"Currency {currency_code}",
            "symbol": currency_code,
            "is_active": True
        })
    
    return {
        "message": f"Currency {currency_code} activated successfully",
        "currency_code": currency_code
    }

@router.get("/settings")
async def get_currency_settings():
    """Get currency configuration settings"""
    return currency_settings

@router.put("/settings")
async def update_currency_settings(settings: Dict[str, Any]):
    """Update currency configuration settings"""
    
    global currency_settings
    currency_settings.update(settings)
    
    return {
        "message": "Currency settings updated successfully",
        "settings": currency_settings
    }

@router.get("/cross-rates")
async def get_cross_rates(base: Optional[str] = Query(None, description="Base currency for cross rates")):
    """Get cross-rate matrix for all active currencies"""
    
    base = base or currency_settings["base_currency"]
    active_currencies = [c["code"] for c in currency_settings["active_currencies"]]
    
    # Build cross-rate matrix
    matrix = {}
    for from_curr in active_currencies:
        matrix[from_curr] = {}
        for to_curr in active_currencies:
            if from_curr == to_curr:
                matrix[from_curr][to_curr] = 1.0
            else:
                try:
                    result = await convert_amount(
                        amount=1.0,
                        from_currency=from_curr,
                        to_currency=to_curr
                    )
                    matrix[from_curr][to_curr] = result["exchange_rate"]
                except:
                    matrix[from_curr][to_curr] = None
    
    return {
        "base_currency": base,
        "cross_rates": matrix,
        "as_of": datetime.now().isoformat(),
        "currencies": active_currencies
    }

@router.post("/bulk-update")
async def bulk_update_rates(rates: List[Dict[str, Any]]):
    """Bulk update exchange rates"""
    
    updated_count = 0
    errors = []
    
    for rate_data in rates:
        try:
            await create_exchange_rate(rate_data)
            updated_count += 1
        except Exception as e:
            errors.append({
                "currency_pair": f"{rate_data.get('from_currency')}/{rate_data.get('to_currency')}",
                "error": str(e)
            })
    
    return {
        "message": f"Bulk update completed. {updated_count} rates updated.",
        "updated_count": updated_count,
        "errors": errors
    }

@router.get("/rates/calendar")
async def get_rate_calendar(
    year: int = Query(..., description="Year"),
    month: int = Query(..., description="Month (1-12)"),
    currency_pair: Optional[str] = Query(None, description="Currency pair (e.g., USD/GHS)")
):
    """Get exchange rate calendar for a month"""
    
    import calendar
    from datetime import date
    
    # Get calendar for the month
    cal = calendar.monthcalendar(year, month)
    month_data = []
    
    for week in cal:
        week_data = []
        for day in week:
            if day == 0:
                week_data.append(None)
            else:
                date_str = f"{year:04d}-{month:02d}-{day:02d}"
                day_rates = {}
                
                if date_str in daily_rates:
                    if currency_pair:
                        if currency_pair in daily_rates[date_str]:
                            day_rates[currency_pair] = daily_rates[date_str][currency_pair]
                    else:
                        day_rates = daily_rates[date_str]
                
                week_data.append({
                    "date": date_str,
                    "day": day,
                    "rates": day_rates,
                    "has_rates": len(day_rates) > 0,
                    "is_weekend": date(year, month, day).weekday() >= 5,
                    "is_today": date_str == datetime.now().date().isoformat()
                })
        month_data.append(week_data)
    
    return {
        "year": year,
        "month": month,
        "month_name": calendar.month_name[month],
        "calendar": month_data,
        "currency_pair": currency_pair
    }

@router.post("/rates/import")
async def import_rates(
    file_type: str = Query("csv", description="File type: csv or json"),
    rates_data: List[Dict[str, Any]] = Body(..., description="List of rates to import")
):
    """Bulk import exchange rates from file"""
    
    imported_count = 0
    errors = []
    
    for rate_entry in rates_data:
        try:
            date = rate_entry.get("date", datetime.now().date().isoformat())
            
            if date not in daily_rates:
                daily_rates[date] = {}
            
            pair_key = f"{rate_entry['from_currency']}/{rate_entry['to_currency']}"
            
            daily_rates[date][pair_key] = {
                "rate_id": str(uuid.uuid4()),
                "from_currency": rate_entry["from_currency"],
                "to_currency": rate_entry["to_currency"],
                "rate": float(rate_entry["rate"]),
                "rate_type": rate_entry.get("rate_type", RateType.FIXING),
                "source": rate_entry.get("source", RateSource.API),
                "effective_date": date,
                "bid_rate": float(rate_entry.get("bid_rate", rate_entry["rate"] * 0.998)),
                "ask_rate": float(rate_entry.get("ask_rate", rate_entry["rate"] * 1.002)),
                "mid_rate": float(rate_entry["rate"]),
                "is_active": date == datetime.now().date().isoformat(),
                "created_date": datetime.now().isoformat(),
                "created_by": "import",
                "is_interpolated": False
            }
            
            imported_count += 1
            
        except Exception as e:
            errors.append({
                "entry": rate_entry,
                "error": str(e)
            })
    
    return {
        "message": f"Imported {imported_count} rates successfully",
        "imported_count": imported_count,
        "errors": errors,
        "error_count": len(errors)
    }

@router.get("/rates/export")
async def export_rates(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    format: str = Query("json", description="Export format: json or csv")
):
    """Export exchange rates for a date range"""
    
    export_data = []
    
    for date_key in sorted(daily_rates.keys()):
        if date_key >= start_date and date_key <= end_date:
            for pair_key, rate_info in daily_rates[date_key].items():
                export_entry = {
                    "date": date_key,
                    "from_currency": rate_info["from_currency"],
                    "to_currency": rate_info["to_currency"],
                    "rate": rate_info["rate"],
                    "bid_rate": rate_info["bid_rate"],
                    "ask_rate": rate_info["ask_rate"],
                    "rate_type": rate_info["rate_type"],
                    "source": rate_info["source"]
                }
                export_data.append(export_entry)
    
    if format == "csv":
        # Convert to CSV format
        import csv
        import io
        
        output = io.StringIO()
        if export_data:
            writer = csv.DictWriter(output, fieldnames=export_data[0].keys())
            writer.writeheader()
            writer.writerows(export_data)
        
        return {
            "format": "csv",
            "data": output.getvalue(),
            "record_count": len(export_data)
        }
    
    return {
        "format": "json",
        "data": export_data,
        "record_count": len(export_data),
        "date_range": {
            "start": start_date,
            "end": end_date
        }
    }

@router.get("/rates/missing-dates")
async def get_missing_rate_dates(
    start_date: str = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(..., description="End date (YYYY-MM-DD)"),
    currency_pair: Optional[str] = Query(None, description="Specific currency pair")
):
    """Get dates with missing exchange rates"""
    
    missing_dates = []
    current = datetime.fromisoformat(start_date).date()
    end = datetime.fromisoformat(end_date).date()
    
    while current <= end:
        date_str = current.isoformat()
        
        if date_str not in daily_rates:
            missing_dates.append({
                "date": date_str,
                "day_of_week": current.strftime("%A"),
                "is_weekend": current.weekday() >= 5
            })
        elif currency_pair and currency_pair not in daily_rates[date_str]:
            missing_dates.append({
                "date": date_str,
                "day_of_week": current.strftime("%A"),
                "is_weekend": current.weekday() >= 5,
                "missing_pair": currency_pair
            })
        
        current += timedelta(days=1)
    
    return {
        "missing_dates": missing_dates,
        "total_missing": len(missing_dates),
        "date_range": {
            "start": start_date,
            "end": end_date
        },
        "currency_pair": currency_pair
    }

@router.get("/analytics")
async def get_currency_analytics():
    """Get currency usage analytics"""
    
    # In production, this would analyze actual transaction data
    analytics = {
        "most_used_currencies": [
            {"currency": "GHS", "transaction_count": 15234, "volume": 125000000},
            {"currency": "USD", "transaction_count": 3456, "volume": 8500000},
            {"currency": "EUR", "transaction_count": 892, "volume": 2100000},
            {"currency": "GBP", "transaction_count": 234, "volume": 650000}
        ],
        "conversion_statistics": {
            "total_conversions_today": 89,
            "total_conversions_month": 2145,
            "average_conversion_amount": 45000,
            "most_common_pair": "USD/GHS"
        },
        "rate_update_statistics": {
            "last_update": datetime.now().isoformat(),
            "updates_today": 4,
            "updates_this_month": 120,
            "primary_source": "Bank of Ghana"
        },
        "exposure_summary": {
            "USD": {"amount": 2500000, "ghs_equivalent": 38625000},
            "EUR": {"amount": 500000, "ghs_equivalent": 8425000},
            "GBP": {"amount": 100000, "ghs_equivalent": 1965000},
            "total_foreign_exposure_ghs": 49015000
        }
    }
    
    return analytics