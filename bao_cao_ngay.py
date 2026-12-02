"""Báo cáo cuối ngày của sàn Shopee. Hàm daily_report là bản đang chạy; bạn viết daily_report_fast."""


def daily_report(orders):
    """Có sẵn: bản đang chạy. orders là list dict {"code", "buyer", "amount"}. Không sửa hàm này."""
    total = 0
    for o in orders:
        total += o["amount"]

    buyers = []
    for o in orders:
        if o["buyer"] not in buyers:
            buyers.append(o["buyer"])

    best_buyer, best_spent = None, -1
    for b in buyers:
        spent = 0
        for o in orders:
            if o["buyer"] == b:
                spent += o["amount"]
        if spent > best_spent:
            best_buyer, best_spent = b, spent

    big = []
    for o in orders:
        average = sum(x["amount"] for x in orders) / len(orders)
        if o["amount"] > 2 * average:
            big.append(o["code"])

    orders.sort(key=lambda o: o["amount"], reverse=True)
    return {"total": total, "buyers": len(buyers), "best_buyer": best_buyer,
            "big_orders": big, "largest": orders[0]["code"]}


def daily_report_fast(orders):
    """Bản bạn viết: cùng kết quả với daily_report, chạy 200.000 đơn trong 3 giây, không sửa orders (xem đề, mục 2)."""
    n = len(orders)
    if n == 0:
        return {
            "total": 0,
            "buyers": 0,
            "best_buyer": None,
            "big_orders": [],
            "largest": None,
        }

    # 1. Duyệt 1 vòng O(n) để tính tổng tiền, tìm đơn cao nhất và trích xuất danh sách tuple gom khách
    total = 0
    largest_code = orders[0]["code"]
    largest_amount = orders[0]["amount"]
    records = []

    for idx, o in enumerate(orders):
        amt = o["amount"]
        total += amt
        # Dùng '>' chặt để giữ đơn đứng trước trong list nếu bằng giá trị cao nhất (Bẫy 2)
        if amt > largest_amount:
            largest_amount = amt
            largest_code = o["code"]
        records.append((o["buyer"], idx, amt))

    # 2. Tìm các đơn lớn hơn gấp đôi giá trị trung bình theo đúng thứ tự trong list: O(n)
    average = total / n
    threshold = 2 * average
    big_orders = [o["code"] for o in orders if o["amount"] > threshold]

    # 3. Sắp xếp records theo (tên khách, chỉ số xuất hiện) để gom nhóm: O(n log n)
    # Không dùng set/dict/collections, không sửa list orders gốc (Bẫy 3 & Bẫy 5)
    records.sort(key=lambda r: (r[0], r[1]))

    unique_buyers = 0
    best_buyer = None
    best_spent = -1
    best_first_idx = n

    curr_buyer = records[0][0]
    curr_first_idx = records[0][1]
    curr_spent = 0

    for buyer, idx, amt in records:
        if buyer == curr_buyer:
            curr_spent += amt
        else:
            unique_buyers += 1
            # So sánh (tổng chi, -vị trí xuất hiện đầu) để chọn khách xuất hiện trước khi bằng tiền (Bẫy 1)
            if curr_spent > best_spent or (curr_spent == best_spent and curr_first_idx < best_first_idx):
                best_spent = curr_spent
                best_buyer = curr_buyer
                best_first_idx = curr_first_idx

            curr_buyer = buyer
            curr_first_idx = idx
            curr_spent = amt

    # Xử lý nhóm khách hàng cuối cùng sau khi kết thúc vòng lặp
    unique_buyers += 1
    if curr_spent > best_spent or (curr_spent == best_spent and curr_first_idx < best_first_idx):
        best_spent = curr_spent
        best_buyer = curr_buyer
        best_first_idx = curr_first_idx

    return {
        "total": total,
        "buyers": unique_buyers,
        "best_buyer": best_buyer,
        "big_orders": big_orders,
        "largest": largest_code,
    }


if __name__ == "__main__":
    def sample():
        return [
            {"code": "DH01", "buyer": "an", "amount": 300000},
            {"code": "DH02", "buyer": "binh", "amount": 1500000},
            {"code": "DH03", "buyer": "an", "amount": 200000},
            {"code": "DH04", "buyer": "chi", "amount": 250000},
            {"code": "DH05", "buyer": "binh", "amount": 100000},
            {"code": "DH06", "buyer": "dung", "amount": 1600000},
            {"code": "DH07", "buyer": "an", "amount": 150000},
        ]
    orders = sample()
    print("Bản đang chạy:", daily_report(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    orders = sample()
    print("Bản của bạn:  ", daily_report_fast(orders))
    print("Thứ tự đơn sau khi chạy:", [o["code"] for o in orders])
    print("Ngày chưa có đơn:", daily_report_fast([]))