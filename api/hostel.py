"""Hostel CampusMix simulation. No actual order, prizes, payment, or student records."""
from http.server import BaseHTTPRequestHandler
import json

ZONES = {"north":"North hostel gate", "south":"South hostel gate"}
WINDOWS = {"19:00":"7:00–7:20 PM", "21:00":"9:00–9:20 PM"}
MENU = {
    "dal": {"name":"Dal-rice + curd","price":90,"offer":10,"merchant":"Campus Café"},
    "paratha": {"name":"Aloo paratha + buttermilk","price":95,"offer":10,"merchant":"Campus Café"},
    "wrap": {"name":"Paneer wrap + banana","price":105,"offer":10,"merchant":"Campus Café"}
}
# Fictional demo IDs only; each order retains a separate label and item.
FIXTURES = (
    {"id":"H-102","zone":"north","window":"19:00","item":"paratha","opted_in":True},
    {"id":"H-103","zone":"north","window":"19:00","item":"wrap","opted_in":True},
    {"id":"H-104","zone":"north","window":"21:00","item":"dal","opted_in":True},
    {"id":"H-105","zone":"south","window":"19:00","item":"dal","opted_in":True},
    {"id":"H-106","zone":"north","window":"19:00","item":"dal","opted_in":False},
)
SOLO_FEE = 25
POOL_FEE = 30
ROUTE_KM = 1.8

def calculate(q):
    if not isinstance(q,dict): raise ValueError("Object required")
    zone, window, item, opted = q.get("zone"),q.get("window"),q.get("item"),q.get("opt_in")
    if zone not in ZONES or window not in WINDOWS or item not in MENU or type(opted) is not bool:
        raise ValueError("Choose a valid hostel zone, pickup window, meal and opt-in preference.")
    current = {"id":"H-101","zone":zone,"window":window,"item":item,"opted_in":opted}
    eligible = [p for p in FIXTURES if p["zone"]==zone and p["window"]==window and p["opted_in"] and MENU[p["item"]]["merchant"]==MENU[item]["merchant"]]
    pooled = bool(opted and eligible)
    people = [current]+eligible if pooled else [current]
    n=len(people)
    route_fee=POOL_FEE if pooled else SOLO_FEE
    base,rem=divmod(route_fee,n)
    rows=[]
    for i,p in enumerate(people):
        m=MENU[p["item"]]
        fee=base+(i<rem)
        rows.append({"parcel_id":p["id"],"meal":m["name"],"merchant":m["merchant"],"meal_price":m["price"],"student_offer":m["offer"],"delivery_fee":fee,"total":m["price"]-m["offer"]+fee,"sealed_individual_parcel":True})
    me=rows[0]
    standalone_total=MENU[item]["price"]-MENU[item]["offer"]+SOLO_FEE
    return {"mode":"simulated","zone":ZONES[zone],"window":WINDOWS[window],"pooled":pooled,
            "eligible_mock_peers":len(eligible),"participants":rows,
            "comparison":{"separate_routes":n,"pooled_routes":1,"separate_km":round(ROUTE_KM*n,1),"pooled_km":ROUTE_KM,"separate_delivery_fee":SOLO_FEE*n,"proposed_delivery_fee":route_fee,"your_standalone_total":standalone_total,"your_proposed_total":me["total"],"your_savings":standalone_total-me["total"]},
            "reward":{"points":10,"cash_value":0,"challenge":"Choose the safe handoff: keep parcels sealed, match your parcel code, collect at the permitted gate.","rule":"One correct answer earns 10 demo points on this page; no payment, luck, monetary prize or real redemption."},
            "message":"No real food order, route, payment, or reward issued."}

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 1<=n<=4096: raise ValueError("Invalid body length")
            data=calculate(json.loads(self.rfile.read(n)))
            status=200
        except (ValueError,TypeError,KeyError) as e:
            data={"error":str(e)}
            status=400
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers()
        self.wfile.write(body)
