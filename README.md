 # 📈 Real-Time Stock Sentiment Analytics & Forecast Dashboard

An end-to-end MLOps and Data Engineering platform that processes unstructured financial news streams using deep learning NLP, stores real-time sentiment aggregates in a PostgreSQL database, and presents interactive price predictions and market signals through a dark-mode Streamlit dashboard.

---

## 🌟 Key Features

- **Deep Learning NLP (`FinBERT`):** Uses Hugging Face's `ProsusAI/finbert` sequence classification transformer to score financial news headlines (+1.0 Bullish to -1.0 Bearish).
- **Persistent Storage (PostgreSQL):** Optimized database schema using atomic `ON CONFLICT` (UPSERT) operations for low-latency memory aggregation.
- **Live Market Integrations:** Integrates Alpha Vantage REST APIs and embedded TradingView widgets for real-time asset pricing and market tape feeds.
- **Interactive Directional Filtering:** Single-click UI matrix toggle to isolate Bullish-only and Bearish-only stock signals.
- **Background Autopilot Automation:** Automated Windows Batch script (`cron.bat`) designed for Task Scheduler to execute news ingestion, model inference, and automated 7-day data cleanup.

---

## 🏗️ Architecture & Data Pipeline
                ┌─────────────────────────┐
                │   Live News RSS Feed    │
                │ (e.g., Yahoo Finance)   │
                └────────────-────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                   run_pipeline.py                       │
│  1. Ingests news RSS feeds                              │
│  2. Evaluates context with ProsusAI/finbert (PyTorch)   │
│  3. Calculates confidence & net sentiment vectors       │
└──────────────────────────────-──────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                    PostgreSQL DB                        │
│  - Table: aggregated_ticker_sentiment                   │
│  - Atomic UPSERT updates via ON CONFLICT                │
└───────────────────────────────-─────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────┐
│                    dashboard.py                         │
│  1. Queries PostgreSQL sentiment aggregates             │
│  2. Fetches Alpha Vantage live price series             │
│  3. Renders interactive Plotly visual charts            │
└─────────────────────────────────────────────────────────┘

---

## 🛠️ Tech Stack & Dependencies

- **Language:** Python 3.10+
- **Machine Learning / NLP:** PyTorch, Hugging Face `transformers` (`ProsusAI/finbert`)
- **Database:** PostgreSQL, `psycopg2-binary`
- **Frontend / Dashboard:** Streamlit, Plotly Express
- **APIs & Utilities:** Alpha Vantage API, `feedparser`, `python-dotenv`, `requests`, `pandas`
- **Automation:** Windows Batch Scripting (`cron.bat`), Task Scheduler

---

## 📂 Project Structure

```text
stock-sentiment-trader/
├── dashboard.py          # Main Streamlit web application & visual layout
├── run_pipeline.py        # Pipeline worker script (RSS feed ingestion & FinBERT scoring)
├── seed_db.py            # Local database seeding script for quick setup/testing
├── cron.bat              # Batch automation script for scheduled task execution
├── .env                  # Local secret keys & DB configuration settings
├── db/
│   └── db_manager.py     # PostgreSQL connection pool manager
└── requirements.txt      # Python dependencies list

git clone [https://github.com/cyber-rook/stock-sentiment-trader.git](https://github.com/cyber-rook/stock-sentiment-trader.git)
cd stock-sentiment-trader

Set Up Virtual Environment & Install Dependencies
Bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate

# Install required packages:
pip install -r requirements.txt
