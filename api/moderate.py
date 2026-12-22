"""Rule-based text triage for local-only review demos, not audio/video safety certification."""
from http.server import BaseHTTPRequestHandler
import json
import re
import unicodedata

THREAT = re.compile(r"\b(?:i(?:'ll| will) (?:kill|hurt|attack) (?:you|them|him|her)|(?:go )?kill yourself|i hope you die|death to)\b", re.I)
AD_PERSONAM = re.compile(r"\b(?:you(?:'re| are) (?:an? )?(?:idiot|moron|retard|bastard|asshole|stupid|bitch)|(?:fuck|fucking) you|go to hell|shut the fuck up)\b", re.I)
PROFANITY = re.compile(r"\b(?:fuck(?:ing|er|ed)?|motherfucker|asshole|bitch|bastard|chutiya|bhenchod|behenchod|madarchod|gandu)\b|(?:चूतिया|भेंचोद|मादरचोद)", re.I)
PII = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b|(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)")
URL = re.compile(r"\b(?:https?://|www\.)", re.I)

def moderate(q):
    if not isinstance(q,dict):
        return dict(status="review_required",reason="A review object is required.")
    value=q.get("transcript")
    if not isinstance(value,str):
        return dict(status="review_required",reason="A complete transcript or description is required.")
    text=unicodedata.normalize("NFKC",value).strip()
    if len(text)<12 or len(text)>1500:
        return dict(status="review_required",reason="Provide an accurate and complete transcript or description (12–1500 characters).")
    if q.get("student_demo") is not True or q.get("consent") is not True or q.get("complete_text") is not True:
        return dict(status="review_required",reason="Confirm simulated student status, permissions and complete clip text.")
    if THREAT.search(text):
        return dict(status="blocked",reason="Potential threat or targeted harm. Do not post this clip.")
    if AD_PERSONAM.search(text):
        return dict(status="blocked",reason="Personal abuse or harassment detected. Describe your experience respectfully.")
    if PROFANITY.search(text):
        return dict(status="review_required",reason="Potential abusive language. Edit the clip or request human review in the proposed production flow.")
    if PII.search(text) or URL.search(text):
        return dict(status="review_required",reason="Possible contact details or external links. Remove private information before retrying.")
    return dict(status="approved_for_local_demo",reason="No configured text rule matched. This is not a safety certification or audio review.")

class handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_POST(self):
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 1<=size<=12000: raise ValueError("Invalid body size")
            payload=json.loads(self.rfile.read(size))
            result=moderate(payload)
            self.reply(200,{**result,"mode":"rule_based_text_only","video_screened":False})
        except (ValueError,UnicodeError):
            self.reply(400,{"status":"review_required","reason":"Invalid moderation request."})
    def do_GET(self):
        self.reply(405,{"error":"POST required"})
    def reply(self,code,body):
        raw=json.dumps(body,ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type","application/json; charset=utf-8"); self.send_header("Cache-Control","no-store"); self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Content-Length",str(len(raw))); self.end_headers(); self.wfile.write(raw)
