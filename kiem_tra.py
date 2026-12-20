import subprocess
import sys
import time

from don_thuoc import (
    cancel_order,
    create_order,
    get_customer_orders,
    get_top_medicine,
    make_book,
)


def assert_raises_msg(fn, expected_msg):
    try:
        fn()
    except ValueError as err:
        assert str(err) == expected_msg, f"Mong đợi '{expected_msg}', nhận được '{err}'"
        return
    raise AssertionError(f"Không ném ValueError với thông báo '{expected_msg}'")


def test_1_sample_and_lookup():
    book = make_book()
    assert get_customer_orders(book, "0912345678") == ["DT0001", "DT0003"]
    assert get_top_medicine(book, "0912 345 678") == ("VITC", 4)
    print("PASS 1: Dữ liệu mẫu & tra cứu")


def test_2_duplicate_and_format():
    book = make_book()
    assert_raises_msg(
        lambda: create_order(book, "0987654321", "PARA x1, VITC x2, para x3"),
        "Thuốc lặp trong đơn: PARA",
    )
    assert_raises_msg(
        lambda: create_order(book, "0987654321", "AMOX 2"),
        "Dòng thuốc sai dạng: AMOX 2",
    )
    assert_raises_msg(
        lambda: create_order(book, "0987654321", "PARA x0"),
        "Dòng thuốc sai dạng: PARA x0",
    )
    assert_raises_msg(
        lambda: create_order(book, "0987654321", "PARA x11"),
        "Dòng thuốc sai dạng: PARA x11",
    )
    assert_raises_msg(
        lambda: create_order(book, "0987654321", "A x1"),
        "Dòng thuốc sai dạng: A x1",
    )
    assert_raises_msg(
        lambda: create_order(book, "0987654321", "PARA x1, , VITC x1"),
        "Dòng thuốc sai dạng: ",
    )
    assert_raises_msg(
        lambda: create_order(book, "12345", "PARA x1"),
        "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0",
    )
    print("PASS 2: Bẫy trùng thuốc & sai định dạng")


def test_3_continuous_id_and_cancel():
    book = make_book()
    assert_raises_msg(
        lambda: create_order(book, "0987654321", "AMOX 2"),
        "Dòng thuốc sai dạng: AMOX 2",
    )
    new_code = create_order(book, "0900000001", "ZINC x2")
    assert new_code == "DT0004", f"Mong đợi DT0004, nhận được {new_code}"
    cancel_order(book, "DT0004")
    assert_raises_msg(
        lambda: get_customer_orders(book, "0900000001"),
        "Khách 0900000001 chưa có đơn",
    )
    assert_raises_msg(
        lambda: cancel_order(book, "DT0004"),
        "Không có đơn DT0004",
    )
    print("PASS 3: Mã đơn liên tục & hủy hết đơn")


def test_4_performance():
    book = {"orders": {}, "by_phone": {}, "next_num": 1}
    start = time.time()
    for i in range(30000):
        phone = f"09{i % 3000:08d}"
        create_order(book, phone, "PARA x1, VITC x2")
    for i in range(3000):
        phone = f"09{i:08d}"
        assert len(get_customer_orders(book, phone)) == 10
    elapsed = time.time() - start
    assert elapsed < 3.0, f"Quá chậm: {elapsed:.2f}s"
    print(f"PASS 4: Hiệu năng 30.000 đơn / 3.000 khách / 3.000 lần tra ({elapsed:.3f}s)")


def test_5_cli():
    inputs = "\n".join([
        "2", "0912345678", "1",
        "2", "0912345678", "2",
        "1", "0987654321", "PARA x1, VITC x2, para x3",
        "1", "0987654321", "AMOX 2",
        "3", "DT9999",
        "9",
        "4",
    ]) + "\n"
    proc = subprocess.run(
        [sys.executable, "main.py"],
        input=inputs,
        text=True,
        capture_output=True,
        timeout=5,
    )
    assert proc.returncode == 0
    out = proc.stdout
    for expected in [
        "Các đơn: DT0001, DT0003",
        "Mua nhiều nhất: VITC (4)",
        "Lỗi: Thuốc lặp trong đơn: PARA",
        "Lỗi: Dòng thuốc sai dạng: AMOX 2",
        "Lỗi: Không có đơn DT9999",
    ]:
        assert expected in out, f"Thiếu dòng '{expected}' trong output CLI"
    print("PASS 5: Chạy thử CLI main.py")


if __name__ == "__main__":
    test_1_sample_and_lookup()
    test_2_duplicate_and_format()
    test_3_continuous_id_and_cancel()
    test_4_performance()
    test_5_cli()
    print("TẤT CẢ 5 MỤC ĐỀU ĐẠT!")
