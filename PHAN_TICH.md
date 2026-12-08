# Phân tích và thiết kế: dọn đơn Pharmacity

## 1. Input / Output

Mỗi đơn là một list `[mã đơn, trạng thái, số tiền]`, trong đó mã đơn là chuỗi `PC` + 4 chữ số, trạng thái là `MOI` hoặc `HUY`, số tiền là số nguyên dương. Danh sách ban đầu gồm 9 đơn từ `make_orders()`, theo thứ tự nhận. Có 2 đơn hủy và 3 bản sao dư thừa trong các nhóm trùng.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem danh sách | Chọn `1` (chuỗi) | `1. PC1001 \| MOI \| 120.000đ` ... `Tổng: 9 đơn` | Rỗng: `Chưa có đơn nào.`; một đơn: in đúng một dòng và tổng 1 đơn. Không thay đổi thứ tự. |
| 2. Nhận đơn | Chọn `2`; mã đơn, số tiền (chuỗi) | Ví dụ `Đã nhận đơn PC1007.`; thêm `["PC1007", "MOI", 75000]` vào cuối | Mã sai: `Lỗi: Mã đơn phải có dạng PC và 4 chữ số`; tiền sai: `Lỗi: Số tiền phải là số nguyên dương`. Không thêm đơn nếu lỗi. |
| 3. Hủy đơn | Chọn `3`; mã đơn (chuỗi) | `Đã hủy <k> đơn.`; tất cả đơn cùng mã đang MOI đổi sang HUY | Không tồn tại hoặc đã hủy hết: `Lỗi: Không có đơn <MÃ> đang chờ`. Danh sách rỗng cũng xử lý tương tự. |
| 4.1. Bỏ đơn hủy | Chọn `4`, sau đó `1` | `Đã bỏ <k> đơn hủy. Còn <n> đơn.`; mẫu ban đầu: bỏ 2, còn 7 | Giữ thứ tự đơn MOI; rỗng: bỏ 0, còn 0; toàn HUY: xóa hết; 200.000 đơn xử lý tuyến tính. |
| 4.2. Gộp trùng | Chọn `4`, sau đó `2` | `Đã gộp <k> đơn trùng. Còn <n> đơn.`; mẫu ban đầu: gộp 3, còn 6 | A, B, A không gộp; A, A, B, A chỉ gộp hai A đầu. Rỗng hoặc một đơn: gộp 0. |
| 4.3. Đảo thứ tự | Chọn `4`, sau đó `3` | `Đã đảo thứ tự danh sách.` | Rỗng hoặc một đơn: không thay đổi, không lỗi. |
| 5. Thoát | Chọn `5` | `Đã chốt danh sách đơn. Tạm biệt!` | Kết thúc vòng lặp. |
| Menu không hợp lệ | Lựa chọn không thuộc menu | Không thay đổi dữ liệu | Menu chính: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; menu phụ: `Lựa chọn không hợp lệ.` |

### Giao diện các hàm nghiệp vụ

| Hàm | Input | Output / tác động |
|---|---|---|
| `make_orders()` | Không | Bản sao độc lập của 9 đơn mẫu. |
| `money(amount)` | Số tiền nguyên | Chuỗi tiền có dấu chấm phân cách và `đ`. |
| `add_order(orders, code, amount_text)` | List, mã chuỗi, tiền chuỗi | Đơn vừa thêm; chuẩn hóa mã bằng `strip().upper()`; `ValueError` nếu không hợp lệ. |
| `cancel_order(orders, code)` | List, mã chuỗi | Số đơn chuyển từ MOI sang HUY; `ValueError` nếu không có đơn đang chờ. |
| `compact(orders)` | List | Tuple `(số đơn MOI, số lần gán phần tử)`; không đổi độ dài, không mất đơn, giữ thứ tự MOI. Rỗng trả `(0, 0)`. |
| `drop_cancelled(orders)` | List | Số đơn HUY bị bỏ; list chỉ còn MOI. Rỗng trả `0`. |
| `merge_duplicates(orders)` | List | Số đơn trùng liền nhau bị bỏ; giữ nguyên đơn đầu mỗi nhóm, so sánh theo mã, không phân biệt trạng thái hoặc tiền. Rỗng trả `0`. |
| `reverse_in_place(orders)` | List | Không cần giá trị trả về (`None`); đảo trực tiếp list. |

## 2. Luồng chương trình

### Menu chính

```text
Bắt đầu
    orders = make_orders()
    Lặp:
        In menu chính
        Đọc lựa chọn
        Nếu 1: hiển thị danh sách
        Nếu 2: đọc mã và tiền, gọi add_order, in kết quả
        Nếu 3: đọc mã, gọi cancel_order, in kết quả
        Nếu 4:
            In menu phụ, đọc thao tác
            Nếu 1: drop_cancelled, in số đơn bỏ và số đơn còn
            Nếu 2: merge_duplicates, in số đơn gộp và số đơn còn
            Nếu 3: reverse_in_place, in thông báo
            Ngược lại: in lỗi menu phụ
        Nếu 5: in lời chào, thoát vòng lặp
        Ngược lại: in lỗi menu chính
        Nếu phát sinh ValueError: in "Lỗi: " + thông báo
    Kết thúc
```

`main.py` chịu trách nhiệm nhập/xuất. Các hàm trong `don_thuoc.py` chỉ nhận tham số, xử lý dữ liệu và trả kết quả hoặc ném `ValueError`.

### Thuật toán dọn danh sách

**compact:** dùng `read` để duyệt từ trái sang phải, `write` là vị trí tiếp theo dành cho đơn MOI. Khi gặp MOI, nếu hai chỉ số khác nhau thì hoán đổi hai phần tử, tăng số lần gán thêm 2; sau đó tăng `write`. Nếu gặp HUY thì bỏ qua, không tăng `write`. Kết thúc trả `(write, assigns)`.

Bất biến trước mỗi bước: đoạn `[0, write)` chứa các đơn MOI đã gặp theo đúng thứ tự; đoạn `[write, read)` chứa các đơn HUY đã gặp. Hoán đổi một đơn MOI mới với đơn HUY đầu tiên của vùng này không làm thay đổi thứ tự những đơn MOI trước đó. Khi duyệt xong, tất cả HUY nằm sau `write`, độ dài list không đổi.

**drop_cancelled:** lưu độ dài cũ, gọi `compact`, dùng `del orders[kept:]` đúng một lần rồi trả `độ dài cũ - kept`.

**merge_duplicates:** nếu rỗng trả 0. Giữ phần tử đầu, đặt `write = 1`. Với mỗi chỉ số `read` từ 1, so sánh mã hiện tại với mã tại `write - 1` (đơn cuối đã giữ). Nếu giống nhau thì bỏ qua; nếu khác, gán vào `write` khi cần rồi tăng `write`. Cuối cùng xóa đuôi một lần. Vì chỉ so với nhóm liền trước nên không gộp A, B, A.

**reverse_in_place:** đặt `left = 0`, `right = len(orders) - 1`. Khi `left < right`, hoán đổi hai phần tử, tăng `left`, giảm `right`. Rỗng và một đơn không vào vòng lặp.

## 3. Chạy tay compact

Quy ước: chỉ số bắt đầu từ 0. Viết tắt `1` = PC1001, `2H` = PC1002 (HUY), `3a/3b` = hai bản PC1003, `4H` = PC1004 (HUY), `5a/5b/5c` = ba bản PC1005, `6` = PC1006. Các đơn không có H đều là MOI. Các ký hiệu a, b, c giúp theo dõi đúng thứ tự từng bản sao; mã và số tiền thực tế không đổi.

| Ký hiệu | Mã | Trạng thái | Số tiền |
|---|---|---|---:|
| 1 | PC1001 | MOI | 120000 |
| 2H | PC1002 | HUY | 45000 |
| 3a, 3b | PC1003 | MOI | 89000 |
| 4H | PC1004 | HUY | 230000 |
| 5a, 5b, 5c | PC1005 | MOI | 56000 |
| 6 | PC1006 | MOI | 310000 |

Ban đầu: `[1, 2H, 3a, 3b, 4H, 5a, 5b, 5c, 6]`, `write = 0`, `assigns = 0`.

| Chỉ số đọc | Chỉ số ghi trước → sau | Danh sách mã sau bước | Số lần gán bước này | Tổng số lần gán |
|---:|---|---|---:|---:|
| 0 | 0 → 1 | `[1, 2H, 3a, 3b, 4H, 5a, 5b, 5c, 6]` | 0 | 0 |
| 1 | 1 → 1 | `[1, 2H, 3a, 3b, 4H, 5a, 5b, 5c, 6]` | 0 | 0 |
| 2 | 1 → 2 | `[1, 3a, 2H, 3b, 4H, 5a, 5b, 5c, 6]` | 2 | 2 |
| 3 | 2 → 3 | `[1, 3a, 3b, 2H, 4H, 5a, 5b, 5c, 6]` | 2 | 4 |
| 4 | 3 → 3 | `[1, 3a, 3b, 2H, 4H, 5a, 5b, 5c, 6]` | 0 | 4 |
| 5 | 3 → 4 | `[1, 3a, 3b, 5a, 4H, 2H, 5b, 5c, 6]` | 2 | 6 |
| 6 | 4 → 5 | `[1, 3a, 3b, 5a, 5b, 2H, 4H, 5c, 6]` | 2 | 8 |
| 7 | 5 → 6 | `[1, 3a, 3b, 5a, 5b, 5c, 4H, 2H, 6]` | 2 | 10 |
| 8 | 6 → 7 | `[1, 3a, 3b, 5a, 5b, 5c, 6, 2H, 4H]` | 2 | 12 |

Kết quả `compact(orders)` là **`(7, 12)`**, do có 6 lần hoán đổi, mỗi lần ghi vào 2 vị trí list. Không tính gán biến chỉ số. Không hoán đổi một phần tử với chính nó. Sau compact, list vẫn có 9 đơn; hai đơn HUY nằm cuối. Khi gọi `drop_cancelled` trên dữ liệu mẫu ban đầu, cắt từ vị trí 7 trở đi và trả 2; còn 7 đơn MOI đúng thứ tự nhận.

## 4. remove trong vòng lặp và dồn tại chỗ

Gọi `n` là độ dài ban đầu, `k` là số đơn HUY cần bỏ. List Python lưu các tham chiếu liên tiếp. Khi xóa phần tử tại vị trí `i` trong list dài `m`, phải dịch `m - i - 1` tham chiếu sau nó sang trái. Ngoài ra, `remove` còn tìm phần tử theo giá trị, có thể mất O(m). Vừa duyệt trực tiếp list vừa xóa còn có nguy cơ bỏ sót các phần tử liên tiếp do chỉ số thay đổi.

| Cách | Số phần tử bị dịch | Big-O thời gian |
|---|---|---|
| `remove` trong vòng lặp | Tối đa `(n-1)+(n-2)+...+(n-k) = k(2n-k-1)/2` nếu k đơn hủy ở đầu và xóa lần lượt | O(nk + n), trường hợp xấu nhất O(n²) |
| Dồn tại chỗ rồi xóa đuôi | Không dịch hàng loạt; mỗi đơn MOI được hoán đổi tối đa một lần khi duyệt, tối đa `2(n-k)` lần ghi vào list; cắt đuôi không dịch phần tử MOI | O(n) |

Ví dụ mẫu 9 đơn: nếu dùng `remove` đúng cách để xóa PC1002 (vị trí 1) rồi PC1004 (vị trí 3 sau lần xóa đầu), số tham chiếu bị dịch là `7 + 4 = 11`. Với compact, có 12 lần gán vị trí list và một lần cắt đuôi; ví dụ nhỏ không nhất thiết nhanh hơn, nhưng tăng trưởng tuyến tính.

Với 200.000 đơn, MOI ở chỉ số chẵn và HUY ở chỉ số lẻ, xóa từng đơn hủy theo thứ tự ban đầu cần dịch `199998 + 199996 + ... + 0 = 9.999.900.000` tham chiếu. Compact chỉ duyệt 200.000 lần, hoán đổi 99.999 lần (199.998 lần gán), rồi xóa 100.000 đơn ở đuôi. Không cần tìm kiếm lại phần tử theo giá trị.

### Vì sao `del orders[k:]` được phép?

Ở biểu thức này, `k` là chỉ số bắt đầu vùng cần xóa (số đơn được giữ, không phải số đơn hủy). Sau khi dồn, các phần tử giữ lại ở đầu list, nên xóa đuôi không phải dịch chúng. Python chỉ cần giải phóng tham chiếu phần đuôi và có thể điều chỉnh dung lượng list. Chi phí xóa đuôi tối đa O(n), cộng với một lượt dồn O(n) vẫn là O(n). Không tạo list kết quả mới và không lặp lại việc xóa từng phần tử.

### Tổng hợp độ phức tạp

| Hàm | Thời gian | Bộ nhớ phụ ở mức thuật toán |
|---|---|---|
| `add_order` | O(1) trung bình cho append, cộng chi phí kiểm tra chuỗi nhập | O(1) theo số đơn |
| `cancel_order` | O(n) | O(1) |
| `compact` | O(n) | O(1) |
| `drop_cancelled` | O(n) | O(1) |
| `merge_duplicates` | O(n) | O(1) |
| `reverse_in_place` | O(n), thực hiện floor(n/2) hoán đổi | O(1) |

Bộ nhớ phụ O(1) ở đây là các biến do thuật toán quản lý, không tạo list phụ tỷ lệ với số đơn. Nội bộ Python có thể cấp phát vùng tạm khi thực hiện xóa lát cắt, tùy hiện thực; không làm thay đổi tính chất sửa list tại chỗ và thời gian tuyến tính.

## 5. Kiểm thử

Chạy `python kiem_tra.py` trong thư mục chứa các tệp. Kết quả thực nghiệm: 7/7 mục đạt, gồm compact, bỏ đơn hủy, gộp trùng, đảo thứ tự, nhận/hủy và dữ liệu sai, 200.000 đơn, CLI. Chạy `python main.py` để thử menu thủ công.
