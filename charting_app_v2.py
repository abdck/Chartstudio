"""
Financial Charting Application - Version 2
Professional interactive charting tool inspired by TradingView but with unique identity.

Features:
- Interactive candlestick charts with volume
- Real-time KPIs and symbol information
- Multiple timeframes and chart types
- Technical indicators (MA, EMA, RSI, MACD, Bollinger Bands)
- Watchlist management
- Drawing tools (trend lines, horizontal levels)
- Local data persistence
- Professional dark theme
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import yfinance as yf
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="ChartStudio Pro",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Paths
CACHE_DIR = os.path.join(os.path.dirname(__file__), "..", "data_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# Initialize session state
if 'watchlist' not in st.session_state:
    st.session_state.watchlist = []
if 'selected_symbol' not in st.session_state:
    st.session_state.selected_symbol = None
if 'indicators' not in st.session_state:
    st.session_state.indicators = []
if 'drawings' not in st.session_state:
    st.session_state.drawings = []
if 'saved_drawings' not in st.session_state:
    st.session_state.saved_drawings = []
if 'preferences' not in st.session_state:
    st.session_state.preferences = {
        'timeframe': '1d',
        'candle_type': 'Candle',
        'show_volume': True,
        'theme': 'dark'
    }
if 'drawing_mode' not in st.session_state:
    st.session_state.drawing_mode = None  # None, 'trend', 'horizontal', 'marker'

# Custom CSS for professional dark theme
st.markdown("""
<style>
/* Color Tokens */
:root {
    --bg-primary: #0d1117;
    --bg-secondary: #161b22;
    --bg-tertiary: #21262d;
    --bg-surface: #1f2937;
    --text-primary: #e6edf3;
    --text-secondary: #8b949e;
    --text-muted: #6e7681;
    --accent: #58a6ff;
    --accent-hover: #79c0ff;
    --accent-bg: rgba(88, 166, 255, 0.15);
    --success: #238636;
    --success-bg: rgba(35, 134, 54, 0.15);
    --danger: #da3633;
    --danger-bg: rgba(218, 54, 51, 0.15);
    --warning: #d29922;
    --border: #30363d;
    --shadow: rgba(0, 0, 0, 0.3);
}

/* General Setup */
html, body {
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: var(--bg-secondary) !important;
    border-right: 1px solid var(--border);
}

[data-testid="stSidebar"] .css-1d391kg {
    background-color: var(--bg-secondary) !important;
}

/* Main Area */
main {
    background-color: var(--bg-primary);
}

/* Typography */
h1, h2, h3 {
    font-family: 'Space Grotesk', 'Inter', sans-serif;
    font-weight: 600;
    color: var(--text-primary);
}

/* Buttons */
.stButton > button {
    border-radius: 6px !important;
    border: 1px solid var(--border) !important;
    background-color: var(--bg-tertiary) !important;
    color: var(--text-primary) !important;
    font-weight: 500;
    transition: all 0.2s;
}

.stButton > button:hover {
    border-color: var(--accent) !important;
    background-color: rgba(88, 166, 255, 0.1) !important;
}

/* Metric Cards */
[data-testid="stMetric"] {
    background-color: var(--bg-tertiary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px;
    padding: 12px 16px;
}

.metric-label {
    color: var(--text-secondary);
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.metric-value {
    color: var(--text-primary);
    font-family: 'Space Grotesk', monospace;
    font-size: 20px;
    font-weight: 600;
    margin-top: 4px;
}

.metric-trend {
    font-size: 11px;
    margin-top: 4px;
    font-weight: 500;
}

.metric-trend.up {
    color: var(--success);
}

.metric-trend.down {
    color: var(--danger);
}

/* Form Controls */
[data-testid="stTextInput"] > div > div > input,
[data-testid="stSelectbox"] > div > div select,
[data-testid="stMultiSelect"] > div > div select {
    background-color: var(--bg-tertiary) !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    border-radius: 6px !important;
}

/* Custom Scrollbar */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--bg-secondary);
}

::-webkit-scrollbar-thumb {
    background: var(--border);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--text-muted);
}

/* Chart Container */
.chart-container {
    background-color: var(--bg-secondary);
    border-radius: 12px;
    border: 1px solid var(--border);
    overflow: hidden;
}

/* Expander styling */
[data-testid="stExpander"] > div > div > div {
    border-color: var(--border) !important;
}

[data-testid="stExpander"] summary {
    color: var(--text-primary);
    font-weight: 500;
}

/* Dataframe styling */
[data-testid="stDataFrame"] table {
    color: var(--text-primary);
    background-color: transparent;
}

[data-testid="stDataFrame"] th {
    color: var(--text-secondary);
    border-bottom: 2px solid var(--border);
}

[data-testid="stDataFrame"] td {
    border-bottom: 1px solid var(--border);
}

[data-testid="stDataFrame"] tr:hover {
    background-color: var(--bg-tertiary);
}

/* Loading */
[data-testid="stSpinner"] {
    border: 2px solid var(--border) !important;
    border-top: 2px solid var(--accent) !important;
    border-radius: 50%;
    width: 20px;
    height: 20px;
    animation: spin 1s linear infinite;
}

@keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}

/* File Upload */
[data-testid="stFileUploader"] {
    border: 1px dashed var(--border) !important;
    border-radius: 6px !important;
    background-color: var(--bg-tertiary) !important;
}

/* Container */
[data-testid="stVerticalBlock"] > div > [data-testid="stBaseline"] > div {
    margin-bottom: 1rem;
}
</style>
""", unsafe_allow_html=True)

# Indicator Configuration
INDICATOR_CONFIG = {
    'MA': {
        'short': 20,
        'medium': 50,
        'long': 200
    },
    'EMA': {
        'short': 12,
        'medium': 26,
        'long': 200
    },
    'RSI': {
        'period': 14
    },
    'MACD': {
        'fast': 12,
        'slow': 26,
        'signal': 9
    },
    'BB': {
        'period': 20,
        'stddev': 2
    },
    'Volume': {}
}


def load_sample_data(symbol: str, interval: str = '1d', days: int = 365) -> Optional[Dict]:
    """
    Load OHLCV data for a symbol using yfinance.

    TODO: Integrate with project's NSEDataManager when available.
    For now, using yfinance as the primary data source with clear demo labeling.
    """
    try:
        ticker = yf.Ticker(symbol)

        # Get historical data based on timeframe
        periods = {
            '1m': '1mo',
            '5m': '5mo',
            '15m': '1y',
            '1h': '3y',
            '1d': '1y',
            '1wk': '5y',
            '1mo': '10y',
            '3mo': '15y',
            '6mo': '20y',
            '1y': '30y',
            '5y': 'max',
            '10y': 'max'
        }

        period = periods.get(interval, '1y')
        df = ticker.history(period=period, interval=interval)

        if df.empty:
            return None

        # Get latest data
        latest = df.iloc[-1]
        prev_close = df.iloc[-2]['Close'] if len(df) > 1 else latest['Close']

        # Calculate changes
        daily_change = (latest['Close'] - prev_close) / prev_close * 100 if len(df) > 1 else 0.0

        # Get metadata
        info = ticker.info
        symbol_name = info.get('longName', symbol)
        exchange = info.get('exchange', 'N/A')
        market_status = "Open" if info.get('regularMarketState') == 'SESSION_OPEN' else "Closed"

        return {
            'name': symbol_name,
            'exchange': exchange,
            'price': latest['Close'],
            'change': daily_change,
            'change_percent': daily_change,
            'volume': latest['Volume'],
            'market_status': market_status,
            'data': df,
            'metadata': info
        }
    except Exception as e:
        st.error(f"Error loading data for {symbol}: {str(e)}")
        return None


def calculate_technical_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate various technical indicators."""
    df = df.copy()

    # Moving Averages
    df['MA_20'] = df['Close'].rolling(window=20).mean()
    df['MA_50'] = df['Close'].rolling(window=50).mean()
    df['MA_200'] = df['Close'].rolling(window=200).mean()

    # Exponential Moving Averages
    df['EMA_12'] = df['Close'].ewm(span=12, adjust=False).mean()
    df['EMA_26'] = df['Close'].ewm(span=26, adjust=False).mean()

    # RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    # MACD
    macd = df['EMA_12'] - df['EMA_26']
    signal = macd.ewm(span=9, adjust=False).mean()
    df['MACD'] = macd
    df['MACD_Signal'] = signal
    df['MACD_Hist'] = macd - signal

    # Bollinger Bands
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['BB_Std'] = df['Close'].rolling(window=20).std()
    df['BB_Upper'] = df['SMA_20'] + (df['BB_Std'] * 2)
    df['BB_Lower'] = df['SMA_20'] - (df['BB_Std'] * 2)

    # Volume Moving Average
    df['SMA_Vol_20'] = df['Volume'].rolling(window=20).mean()

    return df


def get_indicator_values(df: pd.DataFrame, indicator: str) -> float:
    """Get current value of an indicator."""
    col_map = {
        'MA 20': 'MA_20',
        'MA 50': 'MA_50',
        'MA 200': 'MA_200',
        'EMA 12': 'EMA_12',
        'EMA 26': 'EMA_26',
        'RSI (14)': 'RSI',
        'MACD': 'MACD',
        'Bollinger Band': 'SMA_20'
    }

    col = col_map.get(indicator)
    if col and col in df.columns:
        return df[col].iloc[-1]
    return 0.0


def save_preferences_to_file():
    """Save preferences to local storage."""
    try:
        pref_path = os.path.join(CACHE_DIR, 'chart_preferences.json')
        with open(pref_path, 'w') as f:
            json.dump(st.session_state.preferences, f)
    except Exception as e:
        st.warning(f"Could not save preferences: {e}")


def load_preferences_from_file():
    """Load preferences from local storage."""
    try:
        pref_path = os.path.join(CACHE_DIR, 'chart_preferences.json')
        if os.path.exists(pref_path):
            with open(pref_path, 'r') as f:
                saved_prefs = json.load(f)
                # Validate and merge with defaults to handle format changes
                valid_timeframes = ['1m', '5m', '15m', '1h', '1d', '1wk', '1mo', '3mo', '6mo', '1y', '5y', '10y']
                valid_chart_types = ['Candle', 'Line', 'Area']
                if saved_prefs.get('timeframe') not in valid_timeframes:
                    saved_prefs['timeframe'] = '1d'
                if saved_prefs.get('candle_type') not in valid_chart_types:
                    saved_prefs['candle_type'] = 'Candle'
                if 'show_volume' not in saved_prefs:
                    saved_prefs['show_volume'] = True
                if 'theme' not in saved_prefs:
                    saved_prefs['theme'] = 'dark'
                st.session_state.preferences = saved_prefs
    except Exception:
        pass


def save_watchlist_to_file():
    """Save watchlist to local storage."""
    try:
        watchlist_path = os.path.join(CACHE_DIR, 'watchlist.json')
        with open(watchlist_path, 'w') as f:
            json.dump(st.session_state.watchlist, f)
    except Exception as e:
        st.warning(f"Could not save watchlist: {e}")


def load_watchlist_from_file():
    """Load watchlist from local storage."""
    try:
        watchlist_path = os.path.join(CACHE_DIR, 'watchlist.json')
        if os.path.exists(watchlist_path):
            with open(watchlist_path, 'r') as f:
                st.session_state.watchlist = json.load(f)
    except Exception:
        pass


def add_to_watchlist(symbol: str, data: Dict):
    """Add a symbol to watchlist."""
    if not any(w['symbol'] == symbol.upper() for w in st.session_state.watchlist):
        st.session_state.watchlist.append({
            'symbol': symbol.upper(),
            'name': data['name'],
            'exchange': data['exchange'],
            'price': data['price'],
            'change': data['change'],
            'added_at': datetime.now().isoformat()
        })
        save_watchlist_to_file()
        return True
    return False


def remove_from_watchlist(symbol: str):
    """Remove a symbol from watchlist."""
    st.session_state.watchlist = [w for w in st.session_state.watchlist if w['symbol'] != symbol]
    save_watchlist_to_file()


def draw_trend_line(figure, x_data, y_data_top, y_data_bottom, color='#58a6ff'):
    """Draw a trend line on a plotly figure."""
    figure.add_trace(go.Scatter(
        x=x_data,
        y=y_data_top,
        mode='lines',
        name='Trend Line Top',
        line=dict(color=color, width=2, dash='dash'),
        hovertemplate='Trend Line<br>Price: %{y:.2f}<extra></extra>'
    ))

    figure.add_trace(go.Scatter(
        x=x_data,
        y=y_data_bottom,
        mode='lines',
        name='Trend Line Bottom',
        line=dict(color=color, width=2, dash='dash'),
        hovertemplate='Trend Line<br>Price: %{y:.2f}<extra></extra>'
    ))


def draw_horizontal_line(figure, price, label="Level"):
    """Draw horizontal line at price level."""
    figure.add_layout_shape(
        type="line",
        x0=0,
        x1=1,
        y0=price,
        y1=price,
        line=dict(color="#f78166", width=2, dash='dash')
    )

    figure.add_annotation(
        x=1,
        y=price,
        text=label,
        showarrow=False,
        xanchor='left',
        yanchor='bottom',
        bgcolor='#f78166',
        font=dict(color='white')
    )


def main():
    """Main application."""
    # Load saved preferences and watchlist
    load_preferences_from_file()
    load_watchlist_from_file()

    # Header
    st.title("📊 ChartStudio Pro")
    st.caption("Professional interactive charting for stocks, forex, and crypto")

    # Search bar and controls
    col1, col2, col3 = st.columns([3, 1, 1])

    with col1:
        search_query = st.text_input(
            "Search Symbol/Company",
            value=st.session_state.selected_symbol or "",
            placeholder="e.g., AAPL, MSFT, RELIANCE, TSLA, BTC-USD",
            label_visibility="collapsed"
        )

    with col2:
        load_btn = st.button("Load", type="primary", use_container_width=True)

    with col3:
        refresh_btn = st.button("↻ Refresh", use_container_width=True)

    # Handle search
    if load_btn and search_query:
        search_symbol = search_query.strip().upper()
        if st.session_state.selected_symbol != search_symbol:
            st.session_state.selected_symbol = search_symbol
            st.rerun()
    elif refresh_btn and st.session_state.selected_symbol:
        st.rerun()

    # Load symbol data
    if st.session_state.selected_symbol:
        with st.spinner(f"Loading data for {st.session_state.selected_symbol}..."):
            data = load_sample_data(st.session_state.selected_symbol)

        if data and 'data' in data:
            df = calculate_technical_indicators(data['data'])

            # KPI metrics
            kpi_cols = st.columns(5)
            with kpi_cols[0]:
                st.metric(
                    "Price",
                    f"${data['price']:.2f}",
                    f"{data['change_percent']:+.2f}%",
                    delta_color="inverse" if data['change_percent'] >= 0 else "normal"
                )
            with kpi_cols[1]:
                st.metric(
                    "Daily Change",
                    f"{data['change_percent']:+.2f}%",
                    delta_color="inverse" if data['change_percent'] >= 0 else "normal",
                    help="Percent change from previous close"
                )
            with kpi_cols[2]:
                st.metric(
                    "Volume",
                    f"{data['volume']:,}",
                    help="Trading volume"
                )
            with kpi_cols[3]:
                status_color = "#238636" if data['market_status'] == "Open" else "#da3633"
                st.markdown(f"""
                <div style="
                    background: var(--bg-tertiary);
                    border: 1px solid var(--border);
                    border-radius: 8px;
                    padding: 12px;
                    text-align: center;
                ">
                    <div style="color: var(--text-secondary); font-size: 11px; font-weight: 600; text-transform: uppercase;">
                        Market
                    </div>
                    <div style="color: var(--text-primary); font-size: 16px; font-weight: 600;">
                        {data['market_status']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            with kpi_cols[4]:
                st.metric(
                    "Exchange",
                    data['exchange']
                )

            # Symbol info
            exchange_color = "#8b949e"
            st.info(f"**{data['name']}** • **{st.session_state.selected_symbol}** • Exchange: {data['exchange']}")

            # Add to watchlist
            if add_to_watchlist(st.session_state.selected_symbol, data):
                st.success(f"✓ {st.session_state.selected_symbol} added to watchlist")
            else:
                st.info(f"✓ {st.session_state.selected_symbol} is in your watchlist")

            # Timeframe selection
            st.markdown("---")
            col1, col2 = st.columns(2)

            with col1:
                timeframes = ['1m', '5m', '15m', '1h', '1d', '1wk', '1mo', '3mo', '6mo', '1y', '5y', '10y']
                selected_timeframe = st.selectbox(
                    "Timeframe",
                    options=timeframes,
                    index=timeframes.index(st.session_state.preferences['timeframe']),
                    label_visibility="collapsed"
                )
                st.session_state.preferences['timeframe'] = selected_timeframe

            with col2:
                chart_types = ['Candle', 'Line', 'Area']
                selected_chart_type = st.selectbox(
                    "Chart Type",
                    options=chart_types,
                    index=chart_types.index(st.session_state.preferences['candle_type']),
                    label_visibility="collapsed",
                    horizontal=True
                )
                st.session_state.preferences['candle_type'] = selected_chart_type

            # Toggle show volume
            show_volume = st.checkbox(
                "Show Volume",
                value=st.session_state.preferences['show_volume'],
                help="Toggle volume bars below the chart"
            )
            st.session_state.preferences['show_volume'] = show_volume

            # Indicator settings
            st.markdown("---")

            indicator_col1, indicator_col2, indicator_col3, indicator_col4 = st.columns(4)

            with indicator_col1:
                st.subheader("Indicators")
                available_indicators = [
                    'MA 20',
                    'MA 50',
                    'MA 200',
                    'EMA 12',
                    'EMA 26',
                    'RSI (14)',
                    'MACD',
                    'Bollinger Band'
                ]

                selected_indicators = st.multiselect(
                    "Add Indicators",
                    options=available_indicators,
                    default=st.session_state.indicators,
                    label_visibility="collapsed"
                )
                st.session_state.indicators = selected_indicators

            with indicator_col2:
                st.subheader("Chart Controls")
                chart_controls = st.columns(4)
                with chart_controls[0]:
                    if st.button("Reset", use_container_width=True):
                        st.session_state.drawing_mode = None
                        st.session_state.drawings = []
                with chart_controls[1]:
                    if st.button("Fullscreen", use_container_width=True):
                        st.session_state.preferences['fullscreen'] = not st.session_state.preferences.get('fullscreen', False)
                with chart_controls[2]:
                    if st.button("Clear Drawing", use_container_width=True):
                        st.session_state.drawings = []
                        st.session_state.saved_drawings = []

                # Drawing mode selection
                drawing = st.selectbox(
                    "Drawing Tools",
                    options=["None"] + ["Trend Line", "Horizontal Level"],
                    index=0,
                    label_visibility="collapsed"
                )
                if drawing != "None":
                    st.session_state.drawing_mode = drawing
                else:
                    st.session_state.drawing_mode = None

            # Indicator values
            if st.session_state.indicators:
                st.markdown("### Indicator Values")
                ind_col1, ind_col2, ind_col3 = st.columns(3)
                for i, ind in enumerate(st.session_state.indicators[:6]):  # Show first 6
                    idx = i % 3
                    col = [ind_col1, ind_col2, ind_col3][idx]
                    value = get_indicator_values(df, ind)

                    with col:
                        if ind == 'RSI (14)':
                            status = "Oversold" if value < 30 else ("Overbought" if value > 70 else "Neutral")
                            col.metric(
                                ind,
                                f"{value:.2f}",
                                status,
                                delta_color="inverse" if value < 30 or value > 70 else "normal"
                            )
                        elif ind == 'MACD':
                            col.metric(
                                ind,
                                f"{value:.4f}",
                                f"{df['MACD_Hist'].iloc[-1]:.4f}"
                            )
                        elif ind.startswith('Bollinger'):
                            col.metric(
                                ind,
                                f"\${value:.2f}",
                                ""
                            )
                        else:
                            col.metric(
                                ind,
                                f"\${value:.2f}",
                                ""
                            )

            # Volume toggle
            if show_volume:
                st.markdown("### Volume Analysis")
                vol_ma = df['SMA_Vol_20'].iloc[-1]
                col1, col2 = st.columns(2)
                with col1:
                    st.metric(
                        "Volume (Today)",
                        f"{data['volume']:,}",
                        f"{(data['volume']/vol_ma-1)*100:+.1f}%"
                    )
                with col2:
                    st.metric(
                        "Avg 20-Day Volume",
                        f"{vol_ma:,.0f}"
                    )

            # Chart display
            st.markdown("### Price Chart")

            # Create figure
            if selected_chart_type == 'Candle':
                fig = create_candlestick_chart(df, st.session_state.indicators)
            else:
                fig = create_basic_chart(df, st.session_state.indicators)

            # Add saved drawings
            for drawing in st.session_state.saved_drawings:
                draw_y = drawing.get('y', 0)
                draw_label = drawing.get('label', '')
                draw_type = drawing.get('type', 'horizontal')
                if draw_type == 'horizontal':
                    draw_horizontal_line(fig, draw_y, draw_label)

            # Set layout
            fig.update_layout(
                template="plotly_dark",
                height=600,
                margin=dict(l=10, r=10, t=10, b=10),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(size=10, color="#8b949e")
                ),
                hovermode="x unified",
                xaxis=dict(
                    type='date',
                    rangeslider_visible=False
                ),
                yaxis=dict(
                    title_text="Price",
                    title_font=dict(color="#8b949e"),
                    tickfont=dict(color="#8b949e")
                )
            )

            st.plotly_chart(fig, use_container_width=True)

            # Update timestamp
            st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} • 历史数据仅供演示 • 仅供教育和研究用途")

    # Watchlist section
    st.markdown("---")

    if st.session_state.watchlist:
        st.subheader("📌 My Watchlist")

        watchlist_df = pd.DataFrame(st.session_state.watchlist)
        watchlist_df['change'] = watchlist_df['change'].apply(lambda x: f"{x:+.2f}%")

        def apply_style(row):
            change = str(row['change'])
            if '↑' in change:
                return ['background-color: rgba(35, 134, 54, 0.15);'] * len(row)
            elif '↓' in change:
                return ['background-color: rgba(218, 54, 51, 0.15);'] * len(row)
            return [''] * len(row)

        styled_df = watchlist_df.style.apply(apply_style, axis=1)
        styled_df = styled_df.format({
            'price': '${:,.2f}',
            'change': '{:+.2f}%'
        })

        st.dataframe(
            styled_df,
            use_container_width=True,
            height=200,
            hide_index=True
        )

        # Load chart from watchlist
        watchlist_col1, watchlist_col2 = st.columns([3, 1])
        with watchlist_col1:
            watchlist_load = st.selectbox(
                "Load Chart",
                options=watchlist_df['symbol'].tolist(),
                index=None,
                placeholder="Select a symbol..."
            )
        with watchlist_col2:
            if watchlist_load and st.button("Load", use_container_width=True, type="primary"):
                st.session_state.selected_symbol = watchlist_load
                st.rerun()

        # Clear watchlist
        if st.button("Clear Watchlist", type="secondary", use_container_width=True):
            st.session_state.watchlist = []
            save_watchlist_to_file()
            st.rerun()
    else:
        st.info("Your watchlist is empty. Search for a symbol and click the watchlist button to add it.")

    # Save on interaction
    save_preferences_to_file()

    # Footer
    st.caption("---")
    st.markdown("""
    <div style="text-align: center; color: var(--text-muted); font-size: 12px;">
        <p>⚠️ **Disclaimer:** Historical data for educational and research purposes only. Not financial advice.</p>
        <p>Data sourced from yfinance API. No live trading signals provided.</p>
    </div>
    """, unsafe_allow_html=True)


def create_candlestick_chart(df: pd.DataFrame, indicators: List[str]) -> go.Figure:
    """Create a professional candlestick chart."""
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.03,
        row_heights=[0.8, 0.2]
    )

    # Candlesticks
    up = df[df['Close'] >= df['Open']].copy()
    down = df[df['Close'] < df['Open']].copy()

    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='Candles',
            increasing_line_color='#2ebd85',
            decreasing_line_color='#f6465d',
            increasing_fillcolor='rgba(46, 189, 133, 0.2)',
            decreasing_fillcolor='rgba(246, 70, 93, 0.2)',
            hovertemplate=(
                '<b>%{x|%Y-%m-%d}</b><br>'
                'Open: %{meta.open:.2f}<br>'
                'High: %{meta.high:.2f}<br>'
                'Low: %{meta.low:.2f}<br>'
                'Close: %{meta.close:.2f}'
            ),
            meta={
                'open': df['Open'],
                'high': df['High'],
                'low': df['Low'],
                'close': df['Close']
            }
        ),
        row=1, col=1
    )

    # Volume
    volume_colors = ['rgba(46, 189, 133, 0.7)' if row['Close'] >= row['Open']
                    else 'rgba(246, 70, 93, 0.7)' for _, row in df.iterrows()]

    fig.add_trace(
        go.Bar(
            x=df.index,
            y=df['Volume'],
            name='Volume',
            marker_color=volume_colors,
            marker_opacity=0.7,
            showlegend=True,
            row=2, col=1
        ),
        row=2, col=1
    )

    # Moving Averages
    for ind in indicators:
        if ind in ['MA 20', 'MA 50', 'MA 200']:
            color_map = {
                'MA 20': '#58a6ff',
                'MA 50': '#a371f7',
                'MA 200': '#f78166'
            }
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[ind],
                    mode='lines',
                    name=ind,
                    line=dict(color=color_map[ind], width=1.5),
                    hovertemplate=f'<b>{ind}</b><br>Value: %{y:.2f}<extra></extra>'
                ),
                row=1, col=1
            )

    # Bollinger Bands
    if any(ind.startswith('Bollinger') for ind in indicators):
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df['BB_Upper'],
                mode='lines',
                name='BB Upper',
                line=dict(color='#388bfd', width=0.5, dash='dot'),
                showlegend=False
            ),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df['BB_Lower'],
                mode='lines',
                name='BB Lower',
                line=dict(color='#388bfd', width=0.5, dash='dot'),
                fill='tozeroy',
                fillcolor='rgba(56, 139, 253, 0.1)',
                showlegend=False
            ),
            row=1, col=1
        )

    return fig


def create_basic_chart(df: pd.DataFrame, indicators: List[str]) -> go.Figure:
    """Create line or area chart."""
    fig = go.Figure()

    if st.session_state.preferences['candle_type'] == 'Area':
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df['Close'],
                mode='lines',
                name='Price',
                line=dict(color='#2f81f7', width=2),
                fill='tozeroy',
                fillcolor='rgba(47, 129, 247, 0.2)',
                hovertemplate='Price: %{y:.2f}<extra></extra>'
            )
        )
    else:
        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df['Close'],
                mode='lines',
                name='Price',
                line=dict(color='#2f81f7', width=2),
                hovertemplate='Price: %{y:.2f}<extra></extra>'
            )
        )

    # Add moving averages
    for ind in indicators:
        if ind in ['MA 20', 'MA 50', 'MA 200']:
            color_map = {
                'MA 20': '#58a6ff',
                'MA 50': '#a371f7',
                'MA 200': '#f78166'
            }
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[ind],
                    mode='lines',
                    name=ind,
                    line=dict(color=color_map[ind], width=1.5),
                    hovertemplate=f'<b>{ind}</b><br>Value: %{y:.2f}<extra></extra>'
                )
            )

    return fig


if __name__ == "__main__":
    main()
