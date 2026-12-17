# ChartStudio - Professional Financial Charting Application

A polished, responsive charting tool for stocks, forex, and other financial instruments, inspired by professional platforms like TradingView but with a unique identity.

## Overview

ChartStudio provides:
- Interactive candlestick charts with volume
- Real-time KPIs (price, daily change, volume, market status)
- Customizable timeframes (1D, 5D, 1W, 2W, 1M, 3M, 6M, 1Y)
- Multiple chart types (Candle, Line, Area)
- Technical indicators (MA 20, MA 50, MA 200, RSI)
- Interactive watchlist functionality
- Professional dark interface optimized for long chart sessions

## Features

### Core Charting
- **Interactive Candlestick Charts**: Drag to zoom, pan horizontally, hover for details
- **Volume Bars**: Toggle on/off to visualize trading activity
- **Multiple Chart Types**: Candlestick, line, and area chart views
- **Crosshair & Tooltips**: Real-time price markers with detailed information

### Symbol Information
- **Symbol Search**: Search by ticker symbol or company name
- **Real-time KPIs**: Current price, daily change %, volume
- **Market Status**: Open/closed indicator
- **Company Details**: Exchange, company name

### Technical Indicators
- **Moving Averages**: 20-day (blue), 50-day (purple), 200-day (orange)
- **RSI (14)**: Relative Strength Index with automatic oversold/overbought detection
- **Customizable**: Select which indicators to display

### Watchlist
- **Add Symbols**: Pin symbols to your watchlist for quick reference
- **One-Click Load**: Select any watchlist symbol to load its chart
- **Change Tracking**: Visual highlighting for up/down price movements
- **Multiple Symbols**: Track an unlimited number of symbols

### Timeframes
- Intraday: 1D, 5D
- Weekly: 1W, 2W
- Monthly: 1M, 3M, 6M, 1Y
- Uses yfinance to fetch date-appropriate data

### User Experience
- **Dark Theme**: Optimized for long trading sessions
- **Responsive Design**: Works on desktop and tablet
- **Keyboard Navigation**: Full support for accessibility
- **Focus States**: Clear visual indicators for interactive elements
- **Loading States**: Clear visual feedback during data loading

### Data Handling
- **Fallback Demo Mode**: Uses yfinance as data source with sample data
- **Mock Data**: Displays "前历史数据仅供演示" marker clearly
- **Error States**: Clear error messages for data fetch failures
- **Empty States**: Helpful guidance when no symbol is selected

## Design Details

### Color Palette
- **Primary Background**: Dark (#0d1117)
- **Secondary Background**: Slightly lighter (#161b22)
- **Accent Color**: Bright blue (#2f81f7)
- **Success**: Green (#238636)
- **Danger**: Red (#da3633)
- **Text**: High contrast, light variants for readability

### Typography
- **Headings**: Space Grotesk (characterful, professional)
- **Body**: Inter (clean, easy to read)
- **Data**: Monospace for precise numeric display

### Layout
- **Sidebar**: Symmetric layout with watchlist settings
- **Main Content**: KPI cards at top, chart in center
- **Tables**: Clean, readable with row hover effects
- **Spacing**: Consistent 16px minimum margins

## Installation & Setup

### Prerequisites
- Python 3.8+
- Virtual environment recommended

### Setup

1. **Navigate to the project**:
   ```bash
   cd C:\Users\Abdulla\stock_scanner
   ```

2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   .\venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   This will install:
   - streamlit (web framework)
   - plotly (interactive charts)
   - yfinance (market data)
   - pandas (data manipulation)

### Running the Application

Launch ChartStudio in a separate terminal:

```bash
cd C:\Users\Abdulla\stock_scanner
.\venv\Scripts\activate
streamlit run ui/charting_app.py
```

The application will automatically open in your default browser at:
**`http://localhost:8501`**

## Technical Architecture

### Data Layer
- **Primary Source**: yfinance API (Yahoo Finance)
- **Fallback**: Demo mode with realistic sample data
- **No Live Data Claims**: All data clearly marked as historical/sample

### State Management
- **Session State**: In-memory persistence during browser session
- **Watchlist**: Maintained in st.session_state
- **Chart Settings**: Timeframe, indicators, chart type preferences

### Technical Indicators
- **Simple Moving Average (SMA)**: 20, 50, 200 day periods
- **RSI (14)**: Standard Relative Strength Index calculation

### Chart Rendering
- **Plotly**: Professional interactive charts
- **Subplots**: Combined price and volume charts
- **Custom Styling**: Full control over colors, fonts, grid lines

## Data Source Assumptions

### Current Implementation
- **Primary**: yfinance library connecting to Yahoo Finance API
- **Data Points**: OHLCV (Open, High, Low, Close, Volume)
- **Timeframes**: 1D, 5D, 1W, 2W, 1M, 3M, 6M, 1Y
- **Indicators**: MA 20, MA 50, MA 200, RSI
- **Limitations**:
  - Historical data only (no real-time ticks)
  - Delays on market hours (occasional refresh required)
  - No order placement or brokerage integration
  - Educational/research purposes only

### Future Enhancement
Replace yfinance with project's existing Data API when configured:
- Replace `load_sample_data()` with API call
- Add data source configuration
- Maintain privacy layer around data access

## Usage Guide

### Basic Usage

1. **Search for a Symbol**
   - Type ticker (e.g., AAPL) or company name in the search box
   - Click "Load" or press Enter

2. **Explore the Chart**
   - **Zoom**: Drag vertically to scale price
   - **Pan**: Drag horizontally to move through time
   - **Hover**: See detailed price information on hover
   - **Switch Timeframes**: Use dropdown above chart

3. **Add Indicators**
   - Select indicators from the "Indicators" panel
   - Choose MA 20, MA 50, MA 200 (show lines)
   - Choose RSI (shows numerical value and status)

4. **Change Chart Type**
   - Click Candle, Line, or Area buttons
   - Switch between visualization styles

5. **Manage Watchlist**
   - Click "Add to Watchlist" when viewing a symbol
   - Click "Load Chart for Selected Symbol" to switch quickly
   - Clear watchlist anytime

6. **Reset View**
   - Close the chart to search a new symbol
   - Click "Refresh" to reload current symbol
   - Use sidebar settings to reset all preferences

### Keyboard Shortcuts

- **Tab**: Navigate between controls
- **Enter**: Submit search
- **Arrow Keys**: Navigate list items
- **Spacebar**: Toggle checkboxes

### Tips for Best Experience

1. **Use Candlestick View**: Most comprehensive for technical analysis
2. **Enable Volume**: Important for confirming breakouts
3. **Multiple Indicators**: Combine MA and RSI for robust signals
4. **Different Timeframes**: Use shorter for intraday, longer for trends
5. **Watchlist Management**: Add your key symbols for quick access

## Limitations

### Data
- Historical data only (no real-time ticks)
- Delays on market hours (better after market close)
- No guarantee of uptime during market hours
- Sample data labeled for demo purposes

### Features
- No order placement or brokerage connections
- No alerts or notifications
- No depth/level 2 data
- Limited drawing tools (basic trend lines)
- Not for live trading decisions

### Technical
- Requires internet connection
- May have delays during market hours
- Browser-based (not desktop app)
- Session-based data persistence (refresh clears watchlist)

## Future Enhancements

Potential additions based on request:

1. **Advanced Drawing Tools**
   - Trend lines, horizontal levels
   - Fibonacci retracements
   - Price channels

2. **More Indicators**
   - Bollinger Bands
   - MACD
   - Volume-weighted average price (VWAP)

3. **Real-Time Data**
   - WebSocket connections for live ticks
   - Price alerts

4. **Backtesting**
   - Test indicator combinations
   - Historical performance visualization

5. **Export/Reporting**
   - Chart export as images/PDF
   - Data export to CSV
   - Email reports

## Security & Privacy

- ✅ No user accounts required
- ✅ No payment information collected
- ✅ No real-time brokerage connections
- ✅ Educational/research use only
- ✅ Data sourced from public APIs only

## Battery & Performance

- Optimized for desktop devices
- Smooth interaction even with 1-2 year of history
- Efficient memory usage
- No background processes after session close

## Troubleshooting

### Common Issues

**"Error: Module not found"**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

**"Chart not loading"**
- Check your internet connection
- Verify symbol exists in Yahoo Finance
- Try a different symbol
- Click "Refresh" manually

**"Watchlist keeps clearing"**
- Watchlist persists during browser session only
- Close and reopen with Python still running
- Manually re-add after browser refresh

**"Data shows 'last updated' instead of live"**
- Historical data only from yfinance
- For live data after hours, refresh manually
- Check yfinance API status if frequent failures

## Credits

- **Data**: Yahoo Finance (yfinance library)
- **Charting**: Plotly
- **Framework**: Streamlit
- **Design**: Custom dark theme optimized for trading

## License & Disclaimer

**Educational Purpose Only**

⚠️ **Not Financial Advice**
- This tool is for educational and research purposes only
- Never make investment decisions based solely on this data
- Always verify signals with additional analysis
- Use proper risk management
- Consult qualified financial advisors

**Data Accuracy**
- Historical data is accurate to source
- No guarantee of current price accuracy
- Delays and sample data disclaimers apply
- Computer-based analysis is not infallible

**No Claims of Professional Services**
- Not connected to any brokerage
- No security clearance or trading permissions
- Not a licensed trading platform
- Purely for technical analysis visualization

## Support & Feedback

For issues, questions, or feature requests:

1. Check this README for common issues
2. Review Streamlit documentation
3. Check yfinance library status
4. Verify network connectivity

## Version Information

- **Current Version**: 1.0.0
- **Last Updated**: 2024-12-16
- **Python Version**: 3.8+

---

**Built with Streamlit, Plotly, and yfinance for financial enthusiasts**
