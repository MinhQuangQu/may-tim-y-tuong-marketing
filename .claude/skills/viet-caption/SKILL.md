---
name: viet-caption
description: Viết caption Facebook tiếng Việt cho các ý tưởng đã tìm được, mỗi ý một bản ngắn và một bản kể chuyện, lưu vào nhap/ rồi tạo khung xem thử giống Facebook. Dùng khi người dùng gõ /viet-caption 2 5 7, "viết caption cho ý số ...", "viết bài cho tất cả các ý".
---

# Viết caption

Số thứ tự các ý cần viết: $ARGUMENTS (trống hoặc "tất cả" là viết hết)

## 1. Chuẩn bị
- Đọc file mới nhất trong `y-tuong/`, `giong-van.md`, `khung-bai.md`.
- Mở lại trang gốc của từng ý và đọc nguyên văn. Đừng viết chỉ từ bản tóm tắt trong `y-tuong/`. Thấy bản tóm tắt sai thì sửa luôn và báo lại.

## 2. Viết
Mỗi ý một file `nhap/<ngày>-<ma_chien_dich>.md`:

```markdown
---
tieu_de: Tiệm bánh đắt khách nhờ bánh xấu
y_tuong: 2026-12-22 số 1
ma_chien_dich: banh-kem-xau
kieu: 1
anh: anh/2026-12-22-banh-kem-xau.jpg
nguon_anh: Tên người chụp / Tên báo
goi_y_anh: ảnh người dùng tự chụp hoặc tự vẽ được, để dùng khi không lấy được ảnh
link_anh: trang có ảnh đó
---

## Bản ngắn
(dưới 80 từ)

Nguồn: <thương hiệu, agency nếu biết>, theo <trang>: <link>
#hashtag

## Bản kể chuyện
(120-180 từ)

Nguồn: ...
#hashtag
```

- Hai bản mở bằng hai câu khác nhau.
- Con số, tên riêng, câu trích đều phải có trong trang gốc. Không suy ra giới tính, cảm xúc hay kết quả mà trang gốc không nói.
- Viết lại bằng lời của mình, không dịch nguyên đoạn.
- Concept, bài dự thi, trò đùa thì nói rõ trong caption.

## 3. Lấy ảnh
1. `python scripts/anh.py liet-ke <link trang gốc>` để xem ảnh và chú thích.
2. `python scripts/anh.py tai <link ảnh> <ngày>-<ma_chien_dich>`. Trang chặn tải thì `python scripts/anh.py chup <link trang> <ngày>-<ma_chien_dich>` để chụp màn hình. Vẫn không được, hoặc trang đòi đăng nhập hay captcha: tìm ảnh ở trang khác, không có thì để trống `anh`.
3. **Mở ảnh ra xem** trước khi dùng:
   - Đúng thứ bài đang kể. Ảnh của tiệm khác, sản phẩm khác thì chọn ảnh khác hoặc ghi rõ trong `nguon_anh`.
   - Caption khớp với ảnh. Lệch thì sửa caption.
   - Ưu tiên ảnh sản phẩm, biển, cửa hàng. Tránh ảnh rõ mặt khách hàng, không dùng ảnh rõ mặt trẻ em.
   - Giữ nguyên dấu bản quyền trên ảnh, không cắt, không xóa.
4. `nguon_anh` ghi đúng tên người chụp hoặc đơn vị ghi trên trang gốc. Trang không ghi thì viết "đăng trên <tên trang>". Khung xem thử tự thêm dòng "Ảnh: ..." vào bài.

## 4. Tự kiểm tra
1. `python scripts/nhap.py kiem-tra`. Sửa hết lỗi. Đối chiếu từng con số nó liệt kê với trang gốc.
2. Đọc riêng câu đầu của từng bản: có muốn đọc tiếp không? Không thì viết lại.
3. `python scripts/nhap.py luu-goc` để lưu bản gốc vào `nhap/.goc/`. Từ lúc này không sửa `.goc` nữa.
4. `python scripts/nhap.py xem-thu` để tạo `xem-thu.html`.
5. Cập nhật kho: `python scripts/kho.py cap-nhat` với `trang_thai` là `da_viet`.

## 5. Trả lời
Bảng gọn: số, câu mở của bản ngắn, link tới file nháp. Nhắc mở `xem-thu.html`. Không tự đăng bài lên đâu cả.

Khi người dùng dán nhận xét chép từ khung xem thử: ghi phần "Chữ đã sửa" vào đúng bản trong `nhap/` (không đụng `.goc`), làm theo ghi chú, chạy lại `kiem-tra` và `xem-thu`.
