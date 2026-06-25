import feedparser
import re

def fetch_live_financial_news():
    """
    Ingests live threads directly from top financial subreddits 
    using Reddit's native RSS engine.
    """
    print("Connecting to live Reddit feeds (r/wallstreetbets, r/stocks)...")
    
    # We combine subreddits using the '+' operator and pull the newest submissions
    target_url = "https://www.reddit.com/r/wallstreetbets+stocks+investing/new/.rss?sort=new"
    
    # Send request disguised with a basic browser User-Agent so Reddit accepts the connection
    feed = feedparser.parse(target_url, request_headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    
    scraped_stories = []
    
    if not feed.entries:
        print("[!] No entries found. Reddit might be rate-limiting requests right now.")
        return scraped_stories

    # Process the top 15 latest posts across those communities
    for entry in feed.entries[:15]:
        title = entry.title
        link = entry.link
        
        # Regex scans for uppercase stock abbreviations (2 to 4 letters, e.g., NVDA, TSLA, AAPL)
        potential_tickers = re.findall(r'\b[A-Z]{2,4}\b', title)
        
        # Clean out common capital market terms that aren't stock names
        blacklist = {"CEO", "USA", "US", "FED", "AI", "SEC", "GDP", "YOY", "IPO", "DD", "YOLO", "ATH", "ETF"}
        valid_tickers = [t for t in potential_tickers if t not in blacklist]
        
        # Identify targeted stock ticker; default to 'MARKET' if it's general macro news
        assigned_ticker = valid_tickers[0] if valid_tickers else "MARKET"
        
        scraped_stories.append({
            "ticker": assigned_ticker,
            "title": title,
            "url": link
        })
        
    return scraped_stories

if __name__ == "__main__":
    print("Testing Live Reddit Ingestion Stream...")
    live_data = fetch_live_financial_news()
    if live_data:
        for i, story in enumerate(live_data[:5], 1):
            print(f"\n[{i}] Subreddit Stock Ticker: {story['ticker']}")
            print(f"Post Title: {story['title']}")
            print(f"Direct Link: {story['url']}")
    else:
        print("Failed to pull posts. Verify your terminal network connection.")