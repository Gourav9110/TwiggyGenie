import os
import sys
import subprocess
import uvicorn
import time

mcp_process = subprocess.Popen(
    [sys.executable, "mcp_server.py"]
)

time.sleep(3)

try:
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000))
    )
finally:
    mcp_process.terminate()