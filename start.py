"""
start.py — 一鍵啟動本機 HTTP 伺服器並開啟瀏覽器

直接雙擊或執行：python start.py
"""

import http.server
import threading
import webbrowser
import os
import time

PORT = 8080
os.chdir(os.path.dirname(os.path.abspath(__file__)))

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_): pass  # 不在終端機印 log

def serve():
    with http.server.HTTPServer(("", PORT), QuietHandler) as srv:
        srv.serve_forever()

t = threading.Thread(target=serve, daemon=True)
t.start()

time.sleep(0.4)
url = f"http://localhost:{PORT}/viewer.html"
webbrowser.open(url)

print(f"已開啟：{url}")
print("按 Enter 或關閉此視窗可停止伺服器...")
try:
    input()
except (KeyboardInterrupt, EOFError):
    pass
