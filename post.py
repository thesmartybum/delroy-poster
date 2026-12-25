import os, json, time, requests
IG_ID = os.environ["IG_USER_ID"]; TOK = os.environ["IG_TOKEN"]
REPO = os.environ["GITHUB_REPOSITORY"]
caps = json.load(open("captions.json")); posted = json.load(open("posted.json"))
todo = [f for f in sorted(caps) if f not in posted and os.path.exists(f)]
if not todo: raise SystemExit("all videos posted")
name = todo[0]
url = f"https://raw.githubusercontent.com/{REPO}/main/{name}"
for host in ("https://graph.instagram.com/v21.0", "https://graph.facebook.com/v21.0"):
    c = requests.post(f"{host}/{IG_ID}/media", data={"media_type": "REELS", "video_url": url, "caption": caps[name], "access_token": TOK}, timeout=60)
    if c.ok: break
    print(host, c.status_code, c.text)
c.raise_for_status(); cid = c.json()["id"]
for _ in range(60):
    s = requests.get(f"{host}/{cid}", params={"fields": "status_code", "access_token": TOK}, timeout=60).json()
    if s.get("status_code") == "FINISHED": break
    if s.get("status_code") == "ERROR": raise SystemExit(f"processing error: {s}")
    time.sleep(10)
else: raise SystemExit("video never finished processing")
p = requests.post(f"{host}/{IG_ID}/media_publish", data={"creation_id": cid, "access_token": TOK}, timeout=60)
p.raise_for_status(); print("published", name, p.json())
posted.append(name); json.dump(posted, open("posted.json", "w"))
