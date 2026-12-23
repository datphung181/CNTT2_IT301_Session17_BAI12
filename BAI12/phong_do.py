"""Công cụ đo số phép so sánh của ba thuật toán sắp xếp cho nhóm hạ tầng Lazada."""
import random

KINDS = ["xáo trộn", "gần xếp xong", "đã xếp", "xếp ngược"]
NAMES = {"selection": "Selection", "bubble": "Bubble", "insertion": "Insertion"}


def _sort_copy(data):
    """Trả về bản chép đã xếp tăng dần bằng insertion sort (không dùng sort/sorted)."""
    arr = list(data)
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1
        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = key
    return arr


def make_data(kind, n, seed=15):
    """List n giá thuộc loại kind, luôn giống nhau với cùng (kind, n, seed); loại sai thì ValueError."""
    if kind not in KINDS:
        raise ValueError(f"Loại dữ liệu không hợp lệ: {kind}")
    base = random.Random(seed).sample(range(max(1000, 10 * n)), n)
    if kind == "xáo trộn":
        return base
    sorted_data = _sort_copy(base)
    if kind == "đã xếp":
        return sorted_data
    if kind == "xếp ngược":
        return sorted_data[::-1]
    rng = random.Random(seed + 1)
    if n >= 2:
        for _ in range(5):
            k = rng.randrange(n - 1)
            sorted_data[k], sorted_data[k + 1] = sorted_data[k + 1], sorted_data[k]
    return sorted_data


def _count_selection(arr):
    n = len(arr)
    comparisons = 0
    for i in range(n - 1):
        min_idx = i
        for j in range(i + 1, n):
            comparisons += 1
            if arr[j] < arr[min_idx]:
                min_idx = j
        arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return comparisons


def _count_bubble(arr):
    n = len(arr)
    comparisons = 0
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            comparisons += 1
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return comparisons


def _count_insertion(arr):
    n = len(arr)
    comparisons = 0
    for i in range(1, n):
        key = arr[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if arr[j] > key:
                arr[j + 1] = arr[j]
                j -= 1
            else:
                break
        arr[j + 1] = key
    return comparisons


def count(algorithm, data):
    """Số phép so sánh hai phần tử khi xếp một BẢN CHÉP của data; tên sai thì ValueError."""
    if algorithm not in NAMES:
        raise ValueError(f"Thuật toán không hợp lệ: {algorithm}")
    arr = list(data)
    if algorithm == "selection":
        return _count_selection(arr)
    if algorithm == "bubble":
        return _count_bubble(arr)
    return _count_insertion(arr)


def growth(algorithm, kind, n):
    """Dòng "4950 -> 19900 (×4.02)": số đếm với n và 2n; n < 2 thì "Không đủ dữ liệu"."""
    if n < 2:
        return "Không đủ dữ liệu"
    c_n = count(algorithm, make_data(kind, n))
    c_2n = count(algorithm, make_data(kind, 2 * n))
    ratio = c_2n / c_n
    return f"{c_n} -> {c_2n} (×{ratio:.2f})"


def recommend(n):
    """Mỗi loại dữ liệu một dòng: loại, ba số đếm, thuật toán nên dùng."""
    lines = []
    for kind in KINDS:
        data = make_data(kind, n)
        c_sel = count("selection", data)
        c_bub = count("bubble", data)
        c_ins = count("insertion", data)
        results = [("Selection", c_sel), ("Bubble", c_bub), ("Insertion", c_ins)]
        min_c = min(c_sel, c_bub, c_ins)
        best = [name for name, c in results if c == min_c]
        winner = "như nhau" if len(best) == 3 else " hoặc ".join(best)
        lines.append(f"{kind}: {c_sel} / {c_bub} / {c_ins} -> {winner}")
    return lines


if __name__ == "__main__":
    print("\n".join(recommend(100)))
    print("Insertion, gần xếp xong:", growth("insertion", "gần xếp xong", 100))
    print("Selection, đã xếp:", growth("selection", "đã xếp", 100))
    print("n = 1:", growth("bubble", "xáo trộn", 1))
    data = make_data("xáo trộn", 5)
    print(data, count("bubble", data), data)
    for bad in (("heap", data), ("insertion", None)):
        try:
            print(count(*bad) if bad[1] is not None else make_data("ngẫu nhiên", 5))
        except ValueError as error:
            print(error)
