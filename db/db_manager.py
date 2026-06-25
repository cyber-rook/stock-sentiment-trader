import os
import psycopg2
from dotenv import load_dotenv

# Load key-value properties from the central .env configuration file
load_dotenv()

def get_db_connection():
    """
    Establishes a connection to your local PostgreSQL instance
    using properties saved in the .env file with safe standard fallbacks.
    """
    try:
        connection = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            database=os.getenv("DB_NAME", "sentiment_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "password")  # Put your active pgAdmin/Postgres password here
        )
        return connection
    except Exception as e:
        print(f"\n[Database Error] Could not connect to PostgreSQL: {e}")
        print("Please check that your PostgreSQL service is running and credentials are correct.\n")
        return None

def save_sentiment_result(ticker, title, url, label, score, date):
    """
    Inserts a single processed NLP entry directly into the single_sentiments table.
    Ensures connection isolation and safe resource disposal on closure.
    """
    conn = get_db_connection()
    if conn is None:
        return False
        
    try:
        cursor = conn.cursor()
        
        # Parameterized query to safeguard against exceptions or SQL errors
        query = """
            INSERT INTO single_sentiments (ticker, post_title, source_url, sentiment_label, confidence_score, created_at)
            VALUES (%s, %s, %s, %s, %s, %s);
        """
        
        # Execute query safely matching variable bindings
        cursor.execute(query, (ticker, title, url, label, float(score), date))
        
        # Commit the transaction block permanently to disk
        conn.commit()
        
        # Clean up stream objects
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"[Insertion Error] Failed to write record to table: {e}")
        if conn:
            conn.close()
        return False