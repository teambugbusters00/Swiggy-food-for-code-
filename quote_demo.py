"""Stateless *demo* quotes for Vercel functions; no payment or real reservation."""
import base64, json, time, hashlib
from app import validate, generate

def quote(q):
    q=validate(q)
    payload=json.dumps({"q":q,"at":int(time.time())},separators=(",",":")).encode()
    token=base64.urlsafe_b64encode(payload).decode().rstrip("=")
    return {**generate(q),"quote_id":token,"mode":"simulated"}

def confirm(qid, option_id):
    # This token is an untrusted self-contained demo request, not an authorization credential.
    # Always re-validate and recompute; real checkout must use an authenticated server-side store.
    if not isinstance(qid,str) or not isinstance(option_id,str) or len(qid)>1000: raise ValueError("Invalid quote or option")
    try:
        data=json.loads(base64.urlsafe_b64decode(qid+"="*(-len(qid)%4)))
        q=validate(data["q"]); elapsed=time.time()-int(data["at"])
    except (KeyError,ValueError,TypeError): raise ValueError("Invalid quote")
    if not 0<=elapsed<=300: return None
    option=next((o for o in generate(q,elapsed/60)["options"] if o["id"]==option_id),None)
    if not option:return None
    return {"mode":"simulated","status":"demo_choice_recorded","option_id":option_id,"name":option["name"],"total":option["total"],"message":"No real order or payment was made."}
