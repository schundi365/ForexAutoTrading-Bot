# 🎨 GEM Trading V2 - Dashboard Guide

## Overview

The GEM Trading V2 Dashboard is a modern web interface for monitoring and controlling your trading bot in real-time.

### Features

✅ **Real-Time Monitoring**
- Live account balance & equity
- Open positions tracking
- Profit/loss updates
- WebSocket real-time updates

✅ **Bot Control**
- Start/Stop/Restart bot
- Switch between Real-time and Standard modes
- Choose strategy type (Technical/ML/Ensemble)
- View bot status
- Monitor performance

✅ **Configuration Management**
- Edit trading settings
- Switch bot modes (Real-time/Standard)
- Select strategy type
- Save configurations
- Apply changes instantly

✅ **Trade History**
- View past trades
- Filter by symbol/date
- Export data

✅ **Analytics**
- Win rate calculation
- Profit/loss charts
- Performance metrics

✅ **Live Logs**
- Real-time log viewing
- Filter and search
- Download logs

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install fastapi uvicorn[standard] websockets python-multipart psutil
```

### 2. Start Dashboard

```bash
python scripts/start_dashboard.py
```

### 3. Open Browser

Navigate to: **http://localhost:5000**

---

## 📊 Dashboard Sections

### 1. Status Cards

**Bot Status Card:**
- Current status (Running/Stopped)
- Trading mode (Demo/Live)
- Update interval
- Control buttons (Start/Stop/Restart)

**Account Card:**
- Balance
- Equity
- Profit/Loss
- Margin level

**Positions Card:**
- Open positions count
- Total profit
- Win rate

### 2. Positions Tab

View and manage open positions:
- Ticket number
- Symbol
- Type (Buy/Sell)
- Volume
- Open price
- Stop loss
- Take profit
- Current profit
- Close button

### 3. History Tab

View trade history:
- Timestamp
- Trade type
- Trade details
- Filter by symbol
- Export data

### 4. Configuration Tab

Edit bot settings:
- **Bot Mode**: Switch between Real-time (tick-based) and Standard (time-based)
- **Strategy Type**: Choose Technical, ML, or Ensemble
- Trading symbols
- Timeframe
- Risk percentage
- Max positions
- Update interval
- Save changes

**Note**: Bot restart required after changing Bot Mode or Strategy Type.

See [DASHBOARD_BOT_MODE.md](DASHBOARD_BOT_MODE.md) for detailed guide on bot mode switching.

### 5. Logs Tab

View real-time logs:
- Recent log entries
- Auto-scroll
- Filter logs
- Download logs

---

## 🔧 Configuration

### Dashboard Settings

Edit `config/default_config.yaml`:

```yaml
dashboard:
  enabled: true
  host: 0.0.0.0  # Listen on all interfaces
  port: 5000     # Dashboard port (changed from 8000)
  update_interval: 5  # Status update interval (seconds)
```

### Access Control

For production, add authentication:

```python
# In dashboard/app.py
from fastapi.security import HTTPBasic, HTTPBasicCredentials

security = HTTPBasic()

@app.get("/")
async def root(credentials: HTTPBasicCredentials = Depends(security)):
    # Add authentication logic
    pass
```

---

## 🌐 API Endpoints

### Status

```
GET /api/status
```

Returns bot and account status.

**Response:**
```json
{
  "bot": {
    "running": true,
    "pid": 12345,
    "mode": "demo",
    "update_interval": 60
  },
  "account": {
    "balance": 10000.00,
    "equity": 10050.00,
    "profit": 50.00
  },
  "positions": {
    "count": 2,
    "total_profit": 50.00
  }
}
```

### Bot Control

```
POST /api/bot/control
```

Control bot (start/stop/restart).

**Request:**
```json
{
  "action": "start"  // or "stop", "restart"
}
```

### Positions

```
GET /api/positions
```

Get open positions.

```
POST /api/positions/{ticket}/close
```

Close a position.

### Configuration

```
GET /api/config
```

Get current configuration.

```
POST /api/config
```

Update configuration.

**Request:**
```json
{
  "config": {
    "trading": {
      "symbols": ["XAUUSD", "XAGUSD"],
      "timeframe": "M30",
      "max_positions": 5
    },
    "risk": {
      "risk_percentage": 1.0
    }
  }
}
```

### History

```
GET /api/history?symbol=XAUUSD&limit=100
```

Get trade history.

### Analytics

```
GET /api/analytics
```

Get trading analytics.

### Logs

```
GET /api/logs?lines=100
```

Get recent log entries.

### WebSocket

```
WS /ws
```

Real-time updates via WebSocket.

---

## 🎨 Customization

### Theme Colors

Edit `dashboard/templates/index.html`:

```css
/* Dark theme (default) */
body {
    background: #0f172a;
    color: #e2e8f0;
}

/* Light theme */
body {
    background: #ffffff;
    color: #1e293b;
}
```

### Add Custom Charts

```javascript
// In index.html
async function loadChart() {
    const response = await fetch('/api/analytics');
    const data = await response.json();
    
    // Use Chart.js or similar
    new Chart(ctx, {
        type: 'line',
        data: data
    });
}
```

---

## 🔒 Security

### Production Deployment

1. **Enable HTTPS:**
```bash
uvicorn dashboard.app:app --host 0.0.0.0 --port 443 --ssl-keyfile key.pem --ssl-certfile cert.pem
```

2. **Add Authentication:**
```python
from fastapi.security import HTTPBasic

security = HTTPBasic()

@app.get("/")
async def root(credentials: HTTPBasicCredentials = Depends(security)):
    if credentials.username != "admin" or credentials.password != "password":
        raise HTTPException(status_code=401)
    return FileResponse("dashboard/templates/index.html")
```

3. **Restrict Access:**
```yaml
# config/default_config.yaml
dashboard:
  host: 127.0.0.1  # Only localhost
  port: 8000
```

---

## 🚀 Advanced Features

### Add Custom Indicators

```python
@app.get("/api/indicators/{symbol}")
async def get_indicators(symbol: str):
    # Calculate and return indicators
    return {
        "rsi": 45.5,
        "macd": 2.3,
        "ema_20": 2050.5
    }
```

### Add Notifications

```python
@app.post("/api/notifications/telegram")
async def send_telegram(message: str):
    # Send Telegram notification
    pass
```

### Add Backtesting

```python
@app.post("/api/backtest")
async def run_backtest(params: BacktestParams):
    # Run backtest with parameters
    return results
```

---

## 📱 Mobile Access

### Access from Phone

1. Find your computer's IP address:
```bash
ipconfig  # Windows
ifconfig  # Linux/Mac
```

2. Open on phone:
```
http://YOUR_IP:8000
```

### Responsive Design

The dashboard is mobile-responsive and works on:
- Desktop browsers
- Tablets
- Mobile phones

---

## 🐛 Troubleshooting

### Dashboard Won't Start

```bash
# Check if port is in use
netstat -ano | findstr :5000

# Kill process using port
taskkill /PID <pid> /F

# Try different port
python scripts/start_dashboard.py --port 5001
```

### Can't Connect

```bash
# Check firewall
# Allow port 8000 in Windows Firewall

# Check if dashboard is running
curl http://localhost:8000/api/status
```

### WebSocket Not Working

```bash
# Check browser console for errors
# Ensure WebSocket is not blocked by firewall
# Try different browser
```

---

## 📊 Performance

### Resource Usage

- **CPU**: 1-2% (idle)
- **Memory**: 50-100 MB
- **Network**: Minimal

### Optimization

```yaml
# Reduce update frequency
dashboard:
  update_interval: 10  # 10 seconds instead of 5
```

---

## 🎉 Features Comparison

| Feature | V1 Dashboard | V2 Dashboard |
|---------|-------------|--------------|
| Real-time updates | ✅ | ✅ WebSocket |
| Bot control | ✅ | ✅ Enhanced |
| Configuration | ✅ | ✅ Live edit |
| Trade history | ✅ | ✅ Filterable |
| Analytics | ✅ | ✅ Advanced |
| Logs | ✅ | ✅ Real-time |
| Mobile support | ❌ | ✅ Responsive |
| API | ❌ | ✅ RESTful |
| Charts | Basic | ✅ Advanced |
| Theme | Light | ✅ Dark/Light |

---

## 🚀 Quick Commands

```bash
# Start dashboard
python scripts/start_dashboard.py

# Start dashboard on different port
python scripts/start_dashboard.py --port 8001

# Start with auto-reload (development)
uvicorn dashboard.app:app --reload --port 8000

# Start in background
python scripts/start_dashboard.py &
```

---

## 📚 Next Steps

1. **Customize theme** - Edit colors and layout
2. **Add charts** - Integrate Chart.js or similar
3. **Add notifications** - Telegram/Email alerts
4. **Add backtesting** - Test strategies
5. **Add mobile app** - React Native/Flutter

---

## 🎯 Summary

**Dashboard Features:**
- ✅ Real-time monitoring
- ✅ Bot control (Start/Stop/Restart)
- ✅ Configuration management
- ✅ Trade history
- ✅ Live logs
- ✅ WebSocket updates
- ✅ Mobile responsive
- ✅ RESTful API

**Access:**
- Local: http://localhost:5000
- Network: http://YOUR_IP:5000

**Status**: 🟢 Dashboard Ready!

---

*GEM Trading V2 - Professional Trading Dashboard*
