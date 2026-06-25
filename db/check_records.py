import sys
import os
import pandas as pd

# Allow Python to easily find your db_manager module from inside this subfolder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.db_manager import get_db_connection

def inspect_database_tables():
    print("Connecting to sentiment_db to check rows...")
    conn = get_db_connection()
    if conn is None:
        print("Could not connect to the database. Make sure PostgreSQL is active.")
        return
        
    try:
        query = "SELECT id, ticker, sentiment_label, confidence_score, post_title FROM single_sentiments;"
        
        # Pull the data cleanly using a Pandas DataFrame to show it as a beautiful terminal table
        df = pd.read_sql_query(query, conn)
        
        if df.empty:
            print("\n[!] The database connected, but the 'single_sentiments' table is completely empty.")
            print("Go back and execute: python main.py to insert records!")
        else:
            print("\n=== Verified Records in PostgreSQL ===")
            print(df.to_string(index=False))
            print(f"\nTotal items processed and stored successfully: {len(df)}")
            
        conn.close()
    except Exception as e:
        print(f"[Inspection Failure] Failed to read from tables: {e}")

if __name__ == "__main__":
    inspect_database_tables()
    