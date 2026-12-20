# Phân tích và thiết kế: Hệ thống gom đơn thuốc theo khách (Nhà thuốc An Khang)

## 1. Input / Output từng chức năng

### Dữ liệu lưu trữ (trong `book`)
- `orders`: `dict[str, dict]` ánh xạ từ `mã đơn` (`DT0001`, ...) sang `{"phone": str, "items": list[tuple[str, int]]}`.
- `by_phone`: `dict[str, list[str]]` ánh xạ từ `số điện thoại` sang danh sách `mã đơn` theo thứ tự tạo.
- `next_num`: `int` lưu số thứ tự kế tiếp để sinh mã đơn `DTxxxx`.

### Chức năng 1 — Tạo đơn
- **Input:** `phone` (chuỗi số điện thoại), `raw_items` (chuỗi các dòng thuốc cách nhau bởi dấu phẩy).
- **Xử lý & Kiểm tra:**
  1. Bỏ toàn bộ khoảng trắng trong `phone`. Kiểm tra đúng 10 chữ số và bắt đầu bằng `0`.
  2. Tách `raw_items` theo dấu phẩy `,`. Với mỗi phần:
     - Cắt khoảng trắng hai đầu. Nếu rỗng (ví dụ có `,,` hoặc chuỗi rỗng) → báo lỗi.
     - Kiểm tra đúng dạng `MÃ xSỐ_LƯỢNG` (mã 2–8 ký tự chữ hoặc số, không phân biệt hoa thường; số lượng nguyên từ 1 đến 10).
     - Chuẩn hóa `MÃ` sang chữ hoa. Dùng `set` `seen` để kiểm tra lặp thuốc trong đơn.
  3. Chỉ **sau khi** tất cả kiểm tra đạt mới lấy `next_num` tạo mã đơn `DTxxxx`, lưu vào `orders` và `by_phone.setdefault(phone, []).append(code)`, rồi tăng `next_num` thêm 1.
- **Output thường:** Trả về mã đơn mới (ví dụ `DT0004`).
- **Output các bẫy (raises `ValueError`):**
  - SĐT sai: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`
  - Dòng thuốc sai dạng (thiếu `x`, SL 0/11, mã quá ngắn/dài, ký tự lạ, rỗng): `Dòng thuốc sai dạng: <phần sai>`
  - Thuốc lặp khác kiểu chữ (`PARA x1, VITC x2, para x3`): `Thuốc lặp trong đơn: <MÃ>`
  - Bẫy mã đơn liên tục: Đơn lỗi ném lỗi trước khi tăng `next_num` nên mã đơn kế tiếp không bị nhảy.

### Chức năng 2 — Tra cứu theo khách
- **Input:** `phone` (chuỗi số điện thoại), lựa chọn menu phụ `1` (danh sách đơn) hoặc `2` (thuốc mua nhiều nhất).
- **Output thường:**
  - Lựa chọn `1`: `Các đơn: DT0001, DT0003`
  - Lựa chọn `2`: `Mua nhiều nhất: VITC (4)` (nếu bằng nhau lấy thuốc xuất hiện trước).
- **Output bẫy:**
  - SĐT sai: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`
  - Khách chưa có đơn hoặc đã hủy hết đơn: `Khách <số> chưa có đơn`

### Chức năng 3 — Hủy đơn
- **Input:** `order_code` (mã đơn, chuẩn hóa bỏ khoảng trắng và viết hoa).
- **Xử lý:** Xóa khỏi `orders`, xóa mã khỏi `by_phone[phone]`. Nếu danh sách mã đơn của khách trở nên rỗng thì xóa key `phone` khỏi `by_phone`.
- **Output thường:** Xác nhận đã hủy đơn `<MÃ>`.
- **Output bẫy:** Đơn không tồn tại hoặc đã hủy: `Không có đơn <MÃ>`.

### Chức năng 4 — Thoát
- Kết thúc vòng lặp menu chính.

---

## 2. Luồng chương trình (Mã giả)

```text
book = make_book()
Lặp vô hạn:
    In menu chính (1. Tạo đơn, 2. Tra cứu theo khách, 3. Hủy đơn, 4. Thoát)
    Đọc choice
    Nếu choice == "1":
        Đọc phone, raw_items
        Thử gọi create_order(book, phone, raw_items) -> in mã đơn
        Nếu ValueError e -> in "Lỗi: " + str(e)
    Nếu choice == "2":
        Đọc phone, sub_choice
        Thử chuẩn hóa phone
        Nếu sub_choice == "1":
            Gọi get_customer_orders(book, phone) -> in "Các đơn: ..."
        Ngược lại nếu sub_choice == "2":
            Gọi get_top_medicine(book, phone) -> in "Mua nhiều nhất: <MÃ> (<SL>)"
        Ngược lại -> in thông báo chọn sai
        Nếu ValueError e -> in "Lỗi: " + str(e)
    Nếu choice == "3":
        Đọc code
        Thử gọi cancel_order(book, code) -> in "Đã hủy đơn <MÃ>"
        Nếu ValueError e -> in "Lỗi: " + str(e)
    Nếu choice == "4":
        Thoát vòng lặp
    Ngược lại:
        In thông báo chọn sai
```

---

## 3. Trạng thái hai dict sau từng thao tác của màn hình mẫu

### Trạng thái ban đầu (`make_book()`)
- `orders`:
  - `"DT0001"`: `{"phone": "0912345678", "items": [("PARA", 2), ("VITC", 1)]}`
  - `"DT0002"`: `{"phone": "0987654321", "items": [("AMOX", 1), ("PARA", 1)]}`
  - `"DT0003"`: `{"phone": "0912345678", "items": [("VITC", 3)]}`
- `by_phone`:
  - `"0912345678"`: `["DT0001", "DT0003"]`
  - `"0987654321"`: `["DT0002"]`
- `next_num`: `4`

### Sau lượt 1 (Tra cứu `0912345678`, chọn `1` - Danh sách đơn)
- Chỉ đọc `by_phone["0912345678"]` → `["DT0001", "DT0003"]`.
- `orders`, `by_phone`, `next_num`: **Không thay đổi**.

### Sau lượt 2 (Tra cứu `0912345678`, chọn `2` - Thuốc mua nhiều nhất)
- Chỉ đọc các đơn của `0912345678`: `PARA` = 2, `VITC` = 1 + 3 = 4 → `VITC (4)`.
- `orders`, `by_phone`, `next_num`: **Không thay đổi**.

### Sau lượt 3 (Tạo đơn `0987654321`, `PARA x1, VITC x2, para x3`)
- Phát hiện thuốc lặp `PARA` trong `set` → ném lỗi `Thuốc lặp trong đơn: PARA`.
- `orders`, `by_phone`, `next_num`: **Không thay đổi** (`next_num` vẫn là `4`).

### Sau lượt 4 (Tạo đơn `0987654321`, `AMOX 2`)
- Phát hiện sai dạng → ném lỗi `Dòng thuốc sai dạng: AMOX 2`.
- `orders`, `by_phone`, `next_num`: **Không thay đổi** (`next_num` vẫn là `4`).

---

## 4. Phân tích thiết kế & Độ phức tạp (Big-O)

### Vì sao tạo mã đơn *sau* khi kiểm tra xong dữ liệu?
- Nếu cấp mã đơn (tăng `next_num`) trước khi kiểm tra SĐT và danh sách thuốc, khi đơn bị lỗi thì mã đơn đó bị bỏ trống (nhảy số, ví dụ `DT0003` lên `DT0005`).
- Việc kiểm tra toàn bộ dữ liệu trước khi sinh mã đảm bảo tính **liên tục** của mã đơn và giữ cho `book` không bị lưu dữ liệu rác.

### So sánh Big-O khi tra đơn theo khách
Gọi `N` là tổng số đơn của cả chuỗi nhà thuốc, `k` là số đơn của một khách cụ thể (`k << N`).
- **Bản cũ (duyệt `list` toàn bộ đơn):** Phải duyệt qua mọi phần tử để lọc đúng SĐT → độ phức tạp thời gian **$O(N)$** cho mỗi lần tra. Với 30.000 đơn và 3.000 lần tra → $30.000 	imes 3.000 = 90.000.000$ phép duyệt.
- **Bản mới (`dict` `by_phone` ánh xạ sang `list` mã đơn):** Tra cứu hash table theo khóa `phone` tốn **$O(1)$** trung bình, chỉ duyệt đúng `k` đơn của khách đó → **$O(1 + k)$**. Với 30.000 đơn / 3.000 khách ($k pprox 10$) và 3.000 lần tra → chỉ khoảng $30.000$ thao tác, chạy trong vài mili-giây.
- **Kiểm tra thuốc lặp bằng `set`:** Tra cứu và thêm phần tử vào `set` tốn **$O(1)$** trung bình, nên kiểm tra `m` dòng thuốc trong một đơn chỉ tốn **$O(m)$**.
