"""FastAPI application for Stock Data Intelligence Dashboard."""
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, List
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from database import get_db, StockData, StockSummary
from models import (
    StockDataResponse, StockDataPoint, StockSummary as StockSummaryModel,
    CompaniesResponse, Company, StockComparisonResponse, StockComparison
)
import config
import data_collector

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler for startup and shutdown."""
    # Startup
    try:
        data_collector.initialize_stock_data()
    except Exception as e:
        print(f"Warning: Could not initialize stock data: {str(e)}")
    yield
    # Shutdown (if needed in future)

app = FastAPI(
    title="Stock Data Intelligence Dashboard API",
    description="A comprehensive financial data platform API",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files for frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the dashboard homepage."""
    try:
        with open("static/index.html", "r") as f:
            return f.read()
    except:
        return "<h1>Stock Data Intelligence Dashboard</h1><p>Dashboard file not found. Visit <a href='/docs'>/docs</a> for API documentation.</p>"

@app.get("/api/companies", response_model=CompaniesResponse)
async def get_companies(db: Session = Depends(get_db)):
    """
    Get list of all available companies.
    
    Returns:
        List of companies with their symbols and names
    """
    try:
        # Get unique symbols from database
        symbols = db.query(StockData.symbol).distinct().all()
        symbols = [s[0] for s in symbols]
        
        # If no data in DB, use default symbols
        if not symbols:
            symbols = config.DEFAULT_STOCKS
        
        companies = []
        for symbol in symbols:
            name = data_collector.get_stock_name(symbol)
            companies.append(Company(symbol=symbol, name=name))
        
        return CompaniesResponse(companies=companies, count=len(companies))
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching companies: {str(e)}")

@app.get("/api/data/{symbol}", response_model=StockDataResponse)
async def get_stock_data(
    symbol: str,
    days: Optional[int] = Query(30, description="Number of days to retrieve"),
    db: Session = Depends(get_db)
):
    """
    Get stock data for a specific symbol.
    
    Args:
        symbol: Stock symbol (e.g., 'RELIANCE.NS')
        days: Number of days to retrieve (default: 30)
    
    Returns:
        Stock data with calculated metrics
    """
    try:
        # Normalize symbol to uppercase
        symbol = symbol.upper()
        
        # Calculate date threshold
        date_threshold = datetime.now() - timedelta(days=days)
        
        # Query database
        query = db.query(StockData).filter(
            StockData.symbol == symbol,
            StockData.date >= date_threshold
        ).order_by(StockData.date)
        
        records = query.all()
        
        # If no data in DB, fetch fresh data
        if not records:
            try:
                df = data_collector.fetch_and_process_stock_data(symbol, days=min(days + 30, 365))
                data_collector.save_stock_data_to_db(symbol, df)
                
                # Filter by date
                df_filtered = df[df['date'] >= date_threshold]
                
                data_points = []
                for _, row in df_filtered.tail(days).iterrows():
                    data_points.append(StockDataPoint(
                        date=row['date'],
                        open=float(row['open']),
                        high=float(row['high']),
                        low=float(row['low']),
                        close=float(row['close']),
                        volume=float(row['volume']),
                        daily_return=float(row.get('daily_return', 0)),
                        moving_avg_7d=float(row.get('moving_avg_7d', 0)) if pd.notna(row.get('moving_avg_7d')) else None,
                        volatility_score=float(row.get('volatility_score', 0)) if pd.notna(row.get('volatility_score')) else None
                    ))
            except Exception as e:
                raise HTTPException(status_code=404, detail=f"Stock symbol not found or data unavailable: {str(e)}")
        else:
            # Convert database records to response model
            data_points = []
            for record in records[-days:]:  # Limit to last N days
                data_points.append(StockDataPoint(
                    date=record.date,
                    open=record.open,
                    high=record.high,
                    low=record.low,
                    close=record.close,
                    volume=record.volume,
                    daily_return=record.daily_return,
                    moving_avg_7d=record.moving_avg_7d,
                    volatility_score=record.volatility_score
                ))
        
        return StockDataResponse(symbol=symbol, data=data_points, count=len(data_points))
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stock data: {str(e)}")

@app.get("/api/summary/{symbol}", response_model=StockSummaryModel)
async def get_stock_summary(symbol: str, db: Session = Depends(get_db)):
    """
    Get 52-week high, low, and average close for a stock.
    
    Args:
        symbol: Stock symbol (e.g., 'RELIANCE.NS')
    
    Returns:
        Stock summary statistics
    """
    try:
        # Normalize symbol to uppercase
        symbol = symbol.upper()
        
        # Check cache first
        summary = db.query(StockSummary).filter(StockSummary.symbol == symbol).first()
        
        if summary:
            return StockSummaryModel(
                symbol=summary.symbol,
                week52_high=summary.week52_high,
                week52_low=summary.week52_low,
                avg_close=summary.avg_close,
                current_price=summary.current_price,
                volatility_score=None
            )
        
        # If not in cache, fetch and calculate
        try:
            df = data_collector.fetch_and_process_stock_data(symbol)
            stats = data_collector.calculate_52_week_stats(df)
            data_collector.save_stock_data_to_db(symbol, df)
            
            return StockSummaryModel(
                symbol=symbol,
                week52_high=stats['week52_high'],
                week52_low=stats['week52_low'],
                avg_close=stats['avg_close'],
                current_price=stats['current_price'],
                volatility_score=stats.get('volatility_score')
            )
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Stock symbol not found or data unavailable: {str(e)}")
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stock summary: {str(e)}")

@app.get("/api/compare", response_model=StockComparisonResponse)
async def compare_stocks(
    symbol1: str = Query(..., description="First stock symbol"),
    symbol2: str = Query(..., description="Second stock symbol"),
    db: Session = Depends(get_db)
):
    """
    Compare two stocks' performance.
    
    Args:
        symbol1: First stock symbol
        symbol2: Second stock symbol
    
    Returns:
        Comparison metrics including correlation and returns
    """
    try:
        # Normalize symbols to uppercase
        symbol1 = symbol1.upper()
        symbol2 = symbol2.upper()
        
        # Fetch data for both stocks
        try:
            df1 = data_collector.fetch_and_process_stock_data(symbol1, days=365)
            df2 = data_collector.fetch_and_process_stock_data(symbol2, days=365)
        except Exception as e:
            raise HTTPException(status_code=404, detail=f"Error fetching stock data: {str(e)}")
        
        # Align dates
        merged = pd.merge(
            df1[['date', 'close', 'daily_return']],
            df2[['date', 'close', 'daily_return']],
            on='date',
            suffixes=('_1', '_2')
        )
        
        if len(merged) < 30:
            raise HTTPException(status_code=400, detail="Insufficient overlapping data for comparison")
        
        # Calculate correlation
        correlation = merged['daily_return_1'].corr(merged['daily_return_2'])
        if pd.isna(correlation):
            correlation = 0.0
        
        # Calculate average returns
        avg_return_1 = merged['daily_return_1'].mean() * 100  # Convert to percentage
        avg_return_2 = merged['daily_return_2'].mean() * 100
        
        # Calculate volatility (standard deviation of returns)
        volatility_1 = merged['daily_return_1'].std() * 100
        volatility_2 = merged['daily_return_2'].std() * 100
        
        comparison = StockComparison(
            symbol1=symbol1,
            symbol2=symbol2,
            correlation=float(correlation),
            symbol1_avg_return=float(avg_return_1),
            symbol2_avg_return=float(avg_return_2),
            symbol1_volatility=float(volatility_1),
            symbol2_volatility=float(volatility_2)
        )
        
        message = f"Correlation: {correlation:.3f}. "
        if correlation > 0.7:
            message += "Stocks move strongly together."
        elif correlation > 0.3:
            message += "Moderate positive correlation."
        elif correlation < -0.3:
            message += "Stocks tend to move in opposite directions."
        else:
            message += "Weak correlation between stocks."
        
        return StockComparisonResponse(comparison=comparison, message=message)
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing stocks: {str(e)}")

@app.get("/api/top-gainers")
async def get_top_gainers(limit: int = Query(10, description="Number of top gainers to return"), db: Session = Depends(get_db)):
    """Get top gaining stocks based on recent performance."""
    try:
        # Get most recent data for all stocks
        date_threshold = datetime.now() - timedelta(days=30)
        
        # Query for recent closes grouped by symbol
        subquery = db.query(
            StockData.symbol,
            func.max(StockData.date).label('max_date')
        ).filter(
            StockData.date >= date_threshold
        ).group_by(StockData.symbol).subquery()
        
        recent_data = db.query(StockData).join(
            subquery,
            (StockData.symbol == subquery.c.symbol) &
            (StockData.date == subquery.c.max_date)
        ).all()
        
        if not recent_data:
            return {"gainers": [], "message": "No recent data available"}
        
        # Calculate returns (simplified - would need first and last price)
        gainers = []
        for record in recent_data:
            # Get first and last price in 30-day window
            first_price = db.query(StockData.close).filter(
                StockData.symbol == record.symbol,
                StockData.date >= date_threshold
            ).order_by(StockData.date).first()
            
            if first_price:
                return_pct = ((record.close - first_price[0]) / first_price[0]) * 100
                gainers.append({
                    "symbol": record.symbol,
                    "return": round(return_pct, 2),
                    "current_price": record.close
                })
        
        # Sort by return descending
        gainers.sort(key=lambda x: x['return'], reverse=True)
        
        return {"gainers": gainers[:limit], "count": len(gainers[:limit])}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top gainers: {str(e)}")

@app.get("/api/top-losers")
async def get_top_losers(limit: int = Query(10, description="Number of top losers to return"), db: Session = Depends(get_db)):
    """Get top losing stocks based on recent performance."""
    try:
        date_threshold = datetime.now() - timedelta(days=30)
        
        subquery = db.query(
            StockData.symbol,
            func.max(StockData.date).label('max_date')
        ).filter(
            StockData.date >= date_threshold
        ).group_by(StockData.symbol).subquery()
        
        recent_data = db.query(StockData).join(
            subquery,
            (StockData.symbol == subquery.c.symbol) &
            (StockData.date == subquery.c.max_date)
        ).all()
        
        if not recent_data:
            return {"losers": [], "message": "No recent data available"}
        
        losers = []
        for record in recent_data:
            first_price = db.query(StockData.close).filter(
                StockData.symbol == record.symbol,
                StockData.date >= date_threshold
            ).order_by(StockData.date).first()
            
            if first_price:
                return_pct = ((record.close - first_price[0]) / first_price[0]) * 100
                losers.append({
                    "symbol": record.symbol,
                    "return": round(return_pct, 2),
                    "current_price": record.close
                })
        
        # Sort by return ascending (most negative first)
        losers.sort(key=lambda x: x['return'])
        
        return {"losers": losers[:limit], "count": len(losers[:limit])}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching top losers: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.API_HOST, port=config.API_PORT)

