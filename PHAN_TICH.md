# Phân tích và thiết kế: công thức khuyến mãi Haravan

## 1. Input / Output

Công thức viết dạng hậu tố, các phần cách nhau bằng khoảng trắng: số nguyên không âm, `gia`, và `+ - * /` (`/` là chia lấy phần nguyên `//`). Mọi dữ liệu người dùng nhập vào là `str`.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem giá khuyến mãi | không | `Công thức: <công thức hiện tại>` rồi mỗi sản phẩm một dòng `SP01 \| Áo thun \| 250.000đ -> 225.000đ` | — |
| 2. Đổi công thức | công thức (`str`) | `Đã áp dụng: gia 90 * 100 /` (khoảng trắng thừa được bỏ) | Công thức lỗi: `Lỗi: Biểu thức không hợp lệ` hoặc `Lỗi: Không chia được cho 0`; ra giá âm: `Lỗi: Giá sau khuyến mãi của SP03 bị âm` (sản phẩm đầu tiên bị âm). Mọi lỗi đều giữ công thức cũ |
| 3. Thử với một giá | giải pháp `1`/`2`, công thức, giá gốc (`str`) | `Kết quả: 501đ` | Menu phụ sai: `Lựa chọn không hợp lệ.` (không hỏi tiếp); công thức sai: `Lỗi: Biểu thức không hợp lệ`/`Lỗi: Không chia được cho 0`; giá gốc không phải số nguyên không âm: `Lỗi: Giá gốc phải là số nguyên không âm` (chữ này tự đặt, đề không quy định) |
| 4. Đo | không | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` với n = 1.000, 2.000, 4.000 | — |
| 5. Thoát | `5` | `Đã lưu công thức. Tạm biệt!` | — |
| Menu chính sai | bất kỳ khác 1–5 | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

Các bẫy của công thức (hai hàm `eval_v1`, `eval_v2` cho cùng kết quả và cùng lỗi):

| Bẫy | Công thức | Kết quả |
|---|---|---|
| 1. Thứ tự toán hạng | `5 3 -`; `10 3 /` | `2` (không phải −2); `3` |
| 2. Thiếu, thừa toán hạng | `gia +`, `1 2`, `+`, công thức trống | `Biểu thức không hợp lệ` |
| 3. Phần lạ | `gia 10 % -`, `gia -5 +` | `Biểu thức không hợp lệ` |
| 4. Chia cho 0, theo thứ tự tính | `1 0 / +`; `1 + 0 /` | `Không chia được cho 0`; `Biểu thức không hợp lệ` |
| 5. Nhập sai | công thức ra giá âm, giá gốc không phải số, menu sai | xem bảng trên |

## 2. Luồng chương trình

```
shop = Shop()
lặp:
    in menu chính; đọc lựa chọn (hết dữ liệu nhập → thoát)
    thử:
        1 → in "Công thức: ..."; in từng sản phẩm "giá gốc -> giá khuyến mãi" (promo_prices)
        2 → đọc công thức → set_formula (tính cho mọi sản phẩm, không âm, rồi mới ghi đè) → in "Đã áp dụng: ..."
        3 → in menu phụ, đọc 1/2 (sai → in "Lựa chọn không hợp lệ.", quay lại menu chính)
              đọc công thức, đọc giá gốc → eval_v1 hoặc eval_v2 → in "Kết quả: ..."
        4 → benchmark(SIZES) → in bảng
        5 → in lời chào, thoát
        khác → in thông báo menu chính sai
    bắt ValueError → in "Lỗi: <thông báo>", quay lại menu
```

## 3. Hai giải pháp

Chạy tay trên `gia 3 + 2 * 1 - 4 /` với `gia = 1000`; sau khi tách: `[1000, 3, +, 2, *, 1, -, 4, /]` (9 phần).

### Giải pháp 1: lặp "tìm toán tử đầu tiên, tính, ghép lại danh sách"

Ý tưởng: tìm toán tử đứng đầu trong list; tính nó với hai số đứng ngay trước; thay ba phần đó bằng kết quả và tạo list mới; lặp tới khi hết toán tử.

```
tokens = to_tokens(text, price)
lặp:
    tìm op_index = vị trí toán tử đầu tiên; không có thì dừng
    nếu op_index < 2: báo INVALID
    value = apply(tokens[op_index], tokens[op_index-2], tokens[op_index-1])
    tokens = tokens[:op_index-2] + [value] + tokens[op_index+1:]
nếu len(tokens) != 1: báo INVALID
trả tokens[0]
```

| Bước | Toán tử, tính | List sau bước |
|---|---|---|
| 1 | `+`: 1000 + 3 = 1003 | `[1003, 2, *, 1, -, 4, /]` |
| 2 | `*`: 1003 × 2 = 2006 | `[2006, 1, -, 4, /]` |
| 3 | `-`: 2006 − 1 = 2005 | `[2005, 4, /]` |
| 4 | `/`: 2005 // 4 = 501 | `[501]` |

Số phần tử: mỗi bước duyệt tìm toán tử đầu (ở đây luôn 3 phần tử đầu) và **chép lại toàn bộ phần còn lại vào list mới**. Với bước này: chép 7, 5, 3, 1 phần tử, tổng 16. Với công thức n toán tử (m = 2n + 1 phần), mỗi bước chép khoảng (m − 2k) phần tử, tổng ≈ n² phần tử chép: **O(n²)**.

### Giải pháp 2: ngăn xếp, duyệt một lượt

Ý tưởng: duyệt từ trái sang phải; số thì đẩy vào ngăn xếp; toán tử thì lấy hai số trên cùng, tính, đẩy kết quả lại. Cuối cùng ngăn xếp phải còn đúng một số.

```
stack = rỗng
với mỗi token của to_tokens(text, price):
    nếu là toán tử:
        nếu len(stack) < 2: báo INVALID
        right = pop; left = pop
        push(apply(token, left, right))
    ngược lại: push(token)
nếu len(stack) != 1: báo INVALID
trả stack[0]
```

| Token | Ngăn xếp sau token (đáy → đỉnh) |
|---|---|
| 1000 | `[1000]` |
| 3 | `[1000, 3]` |
| + | `[1003]` |
| 2 | `[1003, 2]` |
| * | `[2006]` |
| 1 | `[2006, 1]` |
| - | `[2005]` |
| 4 | `[2005, 4]` |
| / | `[501]` |

Số phần tử: mỗi phần của công thức được xét **đúng một lần**, mỗi lần đẩy hoặc lấy O(1); ở ví dụ, 9 lần `push` và 8 lần `pop`, không chép list nào. Với m phần: **O(m) = O(n)**.

Cả hai giải pháp cùng kết quả 501 và cùng thứ tự báo lỗi: toán tử đầu tiên gặp khi duyệt trái sang phải luôn được xử lý trước, nên `1 0 / +` báo chia cho 0 còn `1 + 0 /` báo không hợp lệ.

## 4. So sánh

Phiên bản Python, máy đo: Python 3.12.3, Linux x86_64 (sandbox, 1 vCPU); mỗi ô lấy số nhỏ nhất của 3 lần chạy. Số đo phụ thuộc máy, bạn nên chạy lại chức năng 4 trên máy mình và thay bằng số của mình.

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | 2,6 | 0,33 |
| 2.000 | 8,8 | 0,68 |
| 4.000 | 31,7 | 1,36 |

Khi n gấp đôi: giải pháp 1 tăng ≈ 3,4 rồi ≈ 3,6 lần (hướng tới 4 lần của O(n²)); giải pháp 2 tăng ≈ 2,1 rồi ≈ 2,0 lần (đúng O(n)). Với công thức 200.001 phần, giải pháp 2 chạy trong khoảng 0,03 giây.

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n²); 31,7 ms ở n = 4.000 | O(n); 1,36 ms ở n = 4.000 |
| Bộ nhớ phụ | O(m): mỗi bước dựng list mới (cùng lúc giữ hai list) | O(m) trong trường hợp xấu (ngăn xếp) |
| Độ dễ đọc | Ý "tính từng phép rồi ghép lại" dễ hình dung, nhưng phải xử lý cắt ghép chỉ số | Gọn, mỗi token một nhánh; mô hình quen thuộc ở bài kiểm tra ngoặc |
| Dễ bảo trì | Dễ sai chỉ số khi cắt ghép (`op_index - 2`, `op_index + 1`) | Ít chỗ sai, thêm toán tử mới chỉ cần sửa `OPS` và `apply` |
| Phù hợp công thức dài | Không: công thức dài do ghép nhiều chương trình khuyến mãi làm thời gian tăng theo bình phương | Có: tăng tuyến tính, 200.001 phần trong dưới 1 giây |

## 5. Lựa chọn và lý do

Chọn **giải pháp 2 (ngăn xếp)** cho hệ thống (đã dùng trong `set_formula` và `promo_prices`). Lý do: bộ nhớ phụ cùng cỡ O(m) với giải pháp 1, nhưng thời gian giảm từ O(n²) xuống O(n); ở n = 4.000 nhanh hơn ≈ 23 lần và khoảng cách còn tăng khi công thức dài hơn. Công thức khuyến mãi do hệ thống ghép từ nhiều chương trình có thể rất dài, nên tăng tuyến tính là yêu cầu bắt buộc. Giải pháp 1 vẫn giữ lại làm bản đối chứng, vì hai bản phải cho cùng kết quả và cùng lỗi (kiểm tra bằng 300 công thức ngẫu nhiên).
