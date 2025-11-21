# 📊 Stock Data Intelligence Dashboard

A comprehensive financial data platform that collects, analyzes, and visualizes stock market data with REST APIs and an interactive dashboard.

## 🚀 Features

### Part 1: Data Collection & Preparation
- ✅ Real-time stock data collection using yfinance API
- ✅ Data cleaning and transformation
- ✅ Calculated metrics:
  - Daily Returns
  - 7-day Moving Average
  - 52-week High/Low
  - Custom Volatility Score

### Part 2: Backend API Development
- ✅ FastAPI REST APIs with automatic Swagger documentation
- ✅ Endpoints:
  - `GET /companies` - List all available companies
  - `GET /data/{symbol}` - Get last 30 days of stock data
  - `GET /summary/{symbol}` - Get 52-week high, low, and average close
  - `GET /compare?symbol1=X&symbol2=Y` - Compare two stocks
  - `GET /top-gainers` - Top gainers (bonus)
  - `GET /top-losers` - Top losers (bonus)

### Part 3: Visualization Dashboard
- ✅ Interactive web dashboard with Chart.js
- ✅ Company list sidebar
- ✅ Interactive price charts
- ✅ Date range filters
- ✅ Stock comparison visualization

### Part 4: Optional Add-ons
- ✅ Docker support
- ✅ Database persistence (SQLite)
- ✅ Caching for API responses

## 📦 Installation

### Option 1: Using Docker (Recommended)
```bash
docker-compose up --build
```

### Option 2: Local Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python main.py
```

The application will be available at:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Dashboard: http://localhost:8000/static/index.html

## 🔧 Configuration

Edit `config.py` to customize:
- Default stock symbols
- Date ranges
- Moving average periods

## 📝 API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## 🎯 Usage Examples

### Get all companies
```bash
curl http://localhost:8000/companies
```

### Get stock data
```bash
curl http://localhost:8000/data/RELIANCE.NS
```

### Get stock summary
```bash
curl http://localhost:8000/summary/RELIANCE.NS
```

### Compare two stocks
```bash
curl http://localhost:8000/compare?symbol1=RELIANCE.NS&symbol2=TCS.NS
```

## 🏗️ Project Structure

```
.
├── main.py                 # FastAPI application entry point
├── config.py              # Configuration settings
├── data_collector.py      # Stock data collection and processing
├── database.py            # Database models and setup
├── models.py              # Pydantic models for API
├── static/                # Frontend assets
│   └── index.html        # Dashboard HTML
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
└── README.md            # This file
```

## 🎨 Custom Metrics

The platform includes a custom **Volatility Score** metric that calculates stock volatility based on price fluctuations over different time periods, providing insights into stock stability.

## 🐳 Docker

The application is fully containerized. Use `docker-compose up` to run everything in one command.

## 📈 Tech Stack

- **Backend**: FastAPI
- **Database**: SQLite (easily upgradable to PostgreSQL)
- **Data Processing**: Pandas, NumPy
- **Data Source**: yfinance (Yahoo Finance API)
- **Frontend**: HTML, JavaScript, Chart.js
- **Containerization**: Docker

## 🔮 Future Enhancements

- Machine Learning price prediction
- Real-time WebSocket updates
- PostgreSQL database support
- User authentication
- Portfolio management features

