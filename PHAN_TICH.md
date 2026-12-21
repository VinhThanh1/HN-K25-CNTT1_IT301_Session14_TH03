# Phân tích và thiết kế: đơn thuốc An Khang

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| `parse_items(text)` | `text`: chuỗi các dòng thuốc, ngăn cách bằng dấu phẩy. Mỗi dòng theo dạng `MÃ xSỐ_LƯỢNG`. | Trả về list tuple, ví dụ `[("PARA", 2), ("VITC", 1)]`. Mã thuốc được chuyển thành chữ hoa. | Dòng thiếu `x`, mã không gồm 2–8 chữ cái/chữ số, số lượng ngoài 1–10, dòng rỗng hoặc chứa ký tự lạ: `Dòng thuốc sai dạng: <phần sai>`. Mã thuốc lặp, kể cả khác hoa/thường: `Thuốc lặp trong đơn: <MÃ>`.
| `add_order(book, phone_text, items_text)` | `book`: dict sổ đơn; `phone_text`: chuỗi số điện thoại; `items_text`: chuỗi dòng thuốc. | Tạo đơn, trả mã `DTxxxx`; thêm chi tiết vào `book["orders"]`, thêm mã vào list trong `book["by_phone"]`, tăng `book["next"]`. | Số điện thoại sau khi bỏ khoảng trắng không đúng 10 chữ số hoặc không bắt đầu bằng `0`: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Lỗi thuốc dùng các thông báo của `parse_items`. Đơn không hợp lệ không làm thay đổi hai dict và không tăng `next`.
| `orders_of(book, phone_text)` | `book`: dict sổ đơn; `phone_text`: chuỗi số điện thoại. | Trả về list mã đơn của khách theo thứ tự tạo. | Số điện thoại sai: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Khách chưa từng có đơn hoặc đã hủy hết đơn: `Khách <số> chưa có đơn`.
| `top_medicine(book, phone_text)` | `book`: dict sổ đơn; `phone_text`: chuỗi số điện thoại. | Trả tuple `(mã thuốc, tổng số lượng)` có tổng lớn nhất của khách. Nếu bằng nhau, chọn thuốc xuất hiện trước trong thứ tự duyệt đơn và dòng thuốc. | Số điện thoại sai: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Khách không còn đơn: `Khách <số> chưa có đơn`.
| `cancel_order(book, order_text)` | `book`: dict sổ đơn; `order_text`: mã đơn dạng chuỗi. | Xóa đơn khỏi `orders`, xóa mã khỏi list tương ứng trong `by_phone`; nếu khách hết đơn thì xóa luôn khóa số điện thoại. Trả về số điện thoại của khách. | Mã đơn được bỏ khoảng trắng ngoài và chuyển thành chữ hoa. Mã không tồn tại hoặc đã hủy: `Không có đơn <MÃ>`.
| Menu `1. Tạo đơn` | Nhập số điện thoại và chuỗi thuốc. | In `Đã tạo đơn DTxxxx.` | Lỗi nghiệp vụ được in thành `Lỗi: <thông báo>`; chương trình quay lại menu chính.
| Menu `2. Tra cứu theo khách` | Nhập số điện thoại, sau đó chọn `1` (danh sách) hoặc `2` (thuốc mua nhiều nhất). | Chọn `1`: in `Các đơn: <mã đơn...>`. Chọn `2`: in `Mua nhiều nhất: <MÃ> (<tổng>)`. | Khách chưa có đơn hoặc số điện thoại sai: `Lỗi: <thông báo>`. Chọn menu phụ khác `1`/`2`: `Lựa chọn không hợp lệ.`
| Menu `3. Hủy đơn` | Nhập mã đơn. | In `Đã hủy đơn của khách <số điện thoại>.` | Mã không tồn tại/đã hủy: `Lỗi: Không có đơn <MÃ>`.
| Menu `4. Thoát` | Chọn `4`. | In `Đang lưu <số đơn còn lại> đơn. Tạm biệt!` và kết thúc chương trình. | Lựa chọn menu chính khác `1`–`4`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.`

**Quy tắc chuẩn hóa:** Số điện thoại được bỏ khoảng trắng trước khi kiểm tra và lưu; phải còn đúng 10 chữ số ASCII và bắt đầu bằng `0`. Mã thuốc được chuẩn hóa thành chữ hoa nên `para` và `PARA` được coi là cùng một mã. Mã đơn khi hủy cũng được bỏ khoảng trắng ngoài và chuyển thành chữ hoa.

## 2. Luồng chương trình

### 2.1. Khởi tạo

1. Gọi `make_book()` để tạo sổ có `orders`, `by_phone` và `next`.
2. Ba đơn mẫu được tạo lần lượt: `DT0001`, `DT0002`, `DT0003`; vì thế `next = 4`.

### 2.2. Tạo đơn

1. Menu nhận số điện thoại và chuỗi thuốc.
2. Chuẩn hóa số điện thoại: bỏ khoảng trắng, kiểm tra đúng 10 chữ số và ký tự đầu là `0`.
3. Gọi `parse_items()` để tách các dòng bằng dấu phẩy.
4. Với từng dòng, kiểm tra đúng dạng `MÃ xSỐ_LƯỢNG`; mã dài 2–8 ký tự chữ/số và số lượng từ 1 đến 10.
5. Chuyển mã thuốc thành chữ hoa. Dùng `set` để phát hiện mã đã xuất hiện trong cùng đơn hay chưa.
6. Chỉ khi số điện thoại và tất cả dòng thuốc đều hợp lệ mới lấy `book["next"]` để tạo mã `DTxxxx`.
7. Thêm chi tiết đơn vào `orders`; dùng `by_phone.setdefault(phone, []).append(order_code)` để gom mã đơn theo khách và giữ thứ tự tạo; cuối cùng tăng `next` lên 1.

### 2.3. Tra cứu theo khách

1. Chuẩn hóa số điện thoại.
2. Dùng `by_phone.get(phone)` để lấy trực tiếp list mã đơn của khách, không duyệt toàn bộ `orders`.
3. Nếu khách không có list hoặc list rỗng, báo `Khách <số> chưa có đơn`.
4. Nếu chọn danh sách, trả list mã đơn theo thứ tự tạo.
5. Nếu chọn thuốc mua nhiều nhất, chỉ duyệt các đơn của khách; cộng số lượng theo từng mã thuốc trong dict `totals`. Dict giữ thứ tự xuất hiện lần đầu; chỉ cập nhật thuốc tốt nhất khi tổng mới lớn hơn tổng hiện tại nên trường hợp bằng nhau sẽ giữ thuốc xuất hiện trước.

### 2.4. Hủy đơn

1. Chuẩn hóa mã đơn bằng cách bỏ khoảng trắng ngoài và chuyển thành chữ hoa.
2. Tìm trực tiếp mã trong `orders`. Nếu không có, báo `Không có đơn <MÃ>`.
3. Lấy số điện thoại của đơn, xóa đơn khỏi `orders`, rồi xóa mã đơn khỏi list trong `by_phone` của khách.
4. Nếu list mã đơn của khách đã rỗng, xóa khóa số điện thoại khỏi `by_phone`. Vì vậy lần tra cứu tiếp theo sẽ báo khách chưa có đơn.

### 2.5. Menu chính

1. Khởi tạo book một lần trước vòng lặp.
2. In menu và đọc lựa chọn.
3. Gọi hàm nghiệp vụ tương ứng với lựa chọn `1`, `2` hoặc `3`; bắt `ValueError` ở lớp menu và in `Lỗi: ...`.
4. Lựa chọn sai chỉ in thông báo rồi quay lại menu, không làm dừng chương trình.
5. Lựa chọn `4` in số đơn đang còn và thoát vòng lặp.

Các hàm nghiệp vụ chỉ xử lý dữ liệu và trả kết quả/raise `ValueError`; không gọi `input()` hoặc `print()`.

## 3. Hai dict sau từng thao tác

Trong bảng dưới đây, `orders` lưu đơn theo mã; mỗi đơn gồm số điện thoại và list tuple `(mã thuốc, số lượng)`. `by_phone` lưu list mã đơn của từng khách theo thứ tự tạo. Bảng theo dõi kịch bản kiểm tra tự động trong `kiem_tra.py`; phần tra cứu và các thao tác lỗi giữ nguyên dict, còn tạo đơn hợp lệ và hủy đơn làm thay đổi dict.

| Thao tác | `orders` | `by_phone` |
|---|---|---|
| Sau `make_book()` | `DT0001 → (0912345678, [(PARA, 2), (VITC, 1)])`; `DT0002 → (0987654321, [(AMOX, 1)])`; `DT0003 → (0912345678, [(VITC, 3)])` | `0912345678 → [DT0001, DT0003]`; `0987654321 → [DT0002]` |
| Tra `0912345678`, chọn danh sách | Không đổi như trạng thái ban đầu (S0). | Không đổi như trạng thái ban đầu (S0). |
| Tra `0912345678`, chọn thuốc mua nhiều nhất | Không đổi như S0; kết quả là `VITC (4)`. | Không đổi như S0. |
| Tạo đơn với `PARA x1, VITC x2, para x3` | Không đổi như S0; báo `Thuốc lặp trong đơn: PARA`. | Không đổi như S0; `next` vẫn là `4`. |
| Tạo đơn với `AMOX 2` | Không đổi như S0; báo `Dòng thuốc sai dạng: AMOX 2`. | Không đổi như S0; `next` vẫn là `4`. |
| Tạo đơn hợp lệ cho `0987654321` với `AMOX x2` (bước tiếp theo trong `KEYS`) | Thêm `DT0004 → (0987654321, [(AMOX, 2)])` vào S0; các đơn cũ giữ nguyên (S1). | `0912345678 → [DT0001, DT0003]`; `0987654321 → [DT0002, DT0004]` (S1). |
| Tra khách `0900000000` hoặc nhập sai lựa chọn menu phụ | Không đổi như S1. | Không đổi như S1. |
| Hủy `dt0001` | Xóa `DT0001`; còn `DT0002 → (0987654321, [(AMOX, 1)])`, `DT0003 → (0912345678, [(VITC, 3)])`, `DT0004 → (0987654321, [(AMOX, 2)])` (S2). | `0912345678 → [DT0003]`; `0987654321 → [DT0002, DT0004]` (S2). |
| Hủy tiếp `DT0009`, tra lại `0912345678`, hoặc nhập lựa chọn menu chính sai | Không đổi như S2; `DT0009` không tồn tại. | Không đổi như S2; tra cứu trả `Các đơn: DT0003`. |
| Thoát | Còn 3 đơn: `DT0002`, `DT0003`, `DT0004`. | Giữ nguyên như S2. |

**Trạng thái S0 sau khi tạo sổ mẫu:**

```python
orders = {
    "DT0001": {"phone": "0912345678", "items": [("PARA", 2), ("VITC", 1)]},
    "DT0002": {"phone": "0987654321", "items": [("AMOX", 1)]},
    "DT0003": {"phone": "0912345678", "items": [("VITC", 3)]}
}

by_phone = {
    "0912345678": ["DT0001", "DT0003"],
    "0987654321": ["DT0002"]
}
```

**Trạng thái S1 sau khi tạo đơn hợp lệ `DT0004`:**

```python
orders = {
    "DT0001": {"phone": "0912345678", "items": [("PARA", 2), ("VITC", 1)]},
    "DT0002": {"phone": "0987654321", "items": [("AMOX", 1)]},
    "DT0003": {"phone": "0912345678", "items": [("VITC", 3)]},
    "DT0004": {"phone": "0987654321", "items": [("AMOX", 2)]}
}

by_phone = {
    "0912345678": ["DT0001", "DT0003"],
    "0987654321": ["DT0002", "DT0004"]
}
```

**Trạng thái S2 sau khi hủy `DT0001`:**

```python
orders = {
    "DT0002": {"phone": "0987654321", "items": [("AMOX", 1)]},
    "DT0003": {"phone": "0912345678", "items": [("VITC", 3)]},
    "DT0004": {"phone": "0987654321", "items": [("AMOX", 2)]}
}

by_phone = {
    "0912345678": ["DT0003"],
    "0987654321": ["DT0002", "DT0004"]
}
```

Với phần màn hình mẫu được nêu trong đề (hai lần tra cứu và hai lần tạo đơn sai), trạng thái luôn là S0 vì tra cứu không sửa dữ liệu và đơn không hợp lệ bị từ chối trước khi cấp mã. Các trạng thái S1, S2 minh họa thêm thao tác tạo đơn hợp lệ và hủy đơn trong bộ phím `KEYS` của file kiểm tra.

## 4. Thời điểm tạo mã đơn; Big-O tra theo khách

### Vì sao tạo mã đơn sau khi kiểm tra xong dữ liệu?

`book["next"]` là số thứ tự của đơn hợp lệ tiếp theo. Nếu lấy mã hoặc tăng `next` trước khi kiểm tra xong số điện thoại và toàn bộ dòng thuốc, một lần nhập sai có thể làm mất số thứ tự, khiến mã đơn bị nhảy. Vì vậy `add_order()` phải chuẩn hóa/kiểm tra số điện thoại và phân tích toàn bộ thuốc trước. Chỉ khi tất cả hợp lệ mới tạo `DT{:04d}` từ `next`, ghi vào hai dict rồi tăng `next`.

Ví dụ: sau `DT0003`, `next = 4`. Nếu nhập một đơn sai, `next` vẫn bằng `4`; đơn hợp lệ tiếp theo vẫn được cấp `DT0004`.

### Độ phức tạp

Ký hiệu:

- `N`: tổng số đơn của toàn bộ nhà thuốc.
- `K`: số đơn của khách đang tra.
- `L`: số dòng thuốc trung bình trong một đơn.
- `U`: số mã thuốc khác nhau khách đã mua.

| Thao tác | Duyệt list đơn toàn chuỗi | Dùng dict gom theo khách |
|---|---|---|
| Tìm các đơn của một khách | `O(N)` vì phải kiểm tra từng đơn | Tra `by_phone` trung bình `O(1)`, sau đó trả/copy `K` mã đơn là `O(K)` |
| Tính thuốc mua nhiều nhất | Phải quét toàn bộ `N` đơn để lọc đúng khách, sau đó cộng thuốc | Chỉ duyệt `K` đơn của khách và các dòng thuốc: `O(K × L)`; dict tổng hợp dùng `O(U)` bộ nhớ |
| Tạo đơn | Thêm cuối list thường `O(1)`, chưa tính kiểm tra dữ liệu | Phân tích `L` dòng là `O(L)`; cập nhật dict và thêm vào list khách trung bình `O(1)` |
| Hủy đơn | Tìm đơn trong list `O(N)` | Tìm trong `orders` trung bình `O(1)`; xóa mã khỏi list khách `O(K)` |

Như vậy, `orders_of()` không duyệt `orders` gồm toàn bộ `N` đơn. Hàm truy cập thẳng `by_phone.get(phone)` nên phần tìm khách trung bình `O(1)`; thời gian trả bản sao danh sách còn phụ thuộc `K`. Với 30.000 đơn của 3.000 khách, mỗi lần tra chỉ xử lý list đơn của đúng khách, thay vì quét cả 30.000 đơn.
