# 🚀 Quick Start Guide

## Method 1: Local Setup (Python)

### Step 1: Create a Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
python main.py
```

Or use the quick start script:
```bash
python run.py
```

### Step 4: Access the Application
- **Dashboard**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **API Base URL**: http://localhost:8000/api

---

## Method 2: Docker Setup (Easiest)

### Step 1: Build and Run with Docker Compose
```bash
docker-compose up --build
```

### Step 2: Access the Application
- **Dashboard**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **API Base URL**: http://localhost:8000/api

### To Stop Docker
```bash
docker-compose down
```

---

## Method 3: Manual Docker

### Step 1: Build Docker Image
```bash
docker build -t stock-dashboard .
```

### Step 2: Run Docker Container
```bash
docker run -p 8000:8000 stock-dashboard
```

---

## ⚠️ Troubleshooting

### Issue: Port 8000 already in use
**Solution**: Change the port in `config.py` or stop the service using port 8000

### Issue: yfinance API errors
**Solution**: This is normal for the first run. The app will retry fetching data.

### Issue: Database errors
**Solution**: Delete `stock_data.db` and restart the application

---

## 📝 First Run Notes

- The first run will fetch stock data for all default companies (this may take 1-2 minutes)
- Subsequent runs will be faster as data is cached in the database
- You can add/remove companies by editing `config.py`

---

## 🧪 Testing the API

### Using curl (Windows PowerShell)
```powershell
# Get all companies
curl http://localhost:8000/api/companies

# Get stock data
curl http://localhost:8000/api/data/RELIANCE.NS?days=30

# Get stock summary
curl http://localhost:8000/api/summary/RELIANCE.NS

# Compare stocks
curl "http://localhost:8000/api/compare?symbol1=RELIANCE.NS&symbol2=TCS.NS"
```

### Using Browser
Simply visit: http://localhost:8000/docs for interactive API testing

