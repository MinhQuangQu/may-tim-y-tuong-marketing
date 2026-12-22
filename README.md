# Máy tìm ý tưởng marketing sáng tạo

Công cụ chạy bằng Claude Code, giúp chủ shop nhỏ và người tự làm nội dung ở Việt Nam tìm ý tưởng marketing, sản phẩm, bao bì, quảng cáo từ nguồn nước ngoài và Việt Nam.

## Cài đặt

```
python -m pip install -r requirements.txt
```

## Cách dùng

Mở thư mục này bằng Claude Code rồi gõ:

- `/tim-y-tuong`: tìm 10 ý tưởng, chấm điểm, ghi vào `y-tuong/`.
- `/viet-caption 2 5 7`: viết caption Facebook cho các ý đã chọn, lưu vào `nhap/`.
- `/hoc-giong`: rút quy tắc giọng văn từ bản bạn đã sửa.

Kế hoạch đầy đủ ở `plan.md`.

## Lưu ý

Thư mục ảnh `anh/` và kho bài `data/` không nằm trong repo vì chứa nội dung của bên thứ ba. Ảnh trong `xem-thu.html` vì vậy sẽ không hiện khi mở từ bản clone.
