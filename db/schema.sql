-- Table to store standard stock price data over time
CREATE TABLE IF NOT EXISTS stock_prices (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL,
    price NUMERIC(10, 2) NOT NULL,
    timestamp TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

-- Table to store extracted social media/news data along with NLP analysis
CREATE TABLE IF NOT EXISTS single_sentiments (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(10) NOT NULL,
    source_url TEXT,
    post_title TEXT NOT NULL,
    sentiment_label VARCHAR(10) NOT NULL, -- POSITIVE, NEGATIVE, NEUTRAL
    confidence_score NUMERIC(5, 4) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

-- Indexing for rapid queries when correlating data
CREATE INDEX IF NOT EXISTS idx_prices_ticker_time ON stock_prices (ticker, timestamp);
CREATE INDEX IF NOT EXISTS idx_sentiment_ticker_time ON single_sentiments (ticker, created_at);