"""
Start GEM Trading V2 Dashboard
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import and run dashboard
if __name__ == "__main__":
    import uvicorn
    import argparse
    from dashboard.app import app
    from src.utils.config_loader import ConfigLoader
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='GEM Trading V2 Dashboard')
    parser.add_argument('--port', type=int, help='Port to run dashboard on (default: 5000)')
    parser.add_argument('--host', type=str, help='Host to bind to (default: 0.0.0.0)')
    args = parser.parse_args()
    
    config = ConfigLoader()
    host = args.host or config.get('dashboard.host', '0.0.0.0')
    port = args.port or config.get('dashboard.port', 5000)
    
    print("=" * 60)
    print("GEM Trading V2 - Web Dashboard")
    print("=" * 60)
    print(f"Dashboard URL: http://localhost:{port}")
    print(f"Network URL: http://{host}:{port}")
    print()
    print("Features:")
    print("  - Real-time monitoring")
    print("  - Bot control (Start/Stop/Restart)")
    print("  - Configuration management")
    print("  - Trade history & analytics")
    print("  - Live logs")
    print()
    print("Press Ctrl+C to stop")
    print("=" * 60)
    print()
    
    uvicorn.run(app, host=host, port=port, log_level="info")
