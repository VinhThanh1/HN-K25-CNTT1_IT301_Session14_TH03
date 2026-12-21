"""Gom đơn thuốc theo khách cho Nhà thuốc An Khang: tạo đơn, tra đơn của khách, thuốc mua nhiều nhất, hủy đơn."""

import re


_PHONE_ERROR = "Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0"
_ITEM_PATTERN = re.compile(r"([A-Za-z0-9]{2,8})\s+[xX]\s*([0-9]+)")


def make_book():
    """Có sẵn. Sổ đơn mẫu: 3 đơn của 2 khách."""
    book = {"orders": {}, "by_phone": {}, "next": 1}
    for phone, items in (("0912345678", "PARA x2, VITC x1"), ("0987654321", "AMOX x1"), ("0912345678", "VITC x3")):
        add_order(book, phone, items)
    return book


def _normalize_phone(phone_text):
    """Bỏ khoảng trắng và kiểm tra số điện thoại khách."""
    if not isinstance(phone_text, str):
        raise ValueError(_PHONE_ERROR)

    phone = "".join(phone_text.split())
    if len(phone) != 10 or not phone.startswith("0") or not phone.isascii() or not phone.isdigit():
        raise ValueError(_PHONE_ERROR)
    return phone


def parse_items(text):
    """List (mã thuốc, số lượng) từ chuỗi kiểu "PARA x2, VITC x1"."""
    if not isinstance(text, str):
        raise ValueError("Dòng thuốc sai dạng: " + str(text))

    parsed_items = []
    seen_medicines = set()

    for raw_line in text.split(","):
        line = raw_line.strip()
        match = _ITEM_PATTERN.fullmatch(line)
        if match is None:
            raise ValueError("Dòng thuốc sai dạng: " + line)

        medicine_code = match.group(1).upper()
        quantity = int(match.group(2))
        if quantity < 1 or quantity > 10:
            raise ValueError("Dòng thuốc sai dạng: " + line)

        if medicine_code in seen_medicines:
            raise ValueError("Thuốc lặp trong đơn: " + medicine_code)

        seen_medicines.add(medicine_code)
        parsed_items.append((medicine_code, quantity))

    return parsed_items


def add_order(book, phone_text, items_text):
    """Tạo đơn mới; trả mã đơn DTxxxx."""
    phone = _normalize_phone(phone_text)
    parsed_items = parse_items(items_text)

    # Chỉ cấp mã sau khi toàn bộ dữ liệu đã hợp lệ.
    order_code = "DT{:04d}".format(book["next"])
    book["orders"][order_code] = {
        "phone": phone,
        "items": parsed_items,
    }
    book["by_phone"].setdefault(phone, []).append(order_code)
    book["next"] += 1

    return order_code


def orders_of(book, phone_text):
    """Trả list mã đơn của khách theo thứ tự tạo, không quét toàn bộ sổ đơn."""
    phone = _normalize_phone(phone_text)
    order_codes = book["by_phone"].get(phone)
    if not order_codes:
        raise ValueError("Khách " + phone + " chưa có đơn")

    # Trả bản sao để bên gọi không thể vô tình sửa list đang lưu trong sổ.
    return list(order_codes)


def top_medicine(book, phone_text):
    """Trả (mã thuốc, tổng số lượng) mua nhiều nhất; hòa thì lấy thuốc xuất hiện trước."""
    phone = _normalize_phone(phone_text)
    order_codes = book["by_phone"].get(phone)
    if not order_codes:
        raise ValueError("Khách " + phone + " chưa có đơn")

    totals = {}
    for order_code in order_codes:
        order_items = book["orders"][order_code]["items"]
        for medicine_code, quantity in order_items:
            if medicine_code not in totals:
                totals[medicine_code] = 0
            totals[medicine_code] += quantity

    best_medicine = None
    best_quantity = -1
    # Dict giữ thứ tự chèn; chỉ thay lựa chọn khi tổng lớn hơn, nên hòa lấy thuốc xuất hiện trước.
    for medicine_code, total_quantity in totals.items():
        if total_quantity > best_quantity:
            best_medicine = medicine_code
            best_quantity = total_quantity

    return best_medicine, best_quantity


def cancel_order(book, order_text):
    """Hủy đơn; trả số điện thoại của khách sở hữu đơn."""
    order_code = str(order_text).strip().upper()
    order = book["orders"].get(order_code)
    if order is None:
        raise ValueError("Không có đơn " + order_code)

    phone = order["phone"]
