"""CampusMix standalone educational demo. No Swiggy API, payments or live orders."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from itertools import product
from threading import Lock
from urllib.parse import urlparse
import json, time, uuid, os

MENUS = [
    ("Midnight Kitchen",15,21,["late","evening"],[
        ("Veg pulao",65,"nog",["comfort","focus"],"🍚"),("Paneer wrap",75,"veg",["comfort","treat","spicy"],"🌯"),("Dal rice",60,"nog",["comfort","focus"],"🍛")],
        [("Curd",18,"nog",["light","comfort"]),("Lime water",20,"nog",["light","focus"]),("Mini gulab jamun",23,"nog",["treat","comfort"])]),
    ("Campus Café",12,18,["lunch","evening","late"],[
        ("Veg sandwich",55,"veg",["light","focus"],"🥪"),("Aloo paratha",60,"nog",["comfort"],"🫓"),("Poha",50,"veg",["light","focus"],"🍲")],
        [("Buttermilk",20,"nog",["light","comfort"]),("Banana",12,"nog",["light","focus"]),("Tea",15,"nog",["focus","comfort"])]),
    ("Night Bites",18,28,["late","evening"],[
        ("Veg noodles",76,"veg",["treat","comfort","spicy"],"🍜"),("Chole rice",70,"veg",["comfort","spicy"],"🍛")],
        [("Water",10,"nog",["light","focus"]),("Mini brownie",28,"veg",["treat"])])
]
# sealed, custody verified, temperature eligible, merchant opted in, original buyer unrelated
RESCUE = [
    dict(id="r1",name="Sealed dal-rice + curd pack",merchant="Midnight Kitchen",total=72,original=119,eta=14,expiry=24,diet="nog",moods=["comfort"],times=["late"],sealed=True,verified=True,temp=True,radius=1.4,optin=True,unrelated=True,emoji="🍛"),
    dict(id="r2",name="Sealed sandwich + snack pack",merchant="Campus Café",total=64,original=105,eta=12,expiry=18,diet="veg",moods=["light","focus"],times=["late","evening"],sealed=True,verified=True,temp=True,radius=1.1,optin=True,unrelated=True,emoji="🥪"),
    dict(id="r3",name="Temperature-risk ice cream",merchant="Night Bites",total=35,original=90,eta=10,expiry=20,diet="veg",moods=["treat"],times=["late"],sealed=True,verified=True,temp=False,radius=1.0,optin=True,unrelated=True,emoji="🍦"),
    dict(id="r4",name="Expired pack",merchant="Night Bites",total=40,original=99,eta=14,expiry=7,diet="veg",moods=["comfort"],times=["late"],sealed=True,verified=True,temp=True,radius=1,optin=True,unrelated=True,emoji="🍛")
]
MOODS={"comfort","focus","light","treat","spicy"}
TIMES={"late","lunch","evening"}
DIETS={"veg","nog","any"}
def validate(q):
    if not isinstance(q,dict): raise ValueError("Object required")
    if q.get("mood") not in MOODS or q.get("time") not in TIMES or q.get("diet") not in DIETS: raise ValueError("Choose valid mood, time and diet")
    for k,maximum in [("budget",10000),("minutes",240)]:
        v=q.get(k)
        if type(v) is not int or not 0<=v<=maximum: raise ValueError(f"{k}: enter a whole number from 0 to {maximum}")
    if type(q.get("rescue")) is not bool: raise ValueError("rescue must be a boolean")
    return {k:q[k] for k in ["mood","time","diet","budget","minutes","rescue"]}
def diet_ok(d,w): return w=="any" or d==w or (w=="veg" and d=="nog")
def eligible(pack, q, elapsed=0):
    """Fixture checks only; never assert physical food safety."""
    return (q["rescue"] and q["time"] in pack["times"] and q["mood"] in pack["moods"] and
            all(pack[k] for k in ["sealed","verified","temp","optin","unrelated"]) and
            0 <= pack["radius"] <= 3 and pack["eta"] + elapsed <= pack["expiry"] and
            pack["eta"] <= q["minutes"] and pack["total"] <= q["budget"] and diet_ok(pack["diet"],q["diet"]))
def generate(q, elapsed=0):
    q=validate(q)
    fresh=[]
    for vi,(merchant,fee,eta,times,mains,sides) in enumerate(MENUS):
        if q["time"] not in times or eta>q["minutes"]: continue
        for (mi,a),(si,b) in product(enumerate(mains),enumerate(sides)):
            total=a[1]+b[1]+fee
            if total>q["budget"] or not all(diet_ok(x[2],q["diet"]) for x in [a,b]): continue
            fresh.append(dict(id=f"f{vi}-{mi}-{si}", name=f"{a[0]} + {b[0]}", merchant=merchant, total=total, eta=eta,
                             score=3*(q["mood"] in a[3])+2*(q["mood"] in b[3]), emoji=a[4],kind="fresh",
                             breakdown=[{"name":a[0],"amount":a[1]},{"name":b[0],"amount":b[1]},{"name":"All demo fees","amount":fee}]))
    fresh.sort(key=lambda x:(-x["score"],x["total"],x["eta"],x["name"]))
    deals=[dict(id=x["id"],name=x["name"],merchant=x["merchant"],total=x["total"],original=x["original"],eta=x["eta"],expiry=x["expiry"],emoji=x["emoji"],kind="rescue",
                breakdown=[{"name":"Intact pack (all-in demo price)","amount":x["total"]}]) for x in RESCUE if eligible(x,q,elapsed)]
    return {"fresh_count":len(fresh),"rescue_count":len(deals),"options":fresh[:8]+deals}
quotes={}; lock=Lock()
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def reply(self,status,body,ctype="application/json"):
        data=json.dumps(body,ensure_ascii=False).encode() if ctype=="application/json" else body
        self.send_response(status);self.send_header("Content-Type",ctype+"; charset=utf-8");self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(data)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/":
            self.reply(200,Path(__file__).with_name("index.html").read_bytes(),"text/html")
        elif path in ("/reviews.html","/hostel.html","/rewards.html"):
            self.reply(200,Path(__file__).with_name(path[1:]).read_bytes(),"text/html")
        elif path in ("/hero.jpg","/dal.jpg","/paratha.jpg","/rescue.jpg","/wrap.jpg"): self.reply(200,Path(__file__).with_name(path[1:]).read_bytes(),"image/jpeg")
        elif path=="/api/health": self.reply(200,{"status":"ok","mode":"simulated"})
        else: self.reply(404,{"error":"Not found"})
    def do_POST(self):
        try:
            size=int(self.headers.get("Content-Length","0"))
            if size<1 or size>4096: raise ValueError("Invalid request size")
            q=json.loads(self.rfile.read(size))
            if not isinstance(q,dict): raise ValueError("Object required")
            path=urlparse(self.path).path
            if path=="/api/combos":
                q=validate(q);result=generate(q);qid=uuid.uuid4().hex
                with lock:
                    now=time.monotonic()
                    for old in list(quotes):
                        if now-quotes[old]["at"]>300: del quotes[old]
                    quotes[qid]={"q":q,"ids":{x["id"] for x in result["options"]},"at":now,"confirmation":None}
                self.reply(200,{**result,"quote_id":qid,"mode":"simulated"})
            elif path=="/api/confirm":
                qid=q.get("quote_id"); cid=q.get("option_id")
                if not isinstance(qid,str) or not isinstance(cid,str): raise ValueError("Invalid quote or option")
                with lock:
                    item=quotes.get(qid)
                    if not item or cid not in item["ids"] or time.monotonic()-item["at"]>300:
                        self.reply(409,{"error":"Quote expired or unavailable. Generate again."});return
                    if item["confirmation"]:
                        if item["confirmation"]["option_id"]!=cid: self.reply(409,{"error":"Quote already selected"});return
                        self.reply(200,item["confirmation"]);return
                    # Recheck same explicit constraints; expiry fixture advances with time.
                    candidates=generate(item["q"],(time.monotonic()-item["at"])/60)["options"]
                    option=next((x for x in candidates if x["id"]==cid),None)
                    if not option: self.reply(409,{"error":"Option no longer qualifies"});return
                    answer={"mode":"simulated","status":"demo_choice_recorded","option_id":cid,"name":option["name"],"total":option["total"],"message":"No real order or payment was made."}
                    item["confirmation"]=answer
                self.reply(200,answer)
            elif path=="/api/hostel":
                from api.hostel import calculate
                self.reply(200,calculate(q))
            elif path=="/api/moderate":
                from api.moderate import moderate
                self.reply(200,{**moderate(q),"mode":"rule_based_text_only","video_screened":False})
            else: self.reply(404,{"error":"Not found"})
        except (ValueError,TypeError,KeyError) as e: self.reply(400,{"error":str(e)})
if __name__=="__main__":
    port=int(os.environ.get("PORT","8080"))
    print(f"CampusMix demo on http://127.0.0.1:{port}",flush=True)
    ThreadingHTTPServer(("0.0.0.0",port),Handler).serve_forever()
