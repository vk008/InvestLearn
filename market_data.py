
import random
import hashlib
from datetime import datetime, timedelta

import pandas as pd


# -----------------------------------------
# INVESTLEARN SIMULATED INDIAN STOCK MARKET
# -----------------------------------------

STOCKS = {
    "RELIANCE": {
        "name": "Reliance Industries",
        "sector": "Energy",
        "base_price": 1450.00
    },
    "TCS": {
        "name": "Tata Consultancy Services",
        "sector": "IT",
        "base_price": 3200.00
    },
    "INFY": {
        "name": "Infosys",
        "sector": "IT",
        "base_price": 1550.00
    },
    "HDFCBANK": {
        "name": "HDFC Bank",
        "sector": "Banking",
        "base_price": 1750.00
    },
    "ICICIBANK": {
        "name": "ICICI Bank",
        "sector": "Banking",
        "base_price": 1250.00
    },
    "SBIN": {
        "name": "State Bank of India",
        "sector": "Banking",
        "base_price": 850.00
    },
    "ITC": {
        "name": "ITC Limited",
        "sector": "FMCG",
        "base_price": 400.00
    },
    "BHARTIARTL": {
        "name": "Bharti Airtel",
        "sector": "Telecom",
        "base_price": 1900.00
    },
    "TATAMOTORS": {
        "name": "Tata Motors",
        "sector": "Automobile",
        "base_price": 700.00
    },
    "WIPRO": {
        "name": "Wipro",
        "sector": "IT",
        "base_price": 250.00
    },
    "MARUTI": {
        "name": "Maruti Suzuki",
        "sector": "Automobile",
        "base_price": 12000.00
    },
    "SUNPHARMA": {
        "name": "Sun Pharmaceutical",
        "sector": "Pharma",
        "base_price": 1650.00
    },
    "LT": {
        "name": "Larsen & Toubro",
        "sector": "Infrastructure",
        "base_price": 3500.00
    },
    "TATASTEEL": {
        "name": "Tata Steel",
        "sector": "Metals",
        "base_price": 160.00
    },
    "AXISBANK": {
        "name": "Axis Bank",
        "sector": "Banking",
        "base_price": 1100.00
    }
}


def stable_seed(value):
    """Generate a reproducible random seed."""
    digest = hashlib.sha256(value.encode()).hexdigest()
    return int(digest[:8], 16)


def get_market_data():
    """
    Return simulated market prices.
    These are demonstration prices, not live NSE quotes.
    """

    today = datetime.now().strftime("%Y-%m-%d")

    market = []

    for symbol, details in STOCKS.items():

        rng = random.Random(stable_seed(symbol + today))

        base = details["base_price"]

        change_percent = rng.uniform(-3.0, 3.0)

        price = base * (1 + change_percent / 100)

        previous_close = base

        change = price - previous_close

        market.append({
            "Symbol": symbol,
            "Company": details["name"],
            "Sector": details["sector"],
            "Price": round(price, 2),
            "Previous Close": round(previous_close, 2),
            "Change": round(change, 2),
            "Change %": round(change_percent, 2)
        })

    return pd.DataFrame(market)


def get_stock_quote(symbol):
    """Get simulated quote for one stock."""

    market = get_market_data()

    stock = market[
        market["Symbol"] == symbol.upper()
    ]

    if stock.empty:
        return None

    return stock.iloc[0].to_dict()


def get_historical_data(symbol, days=30):
    """
    Generate deterministic simulated historical prices.
    """

    symbol = symbol.upper()

    if symbol not in STOCKS:
        return pd.DataFrame()

    base_price = STOCKS[symbol]["base_price"]

    rng = random.Random(
        stable_seed(symbol + "_historical")
    )

    dates = [
        datetime.now() - timedelta(days=i)
        for i in range(days - 1, -1, -1)
    ]

    price = base_price
    records = []

    for date in dates:

        daily_change = rng.uniform(-0.025, 0.025)

        price = price * (1 + daily_change)

        records.append({
            "Date": date.date(),
            "Price": round(price, 2)
        })

    return pd.DataFrame(records)


def get_stock_list():
    """Return available stock symbols."""

    return list(STOCKS.keys())
