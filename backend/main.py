from proxy_manager import UnifiedIntelligentProxyRotatorAddon
from app import app, UNIFIED_MANAGER
import uvicorn
import threading


def start_test_server():
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8001,
        access_log=False,
    )


# Start server in background for testing
server_thread = threading.Thread(target=start_test_server, daemon=True)
server_thread.start()
addons = [UnifiedIntelligentProxyRotatorAddon(UNIFIED_MANAGER)]
