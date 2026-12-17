import html
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta

MAX_SLOTS = 50
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT_PATH = os.path.join(ROOT, "vizvid_playlist.txt")
JSON_PATH = os.path.join(ROOT, "vizvid_playlist.json")
OUT_DIR = os.path.join(ROOT, "v")


def fetch_title(url: str) -> str:
    """Fetch video title via YouTube oEmbed (fallback to URL)."""
    try:
        oembed = "https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe="")
        req = urllib.request.Request(oembed, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        title = (data.get("title") or "").strip()
        if title:
            return title
    except Exception:
        pass
    return url


def parse_playlist_txt(path: str):
    playlists = []
    current = None
    slot = 0

    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("//"):
                continue
            if line.startswith("#"):
                pl_name = line.lstrip("#").strip() or "プレイリスト"
                current = {"title": pl_name, "items": []}
                playlists.append(current)
                continue

            if "|" in line:
                left, right = line.split("|", 1)
                title = left.strip()
                url = right.strip()
            else:
                title = ""
                url = line

            if not re.match(r"^https?://", url, re.I):
                continue

            if slot >= MAX_SLOTS:
                print(f"WARN: Exceeded MAX_SLOTS={MAX_SLOTS}, skipping: {url}")
                break

            if current is None:
                current = {"title": "おすすめリスト", "items": []}
                playlists.append(current)

            if not title:
                title = fetch_title(url)

            slot += 1
            current["items"].append({
                "slot": slot,
                "title": title,
                "url": url,
            })

    # Drop empty playlists
    playlists = [p for p in playlists if p["items"]]
    return playlists, slot


def write_redirect_html(slot: int, title: str, url: str):
    os.makedirs(OUT_DIR, exist_ok=True)
    out_path = os.path.join(OUT_DIR, f"{slot:02d}.html")
    if url:
        esc_url = html.escape(url, quote=True)
        esc_title = html.escape(title or f"Track {slot:02d}")
        content = (
            "<!DOCTYPE html>\n"
            "<html lang=\"ja\">\n"
            "<head>\n"
            "  <meta charset=\"utf-8\">\n"
            f"  <title>{esc_title}</title>\n"
            f"  <meta http-equiv=\"refresh\" content=\"0;url={esc_url}\">\n"
            "</head>\n"
            "<body>\n"
            f"  <p>Redirecting to <a href=\"{esc_url}\">{esc_title}</a></p>\n"
            "</body>\n"
            "</html>\n"
        )
    else:
        content = (
            "<!DOCTYPE html>\n"
            "<html lang=\"ja\">\n"
            "<head><meta charset=\"utf-8\"><title>Empty Slot</title></head>\n"
            "<body><p>Empty slot</p></body>\n"
            "</html>\n"
        )
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def main():
    playlists, total = parse_playlist_txt(TXT_PATH)

    # Write redirect HTML for all 1..MAX_SLOTS
    by_slot = {}
    for pl in playlists:
        for it in pl["items"]:
            by_slot[it["slot"]] = it

    for s in range(1, MAX_SLOTS + 1):
        it = by_slot.get(s)
        if it:
            write_redirect_html(s, it["title"], it["url"])
        else:
            write_redirect_html(s, "", "")

    jst = timezone(timedelta(hours=9))
    payload = {
        "version": 1,
        "updatedAt": datetime.now(jst).strftime("%Y-%m-%d %H:%M:%S+09:00"),
        "maxSlots": MAX_SLOTS,
        "totalItems": total,
        "playlists": playlists,
    }
    with open(JSON_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print(f"Built vizvid_playlist.json: playlists={len(playlists)}, totalItems={total}, htmlSlots={MAX_SLOTS}")


if __name__ == "__main__":
    main()
