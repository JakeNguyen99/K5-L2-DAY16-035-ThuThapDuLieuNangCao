# Day 16 · Đề B · Tìm tình huống hiếm từ mô tả

Biến mô tả tình huống thành tiêu chí để kiểm từng kết quả tìm kiếm. So sánh hai cách tìm trên cùng kho. Đây là bài làm theo nhóm.

## Nộp bài theo 4 bước

1. Sao chép cả thư mục mẫu của đề B. Giữ nguyên tên tệp và tiêu đề cột CSV.
2. Mở `submission.json`. Điền mã nhóm vào `group_id` và cấu hình thử nghiệm vào mục `protocol`. Giữ nguyên `schema` và `track`. Đổi `status` thành `completed` nếu đã hoàn thành, hoặc `partial` nếu nộp phần đã làm. Với bài chạy lỗi, ghi bước lỗi, log và hướng sửa trong báo cáo.
3. Điền `data_manifest.csv` và các bảng trong `evidence/` rồi lưu CSV dạng UTF-8. Hoàn thành phần **Khung báo cáo nộp bài** bên dưới.
4. Chuẩn bị một link repo hoặc notebook mà người chấm có quyền xem. Đặt README, JSON và CSV cùng bài nộp. Nếu dùng notebook, đính kèm hoặc liên kết tới các tệp minh chứng từ notebook. Xem thông báo của Lab Coach về kênh nộp, thời hạn và ai cần gửi link.

## Cách làm và ghi kết quả

- Viết tình huống trong `protocol.scenario` và cách xác nhận một kết quả đúng trong `protocol.verification_rule`. Chọn `image` hoặc `clip` cho `evaluation_unit`. Dùng clip nếu tiêu chí đòi bằng chứng theo thời gian.
- Điền `evidence/selected.csv` với `method=baseline` cho cách tìm đơn giản và `method=proposed` cho cách của nhóm. Dùng cùng kho và cùng `K` (số kết quả cần kiểm mỗi cách). Đánh `rank` từ 1 đến `K` cho mỗi cách.
- Kiểm thủ công từng kết quả. Điền `verified=true` nếu đúng tình huống và `false` nếu đã kiểm và kết quả sai. Một mẫu xuất hiện ở cả hai danh sách dùng cùng kết quả xác minh.
- Tính **precision@K = số kết quả đúng trong K kết quả đầu ÷ K**. Ghi tử số, mẫu số, số nhóm cảnh và một ví dụ sai. Nếu chưa xác minh đủ K, nộp các dòng đã kiểm và ghi rõ phần còn thiếu.

## Các cột dễ nhầm

| Trường | Cách điền |
| --- | --- |
| `group_id` | Trong `submission.json` là mã **nhóm học viên**. Trong `data_manifest.csv` là mã **cảnh, chuyến, phiên thu hoặc người tham gia** dùng để gom mẫu liên quan. Dùng `unknown` khi chưa xác định. |
| `sample_id`, `source_item_id` | `sample_id` là mã nhóm đặt để nối manifest với các bảng minh chứng. `source_item_id` là mã mẫu tại nguồn. |
| `role` | `train` = huấn luyện, `dev` = phát triển, `pool` = kho ứng viên hoặc nguồn đang phân tích, `test` = kiểm tra độc lập, `excluded` = loại khỏi thử nghiệm. Mẫu trong danh sách đã chọn phải thuộc `pool`. Tách các nhóm mẫu liên quan khi chúng thuộc những tập cần độc lập. |
| Quyền sử dụng | Ghi nguồn, URL, giấy phép hoặc điều khoản dùng, mục đích dùng, ngày và người kiểm quyền. `rights_status` dùng `allowed`, `review` hoặc `blocked`. `share_allowed` dùng `yes`, `no` hoặc `review`. Đưa mẫu chưa rõ quyền dùng vào `excluded`. Chỉ chia sẻ tư liệu gốc khi có quyền chia sẻ. |
| `seed`, `reference` | `seed` là số nguyên để có thể lặp lại lựa chọn ngẫu nhiên. Dùng `null` cho cách chạy tất định. `reference` ghi vị trí bằng chứng đã kiểm trong báo cáo hoặc tệp được phép chia sẻ. Các cờ trong CSV dùng `true` hoặc `false`. |

## Ví dụ điền mẫu

Các ID, số liệu và nguồn dưới đây là dữ liệu giả lập. Khi nộp, thay bằng dữ liệu của nhóm.

`submission.json`

```json
{
  "schema": "day16-codex-v1",
  "group_id": "NHOM-DEMO",
  "track": "B",
  "status": "completed",
  "protocol": {
    "pool": "kho-demo-v1",
    "evaluation_unit": "clip",
    "baseline": {
      "name": "Lọc theo metadata",
      "seed": null
    },
    "proposed": {
      "name": "Tìm theo mô tả",
      "seed": null
    },
    "split_rule": "Chốt kho clip trước khi tìm.",
    "verification_rule": "Xem từng clip và xác minh người đi bộ di chuyển từ bên này sang bên kia đường.",
    "k": 2,
    "scenario": "Một người đi bộ băng qua đường."
  }
}
```

`data_manifest.csv` minh họa một dòng. Thêm một dòng cho mỗi mẫu dùng trong các bảng minh chứng.

```csv
sample_id,source_name,source_url,source_version,source_item_id,access_date,license_ref,rights_status,approved_use,rights_checked_on,rights_checked_by,share_allowed,transformations,checksum,role,group_id
clip-01,DuLieuDemo,https://example.org/day16-demo,v1,goc-01,2026-11-29,Giay-phep-demo,allowed,lab,2026-11-29,Nguoi-kiem-demo,no,none,,pool,scene-01
```

`evidence/selected.csv`

```csv
method,rank,sample_id,verified,reference
baseline,1,clip-02,false,README.md
baseline,2,clip-03,true,README.md
proposed,1,clip-01,true,README.md
proposed,2,clip-03,true,README.md
```

Kết quả ví dụ: precision@2 của đối chứng là **1/2 (50%)** và của cách nhóm đề xuất là **2/2 (100%)**.

## Khung báo cáo nộp bài

Điền nội dung thật dưới từng mục sau.

### Vấn đề và nghiên cứu

**Phạm vi.** Tình huống S, scene "Xe ưu tiên giữa dòng xe": ảnh có *ít nhất 1 xe ưu tiên (cứu thương, cứu hỏa, cảnh sát) đang ở trên đường (không tính bãi đỗ, trạm, triển lãm) và ít nhất 2 phương tiện khác (xe dân dụng hoặc xe ưu tiên khác) cùng khung hình*, trong một kho ảnh nhiều nguồn. Câu hỏi nghiên cứu: tìm theo tên lớp có đủ không, hay CLIP bắt được quan hệ giữa các đối tượng tốt hơn? Đây là tình huống hiếm: lớp này gần như không có trong các bộ lái xe tự động nổi tiếng (nuScenes chỉ có 49 box xe cứu thương trong toàn bộ dữ liệu; BDD100K không có lớp riêng), nên không thể lọc bằng tên lớp.

**Giả thuyết.** Nhãn lớp đảm bảo có xe ưu tiên nhưng không đảm bảo có ít nhất 2 phương tiện khác trong khung hình (ước lượng từ nhãn gốc: 39/91 ảnh thỏa S, nên lọc theo tên lớp sẽ trả về khoảng 57% ảnh không thỏa S). CLIP zero-shot theo câu mô tả ("... among other cars") có thể cho precision@20 cao hơn. Đây là giả thuyết cần kiểm; nếu CLIP không thắng vẫn báo cáo đúng kết quả. Chỉ số: precision@K = số ảnh đúng trong K ảnh đầu ÷ K, K = 20, kiểm tay mù từng ảnh.

**Tài liệu kỹ thuật.** Nhóm đọc ba bài dưới đây, lấy đúng phần dùng cho bài lab.

Radford và cộng sự, *Learning Transferable Visual Models From Natural Language Supervision* (CLIP), arXiv:2103.00020, 2021. Phần zero-shot nói CLIP học chung ảnh và câu, nên có thể tìm ảnh bằng một câu mô tả mà không cần huấn luyện lại. Nhóm làm cách B theo hướng đó: thử bốn câu P1–P4 trên 35 ảnh dev, giữ câu P3 vì điểm cao nhất, rồi mới chạy trên pool.

Kuznetsova và cộng sự, *The Open Images Dataset V4*, arXiv:1811.00982. Bài này nói rõ ảnh Flickr đi kèm giấy phép CC BY 2.0, còn nhãn hộp do Google gán. Nhãn `Ambulance` chỉ cho biết trong ảnh có xe cứu thương. Nó không nói xe đang ở trên đường hay cạnh xe còn có xe nào khác, nên lọc theo tên lớp chỉ dùng làm cách đối chứng.

Gupta và cộng sự, *LVIS: A Dataset for Large Vocabulary Instance Segmentation*, arXiv:1908.03195. LVIS không gán hết mọi lớp trên từng ảnh. Một ảnh không ghi xe ưu tiên trong file nhãn vẫn có thể có xe đó. Vì vậy nhóm không lấy nhãn LVIS làm đáp án, mà vẫn xem ảnh và chấm tay.

**Lý do chọn phương pháp.** CLIP chạy được trên CPU, không cần huấn luyện lại (đúng yêu cầu lab). Đối chứng là lọc theo tên lớp (nhãn gốc có xe ưu tiên) rồi chọn K ngẫu nhiên với `seed=16`, vì đây là cách tìm đơn giản nhất khi có nhãn. Phép so sánh dùng chung kho và chung K.

### Dữ liệu và quyền sử dụng

**Lý do chọn.** Hai nguồn đều có giấy phép và URL nguồn **từng ảnh**, và có nhãn xe ưu tiên để dựng kho đủ ca đúng:
- [Open Images V7](https://www.github.com/openimages/dataset/blob/main/READMEV2.md): lớp `Ambulance`. Ảnh Flickr CC BY 2.0, có tác giả, URL và MD5. Nhãn box do Google phát hành CC BY 4.0.
- [LVIS v1](https://dl.fbaipublicfiles.com/LVIS/lvis_v1_val.json.zip) (nhãn trên ảnh COCO 2017): lớp `ambulance`, `fire_engine`, `police_cruiser`. Giấy phép ảnh theo trường `license` của COCO (nhiều ảnh là NC hoặc ND, dùng cho lab phi thương mại, `share_allowed=no`).

Đã loại bộ Roboflow `smarttrafficsignal/emergency_vehicles_detection` (v1, công bố 3.432 ảnh, lớp `ambulance`, `emergency`, `emergency-vehicles`) vì chưa xác minh được quyền dùng ảnh và nhãn: ngày 2026-11-30 trang dự án bị chặn bằng bước kiểm tra bot nên không đọc được giấy phép và điều khoản, và ảnh tải về chưa có bằng chứng quyền từng ảnh. Số 3.432 là số công bố, chưa phải số ảnh gốc dùng được.

**Số ảnh trước và sau lọc.** Open Images: 199 ảnh ứng viên, bỏ 32 ảnh có link Flickr đã chết, còn 167 (132 pool, 35 dev). LVIS/COCO: 76 ảnh pool. Tổng 243 dòng trong `data_manifest.csv` (206 pool, 35 dev, 2 `excluded`). Hai ảnh `excluded` là `oi-7625fb2fcd51907c` (trang Flickr nay ghi All rights reserved) và `oi-cff6f9cc8858db9d` (link Flickr chết), do Quân chốt ngày 2026-11-30. Kiểm trùng hoàn toàn bằng SHA-256: 243/243 checksum khác nhau (0 ảnh trùng). Kiểm gần trùng bằng pHash (thư viện `imagehash`, ngưỡng khoảng cách Hamming ≤ 8) trên 206 ảnh pool: 0 cặp nghi trùng; cặp gần nhất có khoảng cách 14. Trước khi chạy đã đối chiếu 206 ảnh với `data_manifest.csv`: đủ ID, 206/206 SHA-256 khớp.

**Chia tập** (`build_pool.py`, `seed=16`; số liệu sau khi bỏ 32 ảnh Open Images có link Flickr đã chết):

| Vai trò | Nguồn | Ảnh | Có xe ưu tiên (theo nhãn gốc) | Âm tính |
|---|---|---|---|---|
| pool | Open Images test | 130 (sau khi loại 2 ảnh) | 53 (cứu thương) | 77 |
| pool | LVIS val | 76 | 36 (cứu hỏa 25, cảnh sát 9, cứu thương 2) | 40 (32 có xe tải/buýt/van, 8 chỉ có xe con) |
| dev | Open Images validation | 35 | 8 | 27 |

Pool: **206 ảnh, 197 nhóm** (`group_id` = tác giả Open Images hoặc mã ảnh COCO), 89 ảnh mang nhãn xe ưu tiên theo nhãn gốc (43,2%; trước khi loại 2 ảnh Open Images là 91/208, cả hai ảnh bị loại đều mang nhãn xe ưu tiên). Mục tiêu kho khoảng 150-200 ảnh, thực tế 206; nhóm giữ nguyên, không cắt bớt. Ước lượng từ nhãn gốc: 39 ảnh thỏa S (có ≥ 2 phương tiện khác); con số chính thức chỉ biết sau khi chấm tay. Dev dùng để chọn câu mô tả CLIP; không đo kết quả trên dev. Không `group_id` nào xuất hiện ở cả pool và dev.

**Quyền.** `rights_status=allowed` cho mục đích học tập phi thương mại, ghi công tác giả; `share_allowed` là `review` (CC BY) hoặc `no` (NC/ND). Ảnh gốc **không** đưa lên repo, chỉ nộp ID, URL nguồn và checksum (xem `data_manifest.csv`). Mô hình: CLIP ViT-B/32 trọng số `openai`, giấy phép MIT (theo trang github.com/openai/CLIP). Người kiểm quyền: Lê Ngọc Bích Loan (2026-11-30, cột `rights_checked_by`). Đã mở toàn bộ 167 trang Open Images: 162 trang khớp CC BY 2.0, 4 ảnh tác giả đã đổi giấy phép sau khi phát hành, 1 link chết. Ở LVIS có 11/76 link Flickr đã chết, nhưng ảnh vẫn tải được từ máy chủ COCO. Chi tiết ở `evidence/rights_notes.md`.

**Giới hạn.**
- Ảnh Open Images là bản thumbnail 300K do Open Images tạo, ảnh LVIS là ảnh COCO gốc.
- Nhãn gốc chỉ nói *có xe ưu tiên*, không nói *trên đường*: cần kiểm tay theo quy tắc ở `submission.json`.
- LVIS gán nhãn liên hợp: ảnh âm tính LVIS chỉ có khoảng 15 ảnh được xác nhận vắng mặt xe ưu tiên; phần còn lại dựa vào kiểm tay.
- Dev chỉ có xe cứu thương (Open Images), nên câu mô tả chọn trên dev có thể thiên về loại xe này.
- Ba ảnh đã được Quân chốt ngày 2026-11-30 và manifest đã sửa tay: loại `oi-7625fb2fcd51907c` và `oi-cff6f9cc8858db9d`; giữ `lvis-000000020629` với `share_allowed=no` (xem `evidence/rights_notes.md`).
- Giấy phép ghi trong manifest là giấy phép lúc bộ dữ liệu phát hành. Trang Flickr hiện tại có thể ghi khác, hoặc đã chết (xem `evidence/rights_notes.md`).
- Một số ảnh cùng tác giả Flickr hoặc cùng camera có thể giống nhau; `group_id` chỉ gom theo tác giả Open Images.

### Cài đặt và chạy lại

**Môi trường đã chạy ra kết quả.** Dựng kho (`build_pool.py`): Python 3.12.1. Chạy `tune`, `select` (máy Khánh): Python 3.12.8, Windows, PowerShell, venv. Phiên bản thư viện ghi trong `requirements.txt`: numpy 2.5.2, pandas 2.2.3, pillow 12.3.0, scikit-learn 1.5.2 (chỉ dùng cho `loc-analysis`), certifi 2024.2.2, torch 2.14.1 (máy chạy dùng bản `2.14.1+cu130`), torchvision 0.29.1, open_clip_torch 4.2.2, timm 1.0.31. Mô hình: CLIP ViT-B/32 **QuickGELU**, trọng số `openai` (`MODEL = "ViT-B-32-quickgelu"`, tải lần đầu khoảng 600 MB). Trọng số openai được huấn luyện với QuickGELU, nên dùng cấu hình `ViT-B-32` thường sẽ bị open_clip cảnh báo lệch (commit `6b5de8b`). CLIP chạy trên **CPU** (mã không chuyển mô hình sang GPU), không cần GPU.

**Thứ tự đã chạy, đối chiếu được trong lịch sử git:**

| Commit | Việc |
|---|---|
| `6b5de8b` | Đổi mô hình sang `ViT-B-32-quickgelu`, trước khi tune |
| `b79a6bb` | `tune` trên 35 ảnh dev đã chấm tay theo S → **khóa** `evidence/config_frozen.json` (chọn P3, AP dev 0,733) |
| `624cac9` | Kiểm quyền: loại 2 ảnh khỏi pool, pool còn 206 ảnh. Dev và cấu hình khóa không đổi |
| `0709d2a` | `select` trên pool 206 ảnh → `evidence/selected.csv`, `review/review.html` |
| `e92cd49` | Gộp 2 người chấm mù, `apply`, `score` → `evidence/results.json` |

`select` đã được chạy một lần trên pool 208 ảnh, trước khi bước kiểm quyền loại 2 ảnh. Bản đó bị bỏ: không commit, không gửi người chấm. Sau đó `select` chạy lại trên pool 206 ảnh với **cùng cấu hình khóa** (P3, K=20, `seed=16`); không tham số nào được sửa sau khi thấy kết quả.

**Chạy lại từ repo sạch** (lệnh Windows PowerShell; macOS/Linux dùng `python3` và `source .venv/bin/activate`):

```powershell
git clone <link repo>; cd <thư mục repo>
python -m venv .venv; .\.venv\Scripts\Activate.ps1
$env:PYTHONUTF8 = "1"
pip install -r requirements.txt
python build_pool.py              # tải metadata + ảnh, tạo data/pool, data/dev, data/hidden_labels.csv
git restore data_manifest.csv     # BẮT BUỘC: build_pool.py ghi đè manifest về bản gốc 208 ảnh; lệnh này lấy lại bản đã kiểm quyền (206 ảnh)
python run_experiment.py score    # phải in: baseline 3/20 = 15.0%, proposed 5/20 = 25.0%
git status                        # evidence/results.json không đổi = tái lập đúng
```

- `score` chỉ cần `evidence/selected.csv` (đã chấm) và `data/hidden_labels.csv`, không cần CLIP. Repo **không** chứa `data/` (ảnh và nhãn gốc), nên phải chạy `build_pool.py` trước; nếu không, `score` báo thiếu `data/hidden_labels.csv`.
- Link Flickr chết dần theo thời gian, nên `build_pool.py` có thể tải thiếu ảnh. `score` không cần ảnh; `select` và `tune` thì cần.
- Chạy lại chọn ảnh: `python run_experiment.py select` ghi lại `evidence/selected.csv` với cột `verified` để trống. Sau đó `python run_experiment.py apply review/verifications.csv` rồi `score` để gắn lại kết quả chấm. `git diff evidence/` không đổi nghĩa là chọn lại ra đúng 40 ảnh như bản đã nộp.
- Chạy lại `tune` cần nhãn dev đã chốt `data/dev_labels_S.csv` (bản sao ở `evidence/dev_labels_S.csv`).
- Toàn bộ luồng, theo thứ tự: `build_pool.py` → `dev-review` (gói chấm dev) → `merge a.csv b.csv --out data/dev_labels_S.csv [--resolved r.csv]` → `tune` (khóa) → `select` → 2 người chấm mù `review/review.html` → `merge ... --out review/verifications.csv` → `apply review/verifications.csv` → `score`. Thêm `--dry-run` để thử luồng bằng điểm giả lập (ghi vào `dry_run/`, không phải kết quả).

`data/hidden_labels.csv` là nhãn gốc (có xe ưu tiên): baseline được đọc (đó là cách tìm của nó), CLIP **không** đọc, người chấm không mở tệp này.

**Đã kiểm tái lập:** clone repo sạch ở commit `e92cd49`, đặt `data/hidden_labels.csv`, chạy `score` → `evidence/results.json` trùng từng byte với bản đã commit. Xóa cột `verified` rồi chạy `apply review/verifications.csv` → `evidence/selected.csv` trùng từng byte với bản đã commit.

### Đối chứng và kết quả

Cùng kho (206 ảnh), cùng K=20, đơn vị đếm là ảnh. Mọi ảnh trong hai danh sách (35 ảnh khác nhau, 5 ảnh trùng) đã được hai người chấm mù theo quy tắc S; ảnh lệch ý kiến được hai người bàn lại và chốt từng ảnh.

| Cách | Đúng / K | precision@20 | Số nhóm cảnh |
|---|---|---|---|
| A, đối chứng: lọc theo tên lớp (89 ảnh có nhãn xe ưu tiên), chọn 20 ngẫu nhiên, `seed=16` | 3/20 | **15%** | 20 |
| B, đề xuất: CLIP ViT-B/32 QuickGELU (openai), câu mô tả P3 `a photo of an ambulance` chốt trên dev | 5/20 | **25%** | 20 |
| Chênh lệch B so với A | +2 ảnh | **+10 điểm phần trăm (gấp 1,67 lần)** | |

**Độ tin cậy của việc chấm.** Dev (35 ảnh): đồng ý ĐÚNG/SAI 34/35 (97,1%), kappa 0,84. Pool (35 ảnh cần chấm): đồng ý ĐÚNG/SAI 27/35 (77,1%), kappa 0,35; vị trí xe ưu tiên đồng ý 68,6%, kappa 0,47. Kappa pool thấp nghĩa là điều kiện "đủ 2 phương tiện khác" và "xe ở trên đường" còn khó chấm nhất quán.

**Nhận xét.**
- B hơn A, nhưng chỉ 2 ảnh trên 20. Mẫu nhỏ, nên đây chỉ là kết quả sơ bộ, không đủ để khẳng định B tốt hơn A. Chưa có kiểm định thống kê.
- Cả hai cách đều thấp. Với A, cả 17 ảnh sai đều mang nhãn xe ưu tiên: tên lớp cho biết *có* xe ưu tiên, không cho biết xe đó có ở trên đường hay có đủ 2 phương tiện khác. Với B, cả 20 ảnh được chọn đều có nhãn xe ưu tiên (CLIP tìm xe ưu tiên tốt), nhưng 15 ảnh vẫn không thỏa S.
- Số liệu A thấp hơn ước tính ban đầu (khoảng 43% ảnh có nhãn xe ưu tiên thỏa S). Ước tính đó dựa trên nhãn gốc và không tính điều kiện "xe ở trên đường" mà người chấm áp dụng.
- Câu mô tả P3 hơn P1, P2, P4 trên dev (AP 0,733 so với 0,486, 0,607, 0,618), nhưng dev chỉ có 4 ảnh S, nên lựa chọn này không chắc chắn.

Bằng chứng: `evidence/selected.csv`, `evidence/results.json`, `evidence/location.csv`, `evidence/config_frozen.json`, `review/verifications.csv`.

### Phân tích lỗi và bước tiếp theo

**Các nhóm lỗi** (số ảnh sai theo vị trí xe ưu tiên do người chấm ghi):

| Vị trí ghi nhận | A (17 ảnh sai) | B (15 ảnh sai) | Ý nghĩa |
|---|---|---|---|
| không trên đường | 8 | 7 | Xe ưu tiên đậu ở bãi đỗ, sân hoặc nền không phải đường: sai điều kiện 1 |
| trên đường | 5 | 8 | Xe nằm trên đường nhưng ảnh vẫn SAI: nhiều khả năng thiếu phương tiện khác (sai điều kiện 2), suy ra từ vị trí, chưa kiểm từng ảnh |
| không rõ | 4 | 0 | Xe ưu tiên chỉ là chi tiết nền hoặc bị cắt |

**Ca sai thật (đã xem ảnh).**
- `oi-72cf19b161689453` (B, hạng 2): ba xe cứu thương đậu cạnh nhau trong bãi đỗ trước một cửa hàng. CLIP chọn đúng vì ảnh có xe cứu thương rõ ràng, nhưng xe không ở trên đường nên SAI điều kiện 1. CLIP với câu `a photo of an ambulance` không phân biệt được "xe cứu thương" với "xe cứu thương ở trên đường".
- `oi-258a18e463bba2ce` (cả A và B chọn): xe cứu thương chạy trong một đoàn diễu hành, chỉ thấy rõ một xe dân dụng khác, nên thiếu phương tiện thứ hai. SAI điều kiện 2.
- `oi-daaa999b5eca6f4d` (B, hạng 10): ảnh cận cảnh xe cứu thương đậu bên lề đường, không có phương tiện khác trong khung. SAI điều kiện 2.
- `oi-39a5b533fb5a21b8` (A, hạng 1): ảnh hai người lính cứu hỏa ở tiền cảnh, xe cứu hỏa chỉ là nền. Nhãn gốc có xe ưu tiên nên lọc theo tên lớp chọn ảnh này.

**Giới hạn.**
- K=20 và chênh lệch 2 ảnh: chưa đủ để kết luận. Kappa pool 0,35: người chấm còn lệch ở điều kiện 2 và vị trí xe.
- Dev chỉ có 4 ảnh S, chỉ có xe cứu thương (Open Images), nên câu P3 (`a photo of an ambulance`) có thể thiên về loại xe này và không chọn lọc theo "giữa dòng xe".
- Thang chấm vị trí ban đầu thiếu lựa chọn cho ảnh không có xe ưu tiên; quy tắc bổ sung (ghi `khong_ro`) được chốt sau khi chấm dev, nên kappa vị trí dev (0,03) không dùng được.
- Ảnh tĩnh không cho biết xe đang chạy hay đỗ.

**Cách C (thử thêm, tùy chọn): CLIP + đếm xe.** Mã `run_c.py` (commit `25ba360`); cấu hình khóa ở `0e00c4a` *trước* khi chọn ảnh; danh sách chọn `247424f`; kết quả `4edba8f`. Detector SSDlite (huấn luyện trên COCO) đếm ô tô, xe buýt, xe tải, xe máy, xe đạp; giữ hộp có độ tin cậy ≥ 0,5 và rộng ≥ 4% ảnh; ảnh cần ≥ 3 phương tiện (tham số mặc định theo kế hoạch, không chỉnh theo dev hay pool). Hai biến thể:
- **C1** = câu P3 đã khóa của B + đếm xe: đo riêng đóng góp của bước đếm xe.
- **C2** = câu mô tả mới (một câu cho mỗi loại xe ưu tiên, có bối cảnh "giữa dòng xe"; thêm câu đối chứng như "a close-up photo of a single ambulance") + đếm xe. Câu này được viết **sau** khi xem lỗi của B trên pool, nên C2 là kết quả khám phá, có thể lạc quan.

| Cách | Đúng / 20 | precision@20 | Ảnh có xe ưu tiên (nhãn gốc) | Ảnh LVIS (cứu hỏa, cảnh sát) |
|---|---|---|---|---|
| A | 3 | 15% | 20 | 7 |
| B | 5 | 25% | 20 | 0 |
| C1 | 7 | 35% | 7 | 8 |
| C2 | 7 | 35% | 7 | 9 |

20 ảnh mới của C (chưa có trong A, B) được An và Loan chấm mù theo cùng quy tắc S; ảnh đã chấm ở A, B dùng lại kết quả cũ (`review/verifications_C.csv`, `evidence/results_C.json`). Cách đọc:
- C cao nhất nhưng chưa đủ để kết luận: Fisher p ≈ 0,27 so với A, p ≈ 0,73 so với B (K=20).
- C bổ sung đúng thứ B thiếu: 6/7 ảnh C chọn có xe ưu tiên là đúng S, và C tìm được xe cứu hỏa, xe cảnh sát (B thì không). C tìm thêm 7 ảnh đúng S mà A và B không có.
- Điểm yếu ngược với B: 13/20 ảnh C chọn **không có xe ưu tiên**. Detector đếm thiếu (pool chỉ 19/206 ảnh có ≥ 3 xe theo detector; trên dev 0/4 ảnh đúng S qua lọc), nên khi lọc cứng, C gần như lấy hết 19 ảnh đông xe nhất và điểm CLIP chỉ còn sắp thứ tự.
- C1 và C2 trùng 19/20 ảnh, nên **chưa đánh giá được** câu mô tả mới.
- `lvis-000000200335` đúng S nhưng nhãn gốc không ghi xe ưu tiên: bằng chứng nhãn LVIS không đầy đủ.

**Bước tiếp theo.** Cách tìm cần hiểu *quan hệ* của S, không chỉ nhận ra xe ưu tiên: (1) kết hợp CLIP với detector đếm phương tiện để loại ảnh thiếu xe (đã thử ở cách C; nên kết hợp hai điểm số, ví dụ CLIP × có đủ xe, thay vì lọc cứng, và dùng detector mạnh hơn); (2) thêm một bước kiểm tra bằng mô hình ngôn ngữ-ảnh cho điều kiện "trên đường"; (3) mở rộng dev để có nhiều ảnh S hơn khi chọn câu mô tả.

### Demo và đóng góp

| Người | Việc đã làm |
|---|---|
| Quân | Chốt S, K=20 và nguồn ảnh. Chốt quy tắc chấm và loại 2 ảnh chưa rõ quyền. Cùng Khánh chọn P3 trên dev. Viết mục vấn đề và các giới hạn. |
| Khánh | Cài môi trường, chạy CLIP, `tune` và `select` trên pool 206 ảnh. Viết mục cài đặt. Làm thêm cách C (C1 và C2 đều 7/20). |
| An | Viết hướng dẫn chấm. Chấm mù, gộp kết quả, `apply` và `score`. Viết mục kết quả và phân tích lỗi. |
| Loan | Kiểm giấy phép, pHash (0 cặp trùng), viết mục dữ liệu. Clone sạch và chạy lại `score` ra đúng 15% và 25%. |

So sánh P1–P4 trên dev đã làm: P3 có AP 0,733, cao hơn P4, P2 và P1. Chưa thử nhiều `seed`.
