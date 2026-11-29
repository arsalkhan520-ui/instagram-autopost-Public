"""
Instagram alternate-day auto poster (Instagram Graph API).

posts/ फ़ोल्डर में नाम के क्रम में फ़ाइलें रखें:
  001.jpg + 001.txt  (txt = caption)
  002.png + 002.txt
हर रन पर यह स्क्रिप्ट देखती है कि आख़िरी पोस्ट को INTERVAL_DAYS (डिफ़ॉल्ट 2) दिन हुए या नहीं।
हुए हों तो queue की अगली इमेज पोस्ट करती है और state.json अपडेट करती है।

ज़रूरी env vars:
  IG_USER_ID       Instagram Business/Creator अकाउंट की ID
  IG_ACCESS_TOKEN  लंबी अवधि वाला Page/System-User access token
  IMAGE_BASE_URL   वह public URL जहाँ posts/ की इमेज मिलती हैं
                   (GitHub public repo के लिए: https://raw.githubusercontent.com/<user>/<repo>/main/posts)
वैकल्पिक: INTERVAL_DAYS (2), DRY_RUN=1 (सिर्फ़ जाँच, पोस्ट नहीं), FORCE=1 (अभी पोस्ट करो)
"""
import json, os, sys, time, datetime as dt, urllib.parse, urllib.request

GRAPH = "https://graph.facebook.com/v21.0"
ROOT = os.path.dirname(os.path.abspath(__file__))
POSTS = os.path.join(ROOT, "posts")
STATE = os.path.join(ROOT, "state.json")
IMG_EXT = (".jpg", ".jpeg", ".png")


def api(method, path, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{GRAPH}/{path}"
    if method == "GET":
        req = urllib.request.Request(f"{url}?{data.decode()}")
    else:
        req = urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Graph API error {e.code}: {e.read().decode()}")


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as f:
            return json.load(f)
    return {"last_posted_at": None, "posted": []}


def main():
    interval = int(os.getenv("INTERVAL_DAYS", "2"))
    dry = os.getenv("DRY_RUN") == "1"
    state = load_state()
    now = dt.datetime.now(dt.timezone.utc)

    if state["last_posted_at"] and os.getenv("FORCE") != "1":
        last = dt.datetime.fromisoformat(state["last_posted_at"])
        # 1 घंटे की ढील ताकि cron थोड़ा लेट चले तब भी दिन न छूटे
        if now - last < dt.timedelta(days=interval, hours=-1):
            print(f"अभी बारी नहीं। आख़िरी पोस्ट: {last.isoformat()}")
            return

    queue = sorted(f for f in os.listdir(POSTS)
                   if f.lower().endswith(IMG_EXT) and f not in state["posted"])
    if not queue:
        print("posts/ में कोई नई इमेज नहीं बची। नई इमेज डालें।")
        return

    img = queue[0]
    cap_file = os.path.join(POSTS, os.path.splitext(img)[0] + ".txt")
    caption = open(cap_file, encoding="utf-8").read().strip() if os.path.exists(cap_file) else ""
    image_url = os.environ["IMAGE_BASE_URL"].rstrip("/") + "/" + urllib.parse.quote(img)
    print(f"पोस्ट होगी: {img}\nURL: {image_url}\nCaption: {caption[:80]}...")
    if dry:
        print("DRY_RUN: पोस्ट नहीं की गई।")
        return

    uid, tok = os.environ["IG_USER_ID"], os.environ["IG_ACCESS_TOKEN"]
    container = api("POST", f"{uid}/media", image_url=image_url, caption=caption, access_token=tok)["id"]

    for _ in range(30):  # इमेज प्रोसेस होने का इंतज़ार
        status = api("GET", container, fields="status_code", access_token=tok).get("status_code")
        if status == "FINISHED":
            break
        if status == "ERROR":
            sys.exit("Instagram ने इमेज रिजेक्ट कर दी (फ़ॉर्मेट/साइज़ जाँचें: JPEG बेहतर, ratio 4:5 से 1.91:1)।")
        time.sleep(5)

    media_id = api("POST", f"{uid}/media_publish", creation_id=container, access_token=tok)["id"]
    print(f"पोस्ट हो गई! media id: {media_id}")

    state["posted"].append(img)
    state["last_posted_at"] = now.isoformat()
    with open(STATE, "w") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
