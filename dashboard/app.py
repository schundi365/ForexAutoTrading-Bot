"""
GEM Trading V2 - Web Dashboard
FastAPI backend with WebSocket support for real-time updates
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import json
import asyncio
from datetime import datetime
from pathlib import Path
import sys
import signal
import subprocess

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.utils.config_loader import ConfigLoader
from src.data.mt5_connector import MT5Connector
from src.utils.logger import setup_logger
from src.utils.symbol_config import SymbolConfig

# Initialize FastAPI
app = FastAPI(title="MT5 Auto Trader Dashboard", version="2.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
config = ConfigLoader()
logger = setup_logger("Dashboard", "logs/dashboard.log")
symbol_config = SymbolConfig(logger)
mt5 = None
bot_process = None
websocket_clients: List[WebSocket] = []

# Models
class BotControl(BaseModel):
    action: str  # start, stop, restart

class ConfigUpdate(BaseModel):
    config: Dict

class TradeFilter(BaseModel):
    symbol: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    limit: int = 100

# WebSocket manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        logger.info(f"WebSocket client disconnected. Total: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# Initialize MT5 connection
def init_mt5():
    global mt5
    if mt5 is None:
        # Connect to already logged in MT5 terminal (no credentials needed)
        mt5 = MT5Connector(
            logger=logger,
            auto_connect=True
        )
        mt5.connect()
    return mt5

# Routes
@app.get("/")
async def root():
    """Serve dashboard HTML"""
    return FileResponse("dashboard/templates/index.html")

@app.get("/api/status")
async def get_status():
    """Get bot and account status"""
    global bot_process
    
    try:
        # Check if bot process is running
        bot_running = False
        bot_pid = None
        if bot_process and bot_process.poll() is None:
            bot_running = True
            bot_pid = bot_process.pid
        
        # Get MT5 connection status
        mt5_conn = init_mt5()
        mt5_connected = mt5_conn.connected if mt5_conn else False
        
        # Get account info if connected
        account_info = None
        if mt5_connected:
            account_info = mt5_conn.get_account_info()
        
        # Get positions
        positions = []
        if mt5_connected:
            positions = mt5_conn.get_positions()
        
        # Calculate stats
        total_profit = sum(p.get('profit', 0) for p in positions)
        winning_positions = [p for p in positions if p.get('profit', 0) > 0]
        losing_positions = [p for p in positions if p.get('profit', 0) < 0]
        
        return {
            "bot": {
                "running": bot_running,
                "pid": bot_pid,
                "mode": config.get('trading.bot_mode', 'realtime'),
                "strategy": config.get('strategy.type', 'technical'),
                "update_interval": config.get('trading.update_interval', 60)
            },
            "mt5": {
                "connected": mt5_connected
            },
            "account": {
                "balance": account_info.get('balance', 0) if account_info else 0,
                "equity": account_info.get('equity', 0) if account_info else 0,
                "profit": account_info.get('profit', 0) if account_info else 0,
                "margin_level": account_info.get('margin_level', 0) if account_info else 0
            },
            "positions": {
                "total": len(positions),
                "winning": len(winning_positions),
                "losing": len(losing_positions),
                "total_profit": round(total_profit, 2)
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    try:
        mt5_conn = init_mt5()
        
        # Check if bot is running
        pid_file = project_root / "bot.pid"
        bot_running = False
        bot_pid = None
        
        if pid_file.exists():
            try:
                import psutil
                with open(pid_file, 'r') as f:
                    bot_pid = int(f.read().strip())
                bot_running = psutil.pid_exists(bot_pid)
            except:
                pass
        
        # Get account info
        account_info = mt5_conn.get_account_info() if mt5_conn.connected else None
        
        # Get positions
        positions = mt5_conn.get_positions() if mt5_conn.connected else []
        
        return {
            "bot": {
                "running": bot_running,
                "pid": bot_pid,
                "mode": config.get('trading.mode', 'demo'),
                "bot_mode": config.get('trading.bot_mode', 'realtime'),
                "update_interval": config.get('data.update_interval', 60),
                "tick_based": config.get('data.tick_based', False)
            },
            "account": account_info,
            "positions": {
                "count": len(positions),
                "total_profit": sum(p['profit'] for p in positions),
                "list": positions
            },
            "mt5_connected": mt5_conn.connected if mt5_conn else False,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/config")
async def get_config():
    """Get current configuration"""
    try:
        return {
            "config": config.config,
            "env": {
                "MT5_LOGIN": config.get_env('MT5_LOGIN', ''),
                "MT5_SERVER": config.get_env('MT5_SERVER', ''),
                "TRADING_MODE": config.get_env('TRADING_MODE', 'demo')
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/config")
async def update_config(update: ConfigUpdate):
    """Update configuration and notify bot to reload"""
    try:
        # Deep merge the configuration
        def deep_merge(base: dict, update: dict):
            """Deep merge update into base"""
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    deep_merge(base[key], value)
                else:
                    base[key] = value
        
        # Merge new config into existing
        deep_merge(config.config, update.config)
        
        # Save to file
        config.save()
        
        logger.info(f"Configuration updated from dashboard: {list(update.config.keys())}")
        
        # Broadcast update to all WebSocket clients
        await manager.broadcast({
            "type": "config_updated",
            "config": update.config,
            "timestamp": datetime.now().isoformat()
        })
        
        return {
            "status": "success",
            "message": "Configuration updated successfully. Restart bot to apply changes.",
            "updated_keys": list(update.config.keys())
        }
    except Exception as e:
        logger.error(f"Error updating config: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/bot/control")
async def control_bot(control: BotControl):
    """Control bot (start/stop/restart)"""
    global bot_process
    
    try:
        import subprocess
        import psutil
        
        # Get bot mode from config
        bot_mode = config.get('trading.bot_mode', 'realtime')
        
        if control.action == "start":
            # Check if bot is already running
            if bot_process and bot_process.poll() is None:
                return {"status": "info", "message": "Bot is already running", "bot_mode": bot_mode}
            
            # Start bot based on mode
            if bot_mode == 'realtime':
                script = str(Path(__file__).parent.parent / "scripts" / "start_realtime_bot.py")
            else:
                script = str(Path(__file__).parent.parent / "scripts" / "start_bot.py")
            
            # Start bot as background process
            bot_process = subprocess.Popen(
                [sys.executable, script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
            )
            
            # Wait a moment to check if it started successfully
            await asyncio.sleep(1)
            
            if bot_process.poll() is not None:
                # Process died immediately
                stdout, stderr = bot_process.communicate()
                error_msg = stderr.decode() if stderr else "Unknown error"
                raise Exception(f"Bot failed to start: {error_msg}")
            
            message = f"Bot started successfully in {bot_mode} mode (PID: {bot_process.pid})"
            logger.info(message)
            
        elif control.action == "stop":
            # Stop bot
            if bot_process and bot_process.poll() is None:
                try:
                    # Try graceful shutdown first
                    if sys.platform == 'win32':
                        bot_process.send_signal(signal.CTRL_BREAK_EVENT)
                    else:
                        bot_process.terminate()
                    
                    # Wait up to 5 seconds for graceful shutdown
                    try:
                        bot_process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        # Force kill if still running
                        bot_process.kill()
                        bot_process.wait()
                    
                    message = "Bot stopped successfully"
                    logger.info(message)
                except Exception as e:
                    message = f"Bot stopped (forced): {str(e)}"
                    logger.warning(message)
                
                bot_process = None
            else:
                message = "Bot is not running"
            
        elif control.action == "restart":
            # Stop bot first
            if bot_process and bot_process.poll() is None:
                try:
                    if sys.platform == 'win32':
                        bot_process.send_signal(signal.CTRL_BREAK_EVENT)
                    else:
                        bot_process.terminate()
                    bot_process.wait(timeout=5)
                except:
                    bot_process.kill()
                    bot_process.wait()
                
                bot_process = None
            
            # Wait a moment
            await asyncio.sleep(2)
            
            # Start with current mode
            if bot_mode == 'realtime':
                script = str(Path(__file__).parent.parent / "scripts" / "start_realtime_bot.py")
            else:
                script = str(Path(__file__).parent.parent / "scripts" / "start_bot.py")
            
            bot_process = subprocess.Popen(
                [sys.executable, script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
            )
            
            await asyncio.sleep(1)
            
            if bot_process.poll() is not None:
                stdout, stderr = bot_process.communicate()
                error_msg = stderr.decode() if stderr else "Unknown error"
                raise Exception(f"Bot failed to restart: {error_msg}")
            
            message = f"Bot restarted successfully in {bot_mode} mode (PID: {bot_process.pid})"
            logger.info(message)
        else:
            raise HTTPException(status_code=400, detail="Invalid action")
        
        # Broadcast update
        await manager.broadcast({
            "type": "bot_control",
            "action": control.action,
            "bot_mode": bot_mode,
            "timestamp": datetime.now().isoformat()
        })
        
        return {"status": "success", "message": message, "bot_mode": bot_mode}
    except Exception as e:
        error_msg = f"Bot control error: {str(e)}"
        logger.error(error_msg)
        raise HTTPException(status_code=500, detail=error_msg)

@app.get("/api/positions")
async def get_positions():
    """Get current positions"""
    try:
        mt5_conn = init_mt5()
        positions = mt5_conn.get_positions() if mt5_conn.connected else []
        
        return {
            "positions": positions,
            "count": len(positions),
            "total_profit": sum(p['profit'] for p in positions),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/positions/{ticket}/close")
async def close_position(ticket: int):
    """Close a position"""
    try:
        from src.core.order_manager import OrderManager
        
        mt5_conn = init_mt5()
        order_manager = OrderManager(mt5_conn, config, logger)
        
        success = order_manager.close_position(ticket)
        
        if success:
            await manager.broadcast({
                "type": "position_closed",
                "ticket": ticket,
                "timestamp": datetime.now().isoformat()
            })
            return {"status": "success", "message": f"Position {ticket} closed"}
        else:
            raise HTTPException(status_code=400, detail="Failed to close position")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history")
async def get_history(
    symbol: Optional[str] = None,
    limit: int = 100
):
    """Get trade history"""
    try:
        # Read from log file
        log_file = project_root / "logs" / "trading.log"
        
        if not log_file.exists():
            return {"trades": [], "count": 0}
        
        trades = []
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
            for line in lines:
                if "Order executed" in line:
                    # Parse trade from log
                    try:
                        parts = line.split("|")
                        if len(parts) >= 3:
                            timestamp = parts[0].strip()
                            message = parts[2].strip()
                            
                            # Extract trade details
                            if symbol and symbol not in message:
                                continue
                            
                            trades.append({
                                "timestamp": timestamp,
                                "message": message,
                                "type": "BUY" if "BUY" in message else "SELL"
                            })
                    except:
                        pass
        
        # Return most recent trades
        trades = trades[-limit:]
        
        return {
            "trades": trades,
            "count": len(trades),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analytics")
async def get_analytics():
    """Get comprehensive trading analytics"""
    try:
        # Try to get data from database if available
        try:
            from src.data.database import DatabaseManager
            db = DatabaseManager(config.get('database.path', 'data/trading.db'))
            
            # Get all closed trades
            trades = db.get_trades(limit=1000)
            
            if not trades:
                # Return empty analytics if no trades
                return get_empty_analytics()
            
            # Calculate metrics
            total_trades = len(trades)
            winning_trades = [t for t in trades if t.get('profit', 0) > 0]
            losing_trades = [t for t in trades if t.get('profit', 0) < 0]
            
            wins = len(winning_trades)
            losses = len(losing_trades)
            win_rate = wins / total_trades if total_trades > 0 else 0
            
            gross_profit = sum(t.get('profit', 0) for t in winning_trades)
            gross_loss = sum(t.get('profit', 0) for t in losing_trades)
            total_pnl = gross_profit + gross_loss
            profit_factor = abs(gross_profit / gross_loss) if gross_loss != 0 else 0
            
            avg_win = gross_profit / wins if wins > 0 else 0
            avg_loss = gross_loss / losses if losses > 0 else 0
            
            best_trade = max((t.get('profit', 0) for t in trades), default=0)
            worst_trade = min((t.get('profit', 0) for t in trades), default=0)
            
            # Calculate equity curve
            equity_curve = []
            running_equity = 10000  # Starting balance
            for trade in sorted(trades, key=lambda x: x.get('close_time', '')):
                running_equity += trade.get('profit', 0)
                equity_curve.append({
                    'date': trade.get('close_time', '')[:10],
                    'equity': running_equity
                })
            
            # Calculate max drawdown
            peak = running_equity
            max_dd = 0
            for point in equity_curve:
                if point['equity'] > peak:
                    peak = point['equity']
                dd = (peak - point['equity']) / peak if peak > 0 else 0
                if dd > max_dd:
                    max_dd = dd
            
            # Calculate Sharpe ratio (simplified)
            returns = [t.get('profit', 0) for t in trades]
            avg_return = sum(returns) / len(returns) if returns else 0
            std_return = (sum((r - avg_return) ** 2 for r in returns) / len(returns)) ** 0.5 if returns else 1
            sharpe_ratio = (avg_return / std_return) * (252 ** 0.5) if std_return > 0 else 0
            
            # P/L distribution
            pnl_ranges = [
                {'range': '< -$100', 'count': len([t for t in trades if t.get('profit', 0) < -100])},
                {'range': '-$100 to -$50', 'count': len([t for t in trades if -100 <= t.get('profit', 0) < -50])},
                {'range': '-$50 to $0', 'count': len([t for t in trades if -50 <= t.get('profit', 0) < 0])},
                {'range': '$0 to $50', 'count': len([t for t in trades if 0 <= t.get('profit', 0) < 50])},
                {'range': '$50 to $100', 'count': len([t for t in trades if 50 <= t.get('profit', 0) < 100])},
                {'range': '> $100', 'count': len([t for t in trades if t.get('profit', 0) >= 100])},
            ]
            
            # Symbol performance
            symbol_pnl = {}
            for trade in trades:
                symbol = trade.get('symbol', 'UNKNOWN')
                symbol_pnl[symbol] = symbol_pnl.get(symbol, 0) + trade.get('profit', 0)
            
            symbol_performance = [
                {'symbol': symbol, 'pnl': pnl}
                for symbol, pnl in sorted(symbol_pnl.items(), key=lambda x: x[1], reverse=True)
            ]
            
            # Timeline (last 30 days)
            from datetime import datetime, timedelta
            daily_pnl = {}
            for trade in trades:
                date = trade.get('close_time', '')[:10]
                daily_pnl[date] = daily_pnl.get(date, 0) + trade.get('profit', 0)
            
            timeline = [
                {'date': date, 'pnl': pnl}
                for date, pnl in sorted(daily_pnl.items())[-30:]
            ]
            
            return {
                "total_trades": total_trades,
                "wins": wins,
                "losses": losses,
                "win_rate": win_rate,
                "profit_factor": profit_factor,
                "total_pnl": total_pnl,
                "gross_profit": gross_profit,
                "gross_loss": gross_loss,
                "avg_win": avg_win,
                "avg_loss": avg_loss,
                "best_trade": best_trade,
                "worst_trade": worst_trade,
                "max_drawdown": max_dd,
                "sharpe_ratio": sharpe_ratio,
                "equity_curve": equity_curve,
                "pnl_distribution": pnl_ranges,
                "symbol_performance": symbol_performance,
                "timeline": timeline
            }
            
        except ImportError:
            # Database not available, return empty analytics
            return get_empty_analytics()
            
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        return get_empty_analytics()


def get_empty_analytics():
    """Return empty analytics structure"""
    return {
        "total_trades": 0,
        "wins": 0,
        "losses": 0,
        "win_rate": 0,
        "profit_factor": 0,
        "total_pnl": 0,
        "gross_profit": 0,
        "gross_loss": 0,
        "avg_win": 0,
        "avg_loss": 0,
        "best_trade": 0,
        "worst_trade": 0,
        "max_drawdown": 0,
        "sharpe_ratio": 0,
        "equity_curve": [{'date': datetime.now().strftime('%Y-%m-%d'), 'equity': 10000}],
        "pnl_distribution": [
            {'range': '< -$100', 'count': 0},
            {'range': '-$100 to -$50', 'count': 0},
            {'range': '-$50 to $0', 'count': 0},
            {'range': '$0 to $50', 'count': 0},
            {'range': '$50 to $100', 'count': 0},
            {'range': '> $100', 'count': 0},
        ],
        "symbol_performance": [],
        "timeline": []
    }


@app.get("/api/logs")
async def get_logs(lines: int = 100):
    """Get recent log entries"""
    try:
        log_file = project_root / "logs" / "trading.log"
        
        if not log_file.exists():
            return {"logs": []}
        
        with open(log_file, 'r', encoding='utf-8') as f:
            all_lines = f.readlines()
            recent_lines = all_lines[-lines:]
        
        return {
            "logs": [line.strip() for line in recent_lines],
            "count": len(recent_lines),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Send status updates every 2 seconds
            await asyncio.sleep(2)
            
            try:
                status = await get_status()
                await websocket.send_json({
                    "type": "status_update",
                    "data": status
                })
            except Exception:
                pass
    except (WebSocketDisconnect, asyncio.CancelledError):
        # Normal disconnection or cancellation - not an error
        manager.disconnect(websocket)
    except Exception as e:
        # Unexpected error
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# Mount static files
app.mount("/static", StaticFiles(directory="dashboard/static"), name="static")

if __name__ == "__main__":
    import uvicorn
    import argparse
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='GEM Trading V2 Dashboard')
    parser.add_argument('--port', type=int, help='Port to run dashboard on')
    parser.add_argument('--host', type=str, help='Host to bind to')
    args = parser.parse_args()
    
    host = args.host or config.get('dashboard.host', '0.0.0.0')
    port = args.port or config.get('dashboard.port', 5000)
    
    print("=" * 60)
    print("MT5 Auto Trader - Dashboard")
    print("=" * 60)
    print(f"Starting dashboard on http://{host}:{port}")
    print(f"Local access: http://localhost:{port}")
    print("Press Ctrl+C to stop")
    print("=" * 60)
    
    uvicorn.run(app, host=host, port=port)


@app.get("/api/symbols/available")
async def get_available_symbols():
    """Get list of pre-configured symbols with their settings"""
    try:
        available = symbol_config.get_available_symbols()
        symbols_info = {
            symbol: symbol_config.get_symbol_info(symbol)
            for symbol in available
        }
        
        return {
            "symbols": available,
            "details": symbols_info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/symbols/optimize")
async def optimize_for_symbols(symbols: List[str]):
    """Get optimized configuration for selected symbols"""
    try:
        multi_config = symbol_config.get_multi_symbol_config(symbols)
        
        return {
            "status": "success",
            "optimization": multi_config
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/symbols/apply")
async def apply_symbol_optimization(symbols: List[str]):
    """Apply optimized configuration for selected symbols"""
    try:
        # Get optimized config
        multi_config = symbol_config.get_multi_symbol_config(symbols)
        recommended = multi_config['recommended']
        
        # Update config
        new_config = {
            'trading': {
                'symbols': symbols,
                'timeframe': recommended['timeframe'],
                'bot_mode': recommended['bot_mode']
            },
            'strategy': {
                'type': recommended['strategy_type']
            },
            'risk': {
                'risk_percentage': recommended['risk_percentage']
            }
        }
        
        # Deep merge
        def deep_merge(base: dict, update: dict):
            for key, value in update.items():
                if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                    deep_merge(base[key], value)
                else:
                    base[key] = value
        
        deep_merge(config.config, new_config)
        config.save()
        
        logger.info(f"Applied optimization for symbols: {symbols}")
        
        # Broadcast update
        await manager.broadcast({
            "type": "config_optimized",
            "symbols": symbols,
            "recommended": recommended,
            "timestamp": datetime.now().isoformat()
        })
        
        return {
            "status": "success",
            "message": f"Configuration optimized for {len(symbols)} symbols",
            "symbols": symbols,
            "recommended": recommended
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# MLOps API Endpoints
# ============================================================================

@app.get("/api/mlops/status")
async def get_mlops_status():
    """Get ML models status and metadata"""
    try:
        import os
        from datetime import datetime
        
        models_dir = project_root / "data" / "models"
        models_dir.mkdir(parents=True, exist_ok=True)
        
        def get_model_info(model_name: str, file_pattern: str):
            """Get model file information"""
            model_files = list(models_dir.glob(file_pattern))
            
            if not model_files:
                return {
                    "exists": False,
                    "accuracy": None,
                    "last_trained": None,
                    "size": None
                }
            
            model_file = model_files[0]
            stat = model_file.stat()
            size_mb = stat.st_size / (1024 * 1024)
            modified_time = datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
            
            # Try to load accuracy from metadata
            accuracy = None
            metadata_file = models_dir / f"{model_name}_metadata.pkl"
            if metadata_file.exists():
                try:
                    import pickle
                    with open(metadata_file, 'rb') as f:
                        metadata = pickle.load(f)
                        accuracy = metadata.get('accuracy', metadata.get('test_accuracy'))
                except:
                    pass
            
            return {
                "exists": True,
                "accuracy": accuracy,
                "last_trained": modified_time,
                "size": f"{size_mb:.2f} MB",
                "path": str(model_file)
            }
        
        # Get data info
        training_dir = project_root / "data" / "training"
        feature_files = list(training_dir.glob("*_features.csv"))
        
        data_info = {
            "available": len(feature_files) > 0,
            "last_updated": None,
            "features": None,
            "samples": None
        }
        
        if feature_files:
            import pandas as pd
            latest_file = max(feature_files, key=lambda p: p.stat().st_mtime)
            data_info["last_updated"] = datetime.fromtimestamp(
                latest_file.stat().st_mtime
            ).strftime('%Y-%m-%d %H:%M')
            
            try:
                df = pd.read_csv(latest_file, nrows=1)
                data_info["features"] = len(df.columns)
                
                # Get row count efficiently
                with open(latest_file, 'r') as f:
                    data_info["samples"] = sum(1 for _ in f) - 1  # Subtract header
            except:
                pass
        
        # Get active model from config
        active_model = config.get('strategy.type', 'technical')
        
        return {
            "xgboost": get_model_info("xgboost", "xgboost_model*.pkl"),
            "lstm": get_model_info("lstm", "lstm_model*.h5"),
            "ensemble": get_model_info("ensemble", "ensemble_model*.pkl"),
            "data": data_info,
            "active_model": active_model,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error getting MLOps status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mlops/train")
async def train_model(request: dict):
    """Train a specific ML model"""
    try:
        model_type = request.get('model', 'xgboost')
        
        # Map model type to training script
        script_map = {
            'xgboost': 'ml_training/3_train_xgboost.py',
            'lstm': 'ml_training/4_train_lstm.py',
            'ensemble': 'ml_training/5_train_ensemble.py'
        }
        
        if model_type not in script_map:
            raise HTTPException(status_code=400, detail=f"Invalid model type: {model_type}")
        
        script_path = project_root / script_map[model_type]
        
        if not script_path.exists():
            raise HTTPException(status_code=404, detail=f"Training script not found: {script_path}")
        
        # Run training script
        logger.info(f"Starting {model_type} training...")
        
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        if result.returncode != 0:
            error_msg = result.stderr or "Training failed"
            logger.error(f"{model_type} training failed: {error_msg}")
            return {
                "status": "error",
                "message": error_msg,
                "model": model_type
            }
        
        # Parse metrics from output
        output = result.stdout
        metrics = {}
        
        # Try to extract accuracy
        import re
        accuracy_match = re.search(r'Accuracy[:\s]+([0-9.]+)', output)
        if accuracy_match:
            metrics['accuracy'] = float(accuracy_match.group(1))
        
        logger.info(f"{model_type} training completed successfully")
        
        return {
            "status": "success",
            "message": f"{model_type} model trained successfully",
            "model": model_type,
            "metrics": metrics,
            "output": output[-500:]  # Last 500 chars
        }
        
    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Training timeout (10 minutes exceeded)",
            "model": model_type
        }
    except Exception as e:
        logger.error(f"Error training model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/mlops/evaluate/{model_type}")
async def evaluate_model(model_type: str):
    """Evaluate a specific model"""
    try:
        # Run evaluation script
        eval_script = project_root / "ml_training" / "6_evaluate_models.py"
        
        if not eval_script.exists():
            raise HTTPException(status_code=404, detail="Evaluation script not found")
        
        logger.info(f"Evaluating {model_type} model...")
        
        result = subprocess.run(
            [sys.executable, str(eval_script), "--model", model_type],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode != 0:
            error_msg = result.stderr or "Evaluation failed"
            logger.error(f"{model_type} evaluation failed: {error_msg}")
            return {
                "status": "error",
                "message": error_msg,
                "model": model_type
            }
        
        # Load evaluation results
        results_file = project_root / "data" / "models" / "evaluation_results.json"
        
        if results_file.exists():
            with open(results_file, 'r') as f:
                all_results = json.load(f)
                
            if model_type in all_results:
                return {
                    "status": "success",
                    "model": model_type,
                    "metrics": all_results[model_type]
                }
        
        return {
            "status": "error",
            "message": "Evaluation results not found",
            "model": model_type
        }
        
    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Evaluation timeout (5 minutes exceeded)",
            "model": model_type
        }
    except Exception as e:
        logger.error(f"Error evaluating model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mlops/extract-data")
async def extract_training_data():
    """Extract training data from MT5"""
    try:
        script_path = project_root / "ml_training" / "1_extract_data.py"
        
        if not script_path.exists():
            raise HTTPException(status_code=404, detail="Data extraction script not found")
        
        logger.info("Starting data extraction...")
        
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode != 0:
            error_msg = result.stderr or "Data extraction failed"
            logger.error(f"Data extraction failed: {error_msg}")
            return {
                "status": "error",
                "message": error_msg
            }
        
        # Count extracted samples
        training_dir = project_root / "data" / "training"
        csv_files = list(training_dir.glob("*.csv"))
        
        total_samples = 0
        if csv_files:
            import pandas as pd
            for csv_file in csv_files:
                try:
                    with open(csv_file, 'r') as f:
                        total_samples += sum(1 for _ in f) - 1  # Subtract header
                except:
                    pass
        
        logger.info(f"Data extraction completed: {total_samples} samples")
        
        return {
            "status": "success",
            "message": "Data extracted successfully",
            "samples": total_samples,
            "files": len(csv_files)
        }
        
    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Data extraction timeout (5 minutes exceeded)"
        }
    except Exception as e:
        logger.error(f"Error extracting data: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mlops/prepare-features")
async def prepare_features():
    """Prepare features from extracted data"""
    try:
        script_path = project_root / "ml_training" / "2_prepare_features.py"
        
        if not script_path.exists():
            raise HTTPException(status_code=404, detail="Feature preparation script not found")
        
        logger.info("Starting feature preparation...")
        
        result = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode != 0:
            error_msg = result.stderr or "Feature preparation failed"
            logger.error(f"Feature preparation failed: {error_msg}")
            return {
                "status": "error",
                "message": error_msg
            }
        
        # Count features
        training_dir = project_root / "data" / "training"
        feature_files = list(training_dir.glob("*_features.csv"))
        
        feature_count = 0
        if feature_files:
            import pandas as pd
            df = pd.read_csv(feature_files[0], nrows=1)
            feature_count = len(df.columns)
        
        logger.info(f"Feature preparation completed: {feature_count} features")
        
        return {
            "status": "success",
            "message": "Features prepared successfully",
            "features": feature_count
        }
        
    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Feature preparation timeout (5 minutes exceeded)"
        }
    except Exception as e:
        logger.error(f"Error preparing features: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mlops/deploy")
async def deploy_model(request: dict):
    """Deploy a model by updating configuration"""
    try:
        model_type = request.get('model', 'technical')
        
        # Map model selection to strategy type
        strategy_map = {
            'technical': 'technical',
            'xgboost': 'ml',
            'lstm': 'ml',
            'ensemble': 'ensemble'
        }
        
        if model_type not in strategy_map:
            raise HTTPException(status_code=400, detail=f"Invalid model type: {model_type}")
        
        strategy_type = strategy_map[model_type]
        
        # Update configuration
        config.config['strategy']['type'] = strategy_type
        
        # If ML model, set which one to use
        if strategy_type == 'ml':
            config.config['strategy']['ml_model'] = model_type
        
        config.save()
        
        logger.info(f"Deployed model: {model_type} (strategy: {strategy_type})")
        
        # Broadcast update
        await manager.broadcast({
            "type": "model_deployed",
            "model": model_type,
            "strategy": strategy_type,
            "timestamp": datetime.now().isoformat()
        })
        
        return {
            "status": "success",
            "message": f"{model_type} model deployed. Restart bot to activate.",
            "model": model_type,
            "strategy": strategy_type
        }
        
    except Exception as e:
        logger.error(f"Error deploying model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/mlops/evaluation-results")
async def get_evaluation_results():
    """Get all model evaluation results"""
    try:
        results_file = project_root / "data" / "models" / "evaluation_results.json"
        
        if not results_file.exists():
            return {
                "results": {},
                "message": "No evaluation results found. Train and evaluate models first."
            }
        
        with open(results_file, 'r') as f:
            results = json.load(f)
        
        return {
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error getting evaluation results: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/mlops/drift")
async def get_model_drift():
    """Detect model drift by comparing training vs live performance"""
    try:
        import pandas as pd
        import numpy as np
        from datetime import datetime, timedelta
        
        # Load evaluation results (training performance)
        results_file = project_root / "data" / "models" / "evaluation_results.json"
        
        if not results_file.exists():
            return {
                "status": "no_data",
                "message": "No evaluation results found. Train models first."
            }
        
        with open(results_file, 'r') as f:
            training_results = json.load(f)
        
        # Get live trading performance from database
        try:
            from src.data.database import DatabaseManager
            db = DatabaseManager(config.get('database.path', 'data/trading.db'))
            
            # Get recent trades (last 30 days)
            cutoff_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            recent_trades = db.get_trades(limit=1000)
            recent_trades = [t for t in recent_trades if t.get('close_time', '') >= cutoff_date]
            
            if not recent_trades:
                return {
                    "status": "no_live_data",
                    "message": "No recent live trades found. Start trading to detect drift."
                }
            
            # Calculate live performance metrics
            total_trades = len(recent_trades)
            winning_trades = [t for t in recent_trades if t.get('profit', 0) > 0]
            wins = len(winning_trades)
            
            live_win_rate = wins / total_trades if total_trades > 0 else 0
            live_accuracy = live_win_rate  # Simplified
            
            gross_profit = sum(t.get('profit', 0) for t in winning_trades)
            gross_loss = sum(t.get('profit', 0) for t in recent_trades if t.get('profit', 0) < 0)
            live_profit_factor = abs(gross_profit / gross_loss) if gross_loss != 0 else 0
            
            # Compare with training performance
            drift_analysis = {}
            
            for model_name, training_metrics in training_results.items():
                training_accuracy = training_metrics.get('accuracy', 0)
                training_pf = training_metrics.get('profit_factor', 0)
                
                # Calculate drift
                accuracy_drift = abs(training_accuracy - live_accuracy)
                pf_drift = abs(training_pf - live_profit_factor)
                
                # Determine drift severity
                accuracy_drift_pct = (accuracy_drift / training_accuracy * 100) if training_accuracy > 0 else 0
                pf_drift_pct = (pf_drift / training_pf * 100) if training_pf > 0 else 0
                
                # Classify drift level
                if accuracy_drift_pct > 20 or pf_drift_pct > 30:
                    drift_level = "high"
                    recommendation = "Retrain model immediately"
                elif accuracy_drift_pct > 10 or pf_drift_pct > 15:
                    drift_level = "medium"
                    recommendation = "Consider retraining soon"
                else:
                    drift_level = "low"
                    recommendation = "Model performing well"
                
                drift_analysis[model_name] = {
                    "training_accuracy": training_accuracy,
                    "live_accuracy": live_accuracy,
                    "accuracy_drift": accuracy_drift,
                    "accuracy_drift_pct": accuracy_drift_pct,
                    "training_profit_factor": training_pf,
                    "live_profit_factor": live_profit_factor,
                    "pf_drift": pf_drift,
                    "pf_drift_pct": pf_drift_pct,
                    "drift_level": drift_level,
                    "recommendation": recommendation
                }
            
            # Overall assessment
            high_drift_models = [m for m, d in drift_analysis.items() if d['drift_level'] == 'high']
            
            if high_drift_models:
                overall_status = "critical"
                overall_message = f"High drift detected in {len(high_drift_models)} model(s). Retraining recommended."
            elif any(d['drift_level'] == 'medium' for d in drift_analysis.values()):
                overall_status = "warning"
                overall_message = "Medium drift detected. Monitor closely."
            else:
                overall_status = "healthy"
                overall_message = "All models performing within expected range."
            
            return {
                "status": "success",
                "overall_status": overall_status,
                "overall_message": overall_message,
                "live_trades_analyzed": total_trades,
                "analysis_period_days": 30,
                "drift_analysis": drift_analysis,
                "timestamp": datetime.now().isoformat()
            }
            
        except ImportError:
            return {
                "status": "no_database",
                "message": "Database not available. Enable database in config to track drift."
            }
            
    except Exception as e:
        logger.error(f"Error detecting drift: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/mlops/retrain-all")
async def retrain_all_models():
    """Retrain all models in sequence"""
    try:
        results = []
        
        for model_type in ['xgboost', 'lstm', 'ensemble']:
            logger.info(f"Training {model_type}...")
            
            try:
                result = await train_model({'model': model_type})
                results.append({
                    "model": model_type,
                    "status": result.get('status'),
                    "message": result.get('message')
                })
            except Exception as e:
                results.append({
                    "model": model_type,
                    "status": "error",
                    "message": str(e)
                })
        
        # Count successes
        successes = sum(1 for r in results if r['status'] == 'success')
        
        return {
            "status": "complete",
            "message": f"Trained {successes}/{len(results)} models successfully",
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error retraining all models: {e}")
        raise HTTPException(status_code=500, detail=str(e))
