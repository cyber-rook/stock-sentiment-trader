import re
import datetime
import xml.etree.ElementTree as ET
import requests
from db.db_manager import get_db_connection
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline

# --- SYSTEM CONFIGURATION ---
DATA_RETENTION_DAYS = 7  
TICKERS = ["WEN", "AMD", "BMNR", "ECHO", "HODL", "NFLX", "MU", "NVDA", "TSLA", "AAPL"]

print("🤖 Initializing AI Infrastructure: Loading FinBERT Weights...")
MODEL_NAME = "ProsusAI/finbert"
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME)
nlp_pipeline = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)

def get_news_headlines():
    """Fetches real-time financial headlines from public Yahoo Finance RSS news vectors."""
    headlines = []
    print("🛰️ Ingesting external market news headlines...")
    try:
        url = "https://finance.yahoo.com/news/rssindex"
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            for item in root.findall(".//item"):
                title = item.find("title").text
                headlines.append(title)
    except Exception as e:
        print(f"⚠️ External data pipeline alert: {e}")
    return headlines

def analyze_finbert_sentiment(text):
    """
    Passes news text strings into FinBERT.
    Maps string labels to mathematical directional weights.
    """
    try:
        res = nlp_pipeline([text])[0]
        label = res['label'].lower()  # 'positive', 'negative', or 'neutral'
        confidence = round(float(res['score']), 4)
        
        # Convert text category to actual numerical direction score
        if label == "positive":
            score = 1.0
        elif label == "negative":
            score = -1.0
        else:
            score = 0.0
            
        return score, confidence
    except Exception as e:
        print(f"⚠️ NLP inference skip: {e}")
        return 0.0, 0.5

def process_and_clean_pipeline():
    conn = get_db_connection()
    if not conn:
        print("❌ CRITICAL: Could not resolve database connection cluster.")
        return
    
    cursor = conn.cursor()
    
    # ==========================================
    # 1. OPTIMIZATION: STORAGE PURGE SYSTEM
    # ==========================================
    print(f"🧹 Storage Sweeper active: Dropping database rows older than {DATA_RETENTION_DAYS} days...")
    cutoff_date = datetime.datetime.now() - datetime.timedelta(days=DATA_RETENTION_DAYS)
    
    try:
        cursor.execute("DELETE FROM raw_sentiment_data WHERE last_updated < %s;", (cutoff_date,))
    except Exception:
        conn.rollback()
        try:
            cursor.execute("DELETE FROM aggregated_ticker_sentiment WHERE last_updated < %s;", (cutoff_date,))
        except Exception as err:
            print(f"⚠️ Sweeper execution pass note: {err}")
            conn.rollback()
    
    # ==========================================
    # 2. DATA ACQUISITION & AI INFERENCE LAYER
    # ==========================================
    headlines = get_news_headlines()
    print(f"📥 Processing {len(headlines)} items through FinBERT Transformer models...")
    
    for text in headlines:
        for ticker in TICKERS:
            if re.search(r'\b' + ticker + r'\b', text, re.IGNORECASE):
                # Run the actual AI model inference
                score, confidence = analyze_finbert_sentiment(text)
                
                pos = 1 if score > 0 else 0
                neg = 1 if score < 0 else 0
                neu = 1 if score == 0 else 0
                
                upsert_query = """
                INSERT INTO aggregated_ticker_sentiment 
                (ticker, total_mentions, positive_count, negative_count, neutral_count, avg_confidence, net_sentiment_score, last_updated)
                VALUES (%s, 1, %s, %s, %s, %s, %s, NOW())
                ON CONFLICT (ticker) 
                DO UPDATE SET 
                    total_mentions = aggregated_ticker_sentiment.total_mentions + 1,
                    positive_count = aggregated_ticker_sentiment.positive_count + %s,
                    negative_count = aggregated_ticker_sentiment.negative_count + %s,
                    neutral_count = aggregated_ticker_sentiment.neutral_count + %s,
                    net_sentiment_score = (aggregated_ticker_sentiment.net_sentiment_score + %s) / 2.0,
                    last_updated = NOW();
                """
                try:
                    cursor.execute(upsert_query, (ticker, pos, neg, neu, confidence, score, pos, neg, neu, score))
                except Exception as db_err:
                    print(f"Write failure for ticker {ticker}: {db_err}")
                    conn.rollback()

    conn.commit()
    cursor.close()
    conn.close()
    print("✅ FinBERT aggregation and optimization pipeline task complete.")

if __name__ == "__main__":
    process_and_clean_pipeline()