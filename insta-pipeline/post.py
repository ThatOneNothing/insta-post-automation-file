"""Publish the oldest post in each account folder. Test mode unless LIVE=1."""
import json, os, shutil, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ACCOUNTS = ["brand", "openguide"]
API = "https://graph.instagram.com/v25.0"
ROOT = Path(__file__).parent
LIVE = os.getenv("LIVE") == "1"

def call(url, token, data=None):
    body = urllib.parse.urlencode(data).encode() if data else None
    req = urllib.request.Request(url, body, {"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Instagram error {e.code}: {e.read().decode()[:500]}")

def next_post(name):
    files = sorted((ROOT / "posts" / name).glob("*.jpg"))
    if not files:
        return None
    image = files[0]
    caption = image.with_suffix(".txt")
    if not caption.exists():
        raise RuntimeError(f"missing caption file {caption.name}")
    text = caption.read_text(encoding="utf-8-sig").strip()
    if image.read_bytes()[:2] != b"\xff\xd8":
        raise RuntimeError(f"{image.name} is not a real JPEG")
    if image.stat().st_size > 8_000_000:
        raise RuntimeError(f"{image.name} is over 8 MB")
    if len(text) > 2200:
        raise RuntimeError("caption is over 2200 characters")
    return image, caption, text

def publish(name, image, text):
    token = os.getenv(f"TOKEN_{name.upper()}")
    if not token:
        raise RuntimeError(f"TOKEN_{name.upper()} is not set")
    url = f"{os.environ['MEDIA_BASE_URL']}/posts/{name}/{urllib.parse.quote(image.name)}"
    for _ in range(20):  # wait for GitHub Pages to serve the file
        try:
            urllib.request.urlopen(url, timeout=30).close()
            break
        except urllib.error.URLError:
            time.sleep(15)
    else:
        raise RuntimeError(f"image not public yet: {url}")
    user = call(f"{API}/me?fields=user_id", token)["user_id"]
    box = call(f"{API}/{user}/media", token, {"image_url": url, "caption": text})["id"]
    for _ in range(20):
        status = call(f"{API}/{box}?fields=status_code", token)["status_code"]
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram rejected the image: {status}")
        time.sleep(5)
    else:
        raise RuntimeError("Instagram took too long to process the image")
    call(f"{API}/{user}/media_publish", token, {"creation_id": box})

def main():
    failed = False
    for name in ACCOUNTS:
        try:
            post = next_post(name)
            if not post:
                print(f"[{name}] queue empty")
                continue
            image, caption, text = post
            if not LIVE:
                print(f"[{name}] TEST OK: would post {image.name}: {text[:60]!r}")
                continue
            publish(name, image, text)
            done = ROOT / "posted" / name
            done.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime("%Y%m%d-%H%M")
            for f in (image, caption):
                shutil.move(f, done / f"{stamp}-{f.name}")
            print(f"[{name}] posted {image.name}")
        except Exception as e:
            failed = True
            print(f"[{name}] FAILED: {e}")
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
