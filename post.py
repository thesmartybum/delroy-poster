import os, json, time, requests
IG_ID = os.environ["IG_USER_ID"]; TOK = os.environ["IG_TOKEN"]
REPO = os.environ["GITHUB_REPOSITORY"]
caps = json.load(open("captions.json")); posted = json.load(open("posted.json"))
todo = [f for f in sorted(caps) if f not in posted and os.path.exists(f)]
if not todo: raise SystemExit("all videos posted")
name = todo[0]
url = f"https://raw.githubusercontent.com/{REPO}/main/{name}"
cover = f"covers/{os.path.splitext(name)[0]}.jpg"
base = {"media_type": "REELS", "video_url": url, "caption": caps[name], "access_token": TOK}
tries = ([{**base, "cover_url": f"https://raw.githubusercontent.com/{REPO}/main/{cover}"}] if os.path.exists(cover) else []) + [base]
def ready(data):
    """make the reel; returns (host, id), or None so the next try runs without the cover"""
    for host in ("https://graph.instagram.com/v21.0", "https://graph.facebook.com/v21.0"):
        c = requests.post(f"{host}/{IG_ID}/media", data=data, timeout=60)
        if c.ok: break
        print(host, c.status_code, c.text)
    if not c.ok: return None
    cid = c.json()["id"]
    for _ in range(60):
        s = requests.get(f"{host}/{cid}", params={"fields": "status_code", "access_token": TOK}, timeout=60).json()
        if s.get("status_code") == "FINISHED": return host, cid
        if s.get("status_code") == "ERROR": print("processing error", s); return None
        time.sleep(10)
    return None
got = None
for data in tries:
    got = ready(data)
    if got: print("cover used:", "cover_url" in data); break
if not got: raise SystemExit("could not make the reel")
host, cid = got
p = requests.post(f"{host}/{IG_ID}/media_publish", data={"creation_id": cid, "access_token": TOK}, timeout=60)
p.raise_for_status(); print("published", name, p.json())
posted.append(name); json.dump(posted, open("posted.json", "w"))
