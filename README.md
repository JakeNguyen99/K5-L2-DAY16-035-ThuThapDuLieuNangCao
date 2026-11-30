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

**Tài liệu kỹ thuật.** *(Nhóm điền: đã đọc phần nào, tóm tắt 2–3 câu.)*
- Radford và cộng sự, *Learning Transferable Visual Models From Natural Language Supervision* (CLIP), arXiv:2103.00020, 2021.
- Kuznetsova và cộng sự, *The Open Images Dataset V4*, arXiv:1811.00982 (cách gán nhãn, giấy phép và quy tắc nhãn có/không có).
- Gupta và cộng sự, *LVIS: A Dataset for Large Vocabulary Instance Segmentation*, arXiv:1908.03195 (gán nhãn liên hợp: một lớp vắng trong danh sách nhãn không chứng minh lớp đó vắng mặt trong ảnh).

**Lý do chọn phương pháp.** CLIP chạy được trên CPU, không cần huấn luyện lại (đúng yêu cầu lab). Đối chứng là lọc theo tên lớp (nhãn gốc có xe ưu tiên) rồi chọn K ngẫu nhiên với `seed=16`, vì đây là cách tìm đơn giản nhất khi có nhãn. Phép so sánh dùng chung kho và chung K.

### Dữ liệu và quyền sử dụng

**Lý do chọn.** Hai nguồn đều có giấy phép và URL nguồn **từng ảnh**, và có nhãn xe ưu tiên để dựng kho đủ ca đúng:
- [Open Images V7](https://www.github.com/openimages/dataset/blob/main/READMEV2.md): lớp `Ambulance`. Ảnh Flickr CC BY 2.0, có tác giả, URL và MD5. Nhãn box do Google phát hành CC BY 4.0.
- [LVIS v1](https://dl.fbaipublicfiles.com/LVIS/lvis_v1_val.json.zip) (nhãn trên ảnh COCO 2017): lớp `ambulance`, `fire_engine`, `police_cruiser`. Giấy phép ảnh theo trường `license` của COCO (nhiều ảnh là NC hoặc ND, dùng cho lab phi thương mại, `share_allowed=no`).

Đã loại bộ Roboflow `smarttrafficsignal/emergency_vehicles_detection` (v1, công bố 3.432 ảnh, lớp `ambulance`, `emergency`, `emergency-vehicles`) vì chưa xác minh được quyền dùng ảnh và nhãn: ngày 2026-11-30 trang dự án bị chặn bằng bước kiểm tra bot nên không đọc được giấy phép và điều khoản, và ảnh tải về chưa có bằng chứng quyền từng ảnh. Số 3.432 là số công bố, chưa phải số ảnh gốc dùng được.

**Số ảnh trước và sau lọc.** Open Images: 199 ảnh ứng viên, bỏ 32 ảnh có link Flickr đã chết, còn 167 (132 pool, 35 dev). LVIS/COCO: 76 ảnh pool. Tổng 243 dòng trong `data_manifest.csv` (206 pool, 35 dev, 2 `excluded`). Hai ảnh `excluded` là `oi-7625fb2fcd51907c` (trang Flickr nay ghi All rights reserved) và `oi-cff6f9cc8858db9d` (link Flickr chết), do Quân chốt ngày 2026-11-30. Kiểm trùng hoàn toàn bằng SHA-256: 243/243 checksum khác nhau (0 ảnh trùng). Kiểm gần trùng bằng pHash: *chưa chạy, sẽ ghi kết quả ở đây sau bước 14*.

**Chia tập** (`build_pool.py`, `seed=16`; số liệu sau khi bỏ 32 ảnh Open Images có link Flickr đã chết):

| Vai trò | Nguồn | Ảnh | Có xe ưu tiên (theo nhãn gốc) | Âm tính |
|---|---|---|---|---|
| pool | Open Images test | 130 (sau khi loại 2 ảnh) | *cập nhật từ `data/hidden_labels.csv`* | *cập nhật từ `data/hidden_labels.csv`* |
| pool | LVIS val | 76 | 36 (cứu hỏa 25, cảnh sát 9, cứu thương 2) | 40 (32 có xe tải/buýt/van, 8 chỉ có xe con) |
| dev | Open Images validation | 35 | 8 | 27 |

Pool: **206 ảnh, 197 nhóm** (`group_id` = tác giả Open Images hoặc mã ảnh COCO), số ảnh mang nhãn xe ưu tiên theo nhãn gốc: *chưa cập nhật sau khi loại 2 ảnh* (91/208 trước khi loại; số mới đếm từ `data/hidden_labels.csv`). Mục tiêu kho khoảng 150-200 ảnh, thực tế 206; nhóm giữ nguyên, không cắt bớt. Ước lượng từ nhãn gốc: 39 ảnh thỏa S (có ≥ 2 phương tiện khác); con số chính thức chỉ biết sau khi chấm tay. Dev dùng để chọn câu mô tả CLIP; không đo kết quả trên dev. Không `group_id` nào xuất hiện ở cả pool và dev.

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

Python 3.12.1. Thư viện: xem `requirements.txt` (numpy 2.5.2, pandas 2.2.3, pillow 12.3.0, torch 2.15.0; `open_clip_torch` cần cài, *nhóm ghi phiên bản sau khi cài bằng `pip freeze`*). Chạy trên CPU.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python3 build_pool.py                                      # dựng pool + data_manifest.csv (xóa data/pool, data/dev rồi tải lại)
python3 run_experiment.py dev-review                       # tạo dev_review_pack.zip: gửi cho 2 người chấm dev theo S
python3 run_experiment.py merge a.csv b.csv --out data/dev_labels_S.csv [--resolved r.csv]   # gộp 2 người chấm, in tỷ lệ đồng ý và kappa
python3 run_experiment.py tune                             # chốt câu mô tả CLIP trên dev -> evidence/config_frozen.json (KHÓA)
python3 run_experiment.py select                           # chọn K=20 ảnh cho baseline và proposed -> evidence/selected.csv, review_pack.zip
# 2 người chấm mù từng ảnh trong review/review.html, mỗi người tải verifications.csv riêng
python3 run_experiment.py merge a.csv b.csv --out review/verifications.csv [--resolved r.csv]
python3 run_experiment.py apply review/verifications.csv   # gộp kết quả chấm vào selected.csv
python3 run_experiment.py score                            # precision@K, số nhóm cảnh, ví dụ sai -> evidence/results.json
```

Bước chạy lại khi demo: `python3 run_experiment.py score` (đọc `evidence/selected.csv` đã chấm) hoặc `select` để chọn lại. Thêm `--dry-run` để thử luồng chạy bằng điểm giả lập, ghi vào `dry_run/` (không phải kết quả). Mô hình CLIP tải về lần đầu (~600 MB).

`data/hidden_labels.csv` là nhãn gốc (có xe ưu tiên): baseline được đọc (đó là cách tìm của nó), CLIP **không** đọc, người chấm không mở tệp này.

### Đối chứng và kết quả

**CHƯA CÓ KẾT QUẢ.** Điền sau khi chạy `select`, kiểm tay và `score`. Không điền số giả.

- Đối chứng: lọc theo tên lớp (các ảnh mang nhãn xe ưu tiên trong pool, số đếm ở mục Chia tập), chọn K=20 ngẫu nhiên, `seed=16`. Đề xuất: CLIP ViT-B/32 QuickGELU (trọng số openai) zero-shot, câu mô tả chốt trên dev đã chấm theo S. Cùng pool (206 ảnh), cùng K=20, đơn vị đếm là ảnh.
- Bảng: precision@20 = đúng/20 cho mỗi cách, số nhóm cảnh, chênh lệch (điểm phần trăm; nếu đối chứng bằng 0 thì chỉ báo chênh lệch tuyệt đối).
- Bằng chứng: `evidence/selected.csv`, `evidence/results.json`, `evidence/config_frozen.json`, `review/review.html`.

### Phân tích lỗi và bước tiếp theo

**CHƯA ĐIỀN.** Sau khi có `results.json`, nêu ít nhất một ca sai thật (mã ảnh, vì sao sai) và một giới hạn. Gợi ý các ca cần để ý (chưa kiểm chứng): xe bán kem hoặc xe van trắng bị nhầm là xe cứu thương; ảnh nền trắng hoặc bên trong xe cứu thương (có xe nhưng không ở trên đường); xe cứu hỏa nhỏ hoặc ở xa trong ảnh; nhãn gốc LVIS và kiểm tay khác nhau (`label_disagreements` trong `results.json`).

### Demo và đóng góp

**CHƯA ĐIỀN.** Ghi mỗi thành viên làm gì, bước đã demo (`score` hoặc `select`) và lời giải thích một ca sai. Thử thách bổ sung (+15) gợi ý: so sánh các câu mô tả P1–P4 trong `run_experiment.py` hoặc chạy thêm với nhiều `seed` cho đối chứng ngẫu nhiên.
