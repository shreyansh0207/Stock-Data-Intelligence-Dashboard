"""Stock data collection and processing module."""
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Optional
import config
from database import StockData, StockSummary, SessionLocal

def calculate_volatility_score(df: pd.DataFrame) -> pd.Series:
    """
    Custom metric: Calculate volatility score based on price fluctuations.
    Higher score indicates higher volatility.
    """
    # Calculate rolling standard deviation of returns
    returns = df['close'].pct_change()
    rolling_std = returns.rolling(window=20).std()
    
    # Normalize to 0-100 scale
    volatility_score = (rolling_std / rolling_std.max() * 100).fillna(0)
    
    return volatility_score

def fetch_and_process_stock_data(symbol: str, days: int = None) -> pd.DataFrame:
    """
    Fetch stock data from yfinance and process it.
    
    Args:
        symbol: Stock symbol (e.g., 'RELIANCE.NS')
        days: Number of days to fetch (default from config)
    
    Returns:
        Processed DataFrame with calculated metrics
    """
    if days is None:
        days = config.DAYS_TO_FETCH
    
    # Calculate start and end dates
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # Fetch data from yfinance
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(start=start_date, end=end_date)
        
        if df.empty:
            raise ValueError(f"No data found for symbol: {symbol}")
        
        # Reset index to make Date a column
        df.reset_index(inplace=True)
        df.rename(columns={'Date': 'date'}, inplace=True)
        
        # Ensure required columns exist
        required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        for col in required_cols:
            if col not in df.columns:
                raise ValueError(f"Missing required column: {col}")
        
        # Rename columns to lowercase
        df.rename(columns={
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume'
        }, inplace=True)
        
        # Handle missing values
        df = df.ffill().bfill()
        
        # Convert date column
        if not pd.api.types.is_datetime64_any_dtype(df['date']):
            df['date'] = pd.to_datetime(df['date'])
        
        # Calculate Daily Return
        df['daily_return'] = (df['close'] - df['open']) / df['open']
        
        # Calculate 7-day Moving Average
        df['moving_avg_7d'] = df['close'].rolling(window=config.MOVING_AVERAGE_PERIOD).mean()
        
        # Calculate custom Volatility Score
        df['volatility_score'] = calculate_volatility_score(df)
        
        # Add symbol column
        df['symbol'] = symbol
        
        # Sort by date
        df = df.sort_values('date')
        
        return df
    
    except Exception as e:
        print(f"Error fetching data for {symbol}: {str(e)}")
        raise

def calculate_52_week_stats(df: pd.DataFrame) -> dict:
    """
    Calculate 52-week high, low, and average close.
    
    Args:
        df: DataFrame with stock data
    
    Returns:
        Dictionary with statistics
    """
    # Take last 252 trading days (approximately 1 year)
    lookback_days = min(config.LOOKBACK_PERIOD, len(df))
    recent_df = df.tail(lookback_days)
    
    week52_high = recent_df['high'].max()
    week52_low = recent_df['low'].min()
    avg_close = recent_df['close'].mean()
    current_price = df['close'].iloc[-1] if len(df) > 0 else None
    volatility_score = df['volatility_score'].iloc[-1] if len(df) > 0 and 'volatility_score' in df.columns else None
    
    return {
        'week52_high': float(week52_high),
        'week52_low': float(week52_low),
        'avg_close': float(avg_close),
        'current_price': float(current_price) if current_price is not None else None,
        'volatility_score': float(volatility_score) if volatility_score is not None else None
    }

def save_stock_data_to_db(symbol: str, df: pd.DataFrame):
    """Save processed stock data to database."""
    db = SessionLocal()
    try:
        # Delete existing data for this symbol
        db.query(StockData).filter(StockData.symbol == symbol).delete()
        
        # Insert new data
        for _, row in df.iterrows():
            stock_entry = StockData(
                symbol=row['symbol'],
                date=row['date'],
                open=row['open'],
                high=row['high'],
                low=row['low'],
                close=row['close'],
                volume=row['volume'],
                daily_return=row.get('daily_return'),
                moving_avg_7d=row.get('moving_avg_7d'),
                volatility_score=row.get('volatility_score')
            )
            db.add(stock_entry)
        
        db.commit()
        
        # Update summary
        stats = calculate_52_week_stats(df)
        existing_summary = db.query(StockSummary).filter(StockSummary.symbol == symbol).first()
        
        if existing_summary:
            existing_summary.week52_high = stats['week52_high']
            existing_summary.week52_low = stats['week52_low']
            existing_summary.avg_close = stats['avg_close']
            existing_summary.current_price = stats['current_price']
            existing_summary.last_updated = datetime.utcnow()
        else:
            summary = StockSummary(
                symbol=symbol,
                week52_high=stats['week52_high'],
                week52_low=stats['week52_low'],
                avg_close=stats['avg_close'],
                current_price=stats['current_price']
            )
            db.add(summary)
        
        db.commit()
        
    except Exception as e:
        db.rollback()
        print(f"Error saving data to database: {str(e)}")
        raise
    finally:
        db.close()

def initialize_stock_data():
    """Initialize database with default stock data."""
    print("Initializing stock data...")
    for symbol in config.DEFAULT_STOCKS:
        try:
            print(f"Fetching data for {symbol}...")
            df = fetch_and_process_stock_data(symbol)
            save_stock_data_to_db(symbol, df)
            print(f"[SUCCESS] Successfully loaded {symbol}")
        except Exception as e:
            print(f"[ERROR] Failed to load {symbol}: {str(e)}")
    print("Stock data initialization complete!")

def get_stock_name(symbol: str) -> str:
    """Get company name from symbol."""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        return info.get('longName', symbol) or info.get('shortName', symbol) or symbol
    except:
        return symbol

