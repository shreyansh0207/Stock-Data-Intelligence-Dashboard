# Configuration file for Stock Data Intelligence Dashboard

# Default stock symbols (NSE format)
# Add .NS for NSE stocks, .BO for BSE stocks
DEFAULT_STOCKS = [
    "RELIANCE.NS",
    "TCS.NS",
    "INFY.NS",
    "HDFCBANK.NS",
    "ICICIBANK.NS",
    "HINDUNILVR.NS",
    "BHARTIARTL.NS",
    "SBIN.NS",
    "BAJFINANCE.NS",
    "WIPRO.NS",
    "ITC.NS",
    "KOTAKBANK.NS",
    "LT.NS",
    "ASIANPAINT.NS",
    "AXISBANK.NS",
    "MARUTI.NS",
    "TITAN.NS",
    "ULTRACEMCO.NS",
    "NESTLEIND.NS",
    "BAJAJFINSV.NS",
    "SUNPHARMA.NS",
    "NTPC.NS",
    "ONGC.NS",
    "TECHM.NS",
    "POWERGRID.NS",
    "M&M.NS",
    "TATAMOTORS.NS",
    "ADANIENT.NS",
    "JSWSTEEL.NS",
    "DIVISLAB.NS",
    "TATASTEEL.NS",
    "GRASIM.NS",
    "CIPLA.NS",
    "HEROMOTOCO.NS",
    "INDUSINDBK.NS",
    "BRITANNIA.NS",
    "DRREDDY.NS",
    "HCLTECH.NS",
    "ADANIPORTS.NS",
    "ADANIGREEN.NS",
    "COALINDIA.NS",
    "GAIL.NS",
    "BPCL.NS",
    "EICHERMOT.NS",
    "HAVELLS.NS",
    "SBILIFE.NS",
    "SHREECEM.NS",
    "DABUR.NS",
    "BAJAJ-AUTO.NS",
    "GODREJCP.NS",
    "BEL.NS",
]

# Data collection settings
DAYS_TO_FETCH = 365  # Fetch 1 year of historical data
MOVING_AVERAGE_PERIOD = 7  # 7-day moving average
LOOKBACK_PERIOD = 252  # Trading days for 52-week (approximately 1 year)

# API settings
API_PORT = 8000
API_HOST = "0.0.0.0"

# Database settings
DATABASE_URL = "sqlite:///./stock_data.db"

# Cache settings
CACHE_TTL = 3600  # Cache TTL in seconds (1 hour)

