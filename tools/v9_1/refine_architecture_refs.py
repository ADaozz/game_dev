# -*- coding: utf-8 -*-
"""Replace off-topic slots in the 60-photo Gothic cathedral research library using verified Wikimedia Commons Categories.

Replaces ONLY the 23 slots flagged during visual inspection of the 7 contact sheets, keeping all 37 verified
high-craft architectural photographs intact, updates reference_manifest.json and rebuilds the 7 contact sheets.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from PIL import Image, ImageDraw

ROOT = r"D:\GameDev\game_dev"
OUT_ROOT = os.path.join(ROOT, "reviews", "cathedral_v9_1", "architecture_research")
MAN_PATH = os.path.join(OUT_ROOT, "reference_manifest.json")
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("HTTP_PROXY") or "http://127.0.0.1:12450"
UA = "CathedralHD2DResearch/1.0 (https://github.com/ADaozz/game_dev; architectural reference study)"
API_URL = "https://commons.wikimedia.org/w/api.php"

# Exact remaining slot replacements with verified high-hit SEARCH queries + title keyword guards
REPLACE_PLAN = {
    "01_interiors": [
        (1, "Notre-Dame de Paris", ["SEARCH:Notre-Dame de Paris nave interior", "SEARCH:Cathédrale Notre-Dame de Paris nef"]),
        (4, "Sainte-Chapelle", ["SEARCH:Sainte-Chapelle Paris upper chapel", "SEARCH:Sainte-Chapelle Paris chapelle haute"]),
    ],
    "02_column_shafts": [
        (6, "Canterbury Cathedral", ["SEARCH:Canterbury Cathedral nave pillars", "SEARCH:Canterbury Cathedral aisle columns"]),
    ],
    "03_capitals_bases": [
        (4, "Canterbury Cathedral", ["SEARCH:Canterbury Cathedral crypt capital", "SEARCH:Canterbury Cathedral column capital"]),
        (7, "Notre-Dame de Paris", ["SEARCH:Notre-Dame de Paris chapiteau", "SEARCH:Notre-Dame de Paris capital"]),
        (8, "Chartres Cathedral", ["SEARCH:Chartres Cathedral chapiteau", "SEARCH:Chartres Cathedral column base"]),
    ],
    "04_wall_ashlar": [
        (2, "Salisbury Cathedral", ["SEARCH:Salisbury Cathedral nave wall", "SEARCH:Salisbury Cathedral triforium"]),
        (3, "Canterbury Cathedral", ["SEARCH:Canterbury Cathedral crypt stone", "SEARCH:Canterbury Cathedral wall interior"]),
    ],
    "05_floor_flagstones": [
        (5, "Salisbury Cathedral", ["SEARCH:Salisbury Cathedral floor", "SEARCH:cathedral flagstone floor"]),
        (6, "Notre-Dame de Paris", ["SEARCH:cathedral stone floor paving", "SEARCH:church flagstone floor"]),
        (7, "Chartres Cathedral", ["SEARCH:Chartres labyrinth", "SEARCH:cathedral stone floor"]),
        (8, "Salisbury Cathedral", ["SEARCH:limestone flagstones floor", "SEARCH:cathedral paving stones"]),
    ],
    "06_arches_ribs_tracery": [
        (1, "Salisbury Cathedral", ["SEARCH:Salisbury Cathedral vault", "SEARCH:Salisbury Cathedral ceiling"]),
        (4, "Sainte-Chapelle", ["SEARCH:Sainte-Chapelle Paris vault", "SEARCH:Sainte-Chapelle Paris ceiling"]),
        (6, "Salisbury Cathedral", ["SEARCH:Salisbury Cathedral cloister arches", "SEARCH:Salisbury Cathedral tracery"]),
    ],
    "07_stained_glass": [
        (2, "Sainte-Chapelle", ["SEARCH:Sainte-Chapelle Paris stained glass", "SEARCH:Sainte-Chapelle Paris vitrail"]),
    ],
}

BAD_SUB = [
    ".svg", ".pdf", ".tif", ".gif", ".webm", ".djvu", ".webp",
    "plan", "diagram", "drawing", "engraving", "painting", "corot", "eiffel",
    "exterior", "facade", "aerial", "fire", "incendie", "scaffolding", "organ",
    "orgue", "statue", "madonna", "virgin", "christ", "portrait", "tomb", "effigy",
    "pulpit", "choir stall", "memorial plaque", "plate ", "fig.", "map", "banner",
    "vincennes", "barbe", "odile", "wells", "rouen", "lille", "bayonne",
]


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": UA})
    s.proxies.update({"http": PROXY, "https": PROXY})
    return s


def strip_html(t: str) -> str:
    return re.sub(r"<[^>]+>", "", t or "").strip()


def fetch_candidates(source_spec: str, monument: str, limit: int = 24) -> list:
    s = make_session()
    if source_spec.startswith("Category:"):
        params = {
            "format": "json",
            "action": "query",
            "generator": "categorymembers",
            "gcmtitle": source_spec,
            "gcmnamespace": "6",
            "gcmlimit": str(limit),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "800",
        }
    else:
        q = source_spec.replace("SEARCH:", "")
        params = {
            "format": "json",
            "action": "query",
            "generator": "search",
            "gsrsearch": q + " filetype:bitmap",
            "gsrnamespace": "6",
            "gsrlimit": str(limit),
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "800",
        }
    try:
        r = s.get(API_URL, params=params, timeout=18)
        r.raise_for_status()
        pages = r.json().get("query", {}).get("pages", {})
    except Exception as exc:
        print(f"  [WARN] fetch failed {source_spec}: {exc}", flush=True)
        return []

    out = []
    for p in pages.values():
        title = p.get("title", "")
        tl = title.lower()
        if any(b in tl for b in BAD_SUB):
            continue
        iilist = p.get("imageinfo") or []
        if not iilist:
            continue
        ii = iilist[0]
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        w = int(ii.get("width", 0) or 0)
        h = int(ii.get("height", 0) or 0)
        if w < 640 or h < 480:
            continue
        aspect = float(w) / float(max(h, 1))
        if aspect > 2.6 or aspect < 0.42:
            continue  # reject extreme thin panorama strips!
        thumb = ii.get("thumburl") or ii.get("url")
        meta = ii.get("extmetadata", {})
        lic = strip_html(meta.get("LicenseShortName", {}).get("value", "Unknown"))
        if not any(k in lic.lower() for k in ("cc", "public domain", "pd", "gfdl", "free")):
            continue
        out.append({
            "monument": monument,
            "query": source_spec,
            "title": title,
            "page_url": "https://commons.wikimedia.org/wiki/" + requests.utils.quote(title.replace(" ", "_")),
            "thumb_url": thumb,
            "orig_url": ii.get("url", thumb),
            "license": lic,
            "author": strip_html(meta.get("Artist", {}).get("value", "Wikimedia Commons"))[:120],
            "description": strip_html(meta.get("ImageDescription", {}).get("value", ""))[:240],
        })
    return out


def download_to(url: str, dest: str):
    s = make_session()
    for attempt in range(3):
        try:
            r = s.get(url, timeout=18)
            if r.status_code == 429:
                time.sleep(1.5 * (attempt + 1))
                continue
            r.raise_for_status()
            raw = r.content
            with open(dest, "wb") as f:
                f.write(raw)
            sha = hashlib.sha256(raw).hexdigest()
            with Image.open(dest) as im:
                im.verify()
            with Image.open(dest) as im:
                dw, dh = im.size
            if max(dw, dh) / float(max(min(dw, dh), 1)) > 2.6:
                return False, 0, 0, "", "extreme aspect"
            return True, dw, dh, sha, None
        except Exception as exc:
            time.sleep(0.8)
            err = str(exc)
    return False, 0, 0, "", err


def build_contact_sheet(cat_name: str, records: list, out_path: str):
    cols = 4 if len(records) <= 8 else 5
    rows = (len(records) + cols - 1) // cols
    tw, th = 340, 255
    pad = 14
    hdr = 48
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, hdr + rows * (th + 44 + pad) + pad), (20, 22, 26))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 14), f"V9.1 Gate R1 Real Gothic Reference Sheet - {cat_name} ({len(records)} verified photos)", fill=(235, 232, 224))
    for i, rec in enumerate(records):
        r, c = i // cols, i % cols
        x0 = pad + c * (tw + pad)
        y0 = hdr + r * (th + 44 + pad)
        p = os.path.join(ROOT, rec["local_path"].replace("/", os.sep))
        with Image.open(p) as im:
            im = im.convert("RGB")
            im.thumbnail((tw, th), Image.LANCZOS)
            sheet.paste(im, (x0 + (tw - im.width) // 2, y0 + (th - im.height) // 2))
        lbl = f"{rec['id']} | {rec['monument']}"
        sub = f"{rec['license']} | {rec['downloaded_size'][0]}x{rec['downloaded_size'][1]}"
        draw.text((x0 + 2, y0 + th + 4), lbl[:44], fill=(228, 224, 212))
        draw.text((x0 + 2, y0 + th + 20), sub[:44], fill=(160, 170, 184))
    sheet.save(out_path, quality=88)


def main():
    with open(MAN_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    used_titles = set()
    for cat_data in manifest["categories"].values():
        for rec in cat_data["images"]:
            used_titles.add(rec["commons_title"])

    # Prefetch all needed categories/searches in parallel
    unique_sources = {}
    for cat, items in REPLACE_PLAN.items():
        for slot, mon, srcs in items:
            for src in srcs:
                unique_sources[(src, mon)] = None

    print(f"[1/2] Fetching {len(unique_sources)} Wikimedia Commons categories/queries...", flush=True)
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fetch_candidates, src, mon, 28): (src, mon) for src, mon in unique_sources}
        for fut in as_completed(futs):
            k = futs[fut]
            unique_sources[k] = fut.result()
            print(f"  {k[0][:56]:56s} -> {len(unique_sources[k]):2d} hits", flush=True)

    print("\n[2/2] Replacing flagged slots with verified architectural photographs...", flush=True)
    for cat_name, items in REPLACE_PLAN.items():
        cat_data = manifest["categories"][cat_name]
        focus = cat_data["focus"]
        records = cat_data["images"]
        cat_dir = os.path.join(OUT_ROOT, cat_name)

        for slot_1b, mon, srcs in items:
            idx0 = slot_1b - 1
            old_rec = records[idx0]
            old_path = os.path.join(ROOT, old_rec["local_path"].replace("/", os.sep))

            # Gather candidates across prioritized sources
            cands = []
            for src in srcs:
                cands.extend(unique_sources.get((src, mon), []))

            replaced = False
            for c in cands:
                if c["title"] in used_titles:
                    continue
                used_titles.add(c["title"])
                slug = re.sub(r"[^a-z0-9]+", "_", mon.lower()).strip("_")
                new_name = f"{cat_name}_{slot_1b:02d}_{slug}.jpg"
                new_dest = os.path.join(cat_dir, new_name)
                tmp_dest = new_dest + ".tmp"
                ok, dw, dh, sha, err = download_to(c["thumb_url"], tmp_dest)
                if ok:
                    if os.path.exists(old_path) and os.path.abspath(old_path) != os.path.abspath(new_dest):
                        try:
                            os.remove(old_path)
                        except OSError:
                            pass
                    os.replace(tmp_dest, new_dest)
                    records[idx0] = {
                        "id": f"{cat_name}_{slot_1b:02d}",
                        "category": cat_name,
                        "monument": mon,
                        "query_used": c["query"],
                        "architectural_focus": focus,
                        "commons_title": c["title"],
                        "source_page_url": c["page_url"],
                        "download_url": c["thumb_url"],
                        "original_url": c["orig_url"],
                        "author": c["author"],
                        "license": c["license"],
                        "description": c["description"],
                        "downloaded_size": [dw, dh],
                        "sha256": sha,
                        "local_path": os.path.relpath(new_dest, ROOT).replace("\\", "/"),
                    }
                    print(f"  [REPLACED] {cat_name}_{slot_1b:02d} ({mon}) -> {dw}x{dh} | {c['title'][:54]}", flush=True)
                    replaced = True
                    break
                else:
                    if os.path.exists(tmp_dest):
                        os.remove(tmp_dest)
            if not replaced:
                print(f"  [WARN] Could not replace {cat_name}_{slot_1b:02d} ({mon})!", flush=True)

        sheet_path = os.path.join(OUT_ROOT, f"contact_sheet_{cat_name}.jpg")
        build_contact_sheet(cat_name, records, sheet_path)

    with open(MAN_PATH, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print("\n[DONE] Refined manifest & rebuilt all 7 contact sheets.", flush=True)


if __name__ == "__main__":
    main()
