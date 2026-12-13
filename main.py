"""Chương trình menu dòng lệnh công thức khuyến mãi Haravan. Chạy: python main.py"""
from cong_thuc import Shop, money, eval_v1, eval_v2, set_formula, promo_prices, benchmark

SIZES = (1000, 2000, 4000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== HARAVAN - CÔNG THỨC KHUYẾN MÃI =====")
    print("1. Xem giá khuyến mãi")
    print("2. Đổi công thức")
    print("3. Thử công thức với một giá")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    shop = Shop()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:
            break
        try:
            if choice == "1":
                print(f"Công thức: {shop.formula}")
                for code, name, price, promo in promo_prices(shop):
                    print(f"{code} | {name} | {money(price)} -> {money(promo)}")
            elif choice == "2":
                text = input("Công thức: ")
                print(f"Đã áp dụng: {set_formula(shop, text)}")
            elif choice == "3":
                print("1. Giải pháp 1  2. Giải pháp 2")
                solution = input("Chọn giải pháp: ").strip()
                if solution not in ("1", "2"):
                    print("Lựa chọn không hợp lệ.")
                    continue
                text = input("Công thức: ")
                price_text = input("Giá gốc: ").strip()
                if not (price_text.isascii() and price_text.isdigit()):
                    raise ValueError("Giá gốc phải là số nguyên không âm")
                evaluate = eval_v1 if solution == "1" else eval_v2
                print(f"Kết quả: {money(evaluate(text, int(price_text)))}")
            elif choice == "4":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, ms_1, ms_2 in benchmark(SIZES):
                    print(f"{n} | {ms_1:.1f} | {ms_2:.1f}")
            elif choice == "5":
                print("Đã lưu công thức. Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except EOFError:
            break


if __name__ == "__main__":
    main()
