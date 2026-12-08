"""Nghiệp vụ danh sách đơn đặt thuốc online trong ngày của Pharmacity.

Mỗi đơn là một list [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]. Các thao tác dọn danh sách làm TẠI CHỖ
(sửa chính list, không tạo list mới), trong MỘT lượt duyệt, không gọi pop/remove/insert trong vòng lặp.
"""
import re

SAMPLE = [
    ["PC1001", "MOI", 120000], ["PC1002", "HUY", 45000], ["PC1003", "MOI", 89000], ["PC1003", "MOI", 89000],
    ["PC1004", "HUY", 230000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1006", "MOI", 310000],
]


def make_orders():
    """Có sẵn. Trả về bản sao danh sách mẫu (có đơn hủy và đơn bị gửi trùng liền nhau)."""
    return [o[:] for o in SAMPLE]

def money(amount):
    """Có sẵn. 120000 -> "120.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_order(orders, code, amount_text):
    """Thêm đơn mới trạng thái "MOI" vào cuối và trả về đơn mới."""
    code = code.strip().upper()
    if re.fullmatch(r"PC[0-9]{4}", code) is None:
        raise ValueError("Mã đơn phải có dạng PC và 4 chữ số")

    # Kiểm tra số tiền trước khi thay đổi danh sách.
    try:
        amount = int(amount_text)
    except (ValueError, TypeError):
        raise ValueError("Số tiền phải là số nguyên dương") from None
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    order = [code, "MOI", amount]
    orders.append(order)
    return order


def cancel_order(orders, code):
    """Chuyển mọi đơn cùng mã đang MOI sang HUY, trả về số đơn đã hủy."""
    code = code.strip().upper()
    count = 0
    for order in orders:
        if order[0] == code and order[1] == "MOI":
            order[1] = "HUY"
            count += 1
    if count == 0:
        raise ValueError(f"Không có đơn {code} đang chờ")
    return count


def compact(orders):
    """Dồn MOI về đầu, HUY về cuối; trả về (số đơn MOI, số lần gán)."""
    write = 0
    assigns = 0
    for read in range(len(orders)):
        if orders[read][1] == "MOI":
            if read != write:
                # Hai phép gán vào list cho mỗi lần hoán đổi.
                orders[write], orders[read] = orders[read], orders[write]
                assigns += 2
            write += 1
    return write, assigns


def drop_cancelled(orders):
    """Bỏ mọi đơn HUY tại chỗ; trả về số đơn đã bỏ."""
    original_size = len(orders)
    kept, _ = compact(orders)
    del orders[kept:]
    return original_size - kept


def merge_duplicates(orders):
    """Gộp những đơn có cùng mã liền nhau; giữ đơn đầu của mỗi nhóm."""
    original_size = len(orders)
    if original_size == 0:
        return 0
    write = 1
    for read in range(1, original_size):
        # So sánh với đơn cuối đã giữ, không gộp các nhóm cách nhau.
        if orders[read][0] != orders[write - 1][0]:
            if write != read:
                orders[write] = orders[read]
            write += 1
    del orders[write:]
    return original_size - write


def reverse_in_place(orders):
    """Đảo thứ tự tại chỗ bằng hai chỉ số từ hai đầu vào giữa."""
    left = 0
    right = len(orders) - 1
    while left < right:
        orders[left], orders[right] = orders[right], orders[left]
        left += 1
        right -= 1
