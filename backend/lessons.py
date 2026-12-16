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


def graph_step(title, text, line, nodes, edges, visited, pending, pending_name, cur=None, note=None, cur_name="u"):
    marks = {**{v: "swap" for v in pending}, **{v: "sorted" for v in visited}}
    if cur is not None:
        marks[cur] = "cur"
    return {"title": title, "text": text, "line": line, "note": note,
            "view": {"type": "graph", "nodes": [{"label": l, "x": x, "y": y} for l, x, y in nodes],
                     "edges": [list(e) for e in edges], "marks": marks,
                     "pointers": {} if cur is None else {cur: cur_name},
                     "visited": list(visited), "pending": list(pending), "pendingName": pending_name}}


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


def grid_step(title, text, line, cells, rows, cols, marks=None, note=None):
    marks = marks or {}
    # Ô đang tính có nhãn dp[r][c]; ô kết quả ('ok' ở bước cuối) có nhãn "kết quả".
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
    {"id": "bfs", "group": "Đồ thị và cây", "title": "BFS (duyệt theo chiều rộng)", "tag": "BFS", "steps": bfs, "inputs": {}, "code": [
        "bfs(đồ thị, s):", "  q = [s], đánh dấu s", "  while q còn phần tử:", "    u = lấy ra từ đầu q",
        "    for v kề u chưa đánh dấu:", "      đánh dấu v, thêm v vào cuối q"]},
    {"id": "dfs", "group": "Đồ thị và cây", "title": "DFS (duyệt theo chiều sâu)", "tag": "DFS", "steps": dfs, "inputs": {}, "code": [
        "dfs(đồ thị, s):", "  st = [s]", "  while st còn phần tử:", "    u = lấy ra từ đỉnh st; nếu đã thăm thì bỏ qua",
        "    thăm u", "    đẩy các v kề u chưa thăm lên st"]},
    {"id": "tree-inorder", "group": "Đồ thị và cây", "title": "Duyệt cây nhị phân", "tag": "Duyệt cây", "steps": tree_inorder, "inputs": {}, "code": [
        "inorder(nút):", "  if nút có con trái: inorder(con trái)", "  thăm nút", "  if nút có con phải: inorder(con phải)"]},
    {"id": "fib-memo", "group": "Quy hoạch động", "title": "Ghi nhớ (Fibonacci)", "tag": "Ghi nhớ", "steps": fib_memo, "inputs": {}, "code": [
        "bảng = [0, 1]", "fib(n):", "  if n trong bảng: return bảng[n]", "  bảng[n] = fib(n-1) + fib(n-2)", "  return bảng[n]"]},
    {"id": "coin-change", "group": "Quy hoạch động", "title": "Đổi tiền", "tag": "Đổi tiền", "steps": coin_change, "inputs": {}, "code": [
        "coin_change(xu, S):", "  dp[0] = 0", "  for i từ 1 đến S:", "    dp[i] = min(dp[i - c] + 1) với mỗi đồng c ≤ i", "  return dp[S]"]},
    {"id": "grid-paths", "group": "Quy hoạch động", "title": "Đường đi trên lưới", "tag": "Bảng 2 chiều", "steps": grid_paths, "inputs": {}, "code": [
        "paths(m, n):", "  ô ở hàng 0 hoặc cột 0: 1 cách", "  for mỗi ô (r, c) còn lại:", "    dp[r][c] = dp[r-1][c] + dp[r][c-1]", "  return dp[m-1][n-1]"]},
    {"id": "edit-distance", "group": "Quy hoạch động", "title": "Khoảng cách chỉnh sửa", "tag": "Edit distance", "steps": edit_distance, "inputs": {}, "code": [
        "edit(a, b):", "  dp[i][0] = i, dp[0][j] = j", "  for mỗi ô (i, j):", "    if a[i] == b[j]: dp[i][j] = dp[i-1][j-1]",
        "    else: dp[i][j] = 1 + min(xoá, chèn, thay)", "  return dp[m][n]"]},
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
