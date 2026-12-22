---
name: tim-y-tuong
description: Tìm 10 ý tưởng marketing, sản phẩm, bao bì, quảng cáo lạ và hay từ nguồn nước ngoài và Việt Nam, chấm điểm, ghi vào y-tuong/<ngày>.md. Dùng khi người dùng gõ /tim-y-tuong, "tìm ý tưởng", "chạy skill tim-y-tuong", có thể kèm chủ đề như "bao bì Tết".
---

# Tìm ý tưởng

Chủ đề người dùng nêu (có thể trống): $ARGUMENTS

Đọc `tieu-chi.md` và `nguon.yaml` trước khi bắt đầu. Các bước không phụ thuộc nhau thì chạy song song.

## 1. Gom bài
1. `python scripts/kho.py lay --ngay 14`. Giữ lại bảng nguồn để báo ở cuối.
2. Đọc các nguồn `kieu: web` không có `bi_chan` bằng WebFetch, mỗi nguồn một lần. Không có WebFetch thì dùng agent `web-fetch`. Nguồn trả 403, trang rỗng hoặc đòi đăng nhập: bỏ qua, thêm dòng `bi_chan: "<lỗi> khi thử <ngày>"` vào `nguon.yaml`, và báo lại.
3. Chạy 3-4 lượt WebSearch theo chủ đề người dùng nêu. Không có chủ đề thì lấy bằng `python scripts/kho.py chu-de`. Ít nhất một lượt bằng tiếng Việt. Được lấy ý tưởng cũ tới 24 tháng.
   - Loại tên miền đã bị chặn khỏi kết quả (`blocked_domains`), vì không mở được trang gốc.
   - Tìm bằng tiếng Việt hay ra bài SEO "10 mô hình quán độc đáo". Bỏ qua, tìm bài báo kể về một quán, một người cụ thể.
   - Bài tổng hợp chỉ để tìm tên chiến dịch. Sau đó phải tìm bài riêng về chiến dịch đó.
4. Thêm bài tìm được vào kho: `python scripts/kho.py them`, đưa JSON qua stdin:
   `[{"url": "...", "tieu_de": "...", "tom_tat": "...", "nguon": "...", "ngay_dang": "YYYY-MM-DD"}]`
   Bài trả về `trang_thai` khác `moi` là đã xét ở lần trước, không dùng lại.

## 2. Lọc
1. **Vòng 1:** `python scripts/kho.py moi`, lọc theo tiêu đề và tóm tắt, còn khoảng 25. Dòng đầu `ma_da_chon` là các chiến dịch đã đưa ở lần trước, loại hết, kể cả khi nằm trên trang khác.
2. **Vòng 2:** mở trang gốc của tối đa 15 bài tốt nhất, chấm điểm theo `tieu-chi.md`. Với tiêu chí "Còn mới ở Việt Nam", tìm nhanh bằng tiếng Việt.
3. Chọn tối đa 10, điểm từ 70 trở lên, với điều kiện:
   - không quá 3 ý từ một nguồn
   - ít nhất 2 ý của Việt Nam nếu đạt điểm
   - ít nhất 3 loại khác nhau (bao bì, ngoài trời, sản phẩm, video, sự kiện, cửa hàng...)
   - hai ý cùng một chiêu thì chỉ giữ ý mạnh hơn

   Không đủ 10 thì đưa ít hơn và nói rõ. Không hạ chuẩn cho đủ số.
4. Với ý được chọn, tìm video hoặc hình chính thức (kênh của thương hiệu hoặc agency). Chỉ lưu link.

## 3. Ghi kết quả
Ghi `y-tuong/<YYYY-MM-DD>.md`. File của ngày đó đã có thì thêm hậu tố `-2`, `-3`, không ghi đè. Mẫu mỗi ý:

```markdown
## 1. <Tên ý tưởng, kể được trong một câu> (<điểm> điểm)
- **Thương hiệu / nước / thời gian:** ...
- **Chuyện gì:** 2 câu, chỉ dùng thông tin có trong trang gốc
- **Vì sao lạ:** 1 câu
- **Bài học cho shop nhỏ:** 1 câu, cụ thể
- **Góc viết gợi ý:** 1 câu
- **Link gốc:** ...
- **Video / hình chính thức:** ... (hoặc "chưa tìm thấy")
- **Chưa chắc:** điều gì chưa kiểm chứng được, nếu có
```

Ghi rõ nếu là concept, đồ án hoặc trò đùa. Con số do thương hiệu hoặc chủ quán tự nói thì ghi là "theo ...".

Cuối file có bảng nguồn (được / lỗi / bỏ qua) và danh sách ý suýt được chọn, mỗi ý một dòng kèm lý do.

## 4. Cập nhật kho
`python scripts/kho.py cap-nhat`, đưa JSON qua stdin:
`[{"url": "...", "diem": 88, "trang_thai": "chon", "ma_chien_dich": "ikea-marathon-trong-cua-hang"}]`
- Ý được chọn: `chon`, bắt buộc có `ma_chien_dich` (không dấu, nối bằng gạch ngang).
- Bài đã xét mà bỏ: `loai`. Bài hay nhưng hết chỗ: để nguyên `moi`.
- Lệnh báo trùng chiến dịch thì thay ý đó bằng ý khác.

## 5. Trả lời trong khung chat
Chỉ in bảng gọn: số thứ tự, ý tưởng trong một câu, điểm, link. Thêm một dòng nếu có nguồn lỗi hoặc hôm nay ít ý.
