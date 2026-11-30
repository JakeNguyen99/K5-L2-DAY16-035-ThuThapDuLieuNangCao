# Ghi chú kiểm quyền nguồn ảnh (bước 5)

Người kiểm: Lê Ngọc Bích Loan. Ngày kiểm: 2026-11-30.

## Cách kiểm

- **Open Images (167 ảnh: 132 pool, 35 dev):** mở **toàn bộ** 167 trang `source_url` (trang ảnh trên Flickr), lấy giấy phép đang ghi trên trang rồi so với `license_ref` (CC BY 2.0).
- **LVIS/COCO (76 ảnh pool):** kiểm **toàn bộ** 76 link `source_url` (file ảnh `staticflickr`) xem còn sống không. Với 8 ảnh mẫu, mở thêm trang ảnh Flickr (`flickr.com/photo.gne?id=<mã ảnh>`) để so giấy phép với `license_ref`.
- Chỉ đọc trang công khai, không đăng nhập Flickr.

## Kết quả tóm tắt

| Nguồn | Đã kiểm | Khớp `license_ref` | Cần lưu ý |
|---|---|---|---|
| Open Images | 167/167 trang | 162 | 1 link chết, 4 ảnh tác giả đã đổi giấy phép (bảng A) |
| LVIS/COCO (link) | 76/76 link | 65 link còn sống | 11 link chết (bảng B) |
| LVIS/COCO (giấy phép, mẫu) | 8 trang | 5/5 trang mở được | 2 trang chết, 1 trang bắt đăng nhập |

Nhìn chung, giấy phép trong manifest đúng với giấy phép lúc bộ dữ liệu được phát hành. Các chỗ lệch đều do trang Flickr đã thay đổi sau đó (ảnh bị xóa hoặc tác giả đổi giấy phép), không phải do manifest ghi sai.

## A. Open Images: các ảnh lệch (đều thuộc pool)

| sample_id | group_id | Trên trang Flickr hôm nay | Nhận xét |
|---|---|---|---|
| oi-cff6f9cc8858db9d | oi-jencu | 404, ảnh đã bị xóa | Link chết thêm, ngoài 32 ảnh README nói đã bỏ |
| oi-7625fb2fcd51907c | oi-derek-j-ewing | **All rights reserved** | Nghi ngờ nhất, xem ghi chú bên dưới |
| oi-996fb54233c8c3f5 | oi-the-conmunity-pop-culture-geek | CC BY-NC 2.0 | Tác giả đổi giấy phép |
| oi-92e09e07700ba124 | oi-chris-sampson | CC BY-SA 2.0 | Tác giả đổi giấy phép |
| oi-3fc30c8644f09b0f | oi-daniel-lobo | Public Domain (CC0) | Đổi sang giấy phép thoáng hơn, không có rủi ro |

**Ghi chú.** Giấy phép CC không thu hồi được. Open Images nhận các ảnh này khi chúng còn là CC BY 2.0 (metadata 2018_04), nên bản thumbnail do Open Images phát hành vẫn dùng được theo CC BY 2.0. Tuy vậy, người xem mở `source_url` hôm nay sẽ thấy giấy phép khác với manifest. Đề xuất:
- Giữ `license_ref` như cũ, vì đó là giấy phép lúc lấy ảnh.
- Với `oi-7625fb2fcd51907c` (nay ghi All rights reserved), đề xuất đổi `share_allowed` từ `review` sang `no` cho an toàn, hoặc Quân quyết định loại ảnh khỏi pool. Quân đã chốt: loại khỏi pool (xem mục "Quyết định của Quân" cuối file).

## B. LVIS/COCO: 11 link `source_url` đã chết (đều thuộc pool)

| sample_id | Mã lỗi | Giấy phép theo manifest |
|---|---|---|
| lvis-000000007386 | 404 | CC BY-NC-ND 2.0 |
| lvis-000000020629 | 404 | CC BY 2.0 |
| lvis-000000056132 | 404 | CC BY-NC-ND 2.0 |
| lvis-000000064089 | 404 | CC BY-NC-ND 2.0 |
| lvis-000000165169 | 404 | CC BY-ND 2.0 |
| lvis-000000311909 | 404 | CC BY-NC-SA 2.0 |
| lvis-000000401951 | 410 | CC BY-NC-ND 2.0 |
| lvis-000000423019 | 410 | CC BY-NC-ND 2.0 |
| lvis-000000441468 | 404 | CC BY-ND 2.0 |
| lvis-000000517975 | 404 | CC BY-NC-SA 2.0 |
| lvis-000000568050 | 404 | CC BY-NC-ND 2.0 |

**Ghi chú.** `build_pool.py` tải ảnh LVIS từ `coco_url` (máy chủ COCO), không tải từ `flickr_url`. Vì vậy 11 ảnh này vẫn tải được, nhưng không còn kiểm được giấy phép trên trang gốc. Khi đó chỉ dựa vào trường `license` trong COCO 2017. 10/11 ảnh là NC hoặc ND (`share_allowed=no`), nên không làm tăng rủi ro chia sẻ. Riêng `lvis-000000020629` (CC BY, `share_allowed=review`) đề xuất hạ xuống `no`, vì không còn trang gốc để ghi công tác giả.

## C. LVIS/COCO: 8 ảnh mẫu đã so giấy phép

| sample_id | Trang Flickr | Manifest | Khớp? |
|---|---|---|---|
| lvis-000000236068 | CC BY-NC 2.0 | CC BY-NC 2.0 | Có |
| lvis-000000255889 | CC BY-NC 2.0 | CC BY-NC 2.0 | Có |
| lvis-000000500613 | CC BY-NC-ND 2.0 | CC BY-NC-ND 2.0 | Có |
| lvis-000000449004 | CC BY-NC-ND 2.0 | CC BY-NC-ND 2.0 | Có |
| lvis-000000569030 | CC BY-NC-ND 2.0 | CC BY-NC-ND 2.0 | Có |
| lvis-000000189735 | Bắt đăng nhập (ảnh bị hạn chế hoặc an toàn) | CC BY-NC 2.0 | Không kiểm được, file ảnh vẫn tải được |
| lvis-000000020629 | 404 | CC BY 2.0 | Không kiểm được (bảng B) |
| lvis-000000311909 | 404 | CC BY-NC-SA 2.0 | Không kiểm được (bảng B) |

## Giới hạn về quyền (để đưa vào README hoặc lúc demo)

- 65/76 ảnh LVIS/COCO có giấy phép NC hoặc ND, nên **không chia sẻ lại ảnh gốc**. Repo chỉ chứa ID, URL và checksum.
- Open Images: ảnh Flickr CC BY 2.0, `share_allowed=review`, phải ghi công tác giả (đã có trong `license_ref`).
- Giấy phép trên Flickr có thể đổi theo thời gian (4/167 ảnh Open Images đã đổi). Manifest ghi giấy phép **lúc bộ dữ liệu phát hành**.
- Link Flickr chết dần: thêm 1 ảnh Open Images và 11 link LVIS đã chết (tính đến 2026-11-30), ngoài 32 ảnh Open Images đã bỏ từ trước.
- Roboflow đã loại vì **không xác minh được quyền từng ảnh**. Nhóm không kiểm trang Roboflow trong bước này.

## Quyết định của Quân (2026-11-30) và cách đã sửa `data_manifest.csv`

Sửa tay từng dòng, không chạy lại `build_pool.py` (script này ghi đè manifest).

| sample_id | Quyết định | Thay đổi trong manifest | Lý do |
|---|---|---|---|
| oi-7625fb2fcd51907c | Loại khỏi pool | `role=excluded`, `rights_status=blocked` | Trang Flickr hiện ghi All rights reserved; quy ước chưa rõ quyền thì loại |
| lvis-000000020629 | Giữ trong pool | `share_allowed=no`; thêm vào `license_ref`: link Flickr chết, giấy phép theo trường `license` của COCO | Không xác nhận lại được giấy phép trên Flickr |
| oi-cff6f9cc8858db9d | Loại | `role=excluded`, `rights_status=review` | Link chết, nhất quán với 32 ảnh Open Images đã bỏ trước đó |

Kết quả: pool còn **206 ảnh** (Open Images 130, LVIS 76; 197 nhóm), dev 35, excluded 2, tổng 243 dòng. Không cắt bớt pool: báo cáo ghi rõ mục tiêu khoảng 150-200, thực tế 206.
