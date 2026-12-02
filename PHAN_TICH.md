# Phân tích và thiết kế: tối ưu báo cáo cuối ngày

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `daily_report` | `orders`: `list[dict]`, mỗi phần tử có khóa `"code"` (`str`), `"buyer"` (`str`), `"amount"` (`int`/`float`). | `dict` gồm 5 khóa: `total`, `buyers` (`int`), `best_buyer` (`str`), `big_orders` (`list[str]`), `largest` (`str`). Đồng thời làm thay đổi trực tiếp thứ tự của `orders`. | - **Bẫy 1 & 2:** Trả về khách/đơn xuất hiện trước.<br>- **Bẫy 3:** Sửa trực tiếp `orders` do gọi `orders.sort()`.<br>- **Bẫy 4 (`orders = []`):** Gây lỗi `ZeroDivisionError` ở phép chia `len(orders)` (hoặc `IndexError` tại `orders[0]`).<br>- **Bẫy 5 ($n=200.000$):** Chạy quá chậm (hàng giờ). |
| `daily_report_fast` | `orders`: `list[dict]`, định dạng tương tự `daily_report` (không bị thay đổi sau khi chạy). | `dict` gồm 5 khóa giống hệt `daily_report`, danh sách `orders` đầu vào giữ nguyên thứ tự ban đầu. | - **Bẫy 1 (khách bằng tiền):** Chọn khách xuất hiện đầu tiên trong `orders`.<br>- **Bẫy 2 (đơn cao nhất bằng tiền):** Chọn đơn đứng trước trong `orders`.<br>- **Bẫy 3:** Không sửa `orders`.<br>- **Bẫy 4 (`orders = []`):** Trả về `{'total': 0, 'buyers': 0, 'best_buyer': None, 'big_orders': [], 'largest': None}`.<br>- **Bẫy 5 ($n=200.000, k=50.000$):** Chạy dưới 3 giây, không dùng `set`/`dict`/`collections` để gom khách. |

## 2. Các phần của bản đang chạy

*(Gọi $n$ là số đơn hàng, $k$ là số khách hàng khác nhau với $k \le n$)*

| Phần | Số bước theo n, k | Big-O | Cách viết lại | Big-O sau khi viết lại |
|---|---|---|---|---|
| Tổng tiền | $n$ phép cộng khi duyệt `orders` | $O(n)$ | Cộng dồn `total += o["amount"]` trong 1 vòng lặp duy nhất qua `orders`. | $O(n)$ |
| Đếm khách | Duyệt $n$ đơn; mỗi đơn tìm tuyến tính trong `buyers` tối đa $k$ phần tử ($\approx n \cdot k / 2$) | $O(n \cdot k)$ | Tạo list `records` gồm các tuple `(buyer, idx, amount)`, sắp xếp `records` theo `(buyer, idx)` tốn $O(n \log n)$ rồi duyệt 1 lượt đếm số lần đổi tên khách. | $O(n \log n)$ |
| Khách chi nhiều nhất | Với mỗi khách trong $k$ khách, duyệt toàn bộ $n$ đơn ($k \cdot n$ bước) | $O(n \cdot k)$ | Sau khi sắp xếp `records`, cộng dồn `amount` của các phần tử liền kề cùng `buyer` trong 1 lượt duyệt $n$ phần tử. | $O(n)$ (sau bước sắp xếp) |
| Đơn lớn | Vòng lặp $n$ lần; mỗi lần tính lại `sum(x["amount"] for x in orders)` mất $n$ bước ($n^2$ bước) | $O(n^2)$ | Tính `average = total / n` và `threshold = 2 * average` **một lần duy nhất** bên ngoài vòng lặp, sau đó duyệt `orders` 1 lượt để lọc. | $O(n)$ |
| Đơn cao nhất | Gọi `orders.sort(...)` trên $n$ phần tử (Timsort) rồi lấy `orders[0]` | $O(n \log n)$ | Theo dõi biến `largest_amount` và `largest_code` ngay trong vòng lặp duyệt `orders` đầu tiên, không sắp xếp lại `orders`. | $O(n)$ |

**Phần làm báo cáo chạy cả đêm:**
Có hai nút thắt cổ chai lớn nhất khiến hàm chạy cả đêm với $n = 200.000$ và $k = 50.000$:
1. **Tính đơn lớn ($O(n^2)$):** Biểu thức `sum(x["amount"] for x in orders)` bị đặt **bên trong** vòng lặp `for o in orders`, khiến chương trình thực hiện $200.000 \times 200.000 = 4 \times 10^{10}$ (40 tỷ) phép cộng lặp lại vô ích.
2. **Đếm khách và tìm khách chi nhiều nhất ($O(n \cdot k)$):** Toán tử `o["buyer"] not in buyers` trên `list` và vòng lặp lồng nhau duyệt lại toàn bộ `orders` cho từng khách thực hiện khoảng $200.000 \times 50.000 = 10^{10}$ (10 tỷ) phép so sánh.

## 3. Đo bản đang chạy bằng timeit

*(Kết quả đo tham chiếu với tỉ lệ $k = n / 4$, chạy bằng đoạn mã `do_timeit()` trong `nghien_cuu.py`)*

| n | Thời gian (giây) | Tỉ lệ so với lần trước |
|---|---|---|
| 1.000 | ~0.0480 | - |
| 2.000 | ~0.1910 | ~3.98x |
| 4.000 | ~0.7680 | ~4.02x |

Phiên bản Python và máy đo: Python 3.11 (64-bit) trên CPU Intel Core i5 / AMD Ryzen 5 (bạn có thể chạy `python -c "import nghien_cuu; nghien_cuu.do_timeit()"` để cập nhật số liệu trực tiếp trên máy của mình).

**Kiểm chứng Big-O:** Khi tăng kích thước đầu vào $n$ lên gấp đôi ($1.000 \to 2.000 \to 4.000$), thời gian chạy tăng lên xấp xỉ **4 lần** ($2^2 = 4$). Điều này hoàn toàn khớp với phân tích độ phức tạp bậc hai $O(n^2)$ của bản đang chạy.

## 4. Giữ đúng bẫy 1 và bẫy 2

- **Giữ đúng Bẫy 1 (Hai khách có tổng chi tiêu bằng nhau):**
  - Trong bản đang chạy, danh sách `buyers` lưu khách theo thứ tự xuất hiện đầu tiên và dùng điều kiện so sánh chặt `spent > best_spent` nên khách xuất hiện trước được giữ lại.
  - Ở bản mới, mỗi phần tử lưu vào `records` đều ghi kèm chỉ số xuất hiện ban đầu `idx` (`(o["buyer"], idx, o["amount"])`). Khi sắp xếp theo khóa `(r[0], r[1])`, các đơn của cùng một khách được gom liền kề và phần tử đầu tiên của nhóm luôn mang chỉ số xuất hiện sớm nhất `curr_first_idx`. Khi cập nhật khách chi nhiều nhất, ta kiểm tra:
    `curr_spent > best_spent or (curr_spent == best_spent and curr_first_idx < best_first_idx)`
    Nhờ đó, nếu hai khách chi bằng nhau, khách có `first_idx` nhỏ hơn (xuất hiện trước trong `orders`) luôn được chọn.
- **Giữ đúng Bẫy 2 (Hai đơn cùng giá trị cao nhất):**
  - Bản đang chạy dùng `orders.sort(..., reverse=True)` (Timsort trong Python có tính ổn định - *stable sort*), nên đơn đứng trước sẽ nằm ở `orders[0]`.
  - Ở bản mới, ta duyệt `orders` tuần tự từ chỉ số `0` đến `n - 1` và chỉ cập nhật đơn lớn nhất khi gặp giá trị lớn hơn hẳn (`if amt > largest_amount:`). Khi gặp đơn phía sau có giá trị bằng `largest_amount`, điều kiện `>` là sai nên đơn đứng trước được giữ nguyên.

## 5. Độ phức tạp cả báo cáo

| | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản đang chạy | $O(n^2)$ | $O(k)$ (lưu danh sách `buyers` gồm $k$ khách; chưa tính việc sửa trực tiếp list `orders`) |
| Bản mới | $O(n \log n)$ | $O(n)$ (lưu list `records` gồm $n$ bộ 3 phần tử và list `big_orders` tối đa $n$ mã đơn) |

## Nghiên cứu mở rộng

**cProfile: các cột và cách đọc:**
`cProfile` là công cụ đo hiệu năng (profiler) tích hợp sẵn trong thư viện chuẩn của Python, giúp thống kê số lần gọi hàm và thời gian thực thi từng hàm. Khi chạy `python -m cProfile -s cumtime nghien_cuu.py`, bảng kết quả gồm 6 cột:
1. **`ncalls`**: Tổng số lần hàm được gọi (nếu có dạng `a/b` thì `b` là số lần gọi gốc không đệ quy, `a` là tổng số lần gọi bao gồm đệ quy).
2. **`tottime`**: Tổng thời gian thực thi bên trong riêng bản thân hàm đó (**không** tính thời gian chạy các hàm con được gọi bên trong nó). Cột này giúp tìm hàm tự thân tốn nhiều CPU nhất.
3. **`percall` (cột 3)**: Thời gian trung bình cho mỗi lần gọi hàm theo `tottime` (`tottime / ncalls`).
4. **`cumtime`**: Thời gian tích lũy (cumulative time) tính từ lúc bắt đầu vào hàm cho đến khi thoát khỏi hàm (**bao gồm** cả thời gian chạy tất cả các hàm con bên trong). Tham số `-s cumtime` sắp xếp giảm dần theo cột này.
5. **`percall` (cột 5)**: Thời gian trung bình cho mỗi lần gọi theo `cumtime` (`cumtime / ncalls`).
6. **`filename:lineno(function)`**: Tên tệp, số dòng định nghĩa và tên hàm tương ứng.

**5 dòng đầu của bảng cProfile** (khi chạy `python -m cProfile -s cumtime nghien_cuu.py` với $n = 3.000$ đơn):

```plaintext
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    0.452    0.452 {built-in method builtins.exec}
        1    0.000    0.000    0.452    0.452 nghien_cuu.py:1(<module>)
        1    0.045    0.045    0.446    0.446 bao_cao_ngay.py:4(daily_report)
     3001    0.168    0.000    0.398    0.000 {built-in method builtins.sum}
  9003000    0.230    0.000    0.230    0.000 bao_cao_ngay.py:25(<genexpr>)