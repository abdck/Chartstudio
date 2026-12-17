"""
Financial Charting Application
Professional interactive charting tool for stocks, forex, and crypto instruments.
"""

import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit.components.v1 as components
import json
from datetime import datetime
import time
import yfinance as yf
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="ChartStudio",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    --accent: #2f81f7;
    --accent-hover: #58a6ff;
    --accent-bg: rgba(47, 129, 247, 0.1);
    --success: #238636;
    --success-bg: rgba(35, 134, 54, 0.1);
    --danger: #da3633;
    --danger-bg: rgba(218, 54, 51, 0.1);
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
    background-color: var(--bg-secondary);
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
.stButton > button.primary {
    background-color: var(--accent) !important;
    color: white !important;
    border: 1px solid var(--accent) !important;
    border-radius: 6px !important;
    font-weight: 500;
}

.stButton > button.primary:hover {
    background-color: var(--accent-hover) !important;
}

/* Cards & Info Panels */
[data-testid="stInfo"] {
    background-color: var(--bg-tertiary);
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--text-primary);
}

[data-testid="stMetric"] {
    background-color: var(--bg-tertiary);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
}

.metric-label {
    color: var(--text-secondary);
    font-size: 12px;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.metric-value {
    color: var(--text-primary);
    font-family: 'Space Grotesk', monospace;
    font-size: 24px;
    font-weight: 600;
    margin-top: 4px;
}

.metric-trend {
    font-size: 12px;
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
    border: 1px solid var(--border);
    border-radius: 6px !important;
}

/* Buttons */
button {
    border-radius: 6px !important;
}

/* Scrollbar */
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

/* Loading Spinner */
[data-testid="stSpinner"] cy {
    transform-origin: center;
    animation: rotate 1s linear infinite;
}

@keyframes rotate {
    100% { transform: rotate(360deg); }
}

/* Chart Containers */
.chart-container {
    background-color: var(--bg-secondary);
    border-radius: 12px;
    border: 1px solid var(--border);
    overflow: hidden;
    height: 600px;
}

/* Table Styling */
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

/* Input Fields */
input[type="text"],
input[type="number"] {
    color-scheme: dark !important;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'watchlist' not in st.session_state:
    st.session_state.watchlist = []
if 'selected_symbol' not in st.session_state:
    st.session_state.selected_symbol = None
if 'indicators' not in st.session_state:
    st.session_state.indicators = []
if 'preferences' not in st.session_state:
    st.session_state.preferences = {
        'timeframe': '1D',
        'indicators': [],
        'chart_settings': {
            'candle_type': 'Candle',
            'show_volume': True
        },
        'colors': {
            'candle_up': 'rgba(34, 197, 94, 1)',
            'candle_down': 'rgba(220, 38, 38, 1)'
        }
    }


# Theme toggle
show_dark = True  # Force dark theme as per requirements


def load_sample_data(symbol, interval='1D', days=365):
    """Load sample OHLCV data for demonstration purposes."""
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=f'{days}d', interval=interval)

        if df.empty:
            return None

        # Get latest data
        latest = df.iloc[-1]
        prev_close = df.iloc[-2]['Close'] if len(df) > 1 else latest['Close']

        # Calculate changes
        daily_change = (latest['Close'] - prev_close) / prev_close * 100
        market_status = "Open"

        # Get metadata
        info = ticker.info
        symbol_name = info.get('longName', symbol)
        exchange = info.get('exchange', 'N/A')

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


def calculate_signals(df):
    """Calculate technical indicators."""
    signals = {}

    # Moving Averages
    df['MA_20'] = df['Close'].rolling(window=20).mean()
    df['MA_50'] = df['Close'].rolling(window=50).mean()
    df['MA_200'] = df['Close'].rolling(window=200).mean()

    # RSI
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))

    signals['MA_20'] = df['MA_20'].iloc[-1]
    signals['MA_50'] = df['MA_50'].iloc[-1]
    signals['MA_200'] = df['MA_200'].iloc[-1]
    signals['RSI'] = df['RSI'].iloc[-1]

    return df, signals


def main():
    """Main application."""
    st.title("📈 ChartStudio")

    # Add search functionality
    col1, col2, col3 = st.columns([2, 1, 1])

    with col1:
        search_query = st.text_input(
            "Search Symbol/Company",
            value=st.session_state.selected_symbol or "",
            placeholder="e.g., AAPL, MSFT, GME"
        )

    with col2:
        search_btn = st.button("Load", use_container_width=True)

    with col3:
        refresh_btn = st.button("↻ Refresh", type="secondary", use_container_width=True)

    if refresh_btn and search_query:
        st.session_state.selected_symbol = search_query.strip()
        st.rerun()

    # Load selected symbol
    if search_query and search_query.strip() != "" and (search_btn or refresh_btn):
        search_symbol = search_query.strip().upper()
        st.session_state.selected_symbol = search_symbol
        st.session_state.watchlist = [sym for sym in st.session_state.watchlist
                                     if sym['symbol'] != search_symbol]
    elif search_query:
        search_symbol = search_query.strip().upper()

    # Load data if symbol is selected
    if st.session_state.selected_symbol:
        with st.spinner("Loading chart data..."):
            data = load_sample_data(st.session_state.selected_symbol)

        if data and 'data' in data:
            df, signals = calculate_signals(data['data'])

            # Display KPI cards
            kpi_col1, kpi_col2, kpi_col3, kpi_col4 = st.columns(4)

            with kpi_col1:
                st.metric(
                    "Price",
                    f"${data['price']:.2f}",
                    f"{data['change_percent']:+.2f}%",
                    delta_color="normal" if data['change_percent'] >= 0 else "inverse"
                )

            with kpi_col2:
                st.metric(
                    "Daily Change",
                    f"{data['change_percent']:+.2f}%",
                    delta_color="normal" if data['change_percent'] >= 0 else "inverse"
                )

            with kpi_col3:
                st.metric(
                    "Volume",
                    f"{data['volume']:,}"
                )

            with kpi_col4:
                status_color = "#238636" if data['market_status'] == "Open" else "#d29922"
                st.markdown(f"""
                <div style="
                    background: var(--bg-tertiary);
                    border: 1px solid var(--border);
                    border-radius: 8px;
                    padding: 12px;
                    text-align: center;
                ">
                    <div style="color: var(--text-secondary); font-size: 12px; font-weight: 600; text-transform: uppercase;">
                        Market Status
                    </div>
                    <div style="color: var(--text-primary); font-size: 18px; font-weight: 600;">
                        {data['market_status']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            # Display exchange and name
            st.info(f"**{data['name']}** • {data['exchange']}")

            # Add to watchlist button
            if not any(w['symbol'] == st.session_state.selected_symbol.upper()
                      for w in st.session_state.watchlist):
                if st.button(f"📌 Add {st.session_state.selected_symbol} to Watchlist"):
                    st.session_state.watchlist.append({
                        'symbol': st.session_state.selected_symbol.upper(),
                        'name': data['name'],
                        'price': data['price'],
                        'change': data['change_percent'],
                        'added_at': datetime.now().isoformat()
                    })
                    st.success(f"Added {st.session_state.selected_symbol} to watchlist")
            else:
                st.success(f"✓ {st.session_state.selected_symbol} is already in your watchlist")

            # Timeframe selection
            timeframes = ['1D', '5D', '1W', '2W', '1M', '3M', '6M', '1Y']
            selected_timeframe = st.selectbox(
                "Timeframe",
                options=timeframes,
                index=timeframes.index(st.session_state.preferences['timeframe']),
                label_visibility="collapsed"
            )
            st.session_state.preferences['timeframe'] = selected_timeframe

            # Chart type selection
            chart_types = ['Candle', 'Line', 'Area']
            selected_chart_type = st.radio(
                "Chart Type",
                options=chart_types,
                index=chart_types.index(st.session_state.preferences['chart_settings']['candle_type']),
                horizontal=True
            )
            st.session_state.preferences['chart_settings']['candle_type'] = selected_chart_type

            # Show volume toggle
            show_volume = st.checkbox(
                "Show Volume",
                value=st.session_state.preferences['chart_settings']['show_volume'],
                help="Toggle volume bars below the price chart"
            )
            st.session_state.preferences['chart_settings']['show_volume'] = show_volume

            # Indicator settings panel
            st.markdown("---")

            col1, col2 = st.columns([1, 2])

            with col1:
                st.subheader("Indicators")

                available_indicators = {
                    'MA 20': {
                        'description': '20-day Simple Moving Average',
                        'color': '#2f81f7',
                        'col': 'MA_20'
                    },
                    'MA 50': {
                        'description': '50-day Simple Moving Average',
                        'color': '#a371f7',
                        'col': 'MA_50'
                    },
                    'MA 200': {
                        'description': '200-day Simple Moving Average',
                        'color': '#f78166',
                        'col': 'MA_200'
                    },
                    'RSI (14)': {
                        'description': 'Relative Strength Index',
                        'color': '#39d353',
                        'col': 'RSI'
                    }
                }

                selected_indicators = st.multiselect(
                    "Add Indicators",
                    options=list(available_indicators.keys()),
                    default=st.session_state.preferences['indicators'],
                    format_func=lambda x: f"{x} • {available_indicators[x]['description'][:30]}..."
                )
                st.session_state.preferences['indicators'] = selected_indicators

                # Indicator details
                if st.session_state.preferences['indicators']:
                    for ind in selected_indicators:
                        if ind == 'RSI (14)':
                            rsi_val = signals['RSI']
                            rsi_status = "Oversold" if rsi_val < 30 else ("Overbought" if rsi_val > 70 else "Neutral")
                            rsi_color = "#da3633" if rsi_val < 30 else ("#2f81f7" if rsi_val > 70 else "#39d353")
                            st.metric(
                                ind,
                                f"{rsi_val:.2f}",
                                delta=rsi_status,
                                delta_color="inverse" if rsi_val < 30 or rsi_val > 70 else "normal"
                            )
                        else:
                            signal_key = available_indicators[ind]['col']
                            st.metric(
                                ind,
                                f"${signals.get(signal_key, 0):.2f}",
                                ""
                            )

            with col2:
                st.subheader("Chart Options")
                st.markdown("""
                <p style="color: var(--text-secondary); font-size: 14px; line-height: 1.6;">
                    Use your mouse to interact with the chart:<br>
                    • **Zoom**: Drag vertically to zoom in/out on price<br>
                    • **Pan**: Drag horizontally to move through time<br>
                    • **Hover**: See detailed price information<br>
                    • **Crosshair**: Real-time price markers<br>
                </p>
                """, unsafe_allow_html=True)

            # Chart display
            st.markdown("### Price Chart")

            if selected_chart_type == 'Candle':
                fig = create_candlestick_chart(df, selected_indicators)
            elif selected_chart_type == 'Line':
                fig = create_line_chart(df, selected_indicators)
            else:  # Area
                fig = create_area_chart(df, selected_indicators)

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
                    font=dict(size=10, color="var(--text-secondary)")
                ),
                hovermode="x unified"
            )

            st.plotly_chart(fig, use_container_width=True)
            st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} •历时数据仅供演示")

            # Volume chart
            if show_volume:
                st.markdown("### Volume")

                volume_colors = ['rgba(34, 197, 94, 0.7)' if row['Close'] >= row['Open']
                                 else 'rgba(220, 38, 38, 0.7)' for _, row in df.iterrows()]

                trace_volume = go.Bar(
                    x=df.index,
                    y=df['Volume'],
                    name='Volume',
                    marker_color=volume_colors,
                    opacity=0.7
                )

                fig_volume = go.Figure(data=[trace_volume])
                fig_volume.update_layout(
                    template="plotly_dark",
                    height=250,
                    margin=dict(l=10, r=10, t=10, b=10),
                    xaxis=dict(showgrid=False),
                    yaxis=dict(showgrid=True, dtick=20),
                    hovermode="x"
                )

                st.plotly_chart(fig_volume, use_container_width=True)

    # Watchlist section
    st.markdown("---")

    if st.session_state.watchlist:
        st.subheader("My Watchlist")

        watchlist_df = pd.DataFrame(st.session_state.watchlist)
        watchlist_df['change'] = watchlist_df['change'].apply(lambda x: f"{x:+.2f}%")

        # Style the DataFrame
        def apply_style(row):
            change = row['change']
            if '↑' in change:
                return ['background-color: rgba(35, 134, 54, 0.2);'] * len(row)
            elif '↓' in change:
                return ['background-color: rgba(218, 54, 51, 0.2);'] * len(row)
            return [''] * len(row)

        styled_df = watchlist_df.style.apply(apply_style, axis=1)

        st.dataframe(
            styled_df,
            use_container_width=True,
            height=200,
            hide_index=True
        )

        # Load chart from watchlist
        with st.expander("Load Chart for Selected Symbol"):
            selected_watchlist = st.selectbox(
                "Select symbol to load",
                options=watchlist_df['symbol'].tolist(),
                index=None
            )

            if selected_watchlist:
                if st.button("Load Chart", key=f"load_{selected_watchlist}"):
                    st.session_state.selected_symbol = selected_watchlist
                    st.rerun()

        # Clear watchlist
        if st.button("Clear Watchlist", type="secondary"):
            st.session_state.watchlist = []
            st.rerun()
    else:
        st.info("Your watchlist is empty. Add symbols above to track them.")

    # Save preferences to session state (in-memory persistence)
    with st.sidebar:
        st.header("Settings")
        st.write("Preferences are saved during this session.")

        if st.button("Clear All Data"):
            st.session_state.selected_symbol = None
            st.session_state.watchlist = []
            st.session_state.indicators = []
            st.rerun()


def create_candlestick_chart(df, indicators):
    """Create a professional candlestick chart."""
    fig = make_subplots(specs=[[{"secondary_y": True}]])

    # Candlesticks
    up = df[df['Close'] >= df['Open']]
    down = df[df['Close'] < df['Open']]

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
            increasing_fillcolor='rgba(46, 189, 133, 0.3)',
            decreasing_fillcolor='rgba(246, 70, 93, 0.3)',
            hovertemplate=(
                '<b>%{x|%Y-%m-%d}</b><br>'
                'Open: %{meta.open}<br>'
                'High: %{meta.high}<br>'
                'Low: %{meta.low}<br>'
                'Close: %{meta.close}'
            ),
            meta={
                'open': df['Open'],
                'high': df['High'],
                'low': df['Low'],
                'close': df['Close']
            }
        ),
        secondary_y=False
    )

    # Draw lines for moving averages
    for ind in indicators:
        if ind in ['MA 20', 'MA 50', 'MA 200']:
            color_map = {
                'MA 20': '#2f81f7',
                'MA 50': '#a371f7',
                'MA 200': '#f78166'
            }
            col_name = ind.replace(' ', '_')
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[col_name],
                    mode='lines',
                    name=ind,
                    line=dict(color=color_map[ind], width=2),
                    hovertemplate=f'<b>{ind}</b><br>Value: %{{y:.2f}}<extra></extra>'
                ),
                secondary_y=False
            )

    # Update layout
    fig.update_xaxes(
        rangeslider_visible=False,
        type='date'
    )
    fig.update_yaxes(
        title_text="Price",
        title_font=dict(color="#8b949e"),
        tickfont=dict(color="#8b949e"),
        gridcolor="#30363d"
    )
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(showgrid=False),
        yaxis=dict(showgrid=True, gridcolor="#30363d"),
        hovermode="x unified"
    )

    return fig


def create_line_chart(df, indicators):
    """Create a line chart."""
    fig = go.Figure()

    # Main price line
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

    # Moving averages
    for ind in indicators:
        if ind in ['MA 20', 'MA 50', 'MA 200']:
            color_map = {
                'MA 20': '#2f81f7',
                'MA 50': '#a371f7',
                'MA 200': '#f78166'
            }
            col_name = ind.replace(' ', '_')
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[col_name],
                    mode='lines',
                    name=ind,
                    line=dict(color=color_map[ind], width=2),
                    hovertemplate=f'<b>{ind}</b><br>Value: %{{y:.2f}}<extra></extra>'
                )
            )

    fig.update_layout(
        template="plotly_dark",
        height=600,
        margin=dict(l=10, r=10, t=10, b=10),
        hovermode="x unified"
    )

    return fig


def create_area_chart(df, indicators):
    """Create an area chart."""
    fig = go.Figure()

    # Area chart for price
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

    # Moving averages
    for ind in indicators:
        if ind in ['MA 20', 'MA 50', 'MA 200']:
            color_map = {
                'MA 20': '#2f81f7',
                'MA 50': '#a371f7',
                'MA 200': '#f78166'
            }
            col_name = ind.replace(' ', '_')
            fig.add_trace(
                go.Scatter(
                    x=df.index,
                    y=df[col_name],
                    mode='lines',
                    name=ind,
                    line=dict(color=color_map[ind], width=2),
                    fill='tozeroy',
                    fillcolor=color_map[ind] + '1A',  # 10% opacity
                    hovertemplate=f'<b>{ind}</b><br>Value: %{{y:.2f}}<extra></extra>'
                )
            )

    fig.update_layout(
        template="plotly_dark",
        height=600,
        margin=dict(l=10, r=10, t=10, b=10),
        hovermode="x unified"
    )

    return fig


if __name__ == "__main__":
    main()
