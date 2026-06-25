import os
import re
import praw
from dotenv import load_dotenv

# Load variables from the .env file
load_dotenv()

# Initialize the Reddit API wrapper
reddit = praw.Reddit(
    client_id=os.getenv("REDDIT_CLIENT_ID"),
    client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
    user_agent=os.getenv("REDDIT_USER_AGENT")
)

# Common uppercase words to ignore so they aren't mistakenly flagged as stock tickers
TICKER_BLACKLIST = {"A", "I", "DD", "YOLO", "FOMO", "CEO", "USA", "SEC", "IRS", "ATH", "GDP"}

def extract_tickers(text):
    """
    Scans a string for stock tickers using regex.
    Matches cash tags (e.g., $AAPL) or 2-5 letter words in ALL CAPS.
    """
    potential_tickers = re.findall(r'\b\$?[A-Z]{2,5}\b', text)
    
    cleaned_tickers = []
    for ticker in potential_tickers:
        ticker = ticker.replace('$', '')  # Strip the dollar sign
        if ticker not in TICKER_BLACKLIST:
            cleaned_tickers.append(ticker)
            
    return list(set(cleaned_tickers))  # Deduplicate tickers per post

def fetch_trending_posts():
    print("Connecting to Reddit API...")
    target_subreddits = reddit.subreddit("wallstreetbets+stocks+investing")
    extracted_data = []
    
    print("Fetching top hot posts...")
    for post in target_subreddits.hot(limit=30):
        if post.stickied:
            continue  # Skip pinned daily discussion threads
            
        tickers = extract_tickers(post.title)
        
        if tickers:
            extracted_data.append({
                "title": post.title,
                "tickers": tickers,
                "score": post.score,
                "created_utc": post.created_utc,
                "url": f"https://reddit.com{post.permalink}"
            })
            
    return extracted_data

if __name__ == "__main__":
    try:
        posts = fetch_trending_posts()
        print(f"\n[Success] Found {len(posts)} posts containing stock tickers:\n")
        
        for idx, item in enumerate(posts[:5], 1):
            print(f"{idx}. Tickers: {item['tickers']}")
            print(f"   Title: {item['title']}")
            print(f"   Score: {item['score']} upvotes")
            print("-" * 60)
            
    except Exception as e:
        print(f"\n[Error] Something went wrong: {e}")
