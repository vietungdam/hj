import re

PHONE_PATTERN = re.compile(r"^0\d{9}$")
ITEM_PATTERN = re.compile(r"^([A-Za-z0-9]{2,8})\s+[xX](\d+)$")


def normalize_phone(phone):
    """Bỏ khoảng trắng và kiểm tra số điện thoại gồm 10 chữ số bắt đầu bằng 0."""
    cleaned = "".join(phone.split())
    if not PHONE_PATTERN.match(cleaned):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")
    return cleaned


def parse_items(raw_items):
    """Tách chuỗi dòng thuốc, kiểm tra định dạng và phát hiện thuốc lặp bằng set."""
    items = []
    seen = set()
    parts = raw_items.split(",")
    for part in parts:
        token = part.strip()
        if not token:
            raise ValueError("Dòng thuốc sai dạng: " + token)
        match = ITEM_PATTERN.match(token)
        if not match:
            raise ValueError("Dòng thuốc sai dạng: " + token)
        code = match.group(1).upper()
        qty = int(match.group(2))
        if qty < 1 or qty > 10:
            raise ValueError("Dòng thuốc sai dạng: " + token)
        if code in seen:
            raise ValueError("Thuốc lặp trong đơn: " + code)
        seen.add(code)
        items.append((code, qty))
    return items


def make_book():
    """Khởi tạo sổ đơn mẫu gồm 3 đơn DT0001 đến DT0003 của 2 khách."""
    book = {
        "orders": {},
        "by_phone": {},
        "next_num": 1,
    }
    create_order(book, "0912345678", "PARA x2, VITC x1")
    create_order(book, "0987654321", "AMOX x1, PARA x1")
    create_order(book, "0912345678", "VITC x3")
    return book


def create_order(book, phone, raw_items):
    """Tạo đơn thuốc mới sau khi kiểm tra hợp lệ toàn bộ dữ liệu."""
    clean_phone = normalize_phone(phone)
    items = parse_items(raw_items)
    order_code = f"DT{book['next_num']:04d}"
    book["next_num"] += 1
    book["orders"][order_code] = {"phone": clean_phone, "items": items}
    book["by_phone"].setdefault(clean_phone, []).append(order_code)
    return order_code


def get_customer_orders(book, phone):
    """Trả về danh sách mã đơn của khách theo thứ tự tạo."""
    clean_phone = normalize_phone(phone)
    codes = book["by_phone"].get(clean_phone)
    if not codes:
        raise ValueError(f"Khách {clean_phone} chưa có đơn")
    return list(codes)


def get_top_medicine(book, phone):
    """Trả về (mã thuốc, tổng số lượng) khách mua nhiều nhất; bằng nhau lấy thuốc xuất hiện trước."""
    codes = get_customer_orders(book, phone)
    totals = {}
    for code in codes:
        for med_code, qty in book["orders"][code]["items"]:
            totals[med_code] = totals.get(med_code, 0) + qty
    best_med = None
    best_qty = -1
    for med_code, qty in totals.items():
        if qty > best_qty:
            best_med = med_code
            best_qty = qty
    return best_med, best_qty


def cancel_order(book, order_code):
    """Hủy đơn thuốc theo mã và dọn khóa khách nếu khách không còn đơn nào."""
    code = order_code.strip().upper()
    if code not in book["orders"]:
        raise ValueError(f"Không có đơn {code}")
    order = book["orders"].pop(code)
    phone = order["phone"]
    codes = book["by_phone"].get(phone, [])
    if code in codes:
        codes.remove(code)
    if not codes:
        book["by_phone"].pop(phone, None)
    return code
