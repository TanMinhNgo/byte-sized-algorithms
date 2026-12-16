"""Bài học và trình sinh bước. Mỗi bài chạy thật thuật toán và chụp lại trạng thái từng bước.

Step = {title, text (HTML), line (chỉ số dòng giả mã, -1 = không), view}
view = {type: 'bars', a, marks: {chỉ_số: 'cur'|'swap'|'ok'|'sorted'|'dim'}} | {type: 'bigo', n, focus}
"""
import math
import random

SAMPLE = [5, 2, 8, 1, 9, 3, 7, 4]


def step(title, text, line, a, marks=None, note=None):
    return {"title": title, "text": text, "line": line, "note": note,
            "view": {"type": "bars", "a": list(a), "marks": dict(marks or {})}}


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
         "text": "n = 8. Khoảng cách bắt đầu lộ rõ: O(n²) cần 64 bước trong khi O(log n) chỉ cần 3."},
        {"title": "O(1): hằng số", "line": 1, "view": v(16, 0),
         "text": "Lấy phần tử đầu tiên luôn tốn 1 bước, dù mảng có 16 hay 16 triệu phần tử."},
        {"title": "O(log n): logarit", "line": 4, "view": v(16, 1),
         "text": "Mỗi bước loại bỏ một nửa. Gấp đôi n chỉ thêm <b>một</b> bước.",
         "note": "Một triệu phần tử chỉ cần khoảng 20 bước."},
        {"title": "O(n): tuyến tính", "line": 7, "view": v(16, 2),
         "text": "Duyệt qua từng phần tử một lần: số bước tăng đúng bằng n."},
        {"title": "O(n²): bậc hai", "line": 12, "view": v(16, 3),
         "text": "Hai vòng lặp lồng nhau: mỗi phần tử so với mọi phần tử khác. n = 16 đã cần 256 bước.",
         "note": "Gặp hai vòng lặp lồng nhau trên cùng dữ liệu, hãy nghĩ ngay tới O(n²)."},
    ]


def linear_search(data=SAMPLE, target=9):
    a, x = list(data), target
    s = [step("Bài toán", f"Tìm giá trị <b>{x}</b> trong mảng chưa sắp xếp. Cách đơn giản nhất: xem lần lượt từng ô.", 0, a)]
    for i, v in enumerate(a):
        s.append(step(f"So sánh a[{i}] = {v}", f"{v} {'=' if v == x else '≠'} {x}.", 2, a, {**span(0, i, "dim"), i: "cur"}))
        if v == x:
            s.append(step("Tìm thấy!", f"Trả về chỉ số <b>{i}</b> sau {i + 1} lần so sánh. Trường hợp xấu nhất cần n lần: O(n).", 2, a, {i: "ok"}))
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
        s.append(step(f"Xét giữa: a[{mid}] = {a[mid]}", f"Khoảng tìm kiếm [{lo}, {hi}], phần tử giữa ở vị trí {mid}.", 3, a, marks(lo, hi, mid)))
        if a[mid] == x:
            s.append(step("Tìm thấy!", f"a[{mid}] = {x}. Chỉ cần {compares} lần so sánh: O(log n).", 4, a, marks(lo, hi, mid, "ok")))
            return s
        if a[mid] < x:
            lo = mid + 1
            s.append(step("Bỏ nửa trái", f"{a[mid]} < {x} nên {x} nằm bên phải. lo = {lo}.", 5, a, marks(lo, hi, -1)))
        else:
            hi = mid - 1
            s.append(step("Bỏ nửa phải", f"{a[mid]} > {x} nên {x} nằm bên trái. hi = {hi}.", 6, a, marks(lo, hi, -1)))
    s.append(step("Không tìm thấy", "Khoảng tìm kiếm rỗng, trả về -1.", 7, a, span(0, len(a), "dim")))
    return s


def bubble_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", 'So sánh từng cặp kề nhau và đổi chỗ nếu sai thứ tự. Sau mỗi lượt, phần tử lớn nhất "nổi" lên cuối.', 0, a)]
    for i in range(n - 1):
        done = span(n - i, n, "sorted")
        for j in range(n - 1 - i):
            s.append(step(f"So sánh {a[j]} và {a[j + 1]}", f"Lượt {i + 1}, vị trí {j} và {j + 1}.", 3, a, {**done, j: "cur", j + 1: "cur"}))
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                s.append(step("Đổi chỗ", f"{a[j + 1]} > {a[j]} nên đổi chỗ.", 4, a, {**done, j: "swap", j + 1: "swap"}))
    s.append(step("Hoàn tất", "Mảng đã được sắp xếp. Hai vòng lặp lồng nhau: O(n²).", 0, a, span(0, n, "sorted"),
                   "Nếu một lượt không đổi chỗ lần nào, mảng đã xong và có thể dừng sớm."))
    return s


def selection_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", "Tìm phần tử nhỏ nhất trong phần chưa sắp xếp rồi đặt nó vào đầu phần đó.", 0, a)]
    for i in range(n - 1):
        done = span(0, i, "sorted")
        m = i
        s.append(step(f"Lượt {i + 1}", f"Giả sử nhỏ nhất là a[{i}] = {a[i]}.", 2, a, {**done, m: "ok"}))
        for j in range(i + 1, n):
            if a[j] < a[m]:
                m = j
            s.append(step(f"Xét a[{j}] = {a[j]}", f"Nhỏ nhất hiện tại: {a[m]}.", 4, a, {**done, m: "ok", j: "cur"}))
        a[i], a[m] = a[m], a[i]
        s.append(step(f"Đặt {a[i]} vào vị trí {i}", "Đổi chỗ với đầu phần chưa sắp xếp.", 5, a, {**done, i: "swap", m: "swap"}))
    s.append(step("Hoàn tất", "Luôn tốn khoảng n²/2 phép so sánh, kể cả khi mảng đã sắp xếp: O(n²).", 0, a, span(0, n, "sorted"),
                   "Ưu điểm: số lần đổi chỗ tối đa chỉ n - 1."))
    return s


def insertion_sort(data=SAMPLE):
    a, n = list(data), len(data)
    s = [step("Ý tưởng", "Giống xếp bài trên tay: lấy từng lá và chèn vào đúng chỗ trong phần đã xếp bên trái.", 0, a, {0: "sorted"})]
    for i in range(1, n):
        key, j = a[i], i - 1
        s.append(step(f"Lấy key = {key}", f"Chèn {key} vào phần đã xếp a[0..{i - 1}].", 2, a, {**span(0, i, "sorted"), i: "cur"}))
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
            a[j + 1] = key  # hiện key ở vị trí tạm để dễ theo dõi
            s.append(step(f"Dịch {a[j + 2]} sang phải", f"{a[j + 2]} > {key}.", 4, a, {**span(0, i + 1, "sorted"), j + 1: "cur", j + 2: "swap"}))
        a[j + 1] = key
        s.append(step(f"Đặt {key} vào vị trí {j + 1}", "Phần bên trái vẫn được sắp xếp.", 5, a, {**span(0, i + 1, "sorted"), j + 1: "ok"}))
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
                      {**outside(lo, hi), **span(lo, mid + 1, "cur")}))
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
                          {**outside(lo, hi), **span(lo, k, "sorted"), k: "swap"}))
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
        s.append(step(f"Chốt = {pivot}", f"Lấy phần tử cuối của đoạn [{lo}..{hi}] làm chốt.", 7, a, {**base(lo, hi), hi: "ok"}))
        for j in range(lo, hi):
            s.append(step(f"So sánh {a[j]} với chốt {pivot}", f"{a[j]} {'<' if a[j] < pivot else '≥'} {pivot}.", 9, a,
                          {**base(lo, hi), hi: "ok", j: "cur"}))
            if a[j] < pivot:
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    s.append(step("Đổi chỗ", f"Đưa {a[i]} về vùng nhỏ hơn chốt (vị trí {i}).", 9, a, {**base(lo, hi), hi: "ok", i: "swap", j: "swap"}))
                i += 1
        a[i], a[hi] = a[hi], a[i]
        done.add(i)
        s.append(step(f"Đặt chốt {pivot} vào vị trí {i}", "Bên trái chốt đều nhỏ hơn, bên phải đều không nhỏ hơn. Chốt đã đúng chỗ.", 10, a, base(lo, hi)))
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
        s.append(step(f"push({v})", f"Đặt {v} lên đỉnh.", 1, a, {len(a) - 1: "cur"}))
    order = []
    while a:
        s.append(step(f"Đỉnh là {a[-1]}", "pop() luôn lấy phần tử ở đỉnh, tức phần tử vào sau cùng.", 3, a, {len(a) - 1: "ok"}))
        order.append(a.pop())
        s.append(step(f"pop() → {order[-1]}", f"Đã lấy ra: {', '.join(map(str, order))}.", 3, a))
    s.append(step("Vào sau, ra trước", "Thứ tự lấy ra ngược với thứ tự đưa vào: LIFO. push và pop đều O(1).", -1, a,
                   note="Trình duyệt dùng ngăn xếp cho nút Quay lại; máy tính dùng nó để nhớ các lời gọi hàm."))
    return s


def queue(data=(4, 7, 2, 9)):
    a, s = [], [step("Hàng đợi rỗng", "Hàng đợi (queue) giống xếp hàng mua vé: vào ở <b>cuối</b> (bên phải), ra ở <b>đầu</b> (bên trái).", -1, [])]
    for v in data:
        a.append(v)
        s.append(step(f"enqueue({v})", f"{v} xếp vào cuối hàng.", 1, a, {len(a) - 1: "cur"}))
    order = []
    while a:
        s.append(step(f"Đầu hàng là {a[0]}", "dequeue() luôn lấy phần tử ở đầu, tức phần tử vào sớm nhất.", 3, a, {0: "ok"}))
        order.append(a.pop(0))
        s.append(step(f"dequeue() → {order[-1]}", f"Đã lấy ra: {', '.join(map(str, order))}. Cả hàng dịch lên.", 3, a))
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
                          {**span(0, len(frames) - 1, "dim"), len(frames) - 1: "cur"}))
    s.append(step("Trường hợp cơ sở", "fact(1) trả về 1 ngay, không gọi tiếp. Thiếu bước này, hàm sẽ gọi mãi không dừng.", 1, frames,
                  {**span(0, n - 1, "dim"), n - 1: "ok"}, "Mọi hàm đệ quy cần một trường hợp cơ sở để dừng."))
    result = 1
    for k in range(2, n + 1):
        frames.pop()
        result *= k
        frames[-1] = result
        s.append(step(f"fact({k}) = {k} × {result // k} = {result}", f"fact({k - 1}) trả về {result // k}, fact({k}) nhân với {k} rồi trả về.", 2, frames,
                      {**span(0, len(frames) - 1, "dim"), len(frames) - 1: "ok"}))
    s.append(step("Kết quả", f"{n}! = <b>{result}</b>. Có {n} lời gọi, ngăn xếp sâu {n} tầng: O(n) thời gian và bộ nhớ.", 0, frames, {0: "sorted"},
                  "Ngăn xếp quá sâu sẽ gây lỗi stack overflow."))
    return s


# Đồ thị vô hướng dùng chung cho BFS và DFS. x, y là toạ độ ô lưới trên sàn.
GRAPH_NODES = [("A", 0, 1), ("B", 1, 0), ("C", 1, 2), ("D", 2, 0), ("E", 2, 1), ("F", 2, 2), ("G", 3, 1), ("H", 3, 2)]
GRAPH_EDGES = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (4, 6), (5, 7)]


def graph_step(title, text, line, nodes, edges, visited, pending, pending_name, cur=None, note=None):
    marks = {**{v: "swap" for v in pending}, **{v: "sorted" for v in visited}}
    if cur is not None:
        marks[cur] = "cur"
    return {"title": title, "text": text, "line": line, "note": note,
            "view": {"type": "graph", "nodes": [{"label": l, "x": x, "y": y} for l, x, y in nodes],
                     "edges": [list(e) for e in edges], "marks": marks,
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
        return graph_step(title, text, line, nodes, edges, visited, path, "Ngăn xếp lời gọi", cur, note)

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


LESSONS = [
    {"id": "big-o", "group": "Nền tảng", "title": "Big-O Notation", "tag": "Khái niệm", "steps": big_o, "inputs": {}, "code": [
        "first(a):", "  return a[0]", "",
        "search(a, x):", "  lặp: xem phần giữa, giữ lại một nửa", "",
        "total(a):", "  for mỗi phần tử trong a:", "    cộng dồn", "",
        "any_pair(a):", "  for mỗi phần tử i trong a:", "    for mỗi phần tử j trong a:", "      so sánh i và j"]},
    {"id": "recursion", "group": "Nền tảng", "title": "Đệ quy", "tag": "Đệ quy", "steps": recursion, "inputs": {}, "code": [
        "fact(n):", "  if n == 1: return 1", "  return n × fact(n - 1)"]},
    {"id": "linear-search", "group": "Tìm kiếm", "title": "Tìm kiếm tuyến tính", "tag": "Tuyến tính", "steps": linear_search, "inputs": {"data": SAMPLE, "target": 9}, "code": [
        "linear_search(a, x):", "  for i từ 0 đến n-1:", "    if a[i] == x: return i", "  return -1"]},
    {"id": "binary-search", "group": "Tìm kiếm", "title": "Tìm kiếm nhị phân", "tag": "Nhị phân", "steps": binary_search, "inputs": {"data": [1, 3, 4, 7, 9, 12, 15, 18, 21, 25], "target": 15}, "code": [
        "binary_search(a, x):", "  lo = 0, hi = n-1", "  while lo <= hi:", "    mid = (lo + hi) / 2",
        "    if a[mid] == x: return mid", "    if a[mid] < x: lo = mid + 1", "    else: hi = mid - 1", "  return -1"]},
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
