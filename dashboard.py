import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import datetime
import requests
import subprocess
import sys
import os
import streamlit.components.v1 as components
from db.db_manager import get_db_connection
from dotenv import load_dotenv

# Load environment configs
load_dotenv()
AV_API_KEY = os.getenv("ALPHA_VANTAGE_KEY", "demo")

# Page setup for clean layout spacing
st.set_page_config(page_title="Asset Sentiment & Predictive Engine", layout="wide")

# Inject Custom 60-30-10 CSS Color Palette to override Streamlit defaults
st.markdown("""
    <style>
        /* 60% Background Layer */
        .stApp {
            background-color: #111827;
            color: #F9FAFB;
        }
        /* 30% Cards/Containers Layer */
        div[data-testid="stMetricContainer"] {
            background-color: #1F2937 !important;
            border: 1px solid #3B82F6 !important;
            border-radius: 8px;
            padding: 15px !important;
        }
        div[data-testid="stMetricLabel"] {
            color: #06B6D4 !important;
        }
        div[data-testid="stMetricValue"] {
            color: #F9FAFB !important;
        }
        /* Primary Text Base Settings */
        h1, h2, h3, p, span {
            color: #F9FAFB !important;
        }
        /* Radio Button Navigation Toggles custom UI styling */
        div[data-baseweb="radio"] label {
            color: #F9FAFB !important;
        }
    </style>
""", unsafe_allow_html=True)

st.title("📈 Real-Time Stock Sentiment Analytics & Forecast Dashboard")
st.markdown("Translating alternative social sentiment matrices and structural close history into predictive indicators.")
st.write("---")

# ==========================================================
# SIDEBAR APP INTEGRATION: TRADINGVIEW LIVE MARKET & NEWS
# ==========================================================
with st.sidebar:
    st.header("📰 Live Market Monitor & News")
    st.markdown("Real-time institutional indices and headlines courtesy of TradingView.")
    
    # Widget 1: Live Market Ticker Tape
    ticker_tape_html = """
    <div class="tradingview-widget-container">
      <div class="tradingview-widget-container__widget"></div>
      <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-ticker-tape.js" async>
      {
      "symbols": [
        {"proName": "FOREXCOM:SPXUSD", "title": "S&P 500"},
        {"proName": "NASDAQ:NDAQ", "title": "Nasdaq 100"},
        {"proName": "NASDAQ:NVDA", "title": "NVDA"},
        {"proName": "NASDAQ:TSLA", "title": "TSLA"}
      ],
      "showSymbolLogo": true,
      "colorTheme": "dark",
      "isTransparent": true,
      "displayMode": "adaptive",
      "locale": "en"
    }
      </script>
    </div>
    """
    components.html(ticker_tape_html, height=80)
    st.write("---")
    
    # Widget 2: Live Advanced Financial News Stream
    news_widget_html = """
    <div class="tradingview-widget-container">
      <div class="tradingview-widget-container__widget"></div>
      <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-timeline.js" async>
      {
      "feedMode": "all_symbols",
      "colorTheme": "dark",
      "isTransparent": true,
      "displayMode": "regular",
      "width": "100%",
      "height": "550",
      "locale": "en"
    }
      </script>
    </div>
    """
    components.html(news_widget_html, height=520)
    
    # Widget 3: Control Center Pipeline Actions
    st.write("---")
    st.subheader("🔄 Control Center")
    if st.button("🚀 Fetch Latest Values & Clean Storage"):
        with st.spinner("Executing multi-source scrapers & clearing old database rows..."):
            try:
                python_executable = sys.executable 
                subprocess.run([python_executable, "run_pipeline.py"], check=True)
                st.success("Database fully updated & cleared!")
                st.rerun()  
            except Exception as e:
                st.error(f"Failed to execute background automation: {e}")

# ==========================================================
# MAIN DASHBOARD BODY ELEMENTS
# ==========================================================
conn = get_db_connection()
if conn:
    query = "SELECT * FROM aggregated_ticker_sentiment WHERE UPPER(ticker) != 'MARKET' ORDER BY total_mentions DESC;"
    df_master = pd.read_sql_query(query, conn)
    conn.close()
    
    if df_master.empty:
        st.warning("[!] No individual stock data assets found in database. Click the refresh button in the sidebar to run ingestion.")
    else:
        st.write("### 🔍 Sentiment Signal Filter")
        view_filter = st.radio(
            "Filter Market Data View Direction:",
            ["All Tracked Stocks", "🟢 Bullish Profiles Only (Net Sentiment > 0)", "🔴 Bearish Profiles Only (Net Sentiment < 0)"],
            horizontal=True
        )
        st.write("---")
        
        if "Bullish" in view_filter:
            df = df_master[df_master['net_sentiment_score'] > 0].copy()
        elif "Bearish" in view_filter:
            df = df_master[df_master['net_sentiment_score'] < 0].copy()
        else:
            df = df_master.copy()

        if df.empty:
            st.info(f"No asset metrics fall under the current filtering rule: '{view_filter}'.")
        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Filtered Stock Count", len(df))
            with col2:
                st.metric("Top Buzz Ticker in Segment", df.iloc[0]['ticker'].upper())
            with col3:
                st.metric("Segment Mentions Captured", int(df['total_mentions'].sum()))

            st.write("### Macro Market Sentiment Matrix")
            
            # Custom Color Matrix mapping for macro metrics (Green to Red Palette rules)
            fig_macro = px.bar(
                df, 
                x='ticker', 
                y='net_sentiment_score',
                color='net_sentiment_score',
                color_continuous_scale=[[0.0, '#EF4444'], [0.5, '#1F2937'], [1.0, '#22C55E']],
                range_color=[-1, 1],
                title="Macro Net Sentiment Vector Scale (-1.0 Bearish to +1.0 Bullish)",
                labels={'net_sentiment_score': 'Net Sentiment Value', 'ticker': 'Stock Ticker'}
            )
            fig_macro.update_layout(
                paper_bgcolor='#111827',
                plot_bgcolor='#1F2937',
                font_color='#F9FAFB',
                template='plotly_dark'
            )
            st.plotly_chart(fig_macro, use_container_width=True)
            
            st.write("---")
            
            # ==========================================
            # TARGETED GRAPH PREDICTION ZONE
            # ==========================================
            st.write("### 🎯 Single-Stock Historical Trend & Predictive Projection Engine")
            
            ticker_list = [t.upper() for t in df['ticker'].unique()]
            selected_ticker = st.selectbox("Select an Asset Node for Deep Inspection:", ticker_list)
            
            ticker_data = df[df['ticker'].str.upper() == selected_ticker].iloc[0]
            net_score = float(ticker_data['net_sentiment_score'])
            avg_conf = float(ticker_data['avg_confidence'])
            
            stock_data = pd.DataFrame()
            is_simulated = False
            
            with st.spinner(f"Querying Alpha Vantage API records for {selected_ticker}..."):
                try:
                    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={selected_ticker}&apikey={AV_API_KEY}"
                    res = requests.get(url, timeout=10).json()
                    
                    if "Time Series (Daily)" in res:
                        time_series = res["Time Series (Daily)"]
                        dates = list(time_series.keys())[:60]
                        prices = [float(time_series[date]["4. close"]) for date in dates]
                        
                        stock_data = pd.DataFrame({
                            'Date': pd.to_datetime(dates),
                            'Close': prices
                        }).sort_values(by='Date')
                except Exception:
                    stock_data = pd.DataFrame()
                
            if stock_data.empty:
                is_simulated = True
                end_date = datetime.date.today()
                date_range = [end_date - datetime.timedelta(days=i) for i in range(90, -1, -1)]
                
                ticker_baselines = {
                    "BMNR": 14.02, "WEN": 19.50, "ECHO": 25.00, "AMD": 160.00,
                    "NVDA": 125.00, "TSLA": 180.00, "AAPL": 175.00, "MU": 95.00
                }
                base_price = ticker_baselines.get(selected_ticker, 100.0)
                
                np.random.seed(len(selected_ticker))
                random_walk = np.random.normal(0.01, 0.3, len(date_range)).cumsum()
                sim_prices = base_price + random_walk
                
                stock_data = pd.DataFrame({
                    'Date': date_range,
                    'Close': sim_prices
                })
                
            if not stock_data.empty:
                last_close = float(stock_data['Close'].iloc[-1])
                
                y_prices = stock_data['Close'].values.astype(float)
                x_days = np.arange(len(y_prices))
                slope, intercept = np.polyfit(x_days, y_prices, 1)
                
                sentiment_impact = net_score * avg_conf * (last_close * 0.04) 
                predicted_daily_delta = slope + (sentiment_impact / 5.0)
                
                future_days = 10
                last_market_date = stock_data['Date'].iloc[-1]
                
                if isinstance(last_market_date, pd.Timestamp):
                    last_market_date = last_market_date.to_pydatetime()
                
                future_dates = [last_market_date + datetime.timedelta(days=i) for i in range(1, future_days + 1)]
                
                predictions = []
                running_val = last_close
                for _ in range(future_days):
                    running_val += predicted_daily_delta
                    predictions.append(running_val)
                
                target_price = predictions[-1]
                raw_gain_loss = target_price - last_close
                percentage_gain = (raw_gain_loss / last_close) * 100
                
                if is_simulated:
                    st.info(f"ℹ Shore Target Note: Live Exchange API limits reached. Presenting tracking run calculations.")
                
                # Metrics Display Panels with specific conditional color logic rules
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.metric("Last Price Asset Valuation", f"${last_close:.2f}")
                with c2:
                    st.metric("NLP Sentiment Matrix", f"{net_score:+.2f}", f"Confidence: {avg_conf:.2f}")
                with c3:
                    st.metric("Predicted 10-Day Valuation Target", f"${target_price:.2f}", f"{raw_gain_loss:+.2f} ({percentage_gain:+.2f}%)")
                with c4:
                    momentum_flag = "BULLISH ACCELERATION" if raw_gain_loss > 0 else "BEARISH RETRENCHMENT" if raw_gain_loss < 0 else "SIDEWAYS CONSOLIDATION"
                    st.metric("Algorithmic Market Verdict", momentum_flag)
                    
                # Chart Map using custom accent markers
                fig_forecast = go.Figure()
                
                # Historical closing path configured with Electric Blue
                fig_forecast.add_trace(go.Scatter(
                    x=stock_data['Date'], y=stock_data['Close'],
                    mode='lines', name='Historical Close Performance',
                    line=dict(color='#3B82F6', width=3)
                ))
                
                # Predictive Forecast Path configured with Cyan / Neon Green or Neon Red conditionally
                forecast_color = '#22C55E' if raw_gain_loss > 0 else '#EF4444' if raw_gain_loss < 0 else '#06B6D4'
                fig_forecast.add_trace(go.Scatter(
                    x=[last_market_date] + future_dates, y=[last_close] + predictions,
                    mode='lines+markers', name='Predictive Path Trajectory',
                    line=dict(color=forecast_color, width=3, dash='dash')
                ))
                
                fig_forecast.update_layout(
                    title=f"{selected_ticker} Performance Track vs Expected Rise Target Path",
                    xaxis_title="Timeline Calendar", yaxis_title="Asset Valuation ($ USD)",
                    hovermode="x unified",
                    paper_bgcolor='#111827',
                    plot_bgcolor='#1F2937',
                    font_color='#F9FAFB',
                    template="plotly_dark"
                )
                st.plotly_chart(fig_forecast, use_container_width=True)
                
            st.write("### Filtered Data Reference Matrix")
            st.dataframe(df.style.format({
                'avg_confidence': '{:.4f}',
                'net_sentiment_score': '{:.4f}'
            }), use_container_width=True)
else:
    st.error("Could not bind connectivity socket to target database instances.")