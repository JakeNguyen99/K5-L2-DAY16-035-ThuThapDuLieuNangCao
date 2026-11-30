"""Dung kho cho De B: xe uu tien (cuu thuong / cuu hoa / canh sat) xuat hien tren duong.

Nguon (moi anh deu ghi nguon + giay phep rieng trong data_manifest.csv):
  * Open Images V7 test        -> role=pool : anh co box 'Ambulance' + anh am tinh (xe tai/van/buyt/xe con)
  * LVIS v1 val (anh COCO)     -> role=pool : anh co ambulance / fire_engine / police_cruiser + anh am tinh
  * Open Images V7 validation  -> role=dev  : chon cau mo ta / nguong CLIP, KHONG do ket qua tren dev
Moi tac gia Open Images chi xuat hien o MOT tap (pool hoac dev).

Chay lai:  python3 build_pool.py          (seed=16, tat dinh; xoa data/pool va data/dev truoc khi dung lai)
Ket qua:   data/{pool,dev}/<sample_id>.jpg   (KHONG chia se anh goc)
           data_manifest.csv
           data/hidden_labels.csv            (nhan an: chi de tuning tren dev / doi chieu khi kiem tay)
"""
import csv, hashlib, json, random, re, shutil, ssl, sys, urllib.request, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SEED = 16
TODAY = "2026-11-30"
CHECKED_BY = "TODO-ten-nguoi-kiem"
N_OI_NEG = {"test": 95, "validation": 30}
N_LVIS_NEG, LVIS_NEG_HARD_FRAC = 40, 0.8
HERE = Path(__file__).parent
CACHE = Path.home() / ".cache" / "day16_openimages"
OI = "https://storage.googleapis.com/openimages"
FILES = {
    "classes": f"{OI}/v7/oidv7-class-descriptions-boxable.csv",
    "validation-bbox": f"{OI}/v5/validation-annotations-bbox.csv",
    "test-bbox": f"{OI}/v5/test-annotations-bbox.csv",
    "validation-meta": f"{OI}/2018_04/validation/validation-images-with-rotation.csv",
    "test-meta": f"{OI}/2018_04/test/test-images-with-rotation.csv",
    "lvis": "https://dl.fbaipublicfiles.com/LVIS/lvis_v1_val.json.zip",
}
OI_ROLE = {"test": "pool", "validation": "dev"}
COCO_LICENSE = {1: ("CC BY-NC-SA 2.0", "https://creativecommons.org/licenses/by-nc-sa/2.0/"),
                2: ("CC BY-NC 2.0", "https://creativecommons.org/licenses/by-nc/2.0/"),
                3: ("CC BY-NC-ND 2.0", "https://creativecommons.org/licenses/by-nc-nd/2.0/"),
                4: ("CC BY 2.0", "https://creativecommons.org/licenses/by/2.0/"),
                5: ("CC BY-SA 2.0", "https://creativecommons.org/licenses/by-sa/2.0/"),
                6: ("CC BY-ND 2.0", "https://creativecommons.org/licenses/by-nd/2.0/"),
                7: ("No known copyright restrictions", "https://www.flickr.com/commons/usage/"),
                8: ("United States Government Work", "http://www.usa.gov/copyright.shtml")}
try:  # Python macOS thuong thieu chung chi goc -> dung certifi neu co
    import certifi
    SSL_CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    SSL_CTX = ssl.create_default_context()


def fetch_meta():
    CACHE.mkdir(parents=True, exist_ok=True)
    paths = {}
    for k, u in FILES.items():
        p = CACHE / u.rsplit("/", 1)[1]
        if not p.exists():
            print("tai", u)
            req = urllib.request.Request(u, headers={"User-Agent": "day16-lab/1.0"})
            p.write_bytes(urllib.request.urlopen(req, timeout=300, context=SSL_CTX).read())
        paths[k] = p
    return paths


# ---------------------------------------------------------------- Open Images
def author_key(m):
    return re.sub(r"\W+", "-", (m["Author"] or m["ImageID"]).strip().lower())[:40] or m["ImageID"]


def oi_select(paths, rng, banned_authors):
    cls = {r[1]: r[0] for r in csv.reader(open(paths["classes"], encoding="utf-8"))}
    big = {cls["Truck"], cls["Van"], cls["Bus"]}
    ok_rot = lambda m: m["Rotation"] in ("", "0.0")
    items, used = [], {}
    for split in ("test", "validation"):                      # pool truoc, dev sau
        labels, boxes = defaultdict(set), defaultdict(int)
        for r in csv.DictReader(open(paths[f"{split}-bbox"], encoding="utf-8")):
            labels[r["ImageID"]].add(r["LabelName"])
            if r["LabelName"] == cls["Ambulance"]:
                boxes[r["ImageID"]] += 1
        meta = {r["ImageID"]: r for r in csv.DictReader(open(paths[f"{split}-meta"], encoding="utf-8"))}
        free = lambda i: ok_rot(meta[i]) and author_key(meta[i]) not in used_other(split, used)
        pos = sorted(i for i in boxes if free(i))
        hard = sorted(i for i, l in labels.items() if l & big and cls["Ambulance"] not in l and free(i))
        car = sorted(i for i, l in labels.items() if cls["Car"] in l and not (l & big)
                     and cls["Ambulance"] not in l and free(i))
        n_hard = round(N_OI_NEG[split] * 0.8)
        picks = [(i, 1, "ambulance") for i in pos]
        picks += [(i, 0, "truck/van/bus") for i in rng.sample(hard, n_hard)]
        picks += [(i, 0, "car-only") for i in rng.sample(car, N_OI_NEG[split] - n_hard)]
        for i, y, kind in picks:
            m = meta[i]
            used[author_key(m)] = split
            items.append(dict(
                sample_id=f"oi-{i}", role=OI_ROLE[split], source_name=f"Open Images V7 ({split})",
                source_url=m["OriginalLandingURL"], source_version="V7; bbox v5 CSV; metadata 2018_04",
                item_id=i, license_ref=f'{m["License"]} | tac gia: {m["Author"]} | {m["AuthorProfileURL"]}',
                share="review", urls=[("thumbnail300k", m["Thumbnail300KURL"]), ("original", m["OriginalURL"])],
                group_id=f"oi-{author_key(m)}", y=y, kind=kind, n_boxes=boxes.get(i, 0), verified_absent=""))
    return items


def used_other(split, used):
    """Tac gia da dung o tap KHAC (de khong trung giua pool va dev)."""
    return {a for a, s in used.items() if s != split}


# ----------------------------------------------------------------------- LVIS
def lvis_select(paths, rng):
    with zipfile.ZipFile(paths["lvis"]) as z:
        d = json.load(z.open("lvis_v1_val.json"))
    cats = {c["id"]: c["name"] for c in d["categories"]}
    inv = {v: k for k, v in cats.items()}
    emerg = {inv[n]: n for n in ("ambulance", "fire_engine", "police_cruiser")}
    vehicles = {inv[n] for n in ("car_(automobile)", "truck", "bus_(vehicle)", "minivan", "pickup_truck", "jeep",
                                 "school_bus", "tow_truck", "garbage_truck", "trailer_truck")}
    big = {inv[n] for n in ("truck", "bus_(vehicle)", "minivan", "school_bus", "tow_truck", "garbage_truck",
                            "trailer_truck", "pickup_truck")}
    img = {i["id"]: i for i in d["images"]}
    ann, cnt = defaultdict(set), defaultdict(lambda: defaultdict(int))
    for a in d["annotations"]:
        ann[a["image_id"]].add(a["category_id"])
        cnt[a["image_id"]][a["category_id"]] += 1
    pos = sorted(i for i in ann if ann[i] & set(emerg))
    cand = sorted(i for i in img if ann[i] & vehicles and not ann[i] & set(emerg)
                  and not set(emerg) & set(img[i].get("not_exhaustive_category_ids", [])))
    hard = [i for i in cand if ann[i] & big]
    car = [i for i in cand if i not in set(hard)]
    n_hard = round(N_LVIS_NEG * LVIS_NEG_HARD_FRAC)
    picks = [(i, 1, "+".join(sorted(emerg[c] for c in ann[i] & set(emerg)))) for i in pos]
    picks += [(i, 0, "truck/bus/van") for i in rng.sample(hard, n_hard)]
    picks += [(i, 0, "car-only") for i in rng.sample(car, N_LVIS_NEG - n_hard)]
    items = []
    for i, y, kind in picks:
        im = img[i]
        name, url = COCO_LICENSE[im["license"]]
        nc_nd = im["license"] in (1, 2, 3, 6)
        va = bool(set(emerg) & set(im.get("neg_category_ids", []))) if y == 0 else ""
        items.append(dict(
            sample_id=f"lvis-{i:012d}", role="pool", source_name="LVIS v1 val (anh COCO 2017)",
            source_url=im["flickr_url"], source_version="LVIS v1.0 val; COCO 2017", item_id=str(i),
            license_ref=f"{name} {url} (giay phep anh COCO; nhan LVIS: CC BY 4.0)",
            share="no" if nc_nd else "review", urls=[("original", im["coco_url"])],
            group_id=f"coco-{i}", y=y, kind=kind,
            n_boxes=sum(cnt[i][c] for c in emerg) if y else 0, verified_absent=va))
    return items


# ------------------------------------------------------------------- tai + ghi
def download(item):
    d = HERE / "data" / ("pool" if item["role"] == "pool" else "dev")
    dst = d / f'{item["sample_id"]}.jpg'
    for tag, url in item["urls"]:
        if not url:
            continue
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "day16-lab/1.0"})
            dst.write_bytes(urllib.request.urlopen(req, timeout=30, context=SSL_CTX).read())
            return item, dst, tag
        except Exception:
            continue
    return item, None, None


def main():
    paths = fetch_meta()
    for sub in ("pool", "dev"):
        shutil.rmtree(HERE / "data" / sub, ignore_errors=True)
        (HERE / "data" / sub).mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    items = oi_select(paths, rng, set()) + lvis_select(paths, rng)
    with ThreadPoolExecutor(8) as ex:
        results = list(ex.map(download, items))
    cols = ["sample_id", "source_name", "source_url", "source_version", "source_item_id", "access_date",
            "license_ref", "rights_status", "approved_use", "rights_checked_on", "rights_checked_by",
            "share_allowed", "transformations", "checksum", "role", "group_id"]
    rows, hidden, failed = [], [], []
    for it, dst, tag in results:
        if dst is None:
            failed.append(it["sample_id"])
            continue
        rows.append(dict(
            sample_id=it["sample_id"], source_name=it["source_name"], source_url=it["source_url"],
            source_version=it["source_version"], source_item_id=it["item_id"], access_date=TODAY,
            license_ref=it["license_ref"], rights_status="allowed",
            approved_use="lab hoc tap phi thuong mai, ghi cong tac gia", rights_checked_on=TODAY,
            rights_checked_by=CHECKED_BY, share_allowed=it["share"],
            transformations="ban thumbnail 300K do Open Images tao (thu nho, giu ty le)" if tag == "thumbnail300k" else "none",
            checksum=hashlib.sha256(dst.read_bytes()).hexdigest(), role=it["role"], group_id=it["group_id"]))
        hidden.append(dict(sample_id=it["sample_id"], role=it["role"], label_has_priority_vehicle=it["y"],
                           kind=it["kind"], n_boxes=it["n_boxes"], lvis_verified_absent=it["verified_absent"]))
    with open(HERE / "data_manifest.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)
    with open(HERE / "data" / "hidden_labels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(hidden[0])); w.writeheader(); w.writerows(hidden)
    by = defaultdict(int)
    for r, h in zip(rows, hidden):
        by[(r["role"], h["label_has_priority_vehicle"])] += 1
    print("manifest:", dict(by), "| nhom:", len({r["group_id"] for r in rows}), "| tai loi:", len(failed))
    if failed:
        print("   ", failed)


if __name__ == "__main__":
    sys.exit(main())
