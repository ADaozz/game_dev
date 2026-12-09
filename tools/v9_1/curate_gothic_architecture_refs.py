# -*- coding: utf-8 -*-
"""Fast parallel curator for 60 verified, license-tracked real European Gothic cathedral photographs.

Target monuments (V9.1 Gate R1):
  1. Notre-Dame de Paris
  2. Chartres Cathedral
  3. Salisbury Cathedral
  4. Canterbury Cathedral
  5. Sainte-Chapelle

Uses HTTP Keep-Alive (requests.Session) + polite 6-worker concurrency over proxy http://127.0.0.1:12450,
downloads verified Wikimedia Commons 800-960px architectural photographs across all 7 required categories
(8 + 10 + 8 + 8 + 10 + 8 + 8 = 60 images), saves full provenance + license + SHA-256 to
reference_manifest.json, and builds 7 visual contact sheets.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import requests
from PIL import Image, ImageDraw

ROOT = r"D:\GameDev\game_dev"
OUT_ROOT = os.path.join(ROOT, "reviews", "cathedral_v9_1", "architecture_research")
PROXY = os.environ.get("HTTPS_PROXY") or os.environ.get("HTTP_PROXY") or "http://127.0.0.1:12450"
UA = "CathedralHD2DResearch/1.0 (https://github.com/ADaozz/game_dev; architectural reference study)"
API_URL = "https://commons.wikimedia.org/w/api.php"

CATEGORY_SPECS = [
    (
        "01_interiors",
        8,
        "Full Gothic cathedral interior proportions, nave elevation, spatial rhythm, verticality, lighting hierarchy",
        [
            ("Chartres Cathedral", "Chartres Cathedral nave"),
            ("Notre-Dame de Paris", "Notre-Dame de Paris nave"),
            ("Salisbury Cathedral", "Salisbury Cathedral nave"),
            ("Canterbury Cathedral", "Canterbury Cathedral nave"),
            ("Sainte-Chapelle", "Sainte-Chapelle interior"),
        ],
    ),
    (
        "02_column_shafts",
        10,
        "Compound piers (pilier cantonne), monolithic/drummed dressed limestone cores, engaged shafts, horizontal joints",
        [
            ("Chartres Cathedral", "Chartres Cathedral pillar"),
            ("Chartres Cathedral", "Chartres Cathedral column"),
            ("Salisbury Cathedral", "Salisbury Cathedral Purbeck"),
            ("Salisbury Cathedral", "Salisbury Cathedral pillars"),
            ("Notre-Dame de Paris", "Notre-Dame de Paris pillars"),
            ("Canterbury Cathedral", "Canterbury Cathedral pillars"),
            ("Canterbury Cathedral", "Canterbury Cathedral columns"),
        ],
    ),
    (
        "03_capitals_bases",
        8,
        "Sculpted medieval limestone foliate capitals, crockets, abacus, stepped moulded plinths, attic water-holding bases",
        [
            ("Notre-Dame de Paris", "Notre-Dame de Paris capital"),
            ("Notre-Dame de Paris", "Notre-Dame de Paris chapiteau"),
            ("Chartres Cathedral", "Chartres Cathedral capital"),
            ("Chartres Cathedral", "Chartres Cathedral chapiteau"),
            ("Canterbury Cathedral", "Canterbury Cathedral capital"),
            ("Salisbury Cathedral", "Salisbury Cathedral column"),
            ("Sainte-Chapelle", "Sainte-Chapelle column"),
        ],
    ),
    (
        "04_wall_ashlar",
        8,
        "Dressed medieval ashlar limestone courses, varied block lengths, narrow shallow lime-mortar joints, quiet stone planes",
        [
            ("Notre-Dame de Paris", "Notre-Dame de Paris triforium"),
            ("Chartres Cathedral", "Chartres Cathedral triforium"),
            ("Chartres Cathedral", "Chartres Cathedral ambulatory"),
            ("Salisbury Cathedral", "Salisbury Cathedral cloister"),
            ("Canterbury Cathedral", "Canterbury Cathedral cloister"),
            ("Salisbury Cathedral", "Salisbury Cathedral triforium"),
            ("Canterbury Cathedral", "Canterbury Cathedral crypt"),
        ],
    ),
    (
        "05_floor_flagstones",
        10,
        "Centuries-worn limestone flagstones, staggered rectangular slabs, ledger stones, pilgrim wear, aisle/nave paving",
        [
            ("Chartres Cathedral", "Chartres Cathedral labyrinth"),
            ("Chartres Cathedral", "Chartres Cathedral floor"),
            ("Salisbury Cathedral", "Salisbury Cathedral floor"),
            ("Canterbury Cathedral", "Canterbury Cathedral floor"),
            ("Canterbury Cathedral", "Canterbury Cathedral pavement"),
            ("Notre-Dame de Paris", "Notre-Dame de Paris floor"),
            ("Salisbury Cathedral", "Salisbury Cathedral nave floor"),
            ("Sainte-Chapelle", "Sainte-Chapelle floor"),
        ],
    ),
    (
        "06_arches_ribs_tracery",
        8,
        "Pointed Gothic archivolts, ribbed quadripartite vaults, chamfered ribs, stone mullions, bar tracery, oculi",
        [
            ("Chartres Cathedral", "Chartres Cathedral vault"),
            ("Notre-Dame de Paris", "Notre-Dame de Paris vault"),
            ("Salisbury Cathedral", "Salisbury Cathedral vault"),
            ("Canterbury Cathedral", "Canterbury Cathedral vault"),
            ("Sainte-Chapelle", "Sainte-Chapelle vault"),
            ("Salisbury Cathedral", "Salisbury Cathedral arches"),
            ("Canterbury Cathedral", "Canterbury Cathedral arches"),
        ],
    ),
    (
        "07_stained_glass",
        8,
        "High Gothic lancets, deep stone window embrasures, mullions, lead cames, narrative stained glass, transmitted light",
        [
            ("Sainte-Chapelle", "Sainte-Chapelle stained glass"),
            ("Sainte-Chapelle", "Sainte-Chapelle vitraux"),
            ("Chartres Cathedral", "Chartres Cathedral stained glass"),
            ("Chartres Cathedral", "Chartres Cathedral lancet"),
            ("Notre-Dame de Paris", "Notre-Dame de Paris stained glass"),
            ("Canterbury Cathedral", "Canterbury Cathedral stained glass"),
            ("Salisbury Cathedral", "Salisbury Cathedral stained glass"),
        ],
    ),
]

BAD_TITLE_SUBSTRINGS = [
    ".svg", ".pdf", ".tif", ".tiff", ".gif", ".webm", ".ogv", ".djvu", ".webp",
    "plan", "groundplan", "blueprint", "diagram", "map", "engraving", "drawing",
    "sketch", "logo", "coat of arms", "stamp", "coin", "seal", "painting",
    "postcard", "poster", "portrait", "bust of", "book", "page", "manuscript",
    "exterior", "west front", "aerial", "skyline", "street", "river",
    "seine", "fire", "incendie", "scaffolding", "crane", "model", "maquette",
    "organ", "orgue", "bell", "cloche", "gargoyle", "chimera", "rooftop", "roof",
    "tomb effigy", "altarpiece painting", "choir stalls", "pulpit", "memorial plaque",
]


def make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": UA})
    s.proxies.update({"http": PROXY, "https": PROXY})
    return s


def strip_html(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text or "").strip()


def search_commons(monument: str, query: str, limit: int = 24):
    s = make_session()
    params = {
        "format": "json",
        "action": "query",
        "generator": "search",
        "gsrsearch": query + " filetype:bitmap",
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "800",
    }
    for attempt in range(3):
        try:
            r = s.get(API_URL, params=params, timeout=18)
            r.raise_for_status()
            data = r.json()
            pages = data.get("query", {}).get("pages", {})
            items = []
            for p in pages.values():
                title = p.get("title", "")
                tl = title.lower()
                if any(bad in tl for bad in BAD_TITLE_SUBSTRINGS):
                    continue
                iilist = p.get("imageinfo") or []
                if not iilist:
                    continue
                ii = iilist[0]
                mime = ii.get("mime", "")
                if mime not in ("image/jpeg", "image/png"):
                    continue
                w = int(ii.get("width", 0) or 0)
                h = int(ii.get("height", 0) or 0)
                if w < 640 or h < 480:
                    continue
                thumb = ii.get("thumburl") or ii.get("url")
                if not thumb:
                    continue
                meta = ii.get("extmetadata", {})
                lic = strip_html(meta.get("LicenseShortName", {}).get("value", "Unknown"))
                author = strip_html(meta.get("Artist", {}).get("value", "Wikimedia Commons contributor"))
                desc = strip_html(meta.get("ImageDescription", {}).get("value", ""))[:240]
                if not any(k in lic.lower() for k in ("cc", "public domain", "pd", "gfdl", "free")):
                    continue
                items.append({
                    "index": int(p.get("index", 999)),
                    "monument": monument,
                    "query": query,
                    "title": title,
                    "page_url": "https://commons.wikimedia.org/wiki/" + requests.utils.quote(title.replace(" ", "_")),
                    "thumb_url": thumb,
                    "orig_url": ii.get("url", thumb),
                    "orig_width": w,
                    "orig_height": h,
                    "license": lic,
                    "author": author[:120],
                    "description": desc,
                })
            items.sort(key=lambda x: x["index"])
            return monument, query, items
        except Exception as exc:
            if attempt == 2:
                print(f"  [WARN] search failed '{query}': {exc}", flush=True)
                return monument, query, []
            time.sleep(1.0 * (attempt + 1))
    return monument, query, []


def download_one(task: dict):
    s = make_session()
    dest = task["dest"]
    urls = [task["thumb_url"]]
    if task["orig_url"] != task["thumb_url"] and task["orig_width"] <= 2400:
        urls.append(task["orig_url"])
    last_err = None
    for url in urls:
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
                return True, dw, dh, sha, url, None
            except Exception as exc:
                last_err = str(exc)
                time.sleep(0.8 * (attempt + 1))
    return False, 0, 0, "", "", last_err


def build_contact_sheet(cat_name: str, records: list, out_path: str):
    if not records:
        return
    cols = 4 if len(records) <= 8 else 5
    rows = (len(records) + cols - 1) // cols
    tw, th = 340, 255
    pad = 14
    hdr = 48
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, hdr + rows * (th + 44 + pad) + pad), (20, 22, 26))
    draw = ImageDraw.Draw(sheet)
    draw.text((pad, 14), f"V9.1 Gate R1 Real Gothic Reference Sheet — {cat_name} ({len(records)} photos)", fill=(235, 232, 224))
    for i, rec in enumerate(records):
        r = i // cols
        c = i % cols
        x0 = pad + c * (tw + pad)
        y0 = hdr + r * (th + 44 + pad)
        p = os.path.join(ROOT, rec["local_path"].replace("/", os.sep))
        try:
            with Image.open(p) as im:
                im = im.convert("RGB")
                im.thumbnail((tw, th), Image.LANCZOS)
                ox = x0 + (tw - im.width) // 2
                oy = y0 + (th - im.height) // 2
                sheet.paste(im, (ox, oy))
        except Exception as exc:
            draw.rectangle([x0, y0, x0 + tw, y0 + th], outline=(220, 60, 60))
            draw.text((x0 + 8, y0 + 8), str(exc)[:38], fill=(240, 100, 100))
        lbl = f"{rec['id']} | {rec['monument']}"
        sub = f"{rec['license']} | {rec['downloaded_size'][0]}x{rec['downloaded_size'][1]}"
        draw.text((x0 + 2, y0 + th + 4), lbl[:44], fill=(228, 224, 212))
        draw.text((x0 + 2, y0 + th + 20), sub[:44], fill=(160, 170, 184))
    sheet.save(out_path, quality=88)


def main():
    t0 = time.time()
    os.makedirs(OUT_ROOT, exist_ok=True)

    # 1. Parallel search queries across all 7 categories (29 API calls -> ~5-8s)
    print("[1/3] Querying Wikimedia Commons architectural index...", flush=True)
    search_jobs = []
    for cat_name, target_n, focus, queries in CATEGORY_SPECS:
        for monument, q in queries:
            search_jobs.append((cat_name, monument, q))

    pools_by_cat = {c[0]: [] for c in CATEGORY_SPECS}
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(search_commons, m, q, 24): (cn, m, q) for cn, m, q in search_jobs}
        for fut in as_completed(futs):
            cn, m, q = futs[fut]
            _, _, items = fut.result()
            pools_by_cat[cn].append((m, q, items))
            print(f"  {cn:22s} | {m:20s} -> {len(items):2d} candidates", flush=True)

    # 2. Select balanced unique round-robin candidate pool (select extra backups in case any fails!)
    print("\n[2/3] Selecting & downloading 60 unique photographs in parallel...", flush=True)
    used_titles = set()
    manifest = {
        "schema_version": "cathedral_v9_1_architecture_reference_manifest_v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_policy": "Wikimedia Commons open-licensed architectural photography for research & reference-guided study ONLY (never copied directly into textures).",
        "total_images": 0,
        "categories": {},
    }

    for cat_name, target_n, focus, queries in CATEGORY_SPECS:
        cat_dir = os.path.join(OUT_ROOT, cat_name)
        os.makedirs(cat_dir, exist_ok=True)
        for old_f in os.listdir(cat_dir):
            try:
                os.remove(os.path.join(cat_dir, old_f))
            except OSError:
                pass

        # Order pools stably matching queries list
        q_order = {(m, q): idx for idx, (m, q) in enumerate(queries)}
        pools = sorted(pools_by_cat[cat_name], key=lambda x: q_order.get((x[0], x[1]), 99))
        cursors = [0] * len(pools)

        # Build ordered candidate list of up to target_n + 8 backups
        ordered_cands = []
        while len(ordered_cands) < target_n + 8:
            progressed = False
            for pi, (monument, q, hits) in enumerate(pools):
                while cursors[pi] < len(hits):
                    h = hits[cursors[pi]]
                    cursors[pi] += 1
                    if h["title"] in used_titles:
                        continue
                    used_titles.add(h["title"])
                    ordered_cands.append(h)
                    progressed = True
                    break
            if not progressed:
                break

        # Download in batches of 6 until we have target_n verified images
        cat_records = []
        cand_idx = 0
        while len(cat_records) < target_n and cand_idx < len(ordered_cands):
            need = target_n - len(cat_records)
            batch = ordered_cands[cand_idx: cand_idx + max(need, 4)]
            cand_idx += len(batch)
            tasks = []
            for h in batch:
                slug = re.sub(r"[^a-z0-9]+", "_", h["monument"].lower()).strip("_")
                tmp_name = f"tmp_{hashlib.md5(h['title'].encode('utf-8')).hexdigest()[:8]}_{slug}.jpg"
                tasks.append({**h, "dest": os.path.join(cat_dir, tmp_name)})

            with ThreadPoolExecutor(max_workers=6) as ex:
                futs = {ex.submit(download_one, t): t for t in tasks}
                for fut in as_completed(futs):
                    t = futs[fut]
                    ok, dw, dh, sha, used_url, err = fut.result()
                    if ok and len(cat_records) < target_n:
                        idx = len(cat_records) + 1
                        slug = re.sub(r"[^a-z0-9]+", "_", t["monument"].lower()).strip("_")
                        final_name = f"{cat_name}_{idx:02d}_{slug}.jpg"
                        final_dest = os.path.join(cat_dir, final_name)
                        os.replace(t["dest"], final_dest)
                        cat_records.append({
                            "id": f"{cat_name}_{idx:02d}",
                            "category": cat_name,
                            "monument": t["monument"],
                            "query_used": t["query"],
                            "architectural_focus": focus,
                            "commons_title": t["title"],
                            "source_page_url": t["page_url"],
                            "download_url": used_url,
                            "original_url": t["orig_url"],
                            "author": t["author"],
                            "license": t["license"],
                            "description": t["description"],
                            "downloaded_size": [dw, dh],
                            "sha256": sha,
                            "local_path": os.path.relpath(final_dest, ROOT).replace("\\", "/"),
                        })
                        print(f"  [{cat_name} {idx:02d}/{target_n}] {t['monument']:20s} | {dw}x{dh} | {t['license']:14s} | {t['title'][:46]}", flush=True)
                    else:
                        if os.path.exists(t["dest"]):
                            try:
                                os.remove(t["dest"])
                            except OSError:
                                pass
                        if not ok:
                            print(f"  [SKIP] {t['title'][:42]}: {err}", flush=True)

        sheet_path = os.path.join(OUT_ROOT, f"contact_sheet_{cat_name}.jpg")
        build_contact_sheet(cat_name, cat_records, sheet_path)
        manifest["categories"][cat_name] = {
            "target_count": target_n,
            "actual_count": len(cat_records),
            "focus": focus,
            "contact_sheet": os.path.relpath(sheet_path, ROOT).replace("\\", "/"),
            "images": cat_records,
        }
        manifest["total_images"] += len(cat_records)

    man_path = os.path.join(OUT_ROOT, "reference_manifest.json")
    with open(man_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"\n[3/3] DONE in {time.time() - t0:.1f}s | Curated {manifest['total_images']} / 60 real Gothic photos -> {man_path}", flush=True)


if __name__ == "__main__":
    main()
