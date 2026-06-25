import sys
import os
import datetime
import pandas as pd
import psycopg2

# Configure paths to allow execution from root or subfolders
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.db_manager import get_db_connection

def calculate_and_store_aggregates():
    print("[+] Fetching raw entries from PostgreSQL for aggregation...")
    conn = get_db_connection()
    if conn is None:
        return
        
    try:
        # 1. Pull all raw sentiment logs into a DataFrame
        raw_query = "SELECT ticker, sentiment_label, confidence_score FROM single_sentiments;"
        df = pd.read_sql_query(raw_query, conn)
        
        if df.empty:
            print("[!] No records found to aggregate. Run 'python main.py' first.")
            conn.close()
            return
            
        print(f"[+] Processing {len(df)} records using Pandas...")
        
        # 2. Group by ticker and compute raw summary statistics
        summary = df.groupby('ticker').agg(
            total_mentions=('sentiment_label', 'count'),
            avg_confidence=('confidence_score', 'mean')
        ).reset_index()
        
        # 3. Pivot the dataframe to count individual sentiment labels per ticker
        counts = df.groupby(['ticker', 'sentiment_label']).size().unstack(fill_value=0).reset_index()
        
        # Ensure all columns exist even if a specific label wasn't generated in this run
        for col in ['positive', 'negative', 'neutral']:
            if col not in counts.columns:
                counts[col] = 0
                
        # Merge counts back into our summary dataframe
        final_df = pd.merge(summary, counts, on='ticker')
        
        # 4. Calculate Net Sentiment Score: (Pos - Neg) / Total
        final_df['net_sentiment_score'] = (final_df['positive'] - final_df['negative']) / final_df['total_mentions']
        
        # 5. Upsert calculated records back into PostgreSQL
        cursor = conn.cursor()
        current_time = datetime.datetime.now()
        
        upsert_query = """
            INSERT INTO aggregated_ticker_sentiment 
                (ticker, total_mentions, positive_count, negative_count, neutral_count, avg_confidence, net_sentiment_score, last_updated)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (ticker) DO UPDATE SET
                total_mentions = EXCLUDED.total_mentions,
                positive_count = EXCLUDED.positive_count,
                negative_count = EXCLUDED.negative_count,
                neutral_count = EXCLUDED.neutral_count,
                avg_confidence = EXCLUDED.avg_confidence,
                net_sentiment_score = EXCLUDED.net_sentiment_score,
                last_updated = EXCLUDED.last_updated;
        """
        
        success_count = 0
        for _, row in final_df.iterrows():
            cursor.execute(upsert_query, (
                row['ticker'],
                int(row['total_mentions']),
                int(row['positive']),
                int(row['negative']),
                int(row['neutral']),
                float(row['avg_confidence']),
                float(row['net_sentiment_score']),
                current_time
            ))
            success_count += 1
            
        conn.commit()
        cursor.close()
        conn.close()
        
        print(f"=========================================")
        print(f" AGGREGATION COMPLETE: Compiled {success_count} stock trends.")
        print(f"=========================================")
        
        # Print a quick preview to terminal
        print(final_df[['ticker', 'total_mentions', 'net_sentiment_score', 'avg_confidence']].to_string(index=False))
        
    except Exception as e:
        print(f"[Aggregation Failure] Error processing pipeline metrics: {e}")
        if conn:
            conn.close()

if __name__ == "__main__":
    calculate_and_store_aggregates()