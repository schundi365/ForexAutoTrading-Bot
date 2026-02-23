# 🌐 GEM Trading V2 - Dashboard Port Configuration

## Default Port

The dashboard now runs on **port 5000** (changed from 8000 to avoid conflicts).

---

## Access URLs

### Default (Port 5000)
- **Local**: http://localhost:5000
- **Network**: http://YOUR_IP:5000

---

## Change Port

### Method 1: Command Line (Temporary)

```bash
# Use custom port
python scripts/start_dashboard.py --port 8080

# Use custom host and port
python scripts/start_dashboard.py --host 127.0.0.1 --port 8080
```

### Method 2: Configuration File (Permanent)

Edit `config/default_config.yaml`:

```yaml
dashboard:
  enabled: true
  host: 0.0.0.0
  port: 5000  # Change this to your desired port
  update_interval: 5
```

### Method 3: Environment Variable

Edit `.env`:

```env
DASHBOARD_HOST=0.0.0.0
DASHBOARD_PORT=5000  # Change this
```

---

## Common Ports

| Port | Usage | Recommended For |
|------|-------|-----------------|
| 5000 | Default | General use |
| 8000 | Alternative | If 5000 is busy |
| 8080 | Alternative | Common web port |
| 3000 | Alternative | Development |
| 80 | HTTP | Production (requires admin) |
| 443 | HTTPS | Production with SSL |

---

## Port Already in Use?

### Check What's Using the Port

**Windows:**
```bash
netstat -ano | findstr :5000
```

**Linux/Mac:**
```bash
lsof -i :5000
```

### Kill Process Using Port

**Windows:**
```bash
# Find PID from netstat output
taskkill /PID <pid> /F
```

**Linux/Mac:**
```bash
kill -9 <pid>
```

### Use Different Port

```bash
python scripts/start_dashboard.py --port 5001
```

---

## Firewall Configuration

### Windows Firewall

```powershell
# Allow port 5000
New-NetFirewallRule -DisplayName "GEM Trading Dashboard" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```

### Linux (UFW)

```bash
sudo ufw allow 5000/tcp
```

---

## Access from Other Devices

### Find Your IP Address

**Windows:**
```bash
ipconfig
# Look for IPv4 Address
```

**Linux/Mac:**
```bash
ifconfig
# or
ip addr show
```

### Access from Phone/Tablet

1. Find your computer's IP (e.g., 192.168.1.100)
2. Open browser on phone
3. Navigate to: http://192.168.1.100:5000

---

## Production Deployment

### Using Nginx (Recommended)

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

### Using HTTPS

```bash
# Generate SSL certificate
openssl req -x509 -newkey rsa:4096 -keyout key.pem -out cert.pem -days 365

# Start with SSL
uvicorn dashboard.app:app --host 0.0.0.0 --port 443 --ssl-keyfile key.pem --ssl-certfile cert.pem
```

---

## Troubleshooting

### Dashboard Won't Start

```bash
# Check if port is available
netstat -ano | findstr :5000

# Try different port
python scripts/start_dashboard.py --port 5001
```

### Can't Access from Network

1. Check firewall settings
2. Ensure host is set to `0.0.0.0` (not `127.0.0.1`)
3. Verify IP address is correct
4. Check router port forwarding (if needed)

### WebSocket Connection Failed

1. Ensure port is not blocked by firewall
2. Check browser console for errors
3. Try different browser
4. Verify WebSocket URL matches dashboard URL

---

## Quick Commands

```bash
# Default port (5000)
python scripts/start_dashboard.py

# Custom port
python scripts/start_dashboard.py --port 8080

# Localhost only
python scripts/start_dashboard.py --host 127.0.0.1

# Custom host and port
python scripts/start_dashboard.py --host 192.168.1.100 --port 8080

# Development mode (auto-reload)
uvicorn dashboard.app:app --reload --port 5000
```

---

## Port Configuration Summary

| Configuration | Location | Priority |
|--------------|----------|----------|
| Command Line | `--port` flag | Highest |
| Config File | `config/default_config.yaml` | Medium |
| Environment | `.env` file | Lowest |

**Priority**: Command line > Config file > Environment variable

---

## Examples

### Example 1: Run on Port 8080
```bash
python scripts/start_dashboard.py --port 8080
# Access: http://localhost:8080
```

### Example 2: Localhost Only
```bash
python scripts/start_dashboard.py --host 127.0.0.1 --port 5000
# Access: http://localhost:5000 (network access disabled)
```

### Example 3: Specific Network Interface
```bash
python scripts/start_dashboard.py --host 192.168.1.100 --port 5000
# Access: http://192.168.1.100:5000
```

---

## 🎯 Summary

**Default Port**: 5000 (changed from 8000)

**Access**:
- Local: http://localhost:5000
- Network: http://YOUR_IP:5000

**Change Port**:
```bash
python scripts/start_dashboard.py --port YOUR_PORT
```

**Configuration**:
```yaml
# config/default_config.yaml
dashboard:
  port: 5000  # Change this
```

---

*GEM Trading V2 - Flexible Port Configuration*
