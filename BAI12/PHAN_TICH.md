# Phân tích và thiết kế: công cụ đo số phép so sánh

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `make_data` | `kind: str`, `n: int`, `seed: int = 15` | `list[int]` gồm `n` giá trị khác nhau thuộc loại `kind`, lặp lại được với cùng `(kind, n, seed)`. | - `kind` sai (vd `"ngẫu nhiên"`): `ValueError("Loại dữ liệu không hợp lệ: <kind>")`.<br>- `n < 2` với `"gần xếp xong"`: không đổi chỗ cặp nào, trả về list 0 hoặc 1 phần tử. |
| `count` | `algorithm: str`, `data: list` | `int` — số phép so sánh hai phần tử khi sắp xếp một bản chép của `data`. | - `algorithm` sai (vd `"heap"`): `ValueError("Thuật toán không hợp lệ: <algorithm>")`.<br>- `data` rỗng hoặc 1 phần tử: `0`.<br>- `data` gốc không bị thay đổi sau khi gọi. |
| `growth` | `algorithm: str`, `kind: str`, `n: int` | `str` dạng `"<c_n> -> <c_2n> (×<tỉ lệ>)"` với tỉ lệ làm tròn 2 chữ số thập phân. | - `n < 2`: `"Không đủ dữ liệu"` (tránh chia cho 0).<br>- `algorithm` hoặc `kind` sai: `ValueError` tương ứng. |
| `recommend` | `n: int` | `list[str]` gồm 4 dòng theo thứ tự `xáo trộn`, `gần xếp xong`, `đã xếp`, `xếp ngược`, dạng `"<loại>: <sel> / <bub> / <ins> -> <gợi ý>"`. | - Hòa 2 thuật toán: nối bằng `" hoặc "` theo thứ tự Selection, Bubble, Insertion (vd `"Bubble hoặc Insertion"`).<br>- Hòa cả 3: ghi `"như nhau"`.<br>- `n <= 1`: cả 3 đều `0 -> như nhau`. |

## 2. Quy trình đo từng bước và hàm tương ứng

1. **B1 — Chọn phép toán đếm**: Chọn số phép so sánh hai phần tử (không phụ thuộc phần cứng/máy chạy) -> thực hiện trong `count`.
2. **B2 — Sinh dữ liệu thử**: Tạo đủ 4 loại dữ liệu (`xáo trộn`, `gần xếp xong`, `đã xếp`, `xếp ngược`) với kích thước `n` và hạt giống cố định -> hàm `make_data`.
3. **B3 — Chạy và đếm**: Chạy từng thuật toán (`selection`, `bubble`, `insertion`) trên bản chép của cùng một dữ liệu đầu vào -> hàm `count`.
4. **B4 — So sánh giữa các thuật toán**: Tổng hợp số phép so sánh trên từng loại dữ liệu và chọn thuật toán ít phép so sánh nhất -> hàm `recommend`.
5. **B5 — Kiểm tra tốc độ tăng khi gấp đôi `n`**: Đo số phép so sánh ở `n` và `2n`, tính tỉ lệ `c(2n) / c(n)` để nhận diện $O(n)$ hay $O(n^2)$ -> hàm `growth`.
6. **B6 — Kết luận**: Đọc kết quả từ `recommend` và `growth` để đề xuất thuật toán phù hợp cho từng kịch bản dữ liệu.

## 3. Hạt giống riêng và bản chép

- **Vì sao `make_data` phải dùng `random.Random(seed)` riêng thay vì `random.sample` trực tiếp?**
  Nếu dùng `random.sample` trực tiếp trên bộ sinh số ngẫu nhiên toàn cục (`random`), trạng thái của bộ sinh số sẽ bị ảnh hưởng bởi các lần gọi `random` khác trong chương trình. Dùng `random.Random(seed)` tạo một đối tượng RNG cô lập, đảm bảo cùng `(kind, n, seed)` luôn sinh ra chính xác cùng một `list`, giúp kết quả đo lặp lại được.
- **Vì sao `count` phải xếp bản chép?**
  `data` truyền vào có thể là dữ liệu thật của một màn hình hoặc được dùng lại để đo nhiều thuật toán liên tiếp. Nếu sắp xếp trực tiếp trên `data`, các lần gọi `count` tiếp theo sẽ nhận vào dữ liệu đã bị sắp xếp sẵn, làm sai lệch hoàn toàn số phép so sánh và phá hỏng dữ liệu gốc.

## 4. Chạy tay count trên [13, 10, 14]

- **Selection Sort** trên `[13, 10, 14]`:
  1. `i = 0, j = 1`: so `10 < 13` (Đúng, `min_idx = 1`)
  2. `i = 0, j = 2`: so `14 < 10` (Sai) -> đổi `13` và `10` được `[10, 13, 14]`
  3. `i = 1, j = 2`: so `14 < 13` (Sai) -> đổi `13` với chính nó
  -> **Tổng: 3 phép so sánh.**

- **Bubble Sort (có cờ dừng sớm)** trên `[13, 10, 14]`:
  1. `i = 0, j = 0`: so `13 > 10` (Đúng, đổi chỗ -> `[10, 13, 14]`, `swapped = True`)
  2. `i = 0, j = 1`: so `13 > 14` (Sai)
  3. `i = 1, j = 0`: so `10 > 13` (Sai) -> `swapped = False`, dừng sớm.
  -> **Tổng: 3 phép so sánh.**

- **Insertion Sort** trên `[13, 10, 14]`:
  1. `i = 1 (key = 10), j = 0`: so `13 > 10` (Đúng, dịch `13` sang phải, `j = -1`, gán `arr[0] = 10` -> `[10, 13, 14]`)
  2. `i = 2 (key = 14), j = 1`: so `13 > 14` (Sai, dừng vòng dịch, giữ nguyên `arr[2] = 14`)
  -> **Tổng: 2 phép so sánh.**

## 5. Kết luận gửi nhóm

- **Dữ liệu xáo trộn, gần xếp xong**: Nên dùng **Insertion Sort** (`2388` so với `4830`/`4950` khi xáo trộn; `104` so với `294`/`4950` khi gần xếp xong).
- **Dữ liệu đã xếp**: **Bubble Sort** và **Insertion Sort** cùng đạt `99` phép so sánh (tốt nhất), vượt trội hoàn toàn so với Selection (`4950`).
- **Dữ liệu xếp ngược**: Cả ba thuật toán đều tốn `4950` phép so sánh (**như nhau**).
- **Dấu hiệu độ phức tạp khi gấp đôi `n` (từ 100 lên 200)**:
  - `Insertion, gần xếp xong: 104 -> 204 (×1.96)`: tỉ lệ xấp xỉ `2` -> dấu hiệu của **$O(n)$** (tuyến tính).
  - `Selection, đã xếp: 4950 -> 19900 (×4.02)`: tỉ lệ xấp xỉ `4` -> dấu hiệu của **$O(n^2)$** (bậc hai).

## 6. Bộ dữ liệu thử

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| `recommend(100)` | 4 dòng:<br>`xáo trộn: 4950 / 4830 / 2388 -> Insertion`<br>`gần xếp xong: 4950 / 294 / 104 -> Insertion`<br>`đã xếp: 4950 / 99 / 99 -> Bubble hoặc Insertion`<br>`xếp ngược: 4950 / 4950 / 4950 -> như nhau` | Khớp hoàn toàn |
| `growth("insertion", "gần xếp xong", 100)` | `"104 -> 204 (×1.96)"` | `"104 -> 204 (×1.96)"` |
| `growth("selection", "đã xếp", 100)` | `"4950 -> 19900 (×4.02)"` | `"4950 -> 19900 (×4.02)"` |
| `growth("bubble", "xáo trộn", 1)` | `"Không đủ dữ liệu"` | `"Không đủ dữ liệu"` |
| `count("bubble", data)` với `data = make_data("xáo trộn", 5)` | `9` và `data` giữ nguyên `[988, 213, 11, 533, 753]` | `9` và `data` giữ nguyên `[988, 213, 11, 533, 753]` |
| `count("insertion", [])` và `count("bubble", [7])` | `0` và `0` | `0` và `0` |
| `count("heap", data)` | `ValueError: Thuật toán không hợp lệ: heap` | `Thuật toán không hợp lệ: heap` |
| `make_data("ngẫu nhiên", 5)` | `ValueError: Loại dữ liệu không hợp lệ: ngẫu nhiên` | `Loại dữ liệu không hợp lệ: ngẫu nhiên` |

## 7. Độ phức tạp

- **`count(algorithm, data)`** (với $n = \text{len}(data)$):
  - `selection`: Tốt nhất $O(n^2)$, Xấu nhất $O(n^2)$ (luôn duyệt hết $\frac{n(n-1)}{2}$ phép so sánh).
  - `bubble` (có cờ dừng sớm): Tốt nhất $O(n)$ (dữ liệu đã xếp, dừng sau 1 lượt), Xấu nhất $O(n^2)$ (dữ liệu xếp ngược).
  - `insertion`: Tốt nhất $O(n)$ (dữ liệu đã xếp, mỗi phần tử chỉ so 1 lần), Xấu nhất $O(n^2)$ (dữ liệu xếp ngược).
- **`recommend(n)`**:
  - Chạy `make_data` (tối đa $O(n^2)$ do `_sort_copy` dùng insertion sort không dùng `sort()`/`sorted()`) và gọi `count` 3 lần cho mỗi trong 4 loại dữ liệu -> Tổng độ phức tạp thời gian là **$O(n^2)$**.
