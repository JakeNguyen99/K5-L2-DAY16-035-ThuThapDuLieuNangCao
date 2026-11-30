"""De B - Cach C (tuy chon): CLIP + dem xe bang detector COCO (SSDlite). Hai bien the:

  C1 = P3 (cau mo ta da khoa cua cach B) + dem xe   -> do rieng dong gop cua buoc dem xe (so voi B)
  C2 = cau mo ta moi (3 cau duong theo loai xe, 6 cau doi chung) + dem xe
       LUU Y: cau cua C2 duoc viet SAU khi xem loi cua B tren pool -> ket qua C2 la KHAM PHA, co the lac quan.

Khong sua run_experiment.py, khong doc nhan goc khi chon anh (detector va CLIP chi nhin anh).
Thu tu (moi buoc mot commit):
  python run_c.py detect                 # dem xe tren dev + pool -> evidence/c_counts.csv; in kiem tra tren dev
  python run_c.py freeze                 # khoa tham so C1, C2 -> evidence/config_frozen_C.json  (commit "Khoa cau hinh C")
  python run_c.py select                 # chon 20 anh moi bien the -> evidence/selected_C.csv, review_C_pack.zip (chi anh CHUA cham)
  (2 nguoi cham mu review/review_C.html, moi nguoi tai verifications_C.csv)
  python run_c.py merge a.csv b.csv --out review/verifications_C.csv [--resolved r.csv]
  python run_c.py score                  # precision@20 cua A, B, C1, C2 -> evidence/results_C.json
--dry-run: diem/so xe gia lap, ghi vao dry_run/ (khong phai ket qua).
"""
import argparse, csv, hashlib, json, sys
from pathlib import Path

import run_experiment as rx

HERE = rx.HERE
K = rx.K

# ---- Tham so detector: mac dinh theo KE_HOACH_NHOM muc 11, KHONG chinh theo dev (dev chi co vai anh S)
DET_MODEL = "ssdlite320_mobilenet_v3_large (torchvision, COCO)"
DET_CONF = 0.5          # do tin cay toi thieu cua moi hop
DET_MIN_W = 0.04        # hop rong >= 4% chieu rong anh
MIN_TOTAL = 3           # >= 3 phuong tien COCO (xe uu tien thuong bi dem la car/truck -> 1 xe uu tien + 2 xe khac)
VEH_CLASSES = ("bicycle", "car", "motorcycle", "bus", "truck")

# ---- C2: cau mo ta moi (viet sau khi xem loi cua B -> ghi ro trong config va bao cao)
C2_POS = ["a photo of an ambulance driving on a busy street among other cars",
          "a photo of a fire truck on a road in traffic with other cars",
          "a photo of a police car on a city street surrounded by other vehicles"]
C2_NEG = ["a close-up photo of a single ambulance",
          "an emergency vehicle parked at a station or parking lot",
          "emergency vehicles on display at a show or museum",
          "a toy or model of an emergency vehicle",
          "city traffic with only ordinary cars",
          "a white van or delivery truck in traffic"]

METHODS = {"C1": "C1_p3_dem_xe", "C2": "C2_cau_moi_dem_xe"}


def outdir(a):
    return HERE / ("dry_run" if a.dry_run else "evidence")


def rows_all():
    return rx.manifest("dev") + rx.manifest("pool")


def h01(s, tag):
    return int(hashlib.sha256((tag + s).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF


# ----------------------------------------------------------------------------- detect
def count_vehicles(rows):
    """{sample_id: {lop: so hop}} - chi nhin anh, khong doc nhan."""
    import torch
    from PIL import Image
    from torchvision.models.detection import ssdlite320_mobilenet_v3_large, SSDLite320_MobileNet_V3_Large_Weights
    w = SSDLite320_MobileNet_V3_Large_Weights.DEFAULT
    model = ssdlite320_mobilenet_v3_large(weights=w).eval()
    cats = w.meta["categories"]
    prep = w.transforms()
    out = {}
    with torch.no_grad():
        for i, r in enumerate(rows, 1):
            img = Image.open(rx.img_path(r)).convert("RGB")
            det = model([prep(img)])[0]
            c = {k: 0 for k in VEH_CLASSES}
            for box, lab, sc in zip(det["boxes"], det["labels"], det["scores"]):
                name = cats[int(lab)]
                if name in c and float(sc) >= DET_CONF and float(box[2] - box[0]) >= DET_MIN_W * img.width:
                    c[name] += 1
            out[r["sample_id"]] = c
            if i % 50 == 0:
                print(f"  da dem {i}/{len(rows)} anh")
    return out


def fake_counts(rows):
    return {r["sample_id"]: {k: int(h01(r["sample_id"], k) * 3) for k in VEH_CLASSES} for r in rows}


def cmd_detect(a):
    rows = rows_all()
    cnt = fake_counts(rows) if a.dry_run else count_vehicles(rows)
    out = outdir(a); out.mkdir(exist_ok=True)
    with open(out / "c_counts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["sample_id", "role", "n_vehicles", *VEH_CLASSES])
        for r in rows:
            c = cnt[r["sample_id"]]
            w.writerow([r["sample_id"], r["role"], sum(c.values()), *[c[k] for k in VEH_CLASSES]])
    print(f"Da ghi {out/'c_counts.csv'} ({len(rows)} anh). Tham so: conf>={DET_CONF}, hop>={DET_MIN_W:.0%} chieu rong.")
    # Kiem tra tren DEV (duoc phep xem nhan dev). KHONG dung de doi nguong.
    p = HERE / "data" / "dev_labels_S.csv"
    if p.exists():
        lab = {r["sample_id"]: r["verified"].strip().lower() == "true" for r in rx.read_csv(p)}
        dev = [r["sample_id"] for r in rows if r["role"] == "dev"]
        for want, name in ((True, "dung S"), (False, "sai S")):
            ids = [s for s in dev if lab.get(s) == want]
            ok = sum(sum(cnt[s].values()) >= MIN_TOTAL for s in ids)
            print(f"  DEV {name}: {ok}/{len(ids)} anh co >= {MIN_TOTAL} xe theo detector")
        print("  (chi de biet detector dem dung co nao; KHONG chinh nguong theo dev)")
    pool = [r["sample_id"] for r in rows if r["role"] == "pool"]
    print(f"  POOL: {sum(sum(cnt[s].values()) >= MIN_TOTAL for s in pool)}/{len(pool)} anh qua bo loc >= {MIN_TOTAL} xe")


# ----------------------------------------------------------------------------- freeze
def cmd_freeze(a):
    out = outdir(a)
    fz = out / "config_frozen_C.json"
    if fz.exists() and not a.dry_run:
        sys.exit(f"{fz} da ton tai (da khoa). Khong ghi de.")
    if not (out / "c_counts.csv").exists():
        sys.exit("Chua co c_counts.csv: chay `detect` truoc.")
    b = json.loads((HERE / "evidence" / "config_frozen.json").read_text(encoding="utf-8"))
    cfg = {"note": "CHOT TRUOC KHI CHON ANH CUA C. Khong sua sau khi chay `run_c.py select`.",
           "model": rx.MODEL, "pretrained": rx.PRETRAINED, "k": K,
           "detector": {"model": DET_MODEL, "conf": DET_CONF, "min_box_width_frac": DET_MIN_W,
                        "classes": list(VEH_CLASSES), "min_total": MIN_TOTAL,
                        "source": "mac dinh theo KE_HOACH_NHOM muc 11, khong chinh theo dev"},
           "rule": "diem = diem CLIP neu so xe >= min_total, nguoc lai xep sau tat ca anh qua loc (theo diem CLIP)",
           "C1": {"method": METHODS["C1"], "positive_prompts": [b["positive_prompt"]],
                  "negative_prompts": b["negative_prompts"], "from": "cau P3 da khoa cua cach B (b79a6bb)"},
           "C2": {"method": METHODS["C2"], "positive_prompts": C2_POS, "negative_prompts": C2_NEG,
                  "score": "tong xac suat cua cac cau duong (softmax tren cau duong + doi chung)",
                  "caveat": "Cau C2 viet SAU khi xem loi cua B tren pool (thieu xe khac, khong tren duong, "
                            "chi co xe cuu thuong). Ket qua C2 la KHAM PHA, co the lac quan; can kiem lai tren dev moi."},
           "dry_run": a.dry_run}
    out.mkdir(exist_ok=True)
    fz.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Da khoa", fz, "-> commit rieng 'Khoa cau hinh C' TRUOC khi chay select.")


# ----------------------------------------------------------------------------- select
def clip_multi(rows, sets):
    """{ten: [diem]}: moi bo (cac cau duong, cac cau doi chung) -> tong xac suat cau duong."""
    import torch, open_clip
    from PIL import Image
    torch.manual_seed(0)
    model, _, preprocess = open_clip.create_model_and_transforms(rx.MODEL, pretrained=rx.PRETRAINED)
    tok = open_clip.get_tokenizer(rx.MODEL)
    model.eval()
    feats = []
    with torch.no_grad():
        for i in range(0, len(rows), 32):
            batch = torch.stack([preprocess(Image.open(rx.img_path(r)).convert("RGB")) for r in rows[i:i + 32]])
            f = model.encode_image(batch)
            feats.append(f / f.norm(dim=-1, keepdim=True))
        feats = torch.cat(feats)
        out = {}
        for name, (pos, neg) in sets.items():
            t = model.encode_text(tok(pos + neg))
            t = t / t.norm(dim=-1, keepdim=True)
            out[name] = (100.0 * feats @ t.T).softmax(dim=-1)[:, :len(pos)].sum(dim=-1).tolist()
    return out


def cmd_select(a):
    out = outdir(a)
    fz = out / "config_frozen_C.json"
    if not fz.exists():
        sys.exit("Chua khoa: chay `freeze` va commit truoc.")
    cfg = json.loads(fz.read_text(encoding="utf-8"))
    pool = rx.manifest("pool")
    ids = [r["sample_id"] for r in pool]
    cnt = {r["sample_id"]: int(r["n_vehicles"]) for r in rx.read_csv(out / "c_counts.csv")}
    sets = {v: (cfg[v]["positive_prompts"], cfg[v]["negative_prompts"]) for v in ("C1", "C2")}
    if a.dry_run:
        sc = {v: [h01(s, v) for s in ids] for v in sets}
    else:
        sc = clip_multi(pool, sets)
        # Kiem: diem C1 phai trung diem P3 cua cach B (scores_pool.csv)
        b = {r["sample_id"]: float(r["proposed_score"]) for r in rx.read_csv(HERE / "evidence" / "scores_pool.csv")}
        diff = max(abs(sc["C1"][i] - b[s]) for i, s in enumerate(ids))
        print(f"Kiem: diem C1 lech toi da {diff:.2e} so voi diem P3 cua cach B" + (" (OK)" if diff < 1e-3 else " -> BAO CLAUDE"))
    rows, top = [], {}
    for v in ("C1", "C2"):
        order = sorted(range(len(ids)), key=lambda i: (-(cnt[ids[i]] >= cfg["detector"]["min_total"]), -sc[v][i], ids[i]))
        top[v] = [ids[i] for i in order[:K]]
        npass = sum(cnt[s] >= cfg["detector"]["min_total"] for s in ids)
        print(f"{v}: {npass} anh pool qua loc >= {cfg['detector']['min_total']} xe; chon {K}"
              + ("" if npass >= K else f" (THIEU {K-npass} -> lay them anh khong qua loc theo diem CLIP)"))
        rows += [(cfg[v]["method"], n, s) for n, s in enumerate(top[v], 1)]
    with open(out / "selected_C.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["method", "rank", "sample_id", "verified", "reference"])
        for m, n, s in rows:
            w.writerow([m, n, s, "", "review/review.html + review/review_C.html"])
    with open(out / "scores_pool_C.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["sample_id", "n_vehicles", "C1_clip", "C2_clip"])
        for i, s in enumerate(ids):
            w.writerow([s, cnt[s], f"{sc['C1'][i]:.6f}", f"{sc['C2'][i]:.6f}"])
    graded = {r["sample_id"] for r in rx.read_csv(HERE / "review" / "verifications.csv") if r["verified"] in ("true", "false")}
    sel = {s for _, _, s in rows}
    new = sorted(sel - graded)
    zp = rx.make_review("pool", new, {r["sample_id"]: r for r in pool}, a.dry_run,
                        "Chấm tay ảnh MỚI theo tình huống S (mù: không biết ảnh thuộc cách nào)", "review_C",
                        "verifications_C.csv")
    old_ab = {r["sample_id"] for r in rx.read_csv(HERE / "evidence" / "selected.csv")}
    print(f"Da ghi {out/'selected_C.csv'} ({len(rows)} dong). C1 va C2 trung nhau: {len(set(top['C1']) & set(top['C2']))};"
          f" trung voi A/B: C1 {len(set(top['C1']) & old_ab)}, C2 {len(set(top['C2']) & old_ab)}")
    print(f"Anh da co ket qua cham (dung lai): {len(sel & graded)}; anh MOI can cham: {len(new)}")
    if zp:
        print("Gui", zp.name, "cho An va Loan (KHONG noi anh thuoc cach nao).")


# ----------------------------------------------------------------------------- merge / score
def cmd_merge(a):
    rx.cmd_merge(a)


def cmd_score(a):
    out = outdir(a)
    ver, loc = {}, {}
    for f in [HERE / "review" / "verifications.csv", HERE / "review" / "verifications_C.csv"]:
        if f.exists():
            for s, x in rx.read_votes(f).items():
                if x["verified"] in ("true", "false"):
                    ver[s] = x["verified"]
                if x["location"]:
                    loc[s] = x["location"]
    selC = rx.read_csv(out / "selected_C.csv")
    for r in selC:
        r["verified"] = ver.get(r["sample_id"], "")
    with open(out / "selected_C.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["method", "rank", "sample_id", "verified", "reference"]); w.writeheader(); w.writerows(selC)
    allsel = rx.read_csv(HERE / "evidence" / "selected.csv") + selC
    man = {r["sample_id"]: r for r in rx.read_csv(HERE / "data_manifest.csv")}
    hid = {r["sample_id"]: r for r in rx.read_csv(HERE / "data" / "hidden_labels.csv")}
    cnt = {r["sample_id"]: int(r["n_vehicles"]) for r in rx.read_csv(out / "c_counts.csv")}
    res = {"note": "C2 la KHAM PHA (cau viet sau khi xem loi cua B tren pool). Mau K=20: chenh lech nho co the do ngau nhien."}
    names = [("baseline", "A"), ("proposed", "B"), (METHODS["C1"], "C1"), (METHODS["C2"], "C2")]
    for m, short in names:
        rs = [r for r in allsel if r["method"] == m]
        done = [r for r in rs if r["verified"] in ("true", "false")]
        ok = [r for r in done if r["verified"] == "true"]
        wrong = [r["sample_id"] for r in done if r["verified"] == "false"]
        kinds = {}
        for r in rs:
            k = hid[r["sample_id"]]["kind"]; kinds[k] = kinds.get(k, 0) + 1
        res[short] = dict(method=m, k=len(rs), checked=len(done), correct=len(ok),
                          precision=round(len(ok) / len(done), 4) if done else None,
                          groups=len({man[r["sample_id"]]["group_id"] for r in rs}),
                          has_priority_label=sum(hid[r["sample_id"]]["label_has_priority_vehicle"] == "1" for r in rs),
                          kinds=kinds, lvis=sum(r["sample_id"].startswith("lvis") for r in rs),
                          wrong_ids=wrong,
                          wrong_not_on_road=sum(loc.get(s) == "khong_tren_duong" for s in wrong),
                          wrong_but_detector_ge_min=sum(cnt.get(s, 0) >= MIN_TOTAL for s in wrong))
    (out / "results_C.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{'Cach':4} {'dung/K':>8} {'precision':>9} {'co xe UT':>9} {'LVIS':>5}  loai xe")
    for _, short in names:
        r = res[short]
        pr = "chua du" if r["precision"] is None else f"{100*r['precision']:.0f}%"
        print(f"{short:4} {str(r['correct'])+'/'+str(r['checked']):>8} {pr:>9} {r['has_priority_label']:>6}/20 {r['lvis']:>5}  {r['kinds']}")
    miss = [r["sample_id"] for r in selC if not r["verified"]]
    if miss:
        print(f"CHUA CHAM {len(miss)} dong cua C -> chua co precision day du.")
    print("Da ghi", out / "results_C.json")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["detect", "freeze", "select", "merge", "score"])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--resolved")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"detect": cmd_detect, "freeze": cmd_freeze, "select": cmd_select, "merge": cmd_merge, "score": cmd_score}[a.cmd](a)


if __name__ == "__main__":
    main()
