import os
import sys
import time

# -------------------------------------------------------------
# PATH CONFIGURATION
# Ensures Python can locate your subfolders regardless of where you run it from
# -------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

# Import our custom pipeline modules
from nlp.sentiment_engine import analyze_sentiment
from scraper.news_scrapper import fetch_live_financial_news
from db.db_manager import save_sentiment_result

def run_pipeline():
    print("=========================================")
    print("   STOCK SENTIMENT PIPELINE ORCHESTRATOR ")
    print("=========================================\n")
    
    # 1. Fetch live un-gated stream elements from target Subreddits
    raw_posts = fetch_live_financial_news()
    
    if not raw_posts:
        print("[!] Ingestion returned 0 items. Pipeline paused.")
        return
        
    print(f"\n[+] Ingested {len(raw_posts)} live threads. Beginning NLP inference...\n")
    
    success_count = 0
    current_timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    
    # 2. Iterate through each real forum post
    for index, post in enumerate(raw_posts, 1):
        print(f"[{index}/{len(raw_posts)}] Analyzing: \"{post['title'][:50]}...\"")
        
        # Run FinBERT evaluation safely
        raw_output = analyze_sentiment(post['title'])
        
        # Deep extraction logic to cleanly extract short words ('positive', 'negative', 'neutral')
        # regardless of whether the model returns a tuple, a dictionary, or a nested list.
        label = "neutral"
        confidence = 0.0
        
        if isinstance(raw_output, (tuple, list)) and len(raw_output) == 2:
            label, confidence = raw_output
        elif isinstance(raw_output, dict):
            label = raw_output.get('label', 'neutral')
            confidence = raw_output.get('score', 0.0)
        elif isinstance(raw_output, list) and len(raw_output) > 0 and isinstance(raw_output[0], dict):
            # Safe catch for standard Hugging Face pipeline lists: [{'label': 'positive', 'score': 0.99}]
            label = raw_output[0].get('label', 'neutral')
            confidence = raw_output[0].get('score', 0.0)
        else:
            label = str(raw_output)
            confidence = 0.95
            
        # Clean up text and convert to lowercase
        label = label.strip().lower()
        
        # 3. Store the evaluation context straight into PostgreSQL
        db_success = save_sentiment_result(
            ticker=post['ticker'][:10], # Safeguard field width limits
            title=post['title'],
            url=post['url'],
            label=label,
            score=float(confidence),
            date=current_timestamp
        )
        
        if db_success:
            success_count += 1
            
        # Small sleep interval to match standard stream processing pacing
        time.sleep(0.1)
        
    print("\n=========================================")
    print(f" PIPELINE COMPLETE: Stored {success_count}/{len(raw_posts)} entries to db.")
    print("=========================================")

if __name__ == "__main__":
    run_pipeline()