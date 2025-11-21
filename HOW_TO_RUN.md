# 🚀 How to Run the Stock Data Intelligence Dashboard

## Quick Start (Easiest Method)

### Step 1: Activate Virtual Environment
```powershell
venv\Scripts\activate
```

### Step 2: Run the Application
```powershell
python main.py
```

That's it! The server will start automatically.

---

## Complete Setup (First Time Only)

### Step 1: Create Virtual Environment (if not already created)
```powershell
python -m venv venv
```

### Step 2: Activate Virtual Environment
```powershell
venv\Scripts\activate
```

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 4: Run the Application
```powershell
python main.py
```

---

## What You'll See

When you run `python main.py`, you should see:

```
INFO:     Started server process [XXXXX]
INFO:     Waiting for application startup.
Initializing stock data...
Fetching data for RELIANCE.NS...
[SUCCESS] Successfully loaded RELIANCE.NS
...
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
```

---

## Access the Application

Once the server starts, open your browser and go to:

- **📊 Dashboard**: http://localhost:8000
- **📝 API Documentation**: http://localhost:8000/docs
- **🔌 API Base URL**: http://localhost:8000/api

---

## Using the Alternative Run Script

You can also use the run script:

```powershell
python run.py
```

---

## Stop the Server

To stop the server, press:
```
Ctrl + C
```

---

## Troubleshooting

### Port Already in Use
If port 8000 is already in use, edit `config.py` and change:
```python
API_PORT = 8000  # Change to another port like 8001
```

### Virtual Environment Not Found
If you get an error about venv, run:
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Dependencies Installation Fails
Make sure you have Python 3.11+ installed:
```powershell
python --version
```

---

## First Run Notes

- The first run will fetch stock data for all companies (takes 1-2 minutes)
- You'll see progress messages like "[SUCCESS] Successfully loaded RELIANCE.NS"
- Subsequent runs will be faster as data is cached in the database

