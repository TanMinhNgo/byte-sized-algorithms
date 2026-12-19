"""Chạy: docker compose up -d && python -m pytest backend (từ thư mục gốc dự án). Cần Postgres đang chạy."""
import uuid

import pytest
from fastapi.testclient import TestClient

from backend.lessons import LESSONS
from backend.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:  # "with" để chạy lifespan (tạo bảng)
        yield c


def test_every_lesson_is_consistent():
    for l in LESSONS:
        steps = l["steps"]()
        assert steps, l["id"]
        assert all(s["line"] < len(l["code"]) for s in steps), l["id"]
        assert all(isinstance(v, str) for s in steps for v in s["view"].get("pointers", {}).values()), l["id"]  # frontend chỉ nhận chuỗi
        if l["group"] == "Sắp xếp":
            a = steps[-1]["view"]["a"]
            assert a == sorted(a), l["id"]


def test_searches_find_target(client):
    for lid in ("linear-search", "binary-search"):
        assert client.get(f"/api/lessons/{lid}").json()["steps"][-1]["title"] == "Tìm thấy!"


def test_lessons_api(client):
    ids = [l["id"] for l in client.get("/api/lessons").json()]
    assert ids == [l["id"] for l in LESSONS]
    assert client.get("/api/lessons/nope").status_code == 404


def test_progress_roundtrip_and_validation(client):
    uid = str(uuid.uuid4())
    assert client.get(f"/api/progress/{uid}").json() == []
    assert client.put(f"/api/progress/{uid}/bubble-sort").status_code == 204
    assert client.put(f"/api/progress/{uid}/bubble-sort").status_code == 204  # lặp lại không lỗi
    assert client.get(f"/api/progress/{uid}").json() == ["bubble-sort"]
    assert client.put(f"/api/progress/{uid}/nope").status_code == 404
    assert client.get("/api/progress/not-a-uuid").status_code == 422


def test_custom_data_sorts(client):
    for lid in ("bubble-sort", "selection-sort", "insertion-sort", "merge-sort", "quick-sort", "heap-sort", "counting-sort"):
        res = client.get(f"/api/lessons/{lid}", params={"data": "9, 1,5,5,2"}).json()
        assert res["inputs"] == {"data": [9, 1, 5, 5, 2]}
        assert res["steps"][-1]["view"]["a"] == [1, 2, 5, 5, 9], lid


def test_sorts_edge_cases():
    from backend.lessons import merge_sort, quick_sort
    for data in ([1, 2, 3, 4], [4, 3, 2, 1], [7, 7, 7], [2, 1], [3, 1, 3, 1, 2]):
        for f in (merge_sort, quick_sort):
            assert f(data)[-1]["view"]["a"] == sorted(data), (f.__name__, data)


def removed(steps, prefix):
    return [int(s["title"].split("→ ")[1]) for s in steps if s["title"].startswith(prefix)]


def test_stack_and_queue_order(client):
    steps = client.get("/api/lessons/stack", params={"data": "3,8,1"}).json()["steps"]
    assert removed(steps, "pop()") == [1, 8, 3]  # LIFO
    steps = client.get("/api/lessons/queue", params={"data": "3,8,1"}).json()["steps"]
    assert removed(steps, "dequeue()") == [3, 8, 1]  # FIFO
    assert steps[-1]["view"]["a"] == []


def test_traversal_order(client):
    expected = {"bfs": "ABCDEFGH", "dfs": "ABDGECFH", "tree-inorder": ["20", "30", "40", "50", "60", "70", "80"]}
    for lid, want in expected.items():
        view = client.get(f"/api/lessons/{lid}").json()["steps"][-1]["view"]
        assert [view["nodes"][i]["label"] for i in view["visited"]] == list(want), lid


def test_dynamic_programming_results(client):
    last = lambda lid: client.get(f"/api/lessons/{lid}").json()["steps"][-1]["view"]
    assert last("fib-memo")["a"] == [0, 1, 1, 2, 3, 5, 8, 13]
    assert last("coin-change")["a"][-1] == 3  # 11 = 5 + 5 + 1
    assert last("grid-paths")["cells"][-1][-1] == 35  # C(7, 3)
    assert last("edit-distance")["cells"][-1][-1] == 2  # SACH → SANG: thay C, H


def test_pointers():
    from backend.lessons import binary_search, step
    assert step("t", "x", 0, [1, 2], ptr={"lo": 0, "hi": 0, "bỏ": 5})["view"]["pointers"] == {0: "lo, hi"}  # gộp tên, bỏ chỉ số ngoài mảng
    first = binary_search()[1]["view"]["pointers"]
    assert sorted(first.values()) == ["hi", "lo", "mid"]


def test_array_lessons(client):
    get = lambda lid, **p: client.get(f"/api/lessons/{lid}", params=p).json()["steps"]
    assert get("two-pointers", data="1,2,4,7,11", target=13)[-1]["view"]["pointers"] == {"1": "lo", "4": "hi"}  # 2 + 11
    assert get("two-pointers", data="1,2", target=9)[-1]["title"] == "Không có cặp nào"
    assert "<b>11</b>" in get("sliding-window")[-1]["text"]  # 3 + 2 + 6
    assert "<b>27</b>" in get("prefix-sums")[-1]["text"]  # 4 + 1 + 5 + 9 + 2 + 6
    assert get("max-subarray")[-1]["view"]["pointers"] == {"3": "đầu", "4": "cuối"}  # 9 - 5, 7 - 5
    for data in ("5,2,8,1,9,3,7,4", "9,8,7,6,5", "4,4,1"):
        nums = sorted(map(int, data.split(",")))
        assert f"<b>{nums[(len(nums) + 1) // 2 - 1]}</b>" in get("quickselect", data=data)[-1]["text"], data


def test_linked_list_lessons(client):
    from backend.lessons import list_order
    def order(view, head):
        return [view["nodes"][i]["label"] for i in list_order([tuple(e) for e in view["edges"]], head)]
    view = client.get("/api/lessons/linked-list", params={"data": "4,8,2"}).json()["steps"][-1]["view"]
    assert order(view, 0) == ["4", "8", "5", "2"]  # chèn 5 sau nút thứ 2
    view = client.get("/api/lessons/linked-list", params={"data": "4,8"}).json()["steps"][-1]["view"]
    assert order(view, 0) == ["4", "8", "5"]  # chèn vào cuối
    view = client.get("/api/lessons/reverse-list", params={"data": "1,2,3"}).json()["steps"][-1]["view"]
    assert order(view, 2) == ["3", "2", "1"]
    assert client.get("/api/lessons/fast-slow").json()["steps"][-1]["title"] == "Gặp nhau: có vòng!"


def test_advanced_graph_lessons(client):
    get = lambda lid: client.get(f"/api/lessons/{lid}").json()["steps"][-1]["view"]
    topo = get("topo-sort")
    pos = {v: i for i, v in enumerate(topo["visited"])}
    assert len(pos) == len(topo["nodes"]) and all(pos[u] < pos[v] for u, v in topo["edges"])
    dij = get("dijkstra")
    assert [dij["pointers"][str(i)] for i in range(6)] == ["0", "3", "1", "8", "9", "12"]
    mst = get("kruskal")
    taken = [k for k, m in mst["edgeMarks"].items() if m == "ok"]
    assert len(taken) == 5 and sum(mst["weights"][int(k)] for k in taken) == 12


def test_hash_lessons(client):
    get = lambda lid, **p: client.get(f"/api/lessons/{lid}", params=p).json()["steps"]
    steps = get("hash-chaining", data="3,10,17,5", target=17)
    assert steps[-1]["title"] == "Tìm thấy!" and steps[-2]["view"]["cells"][3][:3] == [3, 10, 17]  # cùng ô 3
    assert get("hash-chaining", data="3,10", target=24)[-1]["title"] == "Không tìm thấy"
    table = get("linear-probing", data="4,15,26", target=26)[-1]["view"]["cells"][0]
    assert table[4:7] == [4, 15, 26]  # cùng h = 4, dò sang ô kế tiếp
    assert get("linear-probing", data="4,15", target=5)[-1]["title"] == "Không tìm thấy"


def test_tree_lessons(client):
    get = lambda lid, **p: client.get(f"/api/lessons/{lid}", params=p).json()["steps"]
    heap = [int(n["label"]) for n in get("binary-heap", data="3,1,8,5,9,2")[-1]["view"]["nodes"]]
    assert all(heap[(i - 1) // 2] >= heap[i] for i in range(1, len(heap))) and heap[0] == 9
    view = get("bst", data="50,30,70,20,40", target=40)[-1]["view"]
    assert get("bst", data="50,30,70,20,40", target=40)[-1]["title"] == "Tìm thấy!"
    xs = sorted(view["nodes"], key=lambda n: n["x"] - n["y"])  # trái → phải trên màn hình
    assert [int(n["label"]) for n in xs] == [20, 30, 40, 50, 70]
    assert get("bst", data="5,3", target=4)[-1]["title"] == "Không tìm thấy"
    assert get("trie")[-1]["title"] == "Tìm thấy!"


def test_backtracking_lessons(client):
    get = lambda lid, **p: client.get(f"/api/lessons/{lid}", params=p).json()["steps"]
    leaves = [s["title"] for s in get("subsets", data="1,2,3") if "→ {" in s["title"]]
    assert len(leaves) == 8 and leaves[0].endswith("{1, 2, 3}") and leaves[-1].endswith("{}")
    perms = [s["view"]["a"] for s in get("permutations", data="4,5,6") if s["title"].startswith("Hoán vị ")]
    assert len(perms) == 6 and len({tuple(p) for p in perms}) == 6
    board = get("n-queens")[-1]["view"]["cells"]
    queens = [(r, c) for r, row in enumerate(board) for c, v in enumerate(row) if v == "Q"]
    assert len(queens) == 4 and all(a[1] != b[1] and abs(a[0] - b[0]) != abs(a[1] - b[1]) for a in queens for b in queens if a < b)
    last = get("maze")[-1]["view"]
    path = sorted(((v, (r, c)) for r, row in enumerate(last["cells"]) for c, v in enumerate(row) if last["marks"].get(f"{r},{c}") == "ok"))
    assert path[0][1] == (0, 0) and path[-1][1] == (4, 4)
    assert all(abs(a[1][0] - b[1][0]) + abs(a[1][1] - b[1][1]) == 1 for a, b in zip(path, path[1:]))  # ô liền nhau


def test_more_dp_lessons(client):
    get = lambda lid, **p: client.get(f"/api/lessons/{lid}", params=p).json()["steps"]
    assert get("knapsack")[-1]["view"]["cells"][-1][-1] == 7  # B + D
    assert "<b>4</b>" in get("lis")[-1]["text"]
    assert len(get("lis")[-2]["view"]["pointers"]) == 8  # mỗi ô có nhãn dp riêng, kể cả khi trùng giá trị
    assert "<b>5</b>" in get("lis", data="1,2,3,4,5")[-1]["text"]
    assert "<b>1</b>" in get("lis", data="5,4,3")[-1]["text"]


def test_greedy_bit_and_graph_lessons(client):
    from backend.lessons import count_bits, jump_game, single_number
    get = lambda lid: client.get(f"/api/lessons/{lid}").json()["steps"]
    assert "<b>4</b>" in get("activity-selection")[-1]["text"] and "A, C, D, F" in get("activity-selection")[-1]["text"]
    assert jump_game()[-1]["title"] == "Tới được cuối!" and jump_game((3, 2, 1, 0, 4))[-1]["title"] == "Kẹt lại"
    mst = get("prim")[-1]["view"]
    assert len(mst["visited"]) == 6 and sum(mst["weights"][int(k)] for k, m in mst["edgeMarks"].items() if m == "ok") == 12  # như Kruskal
    bf = get("bellman-ford")[-1]["view"]
    assert [bf["pointers"][str(i)] for i in range(5)] == ["0", "3", "5", "4", "3"]
    for n in (45, 1, 64, 99):
        assert f"<b>{bin(n).count('1')}</b>" in count_bits(n)[-1]["text"], n
    for data in ((4, 1, 2, 1, 2), (7, 3, 3), (9, 5, 9)):
        assert single_number(data)[-1]["text"].startswith(f"Số không có cặp là <b>{[v for v in data if data.count(v) == 1][0]}</b>"), data


def test_recursion_result():
    from backend.lessons import recursion
    assert recursion()[-1]["view"]["a"] == [120]


def test_answers(client):
    uid = str(uuid.uuid4())
    steps = client.get("/api/lessons/bubble-sort", params={"data": "3,1,2"}).json()["steps"]
    i = next(i for i, s in enumerate(steps) if s["quiz"])
    right, wrong = steps[i + 1]["title"], next(c for c in steps[i]["quiz"]["choices"] if c != steps[i + 1]["title"])
    assert right in steps[i]["quiz"]["choices"]
    body = {"user_id": uid, "lesson_id": "bubble-sort", "step": i, "data": "3,1,2"}
    res = client.post("/api/answers", json={**body, "answer": wrong}).json()
    assert res == {"correct": False, "expected": right, "score": {"correct": 0, "total": 1}}
    res = client.post("/api/answers", json={**body, "answer": right}).json()
    assert res["correct"] and res["score"] == {"correct": 0, "total": 1}  # lần đầu mới tính điểm
    assert client.post("/api/answers", json={**body, "step": 0, "answer": "x"}).status_code == 422
    assert client.post("/api/answers", json={**body, "lesson_id": "nope", "answer": "x"}).status_code == 404
    assert client.post("/api/answers", json={**body, "user_id": "bad", "answer": "x"}).status_code == 422


def test_every_quiz_has_one_right_choice():
    from backend.lessons import add_quizzes
    for l in LESSONS:
        steps = add_quizzes(l["id"], l["steps"]())
        for i, s in enumerate(steps):
            if s["quiz"]:
                assert s["quiz"]["choices"].count(steps[i + 1]["title"]) == 1, (l["id"], i)


def test_custom_search(client):
    res = client.get("/api/lessons/binary-search", params={"data": "30,10,20", "target": 30}).json()
    assert res["steps"][0]["view"]["a"] == [10, 20, 30]  # backend tự sắp xếp
    assert res["steps"][-1]["title"] == "Tìm thấy!"
    res = client.get("/api/lessons/linear-search", params={"data": "1,2", "target": 7}).json()
    assert res["steps"][-1]["title"] == "Không tìm thấy"


def test_custom_data_validation(client):
    for bad in ("1,a", "5", ",".join(["1"] * 21), "0,5", "1,100", "1.5,2"):
        res = client.get("/api/lessons/bubble-sort", params={"data": bad})
        assert res.status_code == 422, bad
        assert isinstance(res.json()["detail"], str)
    assert client.get("/api/lessons/linear-search", params={"target": 0}).status_code == 422
    assert client.get("/api/lessons/linear-search", params={"target": "x"}).status_code == 422


def test_frontend_served(client):
    res = client.get("/")
    assert res.status_code == 200 and 'id="root"' in res.text
