---
name: hoc-giong
description: So bản nháp người dùng đã sửa trong nhap/ với bản gốc trong nhap/.goc/, rút ra tối đa 5 quy tắc giọng văn và cập nhật giong-van.md sau khi được đồng ý. Dùng khi người dùng gõ /hoc-giong, "học giọng của tôi", "rút kinh nghiệm từ bản tôi sửa".
---

# Học giọng

1. Nếu người dùng dán nhận xét chép từ khung xem thử, ghi phần "Chữ đã sửa" vào `nhap/` trước.
2. Chạy `python scripts/nhap.py so-sanh`. Không có khác biệt thì nói rõ là chưa có gì để học, chỉ cách sửa, rồi dừng. Không tự nghĩ ra quy tắc.
3. Bỏ qua các file đã ghi ở mục "Đã học từ" trong `giong-van.md`, trừ khi có chỗ sửa mới.
4. Rút ra **tối đa 5 quy tắc**. Mỗi quy tắc gồm: một câu làm theo được, một ví dụ trước và sau chép nguyên từ bản sửa, và số lần gặp.
   - Ưu tiên chỗ sửa lặp lại từ 2 lần. Chỉ gặp 1 lần thì ghi là "mới thấy một lần".
   - Sửa lỗi chính tả hoặc sửa thông tin sai không phải là giọng văn. Báo riêng.
5. **Hỏi người dùng trước khi ghi.** Đưa danh sách, để họ chọn giữ quy tắc nào.
6. Ghi quy tắc được chọn vào `giong-van.md`. Trái với quy tắc cũ thì thay quy tắc cũ, không để cả hai. Từ cần tránh thì thêm vào dòng "Tránh:", đặt trong ngoặc kép để `kiem-tra` tự bắt.
7. Thêm tên file vào mục "Đã học từ".
