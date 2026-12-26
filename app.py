import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from inventory_db import InventoryRepository

repo = InventoryRepository("inventory.db")
if not repo.list_items():
    repo.upsert_item("FD-001", "Food Relief Box", 42, min_threshold=15)
    repo.upsert_item("MED-002", "First Aid Kit", 8, min_threshold=12)
    repo.upsert_item("SCH-003", "School Supplies Pack", 25, min_threshold=10)


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/api/items":
            self._send_json({"items": repo.list_items()})
        elif self.path == "/api/shortages":
            self._send_json({"shortages": repo.critical_shortages()})
        else:
            html = Path("static/index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(html)


if __name__ == "__main__":
    print("Serving Khair Baladna Inventory on http://127.0.0.1:8090")
    HTTPServer(("127.0.0.1", 8090), Handler).serve_forever()
