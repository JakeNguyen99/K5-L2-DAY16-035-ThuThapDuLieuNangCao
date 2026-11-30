"""De B - tim tinh huong S: 'xe uu tien giua dong xe' (xem S_RULE).

Hai cach tim tren CUNG kho (pool) va CUNG K:
  A (baseline): loc theo TEN LOP (nhan goc co xe uu tien), chon K ngau nhien seed=16
  B (proposed): CLIP zero-shot, xep hang theo xac suat cau mo ta; cau mo ta chon tren DEV roi KHOA
  C (mo rong) : xem KE_HOACH_NHOM.md (CLIP xe uu tien x dem phuong tien >= 3)

Phan tich vi tri (chi de bao cao, KHONG dung de chon tham so):
  Nguoi cham ghi them cot 'location' (tren_duong / khong_tren_duong / khong_ro).
  CLIP cham 'LOC' bang cau co dinh LOC_POS/LOC_NEG; loc-analysis so sanh diem nay voi nhan nguoi cham.

Thu tu chay:
  1. python3 run_experiment.py dev-review                 # dev_review_pack.zip de cham tay DEV
  2. python3 run_experiment.py merge a.csv b.csv --out data/dev_labels_S.csv [--resolved r.csv]
  3. python3 run_experiment.py tune                        # chon cau mo ta tren dev -> evidence/config_frozen.json (KHOA)
  4. python3 run_experiment.py select                      # chon K anh -> evidence/selected.csv, review/review.html, review_pack.zip
  5. python3 run_experiment.py merge a.csv b.csv --out review/verifications.csv [--resolved r.csv]
  6. python3 run_experiment.py apply review/verifications.csv   # ghi verified vao selected.csv, location vao evidence/location.csv
  7. python3 run_experiment.py score                       # precision@K, vi tri, vi du sai -> evidence/results.json
  8. python3 run_experiment.py loc-analysis                # AUC cua diem vi tri CLIP so voi nhan nguoi cham -> evidence/loc_analysis.json

--dry-run: thu luong chay bang diem gia lap, ghi vao dry_run/ (KHONG phai ket qua).
Nhan goc (data/hidden_labels.csv): A duoc doc (do la thiet ke cua no); B, C va LOC KHONG doc; pool khong dung de chon tham so.
"""
import argparse, csv, hashlib, html, json, random, sys, zipfile
from pathlib import Path

HERE = Path(__file__).parent
K = 20
BASELINE_SEED = 16
MODEL, PRETRAINED = "ViT-B-32-quickgelu", "openai"  # trong so openai huan luyen voi QuickGELU
CANDIDATES = {
    "P1": ("an ambulance, fire truck or police car on a road among other cars",
           ["a road with only ordinary cars", "a white van among other cars on a road", "a truck on a road",
            "a bus on a road", "an empty road"]),
    "P2": ("an emergency vehicle with flashing lights in city traffic",
           ["city traffic with ordinary cars", "a delivery truck in city traffic", "a minibus in city traffic",
            "a street scene without vehicles"]),
    "P3": ("a photo of an ambulance",
           ["a photo of a truck", "a photo of a van", "a photo of a bus", "a photo of a car", "a photo of a street"]),
    "P4": ("a police car, fire engine or ambulance driving on a city street with other vehicles",
           ["a taxi on a city street", "a bus on a city street", "a truck on a city street",
            "traffic on a city street"]),
}
# Cau co dinh cho vi tri (chi phan tich, khong tinh vao ket qua chinh, khong duoc chinh sau khi thay pool)
LOC_POS = "a photo of an emergency vehicle on a city road"
LOC_NEG = ["a photo of an emergency vehicle parked in a station",
           "a photo of an emergency vehicle in a parking lot",
           "a photo of emergency vehicles on display at an exhibition",
           "a photo of an emergency vehicle on a plain white background"]
LOC_VALUES = ("tren_duong", "khong_tren_duong", "khong_ro")

S_RULE = ("Tình huống: XE ƯU TIÊN GIỮA DÒNG XE. Ảnh ĐÚNG khi cùng lúc: "
          "(1) thấy rõ ít nhất 1 xe cứu thương, cứu hỏa hoặc cảnh sát (màu sơn, chữ, đèn ưu tiên), "
          "nhận ra được bằng mắt thường, và xe đó ở TRÊN ĐƯỜNG (mặt đường, làn đường, lề đường, ngã tư); "
          "đậu bên lề hay đang chạy đều được; "
          "(2) có ít nhất 2 phương tiện khác trong cùng khung hình, gồm xe dân dụng (ô tô, xe tải, xe buýt, "
          "xe van, xe máy, xe đạp) hoặc xe ưu tiên khác, mỗi xe thấy được từ một nửa thân trở lên. "
          "SAI nếu: xe ưu tiên ở bãi đỗ, trạm, sân, nhà xe hoặc triển lãm; xe ưu tiên chỉ có trong ảnh "
          "minh họa/nền trắng, bên trong xe, mô hình đồ chơi; xe thường bị nhầm là xe ưu tiên (xe bán kem, van trắng); "
          "hoặc không đủ 2 phương tiện khác (ví dụ chỉ có 1 xe cứu hỏa khác).")


# ----------------------------------------------------------------------------- dữ liệu
def read_csv(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def manifest(role):
    rows = [r for r in read_csv(HERE / "data_manifest.csv") if r["role"] == role and r["rights_status"] == "allowed"]
    return sorted(rows, key=lambda r: r["sample_id"])


def img_path(r):
    return HERE / "data" / r["role"] / f'{r["sample_id"]}.jpg'


def hidden():
    return {r["sample_id"]: int(r["label_has_priority_vehicle"]) for r in read_csv(HERE / "data" / "hidden_labels.csv")}


def outdir(a):
    return HERE / ("dry_run" if a.dry_run else "evidence")


# ----------------------------------------------------------------------------- CLIP
def fake_scores(rows, tag):
    return {p: [int(hashlib.sha256(f"{tag}{p}{r['sample_id']}".encode()).hexdigest(), 16) % 10_000 / 10_000
                for r in rows] for p in list(CANDIDATES) + ["LOC"]}


def clip_scores(rows):
    """{ma: [diem]} cho CANDIDATES va 'LOC' - CLIP zero-shot, KHONG doc nhan."""
    import torch, open_clip
    from PIL import Image
    torch.manual_seed(0)
    model, _, preprocess = open_clip.create_model_and_transforms(MODEL, pretrained=PRETRAINED)
    tok = open_clip.get_tokenizer(MODEL)
    model.eval()
    feats = []
    with torch.no_grad():
        for i in range(0, len(rows), 32):
            batch = torch.stack([preprocess(Image.open(img_path(r)).convert("RGB")) for r in rows[i:i + 32]])
            f = model.encode_image(batch)
            feats.append(f / f.norm(dim=-1, keepdim=True))
        feats = torch.cat(feats)
        out = {}
        for code, (pos, negs) in CANDIDATES.items():
            t = model.encode_text(tok([pos] + negs))
            t = t / t.norm(dim=-1, keepdim=True)
            out[code] = (100.0 * feats @ t.T).softmax(dim=-1)[:, 0].tolist()
        t = model.encode_text(tok([LOC_POS] + LOC_NEG))
        t = t / t.norm(dim=-1, keepdim=True)
        out["LOC"] = (100.0 * feats @ t.T).softmax(dim=-1)[:, 0].tolist()
    return out


def scores(rows, tag, dry):
    return fake_scores(rows, tag) if dry else clip_scores(rows)


# ----------------------------------------------------------------------------- trang kiểm tay
CSS = """body{font:15px system-ui;margin:16px}.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:12px}
.c{border:1px solid #ccc;border-radius:8px;overflow:hidden}.c img{width:100%;height:230px;object-fit:contain;background:#eee}
.m{padding:8px}label{margin-right:10px}.rule{background:#eef;padding:10px;border-radius:8px;margin-bottom:12px}
.g1,.g2{margin-top:6px}button{padding:8px 16px;font-size:15px}"""

JS = """<script>
const ids=__IDS__,KEY='b___NAME__';
function sel(p,s){return document.querySelector('input[name="'+p+s+'"]:checked')}
function val(p,s){const e=sel(p,s);return e?e.value:''}
function st(){let d=0;for(const s of ids){if(val('v_',s))d++}document.getElementById('n').textContent=d+'/'+ids.length+' đã chấm';return d}
function save(){const o={};for(const s of ids){o[s]={v:val('v_',s),l:val('l_',s)}}localStorage.setItem(KEY,JSON.stringify(o))}
document.addEventListener('change',()=>{save();st()});
try{const o=JSON.parse(localStorage.getItem(KEY)||'{}');for(const s of ids){const x=o[s]||{};
if(x.v){const e=document.querySelector('input[name="v_'+s+'"][value="'+x.v+'"]');if(e)e.checked=true}
if(x.l){const e=document.querySelector('input[name="l_'+s+'"][value="'+x.l+'"]');if(e)e.checked=true}}}catch(e){}
st();
function ex(){const d=st();if(d<ids.length&&!confirm('Mới chấm '+d+'/'+ids.length+'. Vẫn tải phần đã chấm?'))return;
let t='sample_id,verified,location\\n';for(const s of ids){const v=val('v_',s),l=val('l_',s);if(v||l)t+=s+','+v+','+l+'\\n'}
const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([t],{type:'text/csv'}));a.download='__CSV__';a.click()}
</script>"""


def make_review(split, ids, rows_by_id, dry, title, name, csvname):
    """review/<name>.html (cham mu) va, neu khong dry-run, <name>_pack.zip de gui nguoi cham."""
    order = sorted(ids, key=lambda s: hashlib.sha256(("blind" + s).encode()).hexdigest())  # tron, khong lo cach nao

    def page(prefix):
        cards = "".join(
            f'<div class="c"><img src="{prefix}{s}.jpg" loading="lazy"><div class="m"><b>{i}.</b> {s}'
            f'<br><a href="{html.escape(rows_by_id[s]["source_url"])}" target="_blank">nguồn</a>'
            f'<div class="g1"><b>Đúng S?</b> <label><input type="radio" name="v_{s}" value="true"> ĐÚNG</label>'
            f'<label><input type="radio" name="v_{s}" value="false"> SAI</label></div>'
            f'<div class="g2"><b>Vị trí xe ưu tiên:</b> '
            f'<label><input type="radio" name="l_{s}" value="tren_duong"> trên đường</label>'
            f'<label><input type="radio" name="l_{s}" value="khong_tren_duong"> không trên đường</label>'
            f'<label><input type="radio" name="l_{s}" value="khong_ro"> không rõ</label></div>'
            f'</div></div>'
            for i, s in enumerate(order, 1))
        head = (f'<!doctype html><meta charset="utf-8"><title>{html.escape(title)}</title>\n'
                f'<style>{CSS}</style>\n')
        body = (f'<h2>{html.escape(title)}{" - DRY RUN" if dry else ""}</h2>\n'
                f'<div class="rule"><b>Quy tắc:</b> {html.escape(S_RULE)}</div>\n'
                f'<p>Chấm ĐỘC LẬP, không hỏi nhau trước khi tải file. Cột <b>Vị trí</b> chỉ để phân tích; '
                f'ĐÚNG/SAI vẫn theo quy tắc. <button onclick="ex()">Tải {csvname}</button> <span id="n"></span></p>\n'
                f'<div class="g">{cards}</div>\n')
        js = JS.replace("__IDS__", json.dumps(order)).replace("__NAME__", name).replace("__CSV__", csvname)
        return head + body + js

    d = HERE / ("dry_run/review" if dry else "review")
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.html").write_text(page(f"../../data/{split}/" if dry else f"../data/{split}/"), encoding="utf-8")
    if dry:
        return None
    zp = HERE / f"{name}_pack.zip"
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"review/{name}.html", page(f"../data/{split}/"))
        for s in order:
            z.write(HERE / "data" / split / f"{s}.jpg", f"data/{split}/{s}.jpg")
    return zp


# ----------------------------------------------------------------------------- dev-review
def cmd_dev_review(a):
    dev = manifest("dev")
    zp = make_review("dev", [r["sample_id"] for r in dev], {r["sample_id"]: r for r in dev}, a.dry_run,
                     "Chấm tập DEV theo tình huống S", "dev_review", "dev_labels_raw.csv")
    print(f"Da tao review/dev_review.html ({len(dev)} anh)" + (f" va {zp.name}" if zp else ""))
    print("Gui dev_review_pack.zip cho nguoi cham; moi nguoi tai dev_labels_raw.csv rieng cua minh.")


# ----------------------------------------------------------------------------- merge
def kappa_cat(a, b):
    n = len(a)
    cats = set(a) | set(b)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def read_votes(path):
    out = {}
    for r in read_csv(path):
        out[r["sample_id"]] = {"verified": r.get("verified", "").strip().lower(),
                               "location": r.get("location", "").strip().lower()}
    return out


def cmd_merge(a):
    if len(a.files) < 2 or not a.out:
        sys.exit("Dung: merge nguoi1.csv nguoi2.csv [...] --out file.csv [--resolved r.csv]")
    votes = [read_votes(f) for f in a.files]
    for v in votes:
        for x in v.values():
            if x["verified"] not in ("true", "false", ""):
                sys.exit("verified khong hop le (chi true/false).")
            if x["location"] not in LOC_VALUES + ("",):
                sys.exit("location khong hop le (dung tren_duong, khong_tren_duong, khong_ro).")
    resolved = read_votes(a.resolved) if a.resolved else {}

    common = sorted(s for s in set.intersection(*[set(v) for v in votes])
                    if all(v[s]["verified"] for v in votes))
    final_v, conflicts_v = {}, []
    for s in common:
        vs = {v[s]["verified"] for v in votes}
        if len(vs) == 1:
            final_v[s] = vs.pop()
        elif resolved.get(s, {}).get("verified") in ("true", "false"):
            final_v[s] = resolved[s]["verified"]
        else:
            conflicts_v.append(s)

    loc_ids = [s for s in common if all(v[s]["location"] for v in votes)]
    final_l, conflicts_l = {}, []
    for s in loc_ids:
        ls = {v[s]["location"] for v in votes}
        if len(ls) == 1:
            final_l[s] = ls.pop()
        elif resolved.get(s, {}).get("location") in LOC_VALUES:
            final_l[s] = resolved[s]["location"]
        else:
            conflicts_l.append(s)

    n_agree_v = sum(len({v[s]["verified"] for v in votes}) == 1 for s in common)
    print(f"ĐÚNG/SAI: {len(common)} ảnh có đủ phiếu, đồng ý {n_agree_v}, "
          f"chưa thống nhất {len(conflicts_v)}.")
    if len(votes) == 2 and common:
        a1 = [votes[0][s]["verified"] for s in common]
        a2 = [votes[1][s]["verified"] for s in common]
        agree = sum(x == y for x, y in zip(a1, a2)) / len(common)
        print(f"  tỷ lệ đồng ý = {100*agree:.1f}% ; Cohen kappa = {kappa_cat(a1, a2):.2f}")
    if loc_ids:
        print(f"VỊ TRÍ: {len(loc_ids)} ảnh có đủ phiếu, chưa thống nhất {len(conflicts_l)}.")
        if len(votes) == 2:
            l1 = [votes[0][s]["location"] for s in loc_ids]
            l2 = [votes[1][s]["location"] for s in loc_ids]
            agree = sum(x == y for x, y in zip(l1, l2)) / len(loc_ids)
            print(f"  tỷ lệ đồng ý = {100*agree:.1f}% ; Cohen kappa = {kappa_cat(l1, l2):.2f}  (ghi vào báo cáo)")

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    ids_out = sorted(set(final_v) | set(final_l))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sample_id", "verified", "location"])
        for s in ids_out:
            w.writerow([s, final_v.get(s, ""), final_l.get(s, "")])
    pending = sorted(set(conflicts_v) | set(conflicts_l))
    if pending:
        cf = out.with_name(out.stem + "_conflicts.csv")
        with open(cf, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["sample_id", "verified", "location"])
            for s in pending:
                w.writerow([s, "" if s in conflicts_v else final_v.get(s, ""),
                            "" if s in conflicts_l else final_l.get(s, "")])
        print(f"Ảnh lệch ý kiến: {cf} -> họp, điền ô trống (true/false, location), "
              f"rồi chạy lại merge với --resolved {cf.name}")
    print("Da ghi", out, f"({len(ids_out)} dong)")


# ----------------------------------------------------------------------------- tune
def average_precision(y, s):
    order = sorted(range(len(y)), key=lambda i: (-s[i], i))
    hit, ap = 0, 0.0
    for rank, i in enumerate(order, 1):
        if y[i]:
            hit += 1
            ap += hit / rank
    return ap / max(1, sum(y))


def cmd_tune(a):
    dev = manifest("dev")
    p = HERE / "data" / "dev_labels_S.csv"
    ids = {r["sample_id"] for r in dev}
    if p.exists() and ids <= {r["sample_id"] for r in read_csv(p)}:
        lab = {r["sample_id"]: int(r["verified"].strip().lower() == "true") for r in read_csv(p)}
        target = "S (cham tay)"
    else:
        print("CANH BAO: chua co data/dev_labels_S.csv day du -> tune bang nhan goc (xe uu tien), khong phai S.")
        lab, target = hidden(), "proxy: co xe uu tien (nhan goc)"
    y = [lab[r["sample_id"]] for r in dev]
    sc = scores(dev, "dev", a.dry_run)
    ap = {c: average_precision(y, sc[c]) for c in CANDIDATES}
    best = max(CANDIDATES, key=lambda c: (ap[c], -ord(c[-1])))
    cfg = {"note": "CHOT TRUOC KHI DO TREN POOL. Khong sua sau khi da chay `select`.",
           "model": MODEL, "pretrained": PRETRAINED, "k": K,
           "baseline": "loc theo ten lop (nhan goc co xe uu tien), chon K ngau nhien", "baseline_seed": BASELINE_SEED,
           "proposed_seed": None, "dev_size": len(dev), "dev_positives": sum(y), "dev_target": target,
           "dev_average_precision": ap, "chosen": best, "positive_prompt": CANDIDATES[best][0],
           "negative_prompts": CANDIDATES[best][1],
           "location_prompts": {"positive": LOC_POS, "negative": LOC_NEG,
                                "note": "CO DINH, chi phan tich vi tri, KHONG dung de chon tham so"},
           "dry_run": a.dry_run}
    out = outdir(a)
    out.mkdir(exist_ok=True)
    (out / "config_frozen.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Nhan dev:", target, f"({sum(y)}/{len(y)} dung)")
    print("AP tren dev:", {c: round(v, 3) for c, v in ap.items()}, "-> chon", best)


# ----------------------------------------------------------------------------- select
def cmd_select(a):
    out = outdir(a)
    cfg_path = out / "config_frozen.json"
    if not cfg_path.exists():
        sys.exit("Chua co config_frozen.json: chay `tune` truoc.")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    pool = manifest("pool")
    ids = [r["sample_id"] for r in pool]
    lab = hidden()
    named = [s for s in ids if lab[s] == 1]                 # A: loc theo ten lop (nhan goc)
    base = random.Random(cfg["baseline_seed"]).sample(named, K)
    all_sc = scores(pool, "pool", a.dry_run)                 # B va LOC: CLIP, khong doc nhan
    sc = all_sc[cfg["chosen"]]
    loc_sc = all_sc["LOC"]
    order = sorted(range(len(pool)), key=lambda i: (-sc[i], ids[i]))
    prop = [ids[i] for i in order[:K]]
    rows = [("baseline", n, s) for n, s in enumerate(base, 1)] + [("proposed", n, s) for n, s in enumerate(prop, 1)]
    out.mkdir(exist_ok=True)
    with open(out / "selected.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["method", "rank", "sample_id", "verified", "reference"])
        for m, n, s in rows:
            w.writerow([m, n, s, "", "review/review.html"])
    with open(out / "scores_pool.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["sample_id", "proposed_score", "loc_score"])
        for i in order:
            w.writerow([ids[i], f"{sc[i]:.6f}", f"{loc_sc[i]:.6f}"])
    uniq = sorted({s for _, _, s in rows})
    zp = make_review("pool", uniq, {r["sample_id"]: r for r in pool}, a.dry_run,
                     "Chấm tay top-K theo tình huống S (mù: không biết ảnh thuộc cách nào)", "review", "verifications.csv")
    print(f"Pool co {len(named)} anh mang nhan xe uu tien (A chon K={K} trong so do).")
    print(f"Da ghi {out/'selected.csv'} ({len(rows)} dong); {len(uniq)} anh can cham; trung nhau giua 2 cach: {len(set(base) & set(prop))}")
    if zp:
        print("Gui", zp.name, "cho nguoi cham (KHONG noi anh thuoc cach nao).")


# ----------------------------------------------------------------------------- apply / score
def cmd_apply(a):
    out = outdir(a)
    if not a.files:
        sys.exit("Dung: apply verifications.csv [them.csv ...]  (file sau de len file truoc)")
    ver, loc = {}, {}
    for f in a.files:
        for s, x in read_votes(f).items():
            if x["verified"]:
                ver[s] = x["verified"]
            if x["location"]:
                loc[s] = x["location"]
    bad = {v for v in ver.values() if v not in ("true", "false")}
    if bad:
        sys.exit(f"Gia tri verified khong hop le: {bad}")
    rows = read_csv(out / "selected.csv")
    for r in rows:
        r["verified"] = ver.get(r["sample_id"], "")
    with open(out / "selected.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["method", "rank", "sample_id", "verified", "reference"])
        w.writeheader(); w.writerows(rows)
    with open(out / "location.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["sample_id", "location"])
        for s in sorted(loc):
            w.writerow([s, loc[s]])
    print("Da gop", sum(1 for r in rows if r["verified"]), "/", len(rows), "dong da cham;",
          len(loc), "anh co nhan vi tri.")


def cmd_score(a):
    out = outdir(a)
    sel = read_csv(out / "selected.csv")
    man = {r["sample_id"]: r for r in read_csv(HERE / "data_manifest.csv")}
    lab = hidden()
    locpath = out / "location.csv"
    loc = {r["sample_id"]: r["location"] for r in read_csv(locpath)} if locpath.exists() else {}
    res = {}
    for m in ("baseline", "proposed"):
        rows = [r for r in sel if r["method"] == m]
        done = [r for r in rows if r["verified"] in ("true", "false")]
        ok = [r for r in done if r["verified"] == "true"]
        wrong = [r for r in done if r["verified"] == "false"]
        locs = [loc.get(r["sample_id"], "") for r in rows]
        res[m] = dict(k=len(rows), checked=len(done), correct=len(ok),
                      precision=(len(ok) / len(done)) if done else None,
                      groups=len({man[r["sample_id"]]["group_id"] for r in rows}),
                      wrong_example=wrong[0]["sample_id"] if wrong else None,
                      wrong_ids=[r["sample_id"] for r in wrong],
                      priority_label_but_not_S=[r["sample_id"] for r in wrong if lab[r["sample_id"]]],
                      location={v: locs.count(v) for v in LOC_VALUES + ("",)},
                      wrong_but_not_on_road=sum(loc.get(r["sample_id"]) == "khong_tren_duong" for r in wrong))
    b, p = res["baseline"], res["proposed"]
    if b["precision"] is not None and p["precision"] is not None:
        res["difference_points"] = round(100 * (p["precision"] - b["precision"]), 1)
        res["ratio"] = round(p["precision"] / b["precision"], 2) if b["precision"] > 0 else None
    (out / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    for m in ("baseline", "proposed"):
        r = res[m]
        pr = "chua du du lieu" if r["precision"] is None else f'{r["correct"]}/{r["checked"]} = {100*r["precision"]:.1f}%'
        print(f"{m:9s} precision@{r['k']}: {pr} | nhom canh: {r['groups']} | vi du sai: {r['wrong_example']}"
              f" | sai do vi tri: {r['wrong_but_not_on_road']}")
    if "difference_points" in res:
        print("Chenh lech:", res["difference_points"], "diem phan tram",
              "(baseline = 0 -> bao chenh lech tuyet doi, khong tinh so lan)" if res["ratio"] is None else f'(x{res["ratio"]})')


def cmd_loc_analysis(a):
    """Phan tich SAU khi cham xong. Khong doi selected.csv, khong dung de chon lai tham so."""
    out = outdir(a)
    try:
        from sklearn.metrics import roc_auc_score
    except ImportError:
        sys.exit("Can scikit-learn (da co trong requirements.txt).")
    loc = {r["sample_id"]: r["location"] for r in read_csv(out / "location.csv")}
    sc = {r["sample_id"]: float(r["loc_score"]) for r in read_csv(out / "scores_pool.csv")}
    rows = [(s, loc[s]) for s in loc if loc[s] in ("tren_duong", "khong_tren_duong") and s in sc]
    if len({v for _, v in rows}) < 2:
        sys.exit("Chua du ca 2 nhom 'tren_duong' va 'khong_tren_duong' de tinh AUC.")
    y = [1 if v == "tren_duong" else 0 for _, v in rows]
    s_ = [sc[s] for s, _ in rows]
    auc = roc_auc_score(y, s_)
    sel = read_csv(out / "selected.csv")
    prop = [r["sample_id"] for r in sel if r["method"] == "proposed"]
    rated_prop = [s for s in prop if s in loc]
    on_road_prop = sum(loc[s] == "tren_duong" for s in rated_prop)
    res = {"note": "Phan tich sau, KHONG dung de chon lai cau mo ta, nguong hay ket qua chinh.",
           "n_rated_on_or_off_road": len(rows), "n_on_road": sum(y), "n_off_road": len(y) - sum(y),
           "auc_location_score": round(auc, 3),
           "proposed_top20_on_road": f"{on_road_prop}/{len(rated_prop)}",
           "location_unclear": sum(v == "khong_ro" for v in loc.values())}
    (out / "loc_analysis.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["dev-review", "merge", "tune", "select", "apply", "score", "loc-analysis"])
    ap.add_argument("files", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--resolved")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    {"dev-review": cmd_dev_review, "merge": cmd_merge, "tune": cmd_tune, "select": cmd_select,
     "apply": cmd_apply, "score": cmd_score, "loc-analysis": cmd_loc_analysis}[a.cmd](a)


if __name__ == "__main__":
    main()
