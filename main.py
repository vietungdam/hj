from don_thuoc import (
    cancel_order,
    create_order,
    get_customer_orders,
    get_top_medicine,
    make_book,
)


def print_menu():
    """In menu chính của chương trình."""
    print("===== AN KHANG - ĐƠN THUỐC =====")
    print("1. Tạo đơn")
    print("2. Tra cứu theo khách")
    print("3. Hủy đơn")
    print("4. Thoát")


def main():
    """Vòng lặp giao diện dòng lệnh (CLI) cho Nhà thuốc An Khang."""
    book = make_book()
    while True:
        print_menu()
        choice = input("Chọn chức năng (1-4): ").strip()
        if choice == "1":
            phone = input("Số điện thoại: ")
            raw_items = input("Thuốc: ")
            try:
                order_code = create_order(book, phone, raw_items)
                print(f"Đã tạo đơn: {order_code}")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "2":
            phone = input("Số điện thoại: ")
            print("1. Danh sách đơn  2. Thuốc mua nhiều nhất")
            sub = input("Chọn: ").strip()
            try:
                if sub == "1":
                    codes = get_customer_orders(book, phone)
                    print("Các đơn: " + ", ".join(codes))
                elif sub == "2":
                    med_code, qty = get_top_medicine(book, phone)
                    print(f"Mua nhiều nhất: {med_code} ({qty})")
                else:
                    print("Lỗi: Lựa chọn không hợp lệ")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "3":
            code = input("Mã đơn: ")
            try:
                cancelled = cancel_order(book, code)
                print(f"Đã hủy đơn: {cancelled}")
            except ValueError as err:
                print(f"Lỗi: {err}")
        elif choice == "4":
            print("Tạm biệt!")
            break
        else:
            print("Lỗi: Vui lòng chọn từ 1 đến 4")
        print()


if __name__ == "__main__":
    main()
