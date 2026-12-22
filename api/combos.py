from http.server import BaseHTTPRequestHandler
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from quote_demo import quote
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 1<=n<=4096: raise ValueError("Invalid body length")
            data=quote(json.loads(self.rfile.read(n))); status=200
        except (ValueError,TypeError,KeyError) as e:
            data={"error":str(e)}; status=400
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
