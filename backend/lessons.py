"""Bài học và trình sinh bước. Mỗi bài chạy thật thuật toán và chụp lại trạng thái từng bước.

Step = {title, text (HTML), line (chỉ số dòng giả mã, -1 = không), view}
view = {type: 'bars', a, marks: {chỉ_số: 'cur'|'swap'|'ok'|'sorted'|'dim'}} | {type: 'bigo', n, focus}
"""
import math
import random

SAMPLE = [5, 2, 8, 1, 9, 3, 7, 4]


def step(title, text, line, a, marks=None, note=None, ptr=None):
    """ptr: {tên con trỏ: chỉ số}, vẽ thành nhãn có dây nối xuống ô; chỉ số ngoài mảng bị bỏ qua."""
    pointers = {}
    for name, i in (ptr or {}).items():
        if 0 <= i < len(a):
            pointers[i] = f"{pointers[i]}, {name}" if i in pointers else name
    return {"title": title, "text": text, "line": line, "note": note,
            "view": {"type": "bars", "a": list(a), "marks": dict(marks or {}), "pointers": pointers}}


def span(start, stop, cls):
    return {i: cls for i in range(start, stop)}


def big_o():
    def v(n, focus=None):
        return {"type": "bigo", "n": n, "focus": focus,
                "counts": [1, max(1, math.ceil(math.log2(n))), n, n * n]}
    return [
        {"title": "Đếm bước, không đếm giây", "line": -1, "view": v(2),
         "text": "Thời gian chạy phụ thuộc vào máy. Vì vậy ta đếm <b>số bước</b> và hỏi: số bước tăng thế nào khi kích thước đầu vào <b>n</b> tăng? Với n = 2, bốn thuật toán trông gần như nhau.",
         "note": "Với đầu vào nhỏ, thuật toán nào cũng nhanh. Khác biệt chỉ lộ ra khi n lớn dần."},
        {"title": "Gấp đôi đầu vào", "line": -1, "view": v(4),
         "text": "n = 4. O(1) vẫn là 1 bước, O(n) gấp đôi, còn O(n²) đã gấp bốn."},
        {"title": "Gấp đôi lần nữa", "line": -1, "view": v(8),
         "text": "n = 8. Khoảng cách bắt đầu lộ rõ: O(n²) cần 64 bước trong khi O(log n) chỉ cần 3. Mỗi khối nhỏ là một bước."},
        {"title": "O(1): hằng số", "line": 1, "view": v(8, 0),
         "text": "Lấy phần tử đầu tiên luôn tốn 1 bước, dù mảng có 8 hay 8 triệu phần tử."},
        {"title": "O(log n): logarit", "line": 4, "view": v(8, 1),
         "text": "Mỗi bước loại bỏ một nửa: 8 → 4 → 2 → 1 là 3 bước. Gấp đôi n chỉ thêm <b>một</b> bước.",
         "note": "Một triệu phần tử chỉ cần khoảng 20 bước."},
        {"title": "O(n): tuyến tính", "line": 7, "view": v(8, 2),
         "text": "Duyệt qua từng phần tử một lần: 8 phần tử, 8 bước."},
        {"title": "O(n²): bậc hai", "line": 12, "view": v(8, 3),
         "text": "Hai vòng lặp lồng nhau: mỗi phần tử so với mọi phần tử khác. n = 8 đã cần 8 × 8 = 64 bước.",
         "note": "Gặp hai vòng lặp lồng nhau trên cùng dữ liệu, hãy nghĩ ngay tới O(n²)."},
    ]


def linear_search(data=SAMPLE, target=9):
    a, x = list(data), target
    s = [step("Bài toán", f"Tìm giá trị <b>{x}</b> trong mảng chưa sắp xếp. Cách đơn giản nhất: xem lần lượt từng ô.", 0, a)]
    for i, v in enumerate(a):
        s.append(step(f"So sánh a[{i}] = {v}", f"{v} {'=' if v == x else '≠'} {x}.", 2, a, {**span(0, i, "dim"), i: "cur"}, ptr={"i": i}))
        if v == x:
            s.append(step("Tìm thấy!", f"Trả về chỉ số <b>{i}</b> sau {i + 1} lần so sánh. Trường hợp xấu nhất cần n lần: O(n).", 2, a, {i: "ok"}, ptr={"i": i}))
            return s
    s.append(step("Không tìm thấy", "Trả về -1.", 3, a, span(0, len(a), "dim")))
    return s


def binary_search(data=(1, 3, 4, 7, 9, 12, 15, 18, 21, 25), target=15):
    a, x = sorted(data), target  # nhị phân cần mảng đã sắp xếp
    def marks(lo, hi, mid, cls="cur"):
        m = {**span(0, lo, "dim"), **span(hi + 1, len(a), "dim")}
        if mid >= 0:
            m[mid] = cls
        return m

    s = [step("Mảng đã sắp xếp", f"Tìm <b>{x}</b>. Vì mảng đã sắp xếp, mỗi lần so sánh ta có thể bỏ đi một nửa.", 1, a,
              note="Chỉ dùng được khi mảng đã sắp xếp.")]
    lo, hi, compares = 0, len(a) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        compares += 1
        s.append(step(f"Xét giữa: a[{mid}] = {a[mid]}", f"Khoảng tìm kiếm [{lo}, {hi}], phần tử giữa ở vị trí {mid}.", 3, a, marks(lo, hi, mid), ptr={"lo": lo, "mid": mid, "hi": hi}))
        if a[mid] == x:
            s.append(step("Tìm thấy!", f"a[{mid}] = {x}. Chỉ cần {compares} lần so sánh: O(log n).", 4, a, marks(lo, hi, mid, "ok"), ptr={"mid": mid}))
            return s
        if a[mid] < x:
            lo = mid + 1
            s.append(step("Bỏ nửa trái", f"{a[mid]} < {x} nên {x} nằm bên phải. lo = {lo}.", 5, a, marks(lo, hi, -1), ptr={"lo": lo, "hi": hi}))
        else:
            hi = mid - 1
            s.append(step("Bỏ nửa phải", f"{a[mid]} > {x} nên {x} nằm bên trái. hi = {hi}.", 6, a, marks(lo, hi, -1), ptr={"lo": lo, "hi": hi}))
    s.append(step("Không tìm thấy", "Khoảng tìm kiếm rỗng, trả về -1.", 7, a, span(0, len(a), "dim")))
    return s


def bubble_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", 'So sánh từng cặp kề nhau và đổi chỗ nếu sai thứ tự. Sau mỗi lượt, phần tử lớn nhất "nổi" lên cuối.', 0, a)]
    for i in range(n - 1):
        done = span(n - i, n, "sorted")
        for j in range(n - 1 - i):
            s.append(step(f"So sánh {a[j]} và {a[j + 1]}", f"Lượt {i + 1}, vị trí {j} và {j + 1}.", 3, a, {**done, j: "cur", j + 1: "cur"}, ptr={"j": j, "j+1": j + 1}))
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                s.append(step("Đổi chỗ", f"{a[j + 1]} > {a[j]} nên đổi chỗ.", 4, a, {**done, j: "swap", j + 1: "swap"}, ptr={"j": j, "j+1": j + 1}))
    s.append(step("Hoàn tất", "Mảng đã được sắp xếp. Hai vòng lặp lồng nhau: O(n²).", 0, a, span(0, n, "sorted"),
                   "Nếu một lượt không đổi chỗ lần nào, mảng đã xong và có thể dừng sớm."))
    return s


def selection_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", "Tìm phần tử nhỏ nhất trong phần chưa sắp xếp rồi đặt nó vào đầu phần đó.", 0, a)]
    for i in range(n - 1):
        done = span(0, i, "sorted")
        m = i
        s.append(step(f"Lượt {i + 1}", f"Giả sử nhỏ nhất là a[{i}] = {a[i]}.", 2, a, {**done, m: "ok"}, ptr={"i, min": i}))
        for j in range(i + 1, n):
            if a[j] < a[m]:
                m = j
            s.append(step(f"Xét a[{j}] = {a[j]}", f"Nhỏ nhất hiện tại: {a[m]}.", 4, a, {**done, m: "ok", j: "cur"}, ptr={"min": m, "j": j}))
        a[i], a[m] = a[m], a[i]
        s.append(step(f"Đặt {a[i]} vào vị trí {i}", "Đổi chỗ với đầu phần chưa sắp xếp.", 5, a, {**done, i: "swap", m: "swap"}, ptr={"i": i}))
    s.append(step("Hoàn tất", "Luôn tốn khoảng n²/2 phép so sánh, kể cả khi mảng đã sắp xếp: O(n²).", 0, a, span(0, n, "sorted"),
                   "Ưu điểm: số lần đổi chỗ tối đa chỉ n - 1."))
    return s


def insertion_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", "Giống xếp bài trên tay: lấy từng lá và chèn vào đúng chỗ trong phần đã xếp bên trái.", 0, a, {0: "sorted"})]
    for i in range(1, n):
        key, j = a[i], i - 1
        s.append(step(f"Lấy key = {key}", f"Chèn {key} vào phần đã xếp a[0..{i - 1}].", 2, a, {**span(0, i, "sorted"), i: "cur"}, ptr={"key": i}))
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
            a[j + 1] = key  # hiện key ở vị trí tạm để dễ theo dõi
            s.append(step(f"Dịch {a[j + 2]} sang phải", f"{a[j + 2]} > {key}.", 4, a, {**span(0, i + 1, "sorted"), j + 1: "cur", j + 2: "swap"}, ptr={"key": j + 1}))
        a[j + 1] = key
        s.append(step(f"Đặt {key} vào vị trí {j + 1}", "Phần bên trái vẫn được sắp xếp.", 5, a, {**span(0, i + 1, "sorted"), j + 1: "ok"}, ptr={"key": j + 1}))
    s.append(step("Hoàn tất", "Tốt nhất O(n) khi mảng gần như đã sắp xếp, xấu nhất O(n²).", 0, a, span(0, n, "sorted"),
                   "Vì nhanh với mảng nhỏ, nhiều thư viện dùng nó cho các đoạn ngắn bên trong thuật toán lớn."))
    return s


def merge_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", "Chia đôi mảng, sắp xếp từng nửa, rồi <b>trộn</b> hai nửa đã sắp xếp thành một.", 0, a)]

    def outside(lo, hi):
        return {**span(0, lo, "dim"), **span(hi + 1, n, "dim")}

    def sort(lo, hi):
        if lo >= hi:
            return
        mid = (lo + hi) // 2
        s.append(step(f"Chia [{lo}..{hi}]", f"Nửa trái [{lo}..{mid}], nửa phải [{mid + 1}..{hi}].", 2, a,
                      {**outside(lo, hi), **span(lo, mid + 1, "cur")}, ptr={"lo": lo, "mid": mid, "hi": hi}))
        sort(lo, mid)
        sort(mid + 1, hi)
        left, right, out = a[lo:mid + 1], a[mid + 1:hi + 1], []
        s.append(step(f"Trộn [{lo}..{mid}] và [{mid + 1}..{hi}]", "Hai nửa đều đã sắp xếp. So sánh phần tử đầu của mỗi nửa.", 7, a,
                      {**outside(lo, hi), **span(lo, mid + 1, "cur")}))
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i] <= right[j]:
                out.append(left[i]); i += 1
            else:
                out.append(right[j]); j += 1
            # Đoạn đang trộn = phần đã trộn + phần còn lại của hai nửa, luôn là hoán vị nên khối trượt được.
            a[lo:hi + 1] = out + left[i:] + right[j:]
            k = lo + len(out) - 1
            s.append(step(f"Lấy {a[k]}", f"{a[k]} là phần tử nhỏ nhất còn lại ở đầu hai nửa.", 9, a,
                          {**outside(lo, hi), **span(lo, k, "sorted"), k: "swap"}, ptr={"k": k}))
        a[lo:hi + 1] = out + left[i:] + right[j:]
        s.append(step(f"Xong đoạn [{lo}..{hi}]", "Một nửa đã hết, nối phần còn lại của nửa kia vào cuối.", 10, a,
                      {**outside(lo, hi), **span(lo, hi + 1, "sorted")}))

    sort(0, n - 1)
    s.append(step("Hoàn tất", "Mỗi tầng chia tốn O(n) để trộn, có log n tầng: luôn O(n log n).", 0, a, span(0, n, "sorted"),
                   "Đổi lại, cần thêm O(n) bộ nhớ để trộn."))
    return s


def quick_sort(data=SAMPLE):
    a, n, done = list(data), len(data), set()
    s = [step("Ý tưởng", "Chọn một <b>chốt</b> (pivot), đưa các số nhỏ hơn về bên trái, lớn hơn về bên phải, rồi làm tiếp với hai bên.", 0, a)]

    def base(lo, hi):
        return {**{i: "dim" for i in range(n) if not lo <= i <= hi}, **{i: "sorted" for i in done}}

    def sort(lo, hi):
        if lo > hi:
            return
        if lo == hi:
            done.add(lo)
            s.append(step(f"Đoạn [{lo}..{hi}] chỉ có một phần tử", "Không cần làm gì: nó đã đúng chỗ.", 1, a, base(lo, hi)))
            return
        pivot, i = a[hi], lo
        s.append(step(f"Chốt = {pivot}", f"Lấy phần tử cuối của đoạn [{lo}..{hi}] làm chốt.", 7, a, {**base(lo, hi), hi: "ok"}, ptr={"i": i, "chốt": hi}))
        for j in range(lo, hi):
            s.append(step(f"So sánh {a[j]} với chốt {pivot}", f"{a[j]} {'<' if a[j] < pivot else '≥'} {pivot}.", 9, a,
                          {**base(lo, hi), hi: "ok", j: "cur"}, ptr={"i": i, "j": j, "chốt": hi}))
            if a[j] < pivot:
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    s.append(step("Đổi chỗ", f"Đưa {a[i]} về vùng nhỏ hơn chốt (vị trí {i}).", 9, a, {**base(lo, hi), hi: "ok", i: "swap", j: "swap"}, ptr={"i": i, "j": j, "chốt": hi}))
                i += 1
        a[i], a[hi] = a[hi], a[i]
        done.add(i)
        s.append(step(f"Đặt chốt {pivot} vào vị trí {i}", "Bên trái chốt đều nhỏ hơn, bên phải đều không nhỏ hơn. Chốt đã đúng chỗ.", 10, a, base(lo, hi), ptr={"chốt": i}))
        sort(lo, i - 1)
        sort(i + 1, hi)

    sort(0, n - 1)
    s.append(step("Hoàn tất", "Trung bình O(n log n). Xấu nhất O(n²) khi chốt luôn là số lớn nhất hoặc nhỏ nhất, ví dụ mảng đã sắp xếp.", 0, a,
                   span(0, n, "sorted"), "Chọn chốt ngẫu nhiên giúp tránh trường hợp xấu nhất."))
    return s


def stack(data=(4, 7, 2, 9)):
    a, s = [], [step("Ngăn xếp rỗng", "Ngăn xếp (stack) giống chồng đĩa: chỉ thêm và lấy ở <b>đỉnh</b>. Đỉnh ở bên phải.", -1, [])]
    for v in data:
        a.append(v)
        s.append(step(f"push({v})", f"Đặt {v} lên đỉnh.", 1, a, {len(a) - 1: "cur"}, ptr={"đỉnh": len(a) - 1}))
    order = []
    while a:
        s.append(step(f"Đỉnh là {a[-1]}", "pop() luôn lấy phần tử ở đỉnh, tức phần tử vào sau cùng.", 3, a, {len(a) - 1: "ok"}, ptr={"đỉnh": len(a) - 1}))
        order.append(a.pop())
        s.append(step(f"pop() → {order[-1]}", f"Đã lấy ra: {', '.join(map(str, order))}.", 3, a, ptr={"đỉnh": len(a) - 1}))
    s.append(step("Vào sau, ra trước", "Thứ tự lấy ra ngược với thứ tự đưa vào: LIFO. push và pop đều O(1).", -1, a,
                   note="Trình duyệt dùng ngăn xếp cho nút Quay lại; máy tính dùng nó để nhớ các lời gọi hàm."))
    return s


def queue(data=(4, 7, 2, 9)):
    a, s = [], [step("Hàng đợi rỗng", "Hàng đợi (queue) giống xếp hàng mua vé: vào ở <b>cuối</b> (bên phải), ra ở <b>đầu</b> (bên trái).", -1, [])]
    for v in data:
        a.append(v)
        s.append(step(f"enqueue({v})", f"{v} xếp vào cuối hàng.", 1, a, {len(a) - 1: "cur"}, ptr={"đầu": 0, "cuối": len(a) - 1}))
    order = []
    while a:
        s.append(step(f"Đầu hàng là {a[0]}", "dequeue() luôn lấy phần tử ở đầu, tức phần tử vào sớm nhất.", 3, a, {0: "ok"}, ptr={"đầu": 0, "cuối": len(a) - 1}))
        order.append(a.pop(0))
        s.append(step(f"dequeue() → {order[-1]}", f"Đã lấy ra: {', '.join(map(str, order))}. Cả hàng dịch lên.", 3, a, ptr={"đầu": 0, "cuối": len(a) - 1}))
    s.append(step("Vào trước, ra trước", "Thứ tự lấy ra giống thứ tự đưa vào: FIFO. Cài bằng danh sách liên kết hoặc mảng vòng thì cả hai thao tác đều O(1).", -1, a,
                   note="Hàng đợi dùng để xếp lịch công việc, in ấn, và duyệt đồ thị theo chiều rộng (BFS)."))
    return s


def recursion(n=5):
    frames = []
    s = [step("Hàm tự gọi chính nó", f"Tính <b>{n}!</b> = {n} × {n - 1} × … × 1. Mỗi lời gọi được đặt lên <b>ngăn xếp lời gọi</b>, mỗi khối là một lời gọi fact(k).", 0, [])]
    for k in range(n, 0, -1):
        frames.append(k)
        if k > 1:
            s.append(step(f"Gọi fact({k})", f"{k} > 1 nên cần fact({k - 1}) trước. fact({k}) chờ ở dưới.", 2, frames,
                          {**span(0, len(frames) - 1, "dim"), len(frames) - 1: "cur"}, ptr={"đỉnh": len(frames) - 1}))
    s.append(step("Trường hợp cơ sở", "fact(1) trả về 1 ngay, không gọi tiếp. Thiếu bước này, hàm sẽ gọi mãi không dừng.", 1, frames,
                  {**span(0, n - 1, "dim"), n - 1: "ok"}, "Mọi hàm đệ quy cần một trường hợp cơ sở để dừng.", ptr={"đỉnh": n - 1}))
    result = 1
    for k in range(2, n + 1):
        frames.pop()
        result *= k
        frames[-1] = result
        s.append(step(f"fact({k}) = {k} × {result // k} = {result}", f"fact({k - 1}) trả về {result // k}, fact({k}) nhân với {k} rồi trả về.", 2, frames,
                      {**span(0, len(frames) - 1, "dim"), len(frames) - 1: "ok"}, ptr={"đỉnh": len(frames) - 1}))
    s.append(step("Kết quả", f"{n}! = <b>{result}</b>. Có {n} lời gọi, ngăn xếp sâu {n} tầng: O(n) thời gian và bộ nhớ.", 0, frames, {0: "sorted"},
                  "Ngăn xếp quá sâu sẽ gây lỗi stack overflow."))
    return s


# Đồ thị vô hướng dùng chung cho BFS và DFS. x, y là toạ độ ô lưới trên sàn.
GRAPH_NODES = [("A", 0, 1), ("B", 1, 0), ("C", 1, 2), ("D", 2, 0), ("E", 2, 1), ("F", 2, 2), ("G", 3, 1), ("H", 3, 2)]
GRAPH_EDGES = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 6), (5, 7)]


def graph_step(title, text, line, nodes, edges, visited, pending, pending_name, cur=None, note=None, cur_name="u", **extra):
    """extra ghi thẳng vào view: directed, weights (theo thứ tự edges), edgeMarks {chỉ số cạnh: Mark}, pointers, marks."""
    marks = {**{v: "swap" for v in pending}, **{v: "sorted" for v in visited}}
    if cur is not None:
        marks[cur] = "cur"
    return {"title": title, "text": text, "line": line, "note": note,
            "view": {"type": "graph", "nodes": [{"label": l, "x": x, "y": y} for l, x, y in nodes],
                     "edges": [list(e) for e in edges], "marks": marks,
                     "pointers": {} if cur is None else {cur: cur_name},
                     "visited": list(visited), "pending": list(pending), "pendingName": pending_name, **extra}}


def neighbors(n, edges):
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    return [sorted(x) for x in adj]


def bfs():
    nodes, edges = GRAPH_NODES, GRAPH_EDGES
    adj, name = neighbors(len(nodes), edges), [l for l, _, _ in nodes]
    visited, q = [], [0]
    seen = {0}

    def st(title, text, line, cur=None, note=None):
        return graph_step(title, text, line, nodes, edges, visited, q, "Hàng đợi", cur, note)

    s = [st("Duyệt theo chiều rộng", "Bắt đầu từ <b>A</b>, thăm các đỉnh theo từng lớp: gần trước, xa sau. Dùng một <b>hàng đợi</b>.", 1)]
    while q:
        u = q.pop(0)
        visited.append(u)
        s.append(st(f"Thăm {name[u]}", f"Lấy {name[u]} ra khỏi đầu hàng đợi.", 3, u))
        new = [v for v in adj[u] if v not in seen]
        for v in new:
            seen.add(v)
            q.append(v)
        if new:
            s.append(st(f"Thêm hàng xóm của {name[u]}", f"Cho {', '.join(name[v] for v in new)} vào cuối hàng đợi.", 5, u))
    s.append(st("Hoàn tất", f"Thứ tự thăm: <b>{' → '.join(name[v] for v in visited)}</b>. Mỗi đỉnh và cạnh xét một lần: O(V + E).", 0,
                note="BFS tìm được đường đi ít cạnh nhất từ đỉnh bắt đầu."))
    return s


def dfs():
    nodes, edges = GRAPH_NODES, GRAPH_EDGES
    adj, name = neighbors(len(nodes), edges), [l for l, _, _ in nodes]
    visited, stack = [], [0]

    def st(title, text, line, cur=None, note=None):
        return graph_step(title, text, line, nodes, edges, visited, stack, "Ngăn xếp", cur, note)

    s = [st("Duyệt theo chiều sâu", "Bắt đầu từ <b>A</b>, đi sâu nhất có thể rồi mới quay lại. Dùng một <b>ngăn xếp</b>.", 1)]
    while stack:
        u = stack.pop()
        if u in visited:
            s.append(st(f"Bỏ qua {name[u]}", f"{name[u]} đã thăm rồi.", 3))
            continue
        visited.append(u)
        s.append(st(f"Thăm {name[u]}", f"Lấy {name[u]} ra khỏi đỉnh ngăn xếp.", 4, u))
        new = [v for v in reversed(adj[u]) if v not in visited]  # đảo ngược để hàng xóm theo thứ tự chữ cái ra trước
        stack.extend(new)
        if new:
            s.append(st(f"Đẩy hàng xóm của {name[u]}", f"Đẩy {', '.join(name[v] for v in new)} lên ngăn xếp.", 5, u))
    s.append(st("Hoàn tất", f"Thứ tự thăm: <b>{' → '.join(name[v] for v in visited)}</b>. Cũng là O(V + E).", 0,
                note="Thay ngăn xếp bằng đệ quy cũng ra đúng thứ tự này."))
    return s

def list_order(edges, head):
    """Thứ tự nút khi đi theo con trỏ next từ head (dừng nếu gặp lại nút cũ)."""
    nxt, out, u = dict(edges), [], head
    while u is not None and u not in out:
        out.append(u)
        u = nxt.get(u)
    return out


def linked_list(data=(3, 7, 1, 9), value=5):
    vals = list(data)
    nodes = [(str(v), i, 0) for i, v in enumerate(vals)]
    edges = [(i, i + 1) for i in range(len(vals) - 1)]
    at = min(2, len(vals))  # chèn sau nút thứ `at`

    def st(title, text, line, ptr, marks=None, note=None):
        return graph_step(title, text, line, nodes, edges, [], [], "", None, note, directed=True, pointers=ptr, marks=marks or {})

    s = [st("Danh sách liên kết", "Mỗi nút giữ một giá trị và một <b>con trỏ</b> tới nút sau. Các nút không cần nằm liền nhau trong bộ nhớ; chỉ cần biết nút đầu (head).", 0, {0: "head"})]
    for i in range(at):
        text = "Muốn tới nút thứ k phải đi lần lượt từ head theo các con trỏ: O(k), không nhảy thẳng như mảng." if i == 0 else "cur = cur.next."
        s.append(st(f"Đi tới nút {vals[i]}", text, 1, {0: "head, cur"} if i == 0 else {0: "head", i: "cur"}, {i: "cur"}))
    new = len(nodes)
    nodes.append((str(value), at - 0.5, 1))
    if at < len(vals):
        edges.append((new, at))
    s.append(st(f"Tạo nút {value}", "Nút mới nằm đâu cũng được trong bộ nhớ. Cho nó trỏ tới nút sau cur.", 3, {0: "head", at - 1: "cur", new: "mới"}, {new: "swap"}))
    edges[:] = [e for e in edges if e != (at - 1, at)] + [(at - 1, new)]
    s.append(st(f"Nối cur → {value}", "Đổi con trỏ của cur sang nút mới. Không phải dời phần tử nào: O(1) sau khi đã tới cur.", 4, {0: "head", at - 1: "cur", new: "mới"}, {new: "ok"}))
    order = [nodes[i][0] for i in list_order(edges, 0)]
    s.append(st("Hoàn tất", f"Danh sách bây giờ: <b>{' → '.join(order)}</b>. Mảng phải dời mọi phần tử phía sau: O(n).", 0, {0: "head"},
                note="Đổi lại, danh sách liên kết không truy cập ngẫu nhiên được: tìm phần tử thứ k luôn tốn O(k)."))
    return s


def reverse_list(data=(3, 7, 1, 9, 4)):
    vals = list(data)
    nodes = [(str(v), i, 0) for i, v in enumerate(vals)]
    edges = [(i, i + 1) for i in range(len(vals) - 1)]

    def st(title, text, line, prev, cur, emarks=None):
        ptr = {}
        for name, i in (("prev", prev), ("cur", cur), ("next", cur + 1 if cur is not None and cur + 1 < len(vals) else None)):
            if i is not None:
                ptr[i] = f"{ptr[i]}, {name}" if i in ptr else name
        return graph_step(title, text, line, nodes, list(edges), [], [], "", None, None, directed=True, pointers=ptr,
                          marks={i: "sorted" for i in range(cur if cur is not None else len(vals))}, edgeMarks=emarks or {})

    s = [st("Đảo ngược danh sách", "Đổi chiều từng con trỏ, đi từ trái sang phải. Cần ba con trỏ: <b>prev</b>, <b>cur</b> và <b>next</b> (để không mất phần còn lại).", 0, None, 0)]
    for cur in range(len(vals)):
        prev = cur - 1 if cur else None
        edges[:] = [e for e in edges if e != (cur, cur + 1)]
        if prev is not None:
            edges.append((cur, prev))
        k = len(edges) - 1
        s.append(st(f"Đảo con trỏ của {vals[cur]}", f"Giữ next trước, rồi cho {vals[cur]} trỏ về {vals[prev] if prev is not None else 'null'}. Sau đó prev = cur, cur = next.", 3,
                    prev, cur, {k: "cur"} if prev is not None else None))
    order = [nodes[i][0] for i in list_order(edges, len(vals) - 1)]
    s.append(st("Hoàn tất", f"Head mới là {vals[-1]}: <b>{' → '.join(order)}</b>. Một lượt duyệt, không tốn thêm bộ nhớ: O(n).", 4, len(vals) - 1, None))
    return s


def fast_slow():
    # Nút 0..3 thành một hàng, rồi 3 → 4 → 5 → 6 → 3 tạo thành vòng.
    nodes = [("1", 0, 0), ("2", 1, 0), ("3", 2, 0), ("4", 3, 0), ("5", 4, 0), ("6", 4, 1), ("7", 3, 1)]
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3)]
    nxt = dict(edges)

    def st(title, text, line, slow, fast, marks=None, note=None):
        ptr = {slow: "chậm"}
        ptr[fast] = f"{ptr[fast]}, nhanh" if fast in ptr else "nhanh"
        return graph_step(title, text, line, nodes, edges, [], [], "", None, note, directed=True, pointers=ptr, marks=marks or {})

    slow = fast = 0
    s = [st("Danh sách có vòng không?", "Hai con trỏ cùng xuất phát: <b>chậm</b> đi 1 bước, <b>nhanh</b> đi 2 bước. Nếu có vòng, nhanh sẽ đuổi kịp chậm từ phía sau.", 0, slow, fast)]
    while True:
        slow, fast = nxt[slow], nxt[nxt[fast]]
        s.append(st(f"Chậm tới {nodes[slow][0]}, nhanh tới {nodes[fast][0]}", "Mỗi lượt khoảng cách giữa hai con trỏ trong vòng giảm 1.", 2, slow, fast, {slow: "cur", fast: "swap"}))
        if slow == fast:
            break
    s.append(st("Gặp nhau: có vòng!", f"Hai con trỏ gặp nhau ở nút {nodes[slow][0]}. Không có vòng thì nhanh đã chạm cuối danh sách. O(n) thời gian, O(1) bộ nhớ.", 3,
                slow, fast, {slow: "ok"}, "Cũng cách này tìm được nút giữa danh sách: khi nhanh tới cuối, chậm đang ở giữa."))
    return s


def topo_sort():
    names = ["Toán", "Lập trình", "CTDL", "Thuật toán", "CSDL", "Đồ án"]
    letters = "ABCDEF"  # khối nhỏ chỉ ghi chữ cái; tên môn nằm trong lời giải thích
    nodes = [(letters[i], x, y) for i, (x, y) in enumerate([(0, 0), (0, 2), (1, 1), (2, 0), (2, 2), (3, 1)])]
    edges = [(0, 2), (1, 2), (0, 3), (2, 3), (2, 4), (3, 5), (4, 5)]
    indeg = [0] * len(nodes)
    for _, v in edges:
        indeg[v] += 1
    order, q = [], [i for i in range(len(nodes)) if indeg[i] == 0]

    def st(title, text, line, cur=None, note=None):
        ptr = {i: f"vào: {indeg[i]}" for i in range(len(nodes)) if i not in order and i != cur}
        if cur is not None:
            ptr[cur] = "lấy ra"
        return graph_step(title, text, line, nodes, edges, order, q, "Hàng đợi", None, note, directed=True, pointers=ptr,
                          edgeMarks={k: "dim" for k, (u, _) in enumerate(edges) if u in order})

    legend = ", ".join(f"{letters[i]} = {n}" for i, n in enumerate(names))
    s = [st("Học môn nào trước?", f"{legend}. Mũi tên X → Y nghĩa là phải học X trước Y. Đếm số mũi tên đi <b>vào</b> mỗi môn; môn nào bằng 0 thì học được ngay.", 1)]
    while q:
        u = q.pop(0)
        s.append(st(f"Học {letters[u]} ({names[u]})", f"{names[u]} không còn môn nào phải học trước.", 3, u))
        order.append(u)
        freed = []
        for a, b in edges:
            if a == u:
                indeg[b] -= 1
                if indeg[b] == 0:
                    q.append(b)
                    freed.append(names[b])
        s.append(st(f"Bỏ mũi tên từ {names[u]}", "Giảm số mũi tên vào của các môn kề sau." + (f" {', '.join(freed)} về 0: thêm vào hàng đợi." if freed else ""), 4))
    s.append(st("Thứ tự học", f"<b>{' → '.join(names[i] for i in order)}</b>. Mỗi đỉnh và cạnh xét một lần: O(V + E).", 5,
                note="Nếu còn môn chưa lấy ra được thì đồ thị có vòng: không có thứ tự hợp lệ."))
    return s


WGRAPH_NODES = [("A", 0, 1), ("B", 1, 0), ("C", 1, 2), ("D", 2, 0), ("E", 2, 2), ("F", 3, 1)]
WGRAPH_EDGES = [(0, 1), (0, 2), (1, 2), (1, 3), (2, 4), (3, 4), (3, 5), (4, 5)]
WGRAPH_W = [4, 1, 2, 5, 8, 1, 6, 3]


def dijkstra():
    nodes, edges, w = WGRAPH_NODES, WGRAPH_EDGES, WGRAPH_W
    name = [l for l, _, _ in nodes]
    INF = float("inf")
    dist, parent, done = [INF] * len(nodes), [None] * len(nodes), []
    dist[0] = 0

    def st(title, text, line, cur=None, emarks=None, note=None):
        ptr = {i: ("∞" if d == INF else str(d)) for i, d in enumerate(dist)}
        tree = {k: "ok" for k, (u, v) in enumerate(edges) if parent[v] == u or parent[u] == v}
        pq = sorted((i for i in range(len(nodes)) if i not in done and dist[i] < INF), key=lambda i: dist[i])
        return graph_step(title, text, line, nodes, edges, done, pq, "Hàng đợi ưu tiên", cur, note, weights=w,
                          pointers=ptr, edgeMarks={**tree, **(emarks or {})})

    s = [st("Đường đi ngắn nhất", "Số trên cạnh là độ dài. Nhãn trên mỗi đỉnh là khoảng cách ngắn nhất <b>đã biết</b> từ A. Ban đầu A = 0, còn lại ∞.", 1)]
    while len(done) < len(nodes):
        u = min((i for i in range(len(nodes)) if i not in done), key=lambda i: dist[i])
        if dist[u] == INF:
            break
        done.append(u)
        s.append(st(f"Chốt {name[u]} = {dist[u]}", f"{name[u]} có khoảng cách nhỏ nhất trong số đỉnh chưa chốt, nên không đường nào ngắn hơn được nữa.", 3, u))
        better = []
        for k, (a, b) in enumerate(edges):
            if u in (a, b):
                v = b if a == u else a
                if v not in done and dist[u] + w[k] < dist[v]:
                    dist[v], parent[v] = dist[u] + w[k], u
                    better.append(f"{name[v]} = {dist[v]}")
        if better:
            s.append(st(f"Cập nhật kề {name[u]}", f"Đi qua {name[u]} ngắn hơn: {', '.join(better)}.", 4, u))
    s.append(st("Hoàn tất", f"Khoảng cách từ A: {', '.join(f'{name[i]} = {dist[i]}' for i in range(len(nodes)))}. Cạnh cam là cây đường đi ngắn nhất. O((V + E) log V) với hàng đợi ưu tiên.", 0,
                note="Dijkstra cần cạnh không âm. Có cạnh âm thì dùng Bellman–Ford."))
    return s


def kruskal():
    nodes, edges, w = WGRAPH_NODES, WGRAPH_EDGES, WGRAPH_W
    name = [l for l, _, _ in nodes]
    parent = list(range(len(nodes)))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    marks, total, taken = {}, 0, []

    def st(title, text, line, note=None):
        groups = {}
        for i in range(len(nodes)):
            groups.setdefault(find(i), []).append(name[i])
        ptr = {i: f"nhóm {name[find(i)]}" for i in range(len(nodes))}
        return graph_step(title, text, line, nodes, edges, [], [], "", None, note, weights=w, edgeMarks=dict(marks), pointers=ptr,
                          marks={i: "sorted" for i in range(len(nodes)) if len(groups[find(i)]) > 1})

    s = [st("Cây khung nhỏ nhất", "Nối mọi đỉnh với tổng độ dài nhỏ nhất. Cách của Kruskal: xét các cạnh từ ngắn đến dài, lấy cạnh nếu nó không tạo vòng. Mỗi đỉnh bắt đầu là một nhóm riêng.", 1)]
    for k in sorted(range(len(edges)), key=lambda k: w[k]):
        u, v = edges[k]
        marks[k] = "cur"
        s.append(st(f"Xét {name[u]}–{name[v]} ({w[k]})", f"{name[u]} thuộc nhóm {name[find(u)]}, {name[v]} thuộc nhóm {name[find(v)]}.", 2))
        if find(u) != find(v):
            parent[find(u)] = find(v)
            marks[k], total = "ok", total + w[k]
            taken.append(k)
            s.append(st(f"Lấy {name[u]}–{name[v]}", "Hai nhóm khác nhau nên không tạo vòng: gộp hai nhóm lại (union).", 3))
        else:
            marks[k] = "dim"
            s.append(st(f"Bỏ {name[u]}–{name[v]}", "Cùng một nhóm: thêm cạnh này sẽ tạo vòng.", 4))
        if len(taken) == len(nodes) - 1:
            break
    s.append(st("Hoàn tất", f"Lấy {len(taken)} cạnh, tổng độ dài <b>{total}</b>. Sắp xếp cạnh O(E log E) là phần tốn nhất.", 5,
                note="Cấu trúc nhóm (Union-Find) cho biết hai đỉnh đã nối với nhau chưa mà không phải duyệt đồ thị."))
    return s


def tree_layout(children, root):
    """Toạ độ sàn cho cây: lá cách đều nhau theo hàng ngang, cha nằm giữa các con, độ sâu xuống dưới.
    Trả về {nút: (x, y)} đã đổi sang trục isometric như bài duyệt cây."""
    pos, leaf = {}, [0]

    def walk(u, d):
        kids = [c for c in children.get(u, []) if c is not None]
        if not kids:
            h = leaf[0]
            leaf[0] += 1
        else:
            hs = [walk(c, d + 1) for c in kids]
            h = sum(hs) / len(hs)
        pos[u] = ((h + 2 * d) / 2, (2 * d - h) / 2)
        return h

    walk(root, 0)
    return pos


def hash_chaining(data=(15, 9, 22, 4, 30, 12, 26), target=22):
    m = 7
    keys = list(dict.fromkeys(data))  # bỏ khoá trùng
    width = max(3, max(sum(1 for k in keys if k % m == b) for b in range(m)))
    cells = [[None] * width for _ in range(m)]
    rows, cols = [f"{b}" for b in range(m)], [f"{c}" for c in range(width)]
    s = [grid_step("Bảng băm", f"Có {m} ô (bucket). Hàm băm h(k) = k mod {m} cho biết khoá nằm ở ô nào. Khoá trùng ô thì nối thành chuỗi trong cùng hàng.", 0,
                   cells, rows, cols, ptr={})]
    for k in keys:
        b = k % m
        c = next(i for i, v in enumerate(cells[b]) if v is None)
        cells[b][c] = k
        clash = f" Ô {b} đã có {c} khoá: nối vào cuối chuỗi (va chạm)." if c else ""
        s.append(grid_step(f"Thêm {k}", f"h({k}) = {k} mod {m} = {b}.{clash}", 2, cells, rows, cols, {(b, c): "cur"}, ptr={(b, c): f"h = {b}"}))
    b = target % m
    s.append(grid_step(f"Tìm {target}", f"h({target}) = {b}: chỉ cần xem hàng {b}, không phải duyệt cả bảng.", 4, cells, rows, cols, {(b, i): "swap" for i in range(width) if cells[b][i] is not None},
                       ptr={(b, 0): f"h = {b}"}))
    for c in range(width):
        if cells[b][c] is None:
            break
        hit = cells[b][c] == target
        s.append(grid_step("Tìm thấy!" if hit else f"{cells[b][c]} ≠ {target}", f"So sánh với khoá thứ {c} trong chuỗi.", 5, cells, rows, cols,
                           {(b, c): "ok" if hit else "cur"}, ptr={(b, c): "so sánh"}))
        if hit:
            break
    else:
        hit = False
    if not hit:
        s.append(grid_step("Không tìm thấy", f"Hết chuỗi ở hàng {b} mà không có {target}.", 5, cells, rows, cols, ptr={}))
    s[-1]["note"] = "Chuỗi ngắn thì thêm và tìm trung bình O(1). Bảng đầy quá thì tăng số ô và băm lại."
    return s


def linear_probing(data=(15, 8, 26, 4, 37, 11, 48), target=37):
    m = 11
    keys = list(dict.fromkeys(data))[:8]  # bảng 11 ô: lấy tối đa 8 khoá để còn chỗ trống
    table = [None] * m
    cols = [str(i) for i in range(m)]

    def st(title, text, line, marks=None, ptr=None, note=None):
        return grid_step(title, text, line, [table], ["ô"], cols, marks, note, ptr=ptr or {})

    s = [st("Dò tuyến tính", f"Chỉ một mảng {m} ô, h(k) = k mod {m}. Ô đã có khoá thì thử ô kế tiếp (vòng lại đầu khi hết mảng)."
                             + (" Chỉ lấy 8 khoá đầu để bảng còn ô trống." if len(dict.fromkeys(data)) > 8 else ""), 0)]
    for k in keys:
        i = k % m
        while table[i] is not None:
            s.append(st(f"Ô {i} đã có {table[i]}", f"{k} không vào được ô {i}: thử ô {(i + 1) % m}.", 3, {(0, i): "swap"}, {(0, i): f"thử {i}"}))
            i = (i + 1) % m
        table[i] = k
        s.append(st(f"Thêm {k} vào ô {i}", f"h({k}) = {k % m}." + (" Đã dò sang ô trống gần nhất." if i != k % m else ""), 2, {(0, i): "cur"}, {(0, i): f"{k}"}))
    i = target % m
    while table[i] is not None and table[i] != target:
        s.append(st(f"Tìm {target}: ô {i} là {table[i]}", "Chưa phải: dò tiếp sang phải.", 5, {(0, i): "cur"}, {(0, i): f"thử {i}"}))
        i = (i + 1) % m
    found = table[i] == target
    s.append(st("Tìm thấy!" if found else "Không tìm thấy", f"{target} ở ô {i}." if found else f"Gặp ô trống {i}: {target} không có trong bảng.", 5,
                {(0, i): "ok"} if found else {}, {(0, i): str(target)} if found else {},
                "Khoá dồn thành cụm thì dò lâu hơn; vì vậy bảng thường chỉ được đầy khoảng 70% rồi phải mở rộng."))
    return s


def heap_layout(n):
    pos = tree_layout({i: [c for c in (2 * i + 1, 2 * i + 2) if c < n] for i in range(n)}, 0) if n else {}
    return [pos[i] for i in range(n)]


def binary_heap(data=(4, 9, 2, 7, 8, 1, 6)):
    vals = list(data)[:15]  # tối đa 4 tầng cho vừa khung
    full = heap_layout(len(vals))  # toạ độ của cây đầy đủ, để nút không nhảy chỗ khi thêm
    a = []

    def st(title, text, line, marks=None, ptr=None, note=None):
        nodes = [(str(v), *full[i]) for i, v in enumerate(a)]
        edges = [((i - 1) // 2, i) for i in range(1, len(a))]
        return graph_step(title, text, line, nodes, edges, [], [], "", None, note, marks=marks or {}, pointers=ptr or {})

    s = [st("Đống max", "Cây nhị phân đầy đủ, lưu trong mảng: con của ô i là 2i+1 và 2i+2. Quy tắc: cha luôn ≥ con, nên số lớn nhất nằm ở gốc.", 0)]
    for v in vals:
        a.append(v)
        i = len(a) - 1
        s.append(st(f"Thêm {v}", "Đặt vào chỗ trống đầu tiên ở tầng dưới cùng, rồi so với cha.", 1, {i: "cur"}, {i: "mới"}))
        while i and a[(i - 1) // 2] < a[i]:
            p = (i - 1) // 2
            a[p], a[i] = a[i], a[p]
            s.append(st(f"Đẩy {a[p]} lên", f"{a[p]} lớn hơn cha {a[i]}: đổi chỗ.", 3, {p: "swap", i: "swap"}, {p: "mới", i: "cha cũ"}))
            i = p
    s.append(st("Hoàn tất", f"Gốc là số lớn nhất: <b>{a[0]}</b>. Mỗi lần thêm chỉ đi lên một đường từ lá tới gốc: O(log n).", 0, {0: "ok"}, {0: "gốc"},
                "Lấy số lớn nhất: đưa phần tử cuối lên gốc rồi đẩy xuống, cũng O(log n). Đây là hàng đợi ưu tiên."))
    return s


def bst(data=(50, 30, 70, 20, 40, 60, 80, 35), target=35):
    keys = list(dict.fromkeys(data))
    left, right = {}, {}
    for k in keys[1:]:  # dựng trước cây đầy đủ để lấy toạ độ cố định
        u = keys[0]
        while True:
            side = left if k < u else right
            if u not in side:
                side[u] = k
                break
            u = side[u]
    pos = tree_layout({u: [left.get(u), right.get(u)] for u in keys}, keys[0])
    idx = {k: i for i, k in enumerate(keys)}
    shown = []

    def st(title, text, line, marks=None, ptr=None, note=None):
        nodes = [(str(k), *pos[k]) for k in keys[:len(shown)]]
        edges = [(idx[u], idx[c]) for u in shown for c in (left.get(u), right.get(u)) if c in shown]
        return graph_step(title, text, line, nodes, edges, [], [], "", None, note, marks=marks or {}, pointers=ptr or {})

    s = [st("Cây nhị phân tìm kiếm", "Mỗi nút: mọi số bên <b>trái</b> nhỏ hơn, mọi số bên <b>phải</b> lớn hơn. Nhờ vậy tìm kiếm chỉ đi một đường từ gốc xuống.", 0)]
    for k in keys:
        path, u = [], keys[0]
        while shown and u in shown:
            path.append(f"{k} {'<' if k < u else '>'} {u}")
            u = (left if k < u else right).get(u)
        shown.append(k)
        s.append(st(f"Chèn {k}", ("Đi xuống: " + ", ".join(path) + ".") if path else "Cây rỗng: nút đầu tiên là gốc.", 2, {idx[k]: "cur"}, {idx[k]: "mới"}))
    u, steps = keys[0], 0
    while u is not None:
        steps += 1
        if u == target:
            s.append(st("Tìm thấy!", f"{target} ở độ sâu {steps - 1}, chỉ {steps} lần so sánh.", 4, {idx[u]: "ok"}, {idx[u]: "tìm"}))
            break
        s.append(st(f"So sánh {target} với {u}", f"{target} {'<' if target < u else '>'} {u}: đi sang {'trái' if target < u else 'phải'}.", 3, {idx[u]: "cur"}, {idx[u]: "tìm"}))
        u = (left if target < u else right).get(u)
    else:
        s.append(st("Không tìm thấy", f"Đi tới chỗ trống: {target} không có trong cây.", 3))
    s[-1]["note"] = "Cây cân bằng thì cao O(log n). Chèn số đã sắp xếp sẽ thành một đường dài O(n): khi đó cần cây tự cân bằng (AVL, đỏ–đen)."
    return s


def trie(words=("CAT", "CAR", "CUP", "DO", "DOG"), target="CAR"):
    kids, label, end = {0: []}, {0: "•"}, set()
    path_of = {}
    for w in words:  # dựng trước để lấy toạ độ cố định
        u = 0
        for ch in w:
            nxt = next((c for c in kids[u] if label[c] == ch), None)
            if nxt is None:
                nxt = len(label)
                label[nxt], kids[nxt] = ch, []
                kids[u].append(nxt)
            u = nxt
        path_of[w] = u
    pos = tree_layout(kids, 0)
    shown, ends = {0}, set()

    def st(title, text, line, marks=None, ptr=None, note=None):
        order = sorted(shown)
        nodes = [(label[u], *pos[u]) for u in order]
        at = {u: i for i, u in enumerate(order)}
        edges = [(at[u], at[c]) for u in order for c in kids[u] if c in shown]
        m = {at[u]: "sorted" for u in ends}
        m.update({at[u]: v for u, v in (marks or {}).items()})
        return graph_step(title, text, line, nodes, edges, [], [], "", None, note, marks=m, pointers={at[u]: v for u, v in (ptr or {}).items()})

    s = [st("Cây tiền tố (trie)", "Mỗi cạnh là một chữ cái; đi từ gốc xuống ghép thành từ. Các từ chung phần đầu dùng chung nút. Nút tô nhạt là nơi một từ kết thúc.", 0)]
    for w in words:
        u, new = 0, []
        for ch in w:
            u = next(c for c in kids[u] if label[c] == ch)
            if u not in shown:
                shown.add(u)
                new.append(ch)
        ends.add(u)
        share = len(w) - len(new)
        s.append(st(f"Thêm “{w}”", (f"Dùng lại {share} chữ đầu đã có. " if share else "") + (f"Tạo nút mới cho: {', '.join(new)}." if new else "Không cần nút mới, chỉ đánh dấu kết thúc từ."),
                    2, {u: "cur"}, {u: w}))
    u = 0
    for i, ch in enumerate(target):
        u = next((c for c in kids[u] if label[c] == ch and c in shown), None)
        if u is None:
            s.append(st("Không tìm thấy", f"Không có cạnh “{ch}”.", 4))
            return s
        s.append(st(f"Tìm “{target}”: theo chữ {ch}", f"Đã khớp “{target[:i + 1]}”.", 3, {u: "cur"}, {u: target[:i + 1]}))
    found = u in ends
    s.append(st("Tìm thấy!" if found else "Chỉ là tiền tố", f"Tìm một từ dài L chữ chỉ tốn O(L), không phụ thuộc có bao nhiêu từ." if found else f"“{target}” là phần đầu của từ khác, không phải một từ.",
                4, {u: "ok"} if found else {}, {u: target}, "Ô gợi ý của bàn phím và ô tìm kiếm dùng trie để liệt kê nhanh các từ có cùng tiền tố."))
    return s


def subsets(data=(2, 5, 8)):
    a = list(dict.fromkeys(data))[:3]  # 3 số → 8 tập con, đủ để thấy cây lựa chọn
    found = []
    s = [step("Liệt kê tập con", f"Với mỗi số trong {', '.join(map(str, a))}: hoặc <b>lấy</b>, hoặc <b>bỏ</b>. Thử nhánh lấy trước, xong thì quay lui thử nhánh bỏ."
              + (" Chỉ dùng 3 số đầu." if len(dict.fromkeys(data)) > 3 else ""), 0, a)]

    def go(i, chosen):
        decided = {**{j: "dim" for j in range(i)}, **{j: "ok" for j in chosen}}
        if i == len(a):
            found.append([a[j] for j in chosen])
            s[-1]["title"] += f" → {{{', '.join(map(str, found[-1]))}}}"
            s[-1]["text"] += f" Đủ {len(a)} lựa chọn: được tập con thứ {len(found)}."
            return
        s.append(step(f"Lấy {a[i]}", "Đi theo nhánh có số này.", 2, a, {**decided, i: "ok"}, ptr={"i": i}))
        go(i + 1, chosen + [i])
        s.append(step(f"Bỏ {a[i]}", "Quay lui: thử nhánh không có số này.", 3, a, {**decided, i: "dim"}, ptr={"i": i}))
        go(i + 1, chosen)

    go(0, [])
    s.append(step("Hoàn tất", f"Có <b>{len(found)}</b> = 2^{len(a)} tập con. Mỗi số có 2 lựa chọn nên luôn là O(2ⁿ).", 0, a,
                  note="Quay lui = thử một lựa chọn, đi tiếp đến cùng, rồi hoàn tác lựa chọn đó để thử cái khác."))
    return s


def permutations(data=(1, 2, 3)):
    a = list(dict.fromkeys(data))[:3]
    perm, used, found = [], [False] * len(a), []
    s = [step("Liệt kê hoán vị", f"Xếp {', '.join(map(str, a))} theo mọi thứ tự. Mỗi vị trí chọn một số chưa dùng; đầy thì ghi lại và quay lui."
              + (" Chỉ dùng 3 số đầu." if len(dict.fromkeys(data)) > 3 else ""), 0, [])]

    def go():
        for i, v in enumerate(a):
            if used[i]:
                continue
            used[i] = True
            perm.append(v)
            if len(perm) == len(a):
                found.append(list(perm))
                s.append(step(f"Hoán vị {len(found)}: {' '.join(map(str, perm))}", "Đã đủ chỗ: ghi lại, rồi quay lui thử số khác ở vị trí trước.", 3, perm,
                              span(0, len(perm), "sorted"), ptr={"mới": len(perm) - 1}))
            else:
                s.append(step(f"Đặt {v} vào vị trí {len(perm) - 1}", f"Các số còn lại: {', '.join(str(x) for j, x in enumerate(a) if not used[j]) or 'không còn'}.", 2,
                              perm, {len(perm) - 1: "cur"}, ptr={"mới": len(perm) - 1}))
                go()
            perm.pop()
            used[i] = False

    go()
    s.append(step("Hoàn tất", f"Có <b>{len(found)}</b> = {len(a)}! hoán vị. Số cách tăng rất nhanh: 10 số đã có 3,6 triệu: O(n!).", 0, found[-1], span(0, len(a), "sorted")))
    return s


def n_queens(n=4):
    cells = [[None] * n for _ in range(n)]
    rows, cols = [str(i) for i in range(n)], [str(i) for i in range(n)]
    queens = []
    s = [grid_step(f"{n} quân hậu", f"Đặt {n} quân hậu lên bàn cờ {n} × {n} sao cho không con nào ăn được con nào (cùng hàng, cột hoặc đường chéo). Mỗi hàng đặt đúng một con.",
                   0, cells, rows, cols, ptr={})]

    def attacker(r, c):
        return next(((qr, qc) for qr, qc in queens if qc == c or abs(qr - r) == abs(qc - c)), None)

    def place(r):
        if r == n:
            return True
        for c in range(n):
            hit = attacker(r, c)
            if hit:
                s.append(grid_step(f"({r}, {c}) bị khống chế", f"Hậu ở ({hit[0]}, {hit[1]}) ăn được ô này.", 2, cells, rows, cols, {hit: "swap"}, ptr={(r, c): "bị ăn"}))
                continue
            cells[r][c] = "Q"
            queens.append((r, c))
            s.append(grid_step(f"Đặt hậu ở ({r}, {c})", f"Hàng {r} an toàn ở cột {c}. Sang hàng {r + 1}.", 3, cells, rows, cols, {(r, c): "cur"}, ptr={(r, c): "hậu"}))
            if place(r + 1):
                return True
            cells[r][c] = None
            queens.pop()
            s.append(grid_step(f"Gỡ hậu ở ({r}, {c})", f"Hàng {r + 1} không còn ô nào đặt được: quay lui, thử cột khác ở hàng {r}.", 4, cells, rows, cols, ptr={(r, c): "gỡ"}))
        return False

    place(0)
    s.append(grid_step("Hoàn tất", f"Đặt xong: {', '.join(f'({r}, {c})' for r, c in queens)}. Nhờ cắt sớm những nhánh hỏng, ta không phải thử hết {n}^{n} cách.", 0, cells, rows, cols,
                       {q: "ok" for q in queens}, ptr={}))
    return s


MAZE = ["S.#..",
        ".#..#",
        "...#.",
        "#.#..",
        "....E"]


def maze():
    g = [list(r) for r in MAZE]
    h, w = len(g), len(g[0])
    cells = [["#" if ch == "#" else None for ch in row] for row in g]
    rows, cols = [str(i) for i in range(h)], [str(i) for i in range(w)]
    dead, path = set(), []
    s = [grid_step("Tìm đường ra mê cung", "Khối # là tường. Từ góc (0, 0) tìm đường tới góc (4, 4). Thử lần lượt: phải, xuống, trái, lên; đường cụt thì quay lui.", 0, cells, rows, cols, ptr={})]

    def marks():
        return {**{p: "dim" for p in dead}, **{p: "cur" for p in path}}

    def go(r, c):
        path.append((r, c))
        cells[r][c] = len(path)
        if (r, c) == (h - 1, w - 1):
            return True
        s.append(grid_step(f"Đi tới ({r}, {c})", f"Bước {len(path)} trên đường đang thử.", 2, cells, rows, cols, marks(), ptr={(r, c): "đang ở"}))
        for dr, dc in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and cells[nr][nc] is None:
                if go(nr, nc):
                    return True
        path.pop()
        dead.add((r, c))
        s.append(grid_step(f"({r}, {c}) là đường cụt", "Không còn hướng nào mới: quay lui về ô trước.", 3, cells, rows, cols, marks(), ptr={(r, c): "cụt"}))
        return False

    go(0, 0)
    s.append(grid_step("Ra được!", f"Đường đi dài {len(path)} ô (các khối cam). Khối mờ là đường cụt đã thử. Mỗi ô đi vào tối đa một lần: O(số ô).", 4, cells, rows, cols,
                       {**{p: "dim" for p in dead}, **{p: "ok" for p in path}}, ptr={path[-1]: "lối ra"},
                       note="Quay lui (DFS) tìm được một đường, chưa chắc ngắn nhất. Muốn ngắn nhất thì dùng BFS."))
    return s


def knapsack():
    items = [("A", 1, 1), ("B", 3, 4), ("C", 4, 5), ("D", 2, 3)]  # (tên, cân nặng, giá trị)
    cap = 5
    n = len(items)
    dp = [[None] * (cap + 1) for _ in range(n + 1)]
    rows, cols = ["∅", *[x[0] for x in items]], [str(c) for c in range(cap + 1)]
    legend = ", ".join(f"{name}: {wt} kg, {val} điểm" for name, wt, val in items)
    s = [grid_step("Cái túi", f"Túi chở được {cap} kg. Đồ vật: {legend}. Chọn để tổng điểm lớn nhất. dp[i][c] = điểm tốt nhất khi chỉ dùng i món đầu và sức chứa c.", 0, dp, rows, cols)]
    dp[0] = [0] * (cap + 1)
    s.append(grid_step("Chưa có món nào", "Không có đồ vật thì được 0 điểm với mọi sức chứa.", 1, dp, rows, cols, {(0, c): "sorted" for c in range(cap + 1)}))
    for i, (name, wt, val) in enumerate(items, 1):
        for c in range(cap + 1):
            skip = dp[i - 1][c]
            take = dp[i - 1][c - wt] + val if wt <= c else None
            dp[i][c] = max(skip, take) if take is not None else skip
            why = f"bỏ {name}: {skip}" + (f", lấy {name}: dp[{i - 1}][{c - wt}] + {val} = {take}" if take is not None else f"; {name} nặng {wt} kg, không vừa")
            m = {(i - 1, c): "swap", (i, c): "cur"}
            if take is not None:
                m[(i - 1, c - wt)] = "swap"
            s.append(grid_step(f"dp[{i}][{c}] = {dp[i][c]}", why + ".", 3, dp, rows, cols, m))
    picks, c = [], cap
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            picks.append(items[i - 1][0])
            c -= items[i - 1][1]
    s.append(grid_step("Kết quả", f"Được tối đa <b>{dp[n][cap]}</b> điểm bằng cách lấy {', '.join(reversed(picks))}. Bảng (n+1) × (W+1): O(n × W).", 4, dp, rows, cols, {(n, cap): "ok"},
                       "Lấy món có điểm/kg cao nhất trước (tham lam) không phải lúc nào cũng đúng với bài này."))
    return s


def lis(data=(3, 1, 8, 2, 5, 9, 4, 7)):
    a = list(data)
    dp, prev = [1] * len(a), [-1] * len(a)
    s = [step("Dãy con tăng dài nhất", "Chọn các số (giữ nguyên thứ tự, không cần liền nhau) tạo thành dãy tăng dài nhất. dp[i] = độ dài dãy tăng dài nhất kết thúc ở a[i].", 0, a)]
    for i in range(len(a)):
        for j in range(i):
            if a[j] < a[i] and dp[j] + 1 > dp[i]:
                dp[i], prev[i] = dp[j] + 1, j
        j = prev[i]
        why = f"Nối sau a[{j}] = {a[j]} (dp = {dp[j]}): dp[{i}] = {dp[i]}." if j >= 0 else "Không có số nhỏ hơn đứng trước: dp = 1."
        s.append(step(f"dp[{i}] = {dp[i]}", f"Xét mọi số đứng trước a[{i}] = {a[i]} mà nhỏ hơn nó. {why}", 3, a,
                      {**({j: "swap"} if j >= 0 else {}), i: "cur"}))
        s[-1]["view"]["pointers"] = {k: f"dp={dp[k]}" for k in range(i + 1)}  # nhiều ô cùng giá trị dp nên gán theo chỉ số
    end = max(range(len(a)), key=lambda k: dp[k])
    seq, k = [], end
    while k >= 0:
        seq.append(k)
        k = prev[k]
    seq.reverse()
    s.append(step("Kết quả", f"Dài nhất là <b>{dp[end]}</b>: {', '.join(str(a[k]) for k in seq)}. Hai vòng lặp: O(n²).", 4, a, {k: "ok" for k in seq},
                  "Có cách O(n log n) dùng tìm kiếm nhị phân trên một mảng phụ."))
    s[-1]["view"]["pointers"] = {k: f"dp={dp[k]}" for k in seq}
    return s


# Cây nhị phân tìm kiếm: giá trị → (con trái, con phải).
TREE = {50: (30, 70), 30: (20, 40), 70: (60, 80), 20: (None, None), 40: (None, None), 60: (None, None), 80: (None, None)}


def tree_inorder():
    vals = sorted(TREE)
    depth = {50: 0, 30: 1, 70: 1, 20: 2, 40: 2, 60: 2, 80: 2}
    # Đổi (thứ tự giữa i, độ sâu d) sang toạ độ sàn sao cho trên màn hình isometric: i thành hoành độ, d thành tung độ.
    nodes = [(str(v), (i + 2 * depth[v]) / 2, (2 * depth[v] - i) / 2) for i, v in enumerate(vals)]
    idx = {v: i for i, v in enumerate(vals)}
    edges = [(idx[p], idx[c]) for p, kids in TREE.items() for c in kids if c is not None]
    visited, path = [], []

    def st(title, text, line, cur=None, note=None):
        return graph_step(title, text, line, nodes, edges, visited, path, "Ngăn xếp lời gọi", cur, note, "nút")

    s = [st("Duyệt cây theo thứ tự giữa", "Với mỗi nút: duyệt cây con <b>trái</b>, thăm <b>nút</b>, rồi duyệt cây con <b>phải</b>.", 0)]

    def walk(v):
        path.append(idx[v])
        left, right = TREE[v]
        s.append(st(f"Vào nút {v}", f"Trước khi thăm {v}, phải duyệt hết cây con trái." if left else f"{v} không có con trái.", 1, idx[v]))
        if left:
            walk(left)
        visited.append(idx[v])
        s.append(st(f"Thăm {v}", f"Cây con trái đã xong, thăm {v}.", 2, idx[v]))
        if right:
            walk(right)
        path.pop()

    walk(50)
    s.append(st("Hoàn tất", f"Thứ tự: <b>{', '.join(nodes[i][0] for i in visited)}</b>. Duyệt giữa một cây nhị phân tìm kiếm cho dãy tăng dần.", 0,
                note="Đổi chỗ dòng thăm nút lên trước hoặc ra sau sẽ được duyệt trước (preorder) hoặc duyệt sau (postorder)."))
    return s


def fib_memo(n=7):
    memo = [0, 1]  # chỉ số = n, nên bảng luôn được điền từ trái sang phải

    def naive_calls(k):
        return 1 if k < 2 else 1 + naive_calls(k - 1) + naive_calls(k - 2)

    s = [step("Bảng ghi nhớ", f"Tính fib({n}). fib(k) = fib(k-1) + fib(k-2). Ta lưu mỗi kết quả vào <b>bảng</b> để không tính lại. Bắt đầu với fib(0) = 0, fib(1) = 1.", 0, memo,
              {0: "sorted", 1: "sorted"})]
    calls = 0

    def f(k):
        nonlocal calls
        calls += 1
        if k < len(memo):
            s.append(step(f"fib({k}) đã có", f"Lấy ngay bảng[{k}] = {memo[k]}, không gọi tiếp.", 2, memo, {k: "ok"}, ptr={"k": k}))
            return memo[k]
        s.append(step(f"Gọi fib({k})", f"fib({k}) chưa có trong bảng: cần fib({k - 1}) và fib({k - 2}).", 3, memo))
        v = f(k - 1) + f(k - 2)
        memo.append(v)
        s.append(step(f"Lưu fib({k}) = {v}", f"fib({k - 1}) + fib({k - 2}) = {memo[k - 1]} + {memo[k - 2]} = {v}.", 3, memo,
                      {k - 1: "swap", k - 2: "swap", k: "cur"}, ptr={"k": k}))
        return v

    f(n)
    s.append(step("Hoàn tất", f"fib({n}) = <b>{memo[n]}</b> sau {calls} lời gọi. Không có bảng sẽ cần {naive_calls(n)} lời gọi, vì cùng một fib(k) bị tính đi tính lại.", 4, memo,
                  span(0, n + 1, "sorted"), "Quy hoạch động = chia bài toán thành bài con chồng lấn nhau, mỗi bài con chỉ giải một lần."))
    return s


def coin_change(coins=(1, 2, 5), amount=11):
    dp, used = [0], []
    s = [step("Đổi tiền", f"Có các đồng xu {', '.join(map(str, coins))}. Cần ít đồng nhất để được <b>{amount}</b>. dp[i] = số đồng ít nhất để được i. dp[0] = 0.", 1, dp, {0: "sorted"})]
    for i in range(1, amount + 1):
        cand = {c: dp[i - c] + 1 for c in coins if c <= i}
        best = min(cand, key=lambda c: (cand[c], -c))
        dp.append(cand[best])
        used.append(best)
        parts = ", ".join(f"dp[{i - c}] + 1 = {v}" for c, v in cand.items())
        s.append(step(f"dp[{i}] = {dp[i]}", f"Thử từng đồng: {parts}. Nhỏ nhất là {dp[i]} (dùng đồng {best}).", 3, dp,
                      {**{i - c: "swap" for c in cand}, i - best: "ok", i: "cur"}, ptr={"i": i}))
    picks, i = [], amount
    while i:
        picks.append(used[i - 1])
        i -= used[i - 1]
    s.append(step("Kết quả", f"Cần <b>{dp[amount]}</b> đồng: {' + '.join(map(str, picks))} = {amount}. Mỗi ô xét mọi loại xu một lần: O(S × số loại xu).", 4, dp,
                  {**span(0, amount + 1, "sorted"), amount: "ok"}, "Lấy đồng to nhất trước (tham lam) không phải lúc nào cũng đúng; quy hoạch động thì luôn đúng."))
    return s


def grid_step(title, text, line, cells, rows, cols, marks=None, note=None, ptr=None):
    """ptr: {(hàng, cột): tên}; bỏ trống thì ô đang tính có nhãn dp[r][c], ô kết quả ('ok' duy nhất) có nhãn "kết quả"."""
    marks = marks or {}
    if ptr is not None:
        pointers = {f"{r},{c}": name for (r, c), name in ptr.items()}
    else:
        pointers = {f"{r},{c}": f"dp[{r}][{c}]" if m == "cur" else "kết quả" for (r, c), m in marks.items() if m == "cur" or (m == "ok" and len(marks) == 1)}
    return {"title": title, "text": text, "line": line, "note": note,
            "view": {"type": "grid", "cells": [list(r) for r in cells], "rows": rows, "cols": cols,
                     "marks": {f"{r},{c}": m for (r, c), m in marks.items()}, "pointers": pointers}}


def grid_paths(m=4, n=5):
    dp = [[None] * n for _ in range(m)]
    rows, cols = [str(r) for r in range(m)], [str(c) for c in range(n)]
    s = [grid_step("Đếm đường đi", f"Robot đi từ góc trên trái tới góc dưới phải lưới {m} × {n}, mỗi bước chỉ sang phải hoặc xuống dưới. Có bao nhiêu đường?", 0, dp, rows, cols)]
    for r in range(m):
        dp[r][0] = 1
    for c in range(n):
        dp[0][c] = 1
    s.append(grid_step("Hàng đầu và cột đầu", "Tới ô ở hàng đầu chỉ có một cách (đi thẳng sang phải); cột đầu cũng vậy (đi thẳng xuống).", 1, dp, rows, cols,
                       {**{(0, c): "sorted" for c in range(n)}, **{(r, 0): "sorted" for r in range(m)}}))
    for r in range(1, m):
        for c in range(1, n):
            dp[r][c] = dp[r - 1][c] + dp[r][c - 1]
            s.append(grid_step(f"Ô ({r}, {c}) = {dp[r][c]}", f"Tới ô này phải đi từ ô trên ({dp[r - 1][c]} cách) hoặc ô trái ({dp[r][c - 1]} cách).", 3, dp, rows, cols,
                               {(r - 1, c): "swap", (r, c - 1): "swap", (r, c): "cur"}))
    s.append(grid_step("Kết quả", f"Có <b>{dp[m - 1][n - 1]}</b> đường đi. Mỗi ô tính một lần: O(m × n).", 4, dp, rows, cols, {(m - 1, n - 1): "ok"},
                       "Bảng 2 chiều: mỗi ô chỉ cần các ô đã tính trước nó."))
    return s


def edit_distance(a="SACH", b="SANG"):
    m, n = len(a), len(b)
    dp = [[None] * (n + 1) for _ in range(m + 1)]
    rows, cols = ["∅", *a], ["∅", *b]
    s = [grid_step("Khoảng cách chỉnh sửa", f"Cần ít nhất bao nhiêu phép <b>xoá, chèn, thay</b> một chữ để biến “{a}” thành “{b}”? dp[i][j] = số phép để biến i chữ đầu của “{a}” thành j chữ đầu của “{b}”.", 0, dp, rows, cols)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    s.append(grid_step("Biến thành chuỗi rỗng và ngược lại", "Từ i chữ thành chuỗi rỗng cần i lần xoá; từ rỗng thành j chữ cần j lần chèn.", 1, dp, rows, cols,
                       {**{(i, 0): "sorted" for i in range(m + 1)}, **{(0, j): "sorted" for j in range(n + 1)}}))
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
                s.append(grid_step(f"{a[i - 1]} = {b[j - 1]}: giữ nguyên", f"Hai chữ giống nhau, không tốn phép nào: lấy ô chéo trên trái = {dp[i][j]}.", 3, dp, rows, cols,
                                   {(i - 1, j - 1): "ok", (i, j): "cur"}))
            else:
                opts = {"xoá": dp[i - 1][j], "chèn": dp[i][j - 1], "thay": dp[i - 1][j - 1]}
                name = min(opts, key=opts.get)
                dp[i][j] = 1 + opts[name]
                s.append(grid_step(f"{a[i - 1]} ≠ {b[j - 1]}: {dp[i][j]}", f"1 + nhỏ nhất của xoá ({opts['xoá']}), chèn ({opts['chèn']}), thay ({opts['thay']}). Chọn {name}.", 4, dp, rows, cols,
                                   {(i - 1, j): "swap", (i, j - 1): "swap", (i - 1, j - 1): "swap", (i, j): "cur"}))
    s.append(grid_step("Kết quả", f"Cần <b>{dp[m][n]}</b> phép. Bảng (m+1) × (n+1): O(m × n).", 5, dp, rows, cols, {(m, n): "ok"},
                       "Trình kiểm tra chính tả dùng ý tưởng này để gợi ý từ gần đúng."))
    return s


def two_pointers(data=(1, 3, 4, 6, 8, 11, 15), target=14):
    a, x = sorted(data), target
    s = [step("Hai con trỏ", f"Tìm hai số có tổng <b>{x}</b> trong mảng đã sắp xếp. Đặt một con trỏ ở đầu, một ở cuối rồi khép dần vào giữa.", 0, a,
              ptr={"lo": 0, "hi": len(a) - 1})]
    lo, hi = 0, len(a) - 1
    while lo < hi:
        total = a[lo] + a[hi]
        s.append(step(f"{a[lo]} + {a[hi]} = {total}", f"So với {x}.", 2, a, {**span(0, lo, "dim"), **span(hi + 1, len(a), "dim"), lo: "cur", hi: "cur"},
                      ptr={"lo": lo, "hi": hi}))
        if total == x:
            s.append(step("Tìm thấy!", f"a[{lo}] + a[{hi}] = {x}. Mỗi bước loại được một số, nên chỉ cần O(n) thay vì thử mọi cặp O(n²).", 3, a, {lo: "ok", hi: "ok"},
                          ptr={"lo": lo, "hi": hi}))
            return s
        if total < x:
            lo += 1
            s.append(step("Tổng nhỏ quá: tăng lo", f"Muốn tổng lớn hơn thì bỏ số nhỏ nhất. lo = {lo}.", 4, a, {**span(0, lo, "dim"), **span(hi + 1, len(a), "dim")}, ptr={"lo": lo, "hi": hi}))
        else:
            hi -= 1
            s.append(step("Tổng lớn quá: giảm hi", f"Muốn tổng nhỏ hơn thì bỏ số lớn nhất. hi = {hi}.", 5, a, {**span(0, lo, "dim"), **span(hi + 1, len(a), "dim")}, ptr={"lo": lo, "hi": hi}))
    s.append(step("Không có cặp nào", "Hai con trỏ gặp nhau mà chưa tìm thấy.", 6, a, span(0, len(a), "dim")))
    return s


def sliding_window(data=(2, 1, 5, 1, 3, 2, 6, 1), k=3):
    a = list(data)
    k = min(k, len(a))
    win = sum(a[:k])
    best, best_at = win, 0
    s = [step(f"Cửa sổ {k} phần tử", f"Tìm {k} số liền nhau có tổng lớn nhất. Tính tổng cửa sổ đầu tiên: <b>{win}</b>.", 1, a, span(0, k, "cur"),
              ptr={"trái": 0, "phải": k - 1})]
    for r in range(k, len(a)):
        l = r - k + 1
        win += a[r] - a[l - 1]
        if win > best:
            best, best_at = win, l
        s.append(step(f"Trượt sang phải: tổng = {win}", f"Thêm a[{r}] = {a[r]}, bỏ a[{l - 1}] = {a[l - 1]}. Không cần cộng lại cả cửa sổ. Lớn nhất đến giờ: {best}.", 3, a,
                      {**span(l, r + 1, "cur"), l - 1: "dim"}, ptr={"trái": l, "phải": r}))
    s.append(step("Kết quả", f"Tổng lớn nhất là <b>{best}</b>, từ vị trí {best_at}. Mỗi phần tử vào và ra cửa sổ đúng một lần: O(n).", 4, a,
                  span(best_at, best_at + k, "ok"), ptr={"trái": best_at, "phải": best_at + k - 1}))
    return s


def prefix_sums(data=(3, 1, 4, 1, 5, 9, 2, 6)):
    a, p = list(data), [0]
    s = [step("Tổng tiền tố", f"Mảng gốc: {', '.join(map(str, a))}. Dựng bảng P với P[i] = tổng i số đầu tiên. P[0] = 0.", 1, p, {0: "sorted"})]
    for i, v in enumerate(a):
        p.append(p[-1] + v)
        s.append(step(f"P[{i + 1}] = {p[i]} + {v} = {p[i + 1]}", f"Cộng thêm a[{i}] vào tổng trước đó.", 3, p, {i: "swap", i + 1: "cur"}, ptr={"i": i + 1}))
    l, r = min(2, len(a) - 1), len(a) - 1
    s.append(step(f"Tổng a[{l}..{r}] = P[{r + 1}] − P[{l}]", f"= {p[r + 1]} − {p[l]} = <b>{p[r + 1] - p[l]}</b>. Một phép trừ thay vì cộng {r - l + 1} số.", 5, p,
                  {l: "ok", r + 1: "ok"}, "Dựng bảng tốn O(n) một lần, sau đó mỗi câu hỏi tổng đoạn chỉ O(1).", ptr={"l": l, "r+1": r + 1}))
    return s


def max_subarray(data=(3, 8, 1, 9, 7, 2, 1, 6)):
    # Số dương hết thì đáp án là cả mảng; vì vậy trừ đi một ngưỡng để có số âm (mảng nhập vào chỉ có 1–99).
    base = round(sum(data) / len(data))
    a = [v - base for v in data]
    s = [step("Dãy con có tổng lớn nhất", f"Lấy mỗi số trừ đi {base} (trung bình) để có cả số âm: {', '.join(map(str, a))}. Tìm đoạn liền nhau có tổng lớn nhất.", 0, data,
              note="Cột vẫn vẽ số gốc; giá trị đã trừ nằm trong lời giải thích.")]
    cur = best = a[0]
    start = best_l = best_r = 0
    for i in range(1, len(a)):
        if cur < 0:
            cur, start = a[i], i
            why = f"Tổng trước đó âm nên bỏ đi, bắt đầu lại từ a[{i}]"
        else:
            cur += a[i]
            why = f"Nối a[{i}] = {a[i]} vào đoạn đang có"
        if cur > best:
            best, best_l, best_r = cur, start, i
        s.append(step(f"Tổng đang có = {cur}", f"{why}. Lớn nhất đến giờ: {best}.", 3, data,
                      span(start, i + 1, "cur"),
                      ptr={"đầu": start, "i": i}))
    s.append(step("Kết quả", f"Đoạn a[{best_l}..{best_r}] có tổng lớn nhất <b>{best}</b>. Chỉ duyệt một lần: O(n) (thuật toán Kadane).", 4, data,
                  span(best_l, best_r + 1, "ok"), ptr={"đầu": best_l, "cuối": best_r}))
    return s


def heap_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", "Xếp mảng thành <b>đống max</b> (cha luôn ≥ hai con: con của i là 2i+1 và 2i+2), rồi lặp lại: đưa gốc (lớn nhất) về cuối.", 0, a)]

    def sift(i, size, line):
        while True:
            l, r, big = 2 * i + 1, 2 * i + 2, i
            if l < size and a[l] > a[big]:
                big = l
            if r < size and a[r] > a[big]:
                big = r
            done = span(size, n, "sorted")
            if big == i:
                return
            a[i], a[big] = a[big], a[i]
            s.append(step(f"Đẩy {a[big]} xuống", f"Con {a[i]} lớn hơn cha nên đổi chỗ vị trí {i} và {big}.", line, a, {**done, i: "swap", big: "swap"},
                          ptr={"cha": i, "con": big}))
            i = big

    for i in range(n // 2 - 1, -1, -1):
        s.append(step(f"Vun đống tại {i}", f"Kiểm tra a[{i}] = {a[i]} với các con.", 2, a, {i: "cur"}, ptr={"cha": i}))
        sift(i, n, 2)
    s.append(step("Đã là đống max", f"Gốc a[0] = {a[0]} là số lớn nhất.", 2, a, {0: "ok"}, ptr={"gốc": 0}))
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        s.append(step(f"Đưa {a[end]} về cuối", f"Đổi gốc với vị trí {end}. Phần từ {end} trở đi đã đúng chỗ.", 4, a, {**span(end, n, "sorted"), 0: "swap"},
                      ptr={"gốc": 0, "cuối": end}))
        sift(0, end, 5)
    s.append(step("Hoàn tất", "Vun đống O(n), rồi n lần lấy gốc, mỗi lần O(log n): O(n log n), không cần thêm bộ nhớ.", 0, a, span(0, n, "sorted")))
    return s


def counting_sort(data=(4, 2, 7, 2, 5, 4, 2, 9)):
    a = list(data)
    counts = {}
    s = [step("Đếm thay vì so sánh", "Đếm mỗi giá trị xuất hiện bao nhiêu lần, rồi viết lại theo thứ tự tăng dần. Không có phép so sánh nào.", 0, a)]
    for i, v in enumerate(a):
        counts[v] = counts.get(v, 0) + 1
        s.append(step(f"Đếm {v}: {counts[v]} lần", f"Bảng đếm: {', '.join(f'{k}×{c}' for k, c in sorted(counts.items()))}.", 2, a, {**span(0, i, "dim"), i: "cur"}, ptr={"i": i}))
    out = []
    for v in sorted(counts):
        out.extend([v] * counts[v])
        s.append(step(f"Viết {counts[v]} số {v}", f"Đi qua bảng đếm theo giá trị tăng dần.", 4, out, span(len(out) - counts[v], len(out), "cur")))
    s.append(step("Hoàn tất", "O(n + k), với k là khoảng giá trị. Nhanh hơn O(n log n) khi k nhỏ.", 0, out, span(0, len(out), "sorted"),
                  "Với giá trị lớn và thưa (ví dụ số điện thoại), bảng đếm quá to: khi đó dùng radix sort, đếm từng chữ số."))
    return s


def quickselect(data=SAMPLE):
    a, n = list(data), len(data)
    k = (n + 1) // 2  # tìm trung vị: số nhỏ thứ k
    s = [step("Tìm số nhỏ thứ k", f"Tìm số nhỏ thứ <b>{k}</b> (trung vị) mà không sắp xếp cả mảng. Giống Quick Sort nhưng chỉ đi tiếp vào <b>một</b> bên.", 0, a)]
    lo, hi = 0, n - 1
    while True:
        out = {i: "dim" for i in range(n) if not lo <= i <= hi}
        if lo == hi:
            break
        pivot, i = a[hi], lo
        s.append(step(f"Chốt = {pivot}", f"Phân hoạch đoạn [{lo}..{hi}] quanh chốt.", 2, a, {**out, hi: "ok"}, ptr={"chốt": hi}))
        for j in range(lo, hi):
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        s.append(step(f"Chốt {pivot} về vị trí {i}", f"Bên trái chốt có {i - lo} số nhỏ hơn. Cần vị trí {k - 1}.", 3, a, {**out, i: "sorted"}, ptr={"chốt": i, "cần": k - 1}))
        if i == k - 1:
            lo = hi = i
            break
        if k - 1 < i:
            hi = i - 1
            why = "Vị trí cần tìm nằm bên trái: bỏ cả nửa phải."
        else:
            lo = i + 1
            why = "Vị trí cần tìm nằm bên phải: bỏ cả nửa trái."
        s.append(step("Chỉ giữ một bên", why, 4, a, {i: "dim" for i in range(n) if not lo <= i <= hi}, ptr={"cần": k - 1}))
    s.append(step("Tìm thấy!", f"Số nhỏ thứ {k} là <b>{a[k - 1]}</b>. Mỗi lượt bỏ khoảng một nửa: trung bình O(n).", 5, a, {k - 1: "ok"}, ptr={"cần": k - 1}))
    return s


def activity_selection(acts=(("B", 2, 5), ("A", 1, 3), ("E", 5, 9), ("C", 4, 6), ("F", 8, 10), ("D", 6, 8))):
    acts = sorted(acts, key=lambda t: t[2])
    rows, cols = [f"{n} {a}–{b}" for n, a, b in acts], [str(t) for t in range(max(b for _, _, b in acts))]
    cells = [[n if a <= t < b else None for t in range(len(cols))] for n, a, b in acts]
    marks, picked, end = {}, [], 0

    def st(title, text, line, ptr=None, note=None):
        return grid_step(title, text, line, cells, rows, cols, dict(marks), note, ptr or {})

    s = [st("Chọn nhiều hoạt động nhất", "Mỗi hàng là một hoạt động chiếm một khoảng giờ. Chọn được nhiều hoạt động nhất mà không cái nào trùng giờ. Mẹo tham lam: <b>xét theo giờ kết thúc sớm nhất</b>.", 1)]
    for r, (n, a, b) in enumerate(acts):
        row = {(r, t): "cur" for t in range(a, b)}
        marks.update(row)
        s.append(st(f"Xét {n} ({a}–{b})", f"{n} bắt đầu lúc {a}; hoạt động đã chọn gần nhất kết thúc lúc {end}.", 2, {(r, a): "xét"}))
        if a >= end:
            marks.update({k: "ok" for k in row})
            picked.append(n)
            end = b
            s.append(st(f"Chọn {n}", f"Không trùng giờ: chọn {n}. Bây giờ phải chờ tới {b}.", 3))
        else:
            marks.update({k: "dim" for k in row})
            s.append(st(f"Bỏ {n}", f"{n} bắt đầu trước {end}: trùng với hoạt động đã chọn.", 4))
    s.append(st("Hoàn tất", f"Chọn được <b>{len(picked)}</b> hoạt động: {', '.join(picked)}. Sắp xếp O(n log n), duyệt O(n).", 5,
                note="Kết thúc sớm nhất để lại nhiều thời gian nhất cho phần còn lại, nên lựa chọn tham lam này không bao giờ thua."))
    return s


def jump_game(data=(2, 3, 1, 1, 4)):
    a, n, reach = list(data), len(data), 0
    s = [step("Nhảy tới cuối mảng", "Đứng ở ô 0. Số trong ô i là bước nhảy xa nhất từ ô đó. Tới được ô cuối không? Tham lam: chỉ cần nhớ <b>ô xa nhất</b> tới được.", 0, a, ptr={"i": 0})]
    for i in range(n):
        if i > reach:
            s.append(step("Kẹt lại", f"Ô {i} nằm sau ô xa nhất tới được ({reach}): không đi tiếp được.", 3, a, {**span(0, reach + 1, "sorted"), **span(reach + 1, n, "dim")}, ptr={"xa nhất": reach}))
            return s
        reach = max(reach, i + a[i])
        s.append(step(f"Ô {i}: xa nhất = {reach}", f"Từ ô {i} nhảy tối đa {a[i]} ô, tới {i + a[i]}. Xa nhất đến giờ: {reach}.", 2, a,
                      {**span(0, min(reach, n - 1) + 1, "sorted"), i: "cur"}, ptr={"i": i, "xa nhất": reach}))
        if reach >= n - 1:
            s.append(step("Tới được cuối!", f"Ô xa nhất ({reach}) đã chạm ô cuối ({n - 1}). Một lượt duyệt: O(n).", 4, a, {**span(0, n, "sorted"), n - 1: "ok"},
                          "Không cần thử mọi cách nhảy: biết ô xa nhất là đủ, vì mọi ô trước nó đều tới được."))
            return s
    return s


def prim():
    nodes, edges, w = WGRAPH_NODES, WGRAPH_EDGES, WGRAPH_W
    name = [l for l, _, _ in nodes]
    tree, taken, total = [0], {}, 0

    def crossing():
        return [k for k, (u, v) in enumerate(edges) if (u in tree) != (v in tree)]

    def st(title, text, line, cur=None, emarks=None, note=None):
        frontier = sorted({x for k in crossing() for x in edges[k]} - set(tree))
        return graph_step(title, text, line, nodes, edges, tree, frontier, "Đỉnh kề cây", cur, note, weights=w, edgeMarks={**taken, **(emarks or {})})

    s = [st("Cây khung nhỏ nhất (Prim)", "Cùng bài toán với Kruskal nhưng mọc cây từ một đỉnh: bắt đầu từ <b>A</b>, mỗi bước lấy cạnh <b>ngắn nhất</b> nối cây với một đỉnh bên ngoài.", 1, 0)]
    while len(tree) < len(nodes):
        cross = crossing()
        k = min(cross, key=lambda k: w[k])
        u, v = edges[k]
        new = v if u in tree else u
        s.append(st(f"Cạnh ngắn nhất: {name[u]}–{name[v]} ({w[k]})", f"Có {len(cross)} cạnh nối cây với bên ngoài; {name[u]}–{name[v]} ngắn nhất.", 3,
                    emarks={**{c: "swap" for c in cross}, k: "cur"}))
        taken[k], total = "ok", total + w[k]
        tree.append(new)
        s.append(st(f"Thêm {name[new]} vào cây", f"Tổng độ dài đến giờ: {total}.", 4, new))
    s.append(st("Hoàn tất", f"Lấy {len(nodes) - 1} cạnh, tổng độ dài <b>{total}</b>, giống Kruskal. Dùng hàng đợi ưu tiên: O(E log V).", 0,
                note="Prim hợp với đồ thị dày (nhiều cạnh); Kruskal hợp với đồ thị thưa."))
    return s


def bellman_ford():
    nodes = [("S", 0, 1), ("A", 1, 0), ("B", 1, 2), ("C", 2, 0), ("D", 2, 2)]
    # Thứ tự cạnh cố ý "xấu" để cần nhiều vòng mới hội tụ.
    edges = [(1, 3), (3, 4), (2, 1), (2, 4), (0, 1), (0, 2)]
    w = [1, -1, -2, 4, 6, 5]
    name = [l for l, _, _ in nodes]
    INF = float("inf")
    dist = [0] + [INF] * (len(nodes) - 1)

    def st(title, text, line, emarks=None, note=None):
        ptr = {i: ("∞" if d == INF else str(d)) for i, d in enumerate(dist)}
        return graph_step(title, text, line, nodes, edges, [i for i, d in enumerate(dist) if d < INF], [], "", None, note,
                          directed=True, weights=w, pointers=ptr, edgeMarks=emarks or {})

    s = [st("Đường đi ngắn nhất có cạnh âm", "Có cạnh âm (B → A = −2, C → D = −1) nên Dijkstra không dùng được. Bellman–Ford: lặp lại việc <b>nới lỏng mọi cạnh</b>, tối đa V − 1 vòng.", 1)]
    for rnd in range(1, len(nodes)):
        changed = []
        for k, (u, v) in enumerate(edges):
            if dist[u] + w[k] < dist[v]:
                dist[v] = dist[u] + w[k]
                changed.append(k)
                s.append(st(f"Vòng {rnd}: {name[u]} → {name[v]}", f"d[{name[u]}] + ({w[k]}) = {dist[v]} nhỏ hơn: cập nhật d[{name[v]}] = {dist[v]}.", 3, {k: "cur"}))
        if not changed:
            s.append(st(f"Vòng {rnd}: không đổi gì", "Một vòng trọn vẹn không cạnh nào nới lỏng được: khoảng cách đã đúng, dừng sớm.", 4))
            break
        s.append(st(f"Hết vòng {rnd}", f"Vòng này cập nhật {len(changed)} lần. Sau vòng k, mọi đường đi tối đa k cạnh đều đã đúng.", 2, {k: "ok" for k in changed}))
    s.append(st("Hoàn tất", f"Khoảng cách từ S: {', '.join(f'{name[i]} = {dist[i]}' for i in range(len(nodes)))}. Tối đa (V − 1) × E phép nới lỏng: O(V × E).", 5,
                note="Nếu vòng thứ V vẫn còn cạnh nới lỏng được thì đồ thị có chu trình âm: không có đường đi ngắn nhất."))
    return s


def bit_row(x, width):
    return [(x >> b) & 1 for b in range(width - 1, -1, -1)]


def count_bits(n=45):
    width = n.bit_length()
    cols = [str(1 << b) for b in range(width - 1, -1, -1)]
    cells, rows, count = [bit_row(n, width)], [f"n = {n}"], 0

    def st(title, text, line, marks=None, note=None):
        return grid_step(title, text, line, cells, rows, cols, marks, note, {})

    s = [st("Đếm số bit 1", f"{n} viết ở hệ nhị phân là <b>{n:b}</b>. Đếm số bit 1 mà không xét từng bit: mỗi lần <b>n & (n − 1)</b> xoá đúng bit 1 thấp nhất.", 0)]
    while n:
        low = (n & -n).bit_length() - 1
        col = width - 1 - low
        nxt = n & (n - 1)
        count += 1
        s.append(st(f"Bit 1 thấp nhất: {1 << low}", f"n − 1 = {n - 1} ({n - 1:0{width}b}) lật bit đó và mọi bit 0 phía sau.", 2, {(len(rows) - 1, col): "cur"}))
        cells.append(bit_row(nxt, width))
        rows.append(f"n = {nxt}")
        s.append(st(f"n & (n − 1) = {nxt}", f"Bit {1 << low} đã bị xoá. Đếm = {count}.", 3, {(len(rows) - 2, col): "swap", (len(rows) - 1, col): "ok"}))
        n = nxt
    s.append(st("Hoàn tất", f"n về 0 sau <b>{count}</b> lần: có {count} bit 1. Số vòng lặp bằng số bit 1, không phải số bit.", 4,
                {(len(rows) - 1, c): "dim" for c in range(width)}, "n & (n − 1) == 0 còn là cách kiểm tra n có phải luỹ thừa của 2 không."))
    return s


def single_number(data=(4, 1, 2, 1, 2)):
    width = max(1, max(data).bit_length())
    cols = [str(1 << b) for b in range(width - 1, -1, -1)]
    x = 0
    cells, rows = [bit_row(0, width)], ["x = 0"]

    def st(title, text, line, marks=None, note=None):
        return grid_step(title, text, line, cells, rows, cols, marks, note, {})

    s = [st("Tìm số không có cặp", f"Mảng {', '.join(map(str, data))}: mọi số xuất hiện hai lần, trừ một số. Dùng <b>XOR</b> (⊕): a ⊕ a = 0 và a ⊕ 0 = a, nên các cặp tự triệt tiêu.", 1)]
    for v in data:
        prev, x = x, x ^ v
        cells.append(bit_row(x, width))
        rows.append(f"⊕ {v} = {x}")
        r = len(rows) - 1
        flipped = {(r, width - 1 - b): "swap" for b in range(width) if (prev ^ x) >> b & 1}
        s.append(st(f"x ⊕ {v} = {x}", f"{prev:0{width}b} ⊕ {v:0{width}b} = {x:0{width}b}: bit nào của {v} là 1 thì lật bit đó của x.", 2, flipped or {(r, 0): "cur"}))
    s.append(st("Kết quả", f"Số không có cặp là <b>{x}</b>. Một lượt duyệt O(n), không cần bảng băm: bộ nhớ O(1).", 3,
                {(len(rows) - 1, c): "ok" for c in range(width)}, "XOR giao hoán: thứ tự các số không quan trọng, cặp nào cũng triệt tiêu."))
    return s


LESSONS = [
    {"id": "big-o", "group": "Nền tảng", "title": "Big-O Notation", "tag": "Khái niệm", "steps": big_o, "inputs": {}, "code": [
        "first(a):", "  return a[0]", "",
        "search(a, x):", "  lặp: xem phần giữa, giữ lại một nửa", "",
        "total(a):", "  for mỗi phần tử trong a:", "    cộng dồn", "",
        "any_pair(a):", "  for mỗi phần tử i trong a:", "    for mỗi phần tử j trong a:", "      so sánh i và j"]},
    {"id": "recursion", "group": "Nền tảng", "title": "Đệ quy", "tag": "Đệ quy", "steps": recursion, "inputs": {}, "code": [
        "fact(n):", "  if n == 1: return 1", "  return n × fact(n - 1)"]},
    {"id": "two-pointers", "group": "Mảng và chuỗi", "title": "Hai con trỏ", "tag": "Hai con trỏ", "steps": two_pointers, "inputs": {"data": [1, 3, 4, 6, 8, 11, 15], "target": 14}, "code": [
        "pair_sum(a, x):", "  lo = 0, hi = n-1", "  while lo < hi:", "    if a[lo] + a[hi] == x: return (lo, hi)",
        "    if a[lo] + a[hi] < x: lo = lo + 1", "    else: hi = hi - 1", "  return không có"]},
    {"id": "sliding-window", "group": "Mảng và chuỗi", "title": "Cửa sổ trượt", "tag": "Cửa sổ trượt", "steps": sliding_window, "inputs": {"data": [2, 1, 5, 1, 3, 2, 6, 1]}, "code": [
        "max_window(a, k):", "  tổng = a[0] + … + a[k-1]", "  for r từ k đến n-1:", "    tổng = tổng + a[r] - a[r-k]", "  return tổng lớn nhất đã gặp"]},
    {"id": "prefix-sums", "group": "Mảng và chuỗi", "title": "Tổng tiền tố", "tag": "Tổng tiền tố", "steps": prefix_sums, "inputs": {"data": [3, 1, 4, 1, 5, 9, 2, 6]}, "code": [
        "prefix(a):", "  P[0] = 0", "  for i từ 0 đến n-1:", "    P[i+1] = P[i] + a[i]", "", "  tổng a[l..r] = P[r+1] - P[l]"]},
    {"id": "max-subarray", "group": "Mảng và chuỗi", "title": "Dãy con tổng lớn nhất", "tag": "Kadane", "steps": max_subarray, "inputs": {"data": [3, 8, 1, 9, 7, 2, 1, 6]}, "code": [
        "kadane(a):", "  cur = best = a[0]", "  for i từ 1 đến n-1:", "    cur = a[i] nếu cur < 0, ngược lại cur + a[i]; best = max(best, cur)",
        "  return best"]},
    {"id": "linear-search", "group": "Tìm kiếm", "title": "Tìm kiếm tuyến tính", "tag": "Tuyến tính", "steps": linear_search, "inputs": {"data": SAMPLE, "target": 9}, "code": [
        "linear_search(a, x):", "  for i từ 0 đến n-1:", "    if a[i] == x: return i", "  return -1"]},
    {"id": "binary-search", "group": "Tìm kiếm", "title": "Tìm kiếm nhị phân", "tag": "Nhị phân", "steps": binary_search, "inputs": {"data": [1, 3, 4, 7, 9, 12, 15, 18, 21, 25], "target": 15}, "code": [
        "binary_search(a, x):", "  lo = 0, hi = n-1", "  while lo <= hi:", "    mid = (lo + hi) / 2",
        "    if a[mid] == x: return mid", "    if a[mid] < x: lo = mid + 1", "    else: hi = mid - 1", "  return -1"]},
    {"id": "quickselect", "group": "Tìm kiếm", "title": "Quickselect", "tag": "Quickselect", "steps": quickselect, "inputs": {"data": SAMPLE}, "code": [
        "quickselect(a, k):", "  lo = 0, hi = n-1", "  p = partition(a, lo, hi)", "  if p == k-1: return a[p]",
        "  thu hẹp về [lo, p-1] hoặc [p+1, hi], lặp lại", "  return a[k-1]"]},
    {"id": "bubble-sort", "group": "Sắp xếp", "title": "Bubble Sort", "tag": "Bubble sort", "steps": bubble_sort, "inputs": {"data": SAMPLE}, "code": [
        "bubble_sort(a):", "  for i từ 0 đến n-2:", "    for j từ 0 đến n-2-i:", "      if a[j] > a[j+1]:", "        đổi chỗ a[j], a[j+1]"]},
    {"id": "selection-sort", "group": "Sắp xếp", "title": "Selection Sort", "tag": "Selection sort", "steps": selection_sort, "inputs": {"data": SAMPLE}, "code": [
        "selection_sort(a):", "  for i từ 0 đến n-2:", "    m = i", "    for j từ i+1 đến n-1:",
        "      if a[j] < a[m]: m = j", "    đổi chỗ a[i], a[m]"]},
    {"id": "insertion-sort", "group": "Sắp xếp", "title": "Insertion Sort", "tag": "Insertion sort", "steps": insertion_sort, "inputs": {"data": SAMPLE}, "code": [
        "insertion_sort(a):", "  for i từ 1 đến n-1:", "    key = a[i], j = i - 1",
        "    while j >= 0 và a[j] > key:", "      a[j+1] = a[j], j = j - 1", "    a[j+1] = key"]},
    {"id": "merge-sort", "group": "Sắp xếp", "title": "Merge Sort", "tag": "Merge sort", "steps": merge_sort, "inputs": {"data": SAMPLE}, "code": [
        "merge_sort(a, lo, hi):", "  if lo >= hi: return", "  mid = (lo + hi) / 2", "  merge_sort(a, lo, mid)",
        "  merge_sort(a, mid+1, hi)", "  merge(a, lo, mid, hi)", "",
        "merge(a, lo, mid, hi):", "  while hai nửa đều còn phần tử:", "    lấy phần tử nhỏ hơn ở đầu hai nửa", "  nối phần còn lại"]},
    {"id": "quick-sort", "group": "Sắp xếp", "title": "Quick Sort", "tag": "Quick sort", "steps": quick_sort, "inputs": {"data": SAMPLE}, "code": [
        "quick_sort(a, lo, hi):", "  if lo >= hi: return", "  p = partition(a, lo, hi)", "  quick_sort(a, lo, p-1)",
        "  quick_sort(a, p+1, hi)", "", "partition(a, lo, hi):", "  pivot = a[hi], i = lo", "  for j từ lo đến hi-1:",
        "    if a[j] < pivot: đổi chỗ a[i], a[j]; i = i + 1", "  đổi chỗ a[i], a[hi]; return i"]},
    {"id": "heap-sort", "group": "Sắp xếp", "title": "Heap Sort", "tag": "Heap sort", "steps": heap_sort, "inputs": {"data": SAMPLE}, "code": [
        "heap_sort(a):", "  # vun đống max", "  for i từ n/2-1 về 0: đẩy_xuống(a, i, n)", "  # lấy dần số lớn nhất",
        "  for end từ n-1 về 1: đổi chỗ a[0], a[end]", "    đẩy_xuống(a, 0, end)"]},
    {"id": "counting-sort", "group": "Sắp xếp", "title": "Counting Sort", "tag": "Counting sort", "steps": counting_sort, "inputs": {"data": [4, 2, 7, 2, 5, 4, 2, 9]}, "code": [
        "counting_sort(a):", "  đếm = bảng rỗng", "  for x trong a: đếm[x] = đếm[x] + 1", "  kết quả = []",
        "  for v tăng dần: thêm đếm[v] lần số v"]},
    {"id": "stack", "group": "Cấu trúc dữ liệu", "title": "Ngăn xếp (Stack)", "tag": "Stack", "steps": stack, "inputs": {"data": [4, 7, 2, 9]}, "code": [
        "push(x):", "  đặt x lên đỉnh", "pop():", "  lấy ra phần tử ở đỉnh"]},
    {"id": "queue", "group": "Cấu trúc dữ liệu", "title": "Hàng đợi (Queue)", "tag": "Queue", "steps": queue, "inputs": {"data": [4, 7, 2, 9]}, "code": [
        "enqueue(x):", "  thêm x vào cuối", "dequeue():", "  lấy ra phần tử ở đầu"]},
    {"id": "linked-list", "group": "Danh sách liên kết", "title": "Danh sách liên kết đơn", "tag": "Linked list", "steps": linked_list, "inputs": {"data": [3, 7, 1, 9]}, "code": [
        "Nút = {giá trị, next}", "cur = head; lặp k-1 lần: cur = cur.next", "", "mới = Nút(x)", "mới.next = cur.next; cur.next = mới"]},
    {"id": "reverse-list", "group": "Danh sách liên kết", "title": "Đảo ngược danh sách", "tag": "Đảo ngược", "steps": reverse_list, "inputs": {"data": [3, 7, 1, 9, 4]}, "code": [
        "reverse(head):", "  prev = null, cur = head", "  while cur:", "    next = cur.next; cur.next = prev; prev = cur; cur = next", "  return prev"]},
    {"id": "fast-slow", "group": "Danh sách liên kết", "title": "Con trỏ nhanh và chậm", "tag": "Nhanh – chậm", "steps": fast_slow, "inputs": {}, "code": [
        "has_cycle(head):", "  chậm = nhanh = head", "  lặp: chậm = chậm.next; nhanh = nhanh.next.next", "    if chậm == nhanh: return có vòng",
        "  (nhanh chạm null: không có vòng)"]},
    {"id": "hash-chaining", "group": "Bảng băm", "title": "Bảng băm", "tag": "Hash table", "steps": hash_chaining, "inputs": {"data": [15, 9, 22, 4, 30, 12, 26], "target": 22}, "code": [
        "h(k) = k mod m", "", "thêm(k):", "  nối k vào chuỗi ở ô h(k)", "tìm(k):", "  duyệt chuỗi ở ô h(k)"]},
    {"id": "linear-probing", "group": "Bảng băm", "title": "Dò tuyến tính", "tag": "Dò tuyến tính", "steps": linear_probing, "inputs": {"data": [15, 8, 26, 4, 37, 11, 48], "target": 37}, "code": [
        "thêm(k):", "  i = k mod m", "  while ô i có khoá: i = (i + 1) mod m", "  (thử ô kế tiếp)", "", "tìm(k): dò như thêm, dừng khi gặp k hoặc ô trống"]},
    {"id": "bfs", "group": "Đồ thị và cây", "title": "BFS (duyệt theo chiều rộng)", "tag": "BFS", "steps": bfs, "inputs": {}, "code": [
        "bfs(đồ thị, s):", "  q = [s], đánh dấu s", "  while q còn phần tử:", "    u = lấy ra từ đầu q",
        "    for v kề u chưa đánh dấu:", "      đánh dấu v, thêm v vào cuối q"]},
    {"id": "dfs", "group": "Đồ thị và cây", "title": "DFS (duyệt theo chiều sâu)", "tag": "DFS", "steps": dfs, "inputs": {}, "code": [
        "dfs(đồ thị, s):", "  st = [s]", "  while st còn phần tử:", "    u = lấy ra từ đỉnh st; nếu đã thăm thì bỏ qua",
        "    thăm u", "    đẩy các v kề u chưa thăm lên st"]},
    {"id": "tree-inorder", "group": "Đồ thị và cây", "title": "Duyệt cây nhị phân", "tag": "Duyệt cây", "steps": tree_inorder, "inputs": {}, "code": [
        "inorder(nút):", "  if nút có con trái: inorder(con trái)", "  thăm nút", "  if nút có con phải: inorder(con phải)"]},
    {"id": "topo-sort", "group": "Đồ thị và cây", "title": "Sắp xếp tô-pô", "tag": "Tô-pô", "steps": topo_sort, "inputs": {}, "code": [
        "topo(đồ thị):", "  vào[v] = số mũi tên vào v", "  q = các đỉnh có vào = 0", "  lặp: u = lấy ra từ q, thêm u vào kết quả",
        "    với mỗi u → v: vào[v] -= 1; nếu bằng 0 thì thêm v vào q", "  return kết quả"]},
    {"id": "dijkstra", "group": "Đồ thị và cây", "title": "Đường đi ngắn nhất (Dijkstra)", "tag": "Dijkstra", "steps": dijkstra, "inputs": {}, "code": [
        "dijkstra(đồ thị, s):", "  d[s] = 0, còn lại ∞", "  while còn đỉnh chưa chốt:", "    u = đỉnh chưa chốt có d nhỏ nhất; chốt u",
        "    với mỗi cạnh u–v: d[v] = min(d[v], d[u] + w)"]},
    {"id": "kruskal", "group": "Đồ thị và cây", "title": "Cây khung nhỏ nhất (Kruskal)", "tag": "Kruskal", "steps": kruskal, "inputs": {}, "code": [
        "kruskal(đồ thị):", "  mỗi đỉnh là một nhóm", "  for cạnh u–v theo độ dài tăng dần:", "    if find(u) ≠ find(v): lấy cạnh, union(u, v)",
        "    else: bỏ (sẽ tạo vòng)", "  return các cạnh đã lấy"]},
    {"id": "prim", "group": "Đồ thị và cây", "title": "Cây khung nhỏ nhất (Prim)", "tag": "Prim", "steps": prim, "inputs": {}, "code": [
        "prim(đồ thị):", "  cây = {s}", "  while cây chưa đủ V đỉnh:", "    lấy cạnh ngắn nhất nối cây với đỉnh v bên ngoài",
        "    thêm v vào cây"]},
    {"id": "bellman-ford", "group": "Đồ thị và cây", "title": "Đường đi ngắn nhất (Bellman–Ford)", "tag": "Bellman–Ford", "steps": bellman_ford, "inputs": {}, "code": [
        "bellman_ford(đồ thị, s):", "  d[s] = 0, còn lại ∞", "  lặp V-1 vòng:", "    với mỗi cạnh u → v: d[v] = min(d[v], d[u] + w)",
        "    vòng không đổi gì: dừng sớm", "  return d"]},
    {"id": "binary-heap", "group": "Cây", "title": "Đống nhị phân (heap)", "tag": "Heap", "steps": binary_heap, "inputs": {"data": [4, 9, 2, 7, 8, 1, 6]}, "code": [
        "thêm(x):", "  đặt x vào cuối mảng (lá mới)", "  i = vị trí của x", "  while i > 0 và a[cha(i)] < a[i]: đổi chỗ, i = cha(i)"]},
    {"id": "bst", "group": "Cây", "title": "Cây nhị phân tìm kiếm", "tag": "BST", "steps": bst, "inputs": {"data": [50, 30, 70, 20, 40, 60, 80, 35], "target": 35}, "code": [
        "chèn(k):", "  u = gốc", "  đi trái nếu k < u, phải nếu k > u, tới chỗ trống thì đặt k", "tìm(k):", "  if k == u: tìm thấy; trái nếu k < u, phải nếu k > u"]},
    {"id": "trie", "group": "Cây", "title": "Cây tiền tố (trie)", "tag": "Trie", "steps": trie, "inputs": {}, "code": [
        "thêm(từ):", "  u = gốc", "  với mỗi chữ c: đi theo cạnh c (tạo nếu chưa có); đánh dấu cuối từ",
        "tìm(từ):", "  với mỗi chữ c: đi theo cạnh c; thiếu cạnh thì không có; cuối cùng xem có dấu cuối từ"]},
    {"id": "fib-memo", "group": "Quy hoạch động", "title": "Ghi nhớ (Fibonacci)", "tag": "Ghi nhớ", "steps": fib_memo, "inputs": {}, "code": [
        "bảng = [0, 1]", "fib(n):", "  if n trong bảng: return bảng[n]", "  bảng[n] = fib(n-1) + fib(n-2)", "  return bảng[n]"]},
    {"id": "coin-change", "group": "Quy hoạch động", "title": "Đổi tiền", "tag": "Đổi tiền", "steps": coin_change, "inputs": {}, "code": [
        "coin_change(xu, S):", "  dp[0] = 0", "  for i từ 1 đến S:", "    dp[i] = min(dp[i - c] + 1) với mỗi đồng c ≤ i", "  return dp[S]"]},
    {"id": "grid-paths", "group": "Quy hoạch động", "title": "Đường đi trên lưới", "tag": "Bảng 2 chiều", "steps": grid_paths, "inputs": {}, "code": [
        "paths(m, n):", "  ô ở hàng 0 hoặc cột 0: 1 cách", "  for mỗi ô (r, c) còn lại:", "    dp[r][c] = dp[r-1][c] + dp[r][c-1]", "  return dp[m-1][n-1]"]},
    {"id": "edit-distance", "group": "Quy hoạch động", "title": "Khoảng cách chỉnh sửa", "tag": "Edit distance", "steps": edit_distance, "inputs": {}, "code": [
        "edit(a, b):", "  dp[i][0] = i, dp[0][j] = j", "  for mỗi ô (i, j):", "    if a[i] == b[j]: dp[i][j] = dp[i-1][j-1]",
        "    else: dp[i][j] = 1 + min(xoá, chèn, thay)", "  return dp[m][n]"]},
    {"id": "knapsack", "group": "Quy hoạch động", "title": "Cái túi (knapsack)", "tag": "Knapsack", "steps": knapsack, "inputs": {}, "code": [
        "knapsack(đồ, W):", "  dp[0][c] = 0", "  for mỗi món i (nặng w, điểm v), mỗi sức chứa c:", "    dp[i][c] = max(dp[i-1][c], dp[i-1][c-w] + v)", "  return dp[n][W]"]},
    {"id": "lis", "group": "Quy hoạch động", "title": "Dãy con tăng dài nhất", "tag": "LIS", "steps": lis, "inputs": {"data": [3, 1, 8, 2, 5, 9, 4, 7]}, "code": [
        "lis(a):", "  dp[i] = 1 với mọi i", "  for i từ 0 đến n-1:", "    dp[i] = 1 + max(dp[j]) với j < i và a[j] < a[i]", "  return max(dp)"]},
    {"id": "subsets", "group": "Quay lui", "title": "Liệt kê tập con", "tag": "Tập con", "steps": subsets, "inputs": {"data": [2, 5, 8]}, "code": [
        "subsets(i, đã chọn):", "  if i == n: ghi lại đã chọn; return", "  subsets(i+1, đã chọn + a[i])    # lấy", "  subsets(i+1, đã chọn)           # bỏ"]},
    {"id": "permutations", "group": "Quay lui", "title": "Liệt kê hoán vị", "tag": "Hoán vị", "steps": permutations, "inputs": {"data": [1, 2, 3]}, "code": [
        "permute(p):", "  for mỗi số x chưa dùng:", "    thêm x vào p; nếu p chưa đủ thì permute(p)", "    (đủ thì ghi lại); bỏ x khỏi p   # quay lui"]},
    {"id": "n-queens", "group": "Quay lui", "title": "N quân hậu", "tag": "N-Queens", "steps": n_queens, "inputs": {}, "code": [
        "place(r):", "  if r == n: xong", "  for mỗi cột c: if (r, c) bị ăn: bỏ qua", "    đặt hậu ở (r, c); if place(r+1): xong", "    gỡ hậu ở (r, c)   # quay lui"]},
    {"id": "maze", "group": "Quay lui", "title": "Tìm đường trong mê cung", "tag": "Mê cung", "steps": maze, "inputs": {}, "code": [
        "go(ô):", "  if ô là lối ra: xong", "  đánh dấu ô, thử phải, xuống, trái, lên", "  hết hướng: bỏ đánh dấu, quay lui", "  return đường đã đi"]},
    {"id": "activity-selection", "group": "Tham lam", "title": "Chọn hoạt động", "tag": "Lịch hoạt động", "steps": activity_selection, "inputs": {}, "code": [
        "select(hoạt động):", "  sắp xếp theo giờ kết thúc", "  for (đầu, cuối) theo thứ tự:", "    if đầu >= kết thúc gần nhất: chọn",
        "    else: bỏ (trùng giờ)", "  return các hoạt động đã chọn"]},
    {"id": "jump-game", "group": "Tham lam", "title": "Nhảy tới cuối mảng", "tag": "Jump game", "steps": jump_game, "inputs": {}, "code": [
        "can_jump(a):", "  xa = 0", "  for i từ 0 đến n-1: xa = max(xa, i + a[i])", "    if i > xa: return không tới được",
        "    if xa >= n-1: return tới được"]},
    {"id": "count-bits", "group": "Thao tác bit", "title": "Đếm số bit 1", "tag": "n & (n-1)", "steps": count_bits, "inputs": {}, "code": [
        "count_bits(n):", "  đếm = 0", "  while n > 0:", "    n = n & (n - 1); đếm = đếm + 1", "  return đếm"]},
    {"id": "single-number", "group": "Thao tác bit", "title": "Số không có cặp (XOR)", "tag": "XOR", "steps": single_number, "inputs": {}, "code": [
        "single(a):", "  x = 0", "  for v trong a: x = x ⊕ v", "  return x"]},
]
BY_ID = {l["id"]: l for l in LESSONS}


def add_quizzes(lesson_id, steps):
    """Gắn câu hỏi "bước tiếp theo là gì?" vào khoảng mỗi 4 bước. Đáp án đúng là tiêu đề bước sau, chỉ backend chấm."""
    titles = list(dict.fromkeys(s["title"] for s in steps))
    for i, s in enumerate(steps):
        s["quiz"] = None
        if i % 4 != 2 or i >= len(steps) - 1:
            continue
        answer = steps[i + 1]["title"]
        rng = random.Random(f"{lesson_id}:{i}")  # cố định để chấm lại ra cùng câu hỏi
        wrong = [x for x in titles if x != answer]
        if len(wrong) < 2:
            continue
        choices = [answer, *rng.sample(wrong, 2)]
        rng.shuffle(choices)
        s["quiz"] = {"choices": choices}
    return steps
