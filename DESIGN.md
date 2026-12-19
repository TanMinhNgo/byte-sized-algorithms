# AlgoBước — Tài liệu thiết kế

Web học thuật toán bằng hình ảnh, đi từng bước. Lấy cảm hứng từ byte-sized-algorithms.vercel.app, nhưng giao diện và nội dung là tự làm, bằng tiếng Việt.

## 1. Yêu cầu

### Chức năng
| # | Yêu cầu | Giai đoạn |
|---|---------|-----------|
| F1 | Danh sách bài học chia theo nhóm, tìm theo tên | 1 ✅ |
| F2 | Mỗi bài là chuỗi bước: hình minh hoạ + giải thích + dòng giả mã đang chạy | 1 ✅ |
| F3 | Điều hướng: trước/sau, tự chạy, thanh kéo, phím ← → Space | 1 ✅ |
| F4 | Link tới từng bước (`#/bai/buoc`) | 1 ✅ |
| F5 | Lưu tiến độ học trên máy chủ | 1 ✅ |
| F6 | Người học tự nhập mảng / giá trị cần tìm | 2 ✅ |
| F7 | Thêm bài: Merge/Quick Sort, Stack, Queue, đệ quy | 3 ✅ |
| F8 | Đồ thị và cây: BFS, DFS, duyệt cây | 4 ✅ |
| F9 | Luyện tập: câu hỏi "bước tiếp theo là gì?" | 5 ✅ |
| F10 | Quy hoạch động: Fibonacci ghi nhớ, đổi tiền, đường đi trên lưới, khoảng cách chỉnh sửa | 7 ✅ |
| F11 | Mảng và chuỗi (hai con trỏ, cửa sổ trượt, tổng tiền tố, Kadane), Heap Sort, Counting Sort, Quickselect | 8 ✅ |
| F12 | Phủ đủ các chủ đề như trang tham khảo (danh sách liên kết, bảng băm, heap, đồ thị nâng cao, tham lam, quay lui, bit…) | 9–12 ✅ |

### Phi chức năng
- Frontend: React 19 + TypeScript + Vite + Tailwind CSS v4 (cùng stack với dự án system-design). Backend: Python + FastAPI. CSDL: PostgreSQL 16 trong Docker.
- Giao diện theo ngôn ngữ thiết kế của byte-sized-algorithms: nền tối, màu nhấn cam san hô, khối isometric, có animation.
- Trả một bài học dưới 100 ms (các bước sinh trong bộ nhớ, mảng ≤ 20 phần tử).
- Dùng được trên điện thoại (cây khoá học thành menu trượt dưới 1280px, 1 cột dưới 768px), bằng bàn phím; tôn trọng cài đặt "giảm chuyển động".
- Mọi đầu vào từ client được kiểm tra ở backend (UUID hợp lệ, bài học tồn tại, mảng 2–20 số nguyên 1–99). Frontend kiểm tra trước bằng zod để báo lỗi ngay.

### Ngoài phạm vi
- Đăng nhập (Clerk như dự án system-design): người dùng ẩn danh, định danh bằng UUID trong localStorage. Thêm khi cần đồng bộ giữa thiết bị.
- Đa ngôn ngữ (chế độ sáng đã có: nút trên thanh trên cùng, lưu trong localStorage).

## 2. Kiến trúc

```
┌──────────────── Frontend (frontend/, React) ────────────────┐        ┌──────────── Backend (backend/) ────────────┐
│ App.tsx          TopBar + router (react-router, HashRouter)  │  HTTP  │ main.py     FastAPI: route /api + phục vụ   │
│ components/      Sidebar, Stage, Stepper, StepCard,          │ ─────► │             frontend/dist (bản build)       │
│                  CodeCard, StatsCard, InputsForm, ui         │  JSON  │ lessons.py  bài học + trình sinh bước       │
│ api.ts           axios + TanStack Query (cache, optimistic)  │ ◄───── │                                             │
│ contracts.ts     schema zod cho dữ liệu API và form          │        └──────────────────────┬──────────────────────┘
│ store.ts         zustand: tìm kiếm, menu, tự chạy            │                               │ psycopg
│ lib/             iso.ts (chiếu isometric), lessons.ts (fuse) │        ┌──────────────────────▼──────────────────────┐
└──────────────────────────────────────────────────────────────┘        │ PostgreSQL 16 (docker compose, cổng 5434)   │
                                                                        │ bảng progress                               │
                                                                        └─────────────────────────────────────────────┘
```

### Thư viện frontend
| Thư viện | Dùng cho |
|----------|----------|
| react-router | URL `#/bai/buoc?data=…&target=…`: link tới từng bước, kể cả dữ liệu tự nhập |
| @tanstack/react-query + axios | Gọi API, cache, giữ hình cũ khi tải dữ liệu mới, cập nhật ✓ lạc quan |
| zod | Kiểm tra phản hồi API (`contracts.ts`) và dữ liệu form |
| react-hook-form + @hookform/resolvers | Form nhập mảng / giá trị cần tìm |
| zustand | Trạng thái giao diện dùng chung (ô tìm kiếm, menu, tự chạy) |
| fuse.js | Tìm bài gần đúng, không cần gõ dấu |
| motion | Animation khối isometric (rơi xuống, bay lên, nhảy vòng khi đổi chỗ) |
| tailwindcss + clsx + tailwind-merge | Giao diện; `cn()` gộp class |
| lucide-react | Icon |
| vitest, eslint, typescript | Test, lint, kiểm tra kiểu |

Không dùng (có trong system-design): Clerk (chưa có đăng nhập), CodeMirror (giả mã chỉ để đọc).

### Animation
- Khối có key cố định theo giá trị (`cellKeys`): đổi chỗ thì trượt, khối đi sang phải nhảy vòng lên trên khối kia.
- Khối mới rơi xuống có lò xo; khối biến mất bay lên và mờ dần (Big-O: số bước đổi thì cột cũ bay đi, cột mới rơi xuống).
- Thẻ giải thích trượt vào từ phải khi tới, từ trái khi lùi; chip số liệu "nảy" lên khi giá trị đổi; chấm bước, màu khối, dòng giả mã đổi màu mượt.

**Phân chia trách nhiệm**
- **Backend** giữ toàn bộ logic thuật toán: chạy thuật toán thật và trả về danh sách bước đã tính sẵn. Backend cũng lưu tiến độ.
- **Frontend** chỉ hiển thị: nhận bước dưới dạng JSON rồi vẽ ra. Frontend không biết thuật toán chạy thế nào.

Vì thế khi thêm thuật toán, ta chỉ sửa backend (trừ khi cần một kiểu hình minh hoạ mới).

### API
| Method | Đường dẫn | Trả về |
|--------|-----------|--------|
| GET | `/api/lessons` | `[{id, group, title}]` |
| GET | `/api/lessons/{id}?data=5,2,8&target=9` | `{id, group, title, code[], inputs, steps[]}` · 404 nếu không có bài, 422 nếu dữ liệu sai (`detail` là câu tiếng Việt). `data`/`target` không bắt buộc; bài không dùng thì bỏ qua |
| GET | `/api/progress/{userId}` | `["bubble-sort", ...]` · 422 nếu userId không phải UUID |
| PUT | `/api/progress/{userId}/{lessonId}` | 204, gọi lại nhiều lần không sao (idempotent) |
| POST | `/api/answers` `{user_id, lesson_id, step, answer, data?, target?}` | `{correct, expected, score: {correct, total}}` · chỉ lần trả lời đầu của mỗi bước được tính điểm · 422 nếu bước không có câu hỏi |

Tài liệu tương tác: `http://localhost:8765/docs` (FastAPI tự tạo).

### Mô hình dữ liệu
```
Step = { title, text (HTML), line (dòng giả mã, -1 = không), note?, quiz: {choices[]} | null, view }
view = { type: 'bars', a: number[], marks: {chỉ_số: 'cur'|'swap'|'ok'|'sorted'|'dim'}, pointers?: {chỉ_số: 'lo, mid'…} }   // con trỏ vẽ thành nhãn có dây nối xuống ô
     | { type: 'bigo', n, focus, counts: [O(1), O(log n), O(n), O(n²)] }   // mỗi bước là một khối nhỏ; n ≤ 8 để O(n²) vừa khung (64 khối)
     | { type: 'graph', nodes: [{label, x, y}], edges: [[u, v]], marks: {đỉnh: Mark}, visited[], pending[], pendingName, pointers?, directed?, weights?, edgeMarks? }   // mũi tên, trọng số, màu từng cạnh
     | { type: 'grid', cells: (number|string|null)[][], rows[], cols[], marks: {"hàng,cột": Mark}, pointers? }   // bảng quy hoạch động

quiz: khoảng mỗi 4 bước hỏi "bước tiếp theo là gì?"; đáp án = tiêu đề bước sau, sinh lại ở backend khi chấm.

inputs = { data?: number[], target?: number }   // bài nhận những đầu vào nào + giá trị đang dùng

PostgreSQL:
  progress(user_id UUID, lesson_id TEXT, done_at TIMESTAMPTZ DEFAULT now(),
           PRIMARY KEY(user_id, lesson_id))     -- tạo khi backend khởi động
  answers(user_id UUID, lesson_id TEXT, step INT, correct BOOL, answered_at TIMESTAMPTZ,
          PRIMARY KEY(user_id, lesson_id, step))
```

**Quyết định chính: sinh bước bằng cách chạy thật thuật toán** ở backend và chụp lại trạng thái. Hình luôn khớp với code, và test chỉ cần kiểm tra kết quả cuối.

Đánh đổi: phải gửi cả danh sách bước trong một response. Với mảng nhỏ, response chỉ vài chục KB, chấp nhận được.

### Luồng chạy
1. Tải trang → `useLessons()` và `useProgress()` gọi song song `GET /api/lessons`, `GET /api/progress/{userId}`.
2. URL `#/{id}/{bước}?data=…` → `useLesson(id, params)` gọi `GET /api/lessons/{id}` (cache theo id + params) → vẽ khung, giả mã, số liệu.
3. Bấm "Chạy" → zod kiểm tra form → đổi URL sang `?data=…&target=…` → tải lại bài, về bước 1. Backend vẫn trả 422 nếu sai → hiện `detail` cạnh ô nhập.
4. Đổi bước chỉ đổi URL (`replace`, không làm đầy lịch sử). Tới bước cuối → `PUT /api/progress/...`, ✓ hiện ngay (optimistic).

### Xử lý lỗi
- Backend không phản hồi → trang hiện "Không kết nối được tới máy chủ".
- Phản hồi sai hợp đồng → zod báo lỗi thay vì vẽ sai.
- Lưu tiến độ thất bại → bỏ dấu ✓ vừa hiện; người học vẫn học tiếp được.

## 3. Lộ trình

Mỗi giai đoạn xong khi `python -m pytest backend` (cần Postgres đang chạy) và `npm test`, `npm run typecheck`, `npm run lint` trong `frontend/` đều qua, mọi bài mở được trên trình duyệt và không có lỗi console.

| Giai đoạn | Nội dung | Tiêu chí hoàn thành |
|-----------|----------|---------------------|
| **1. MVP** ✅ | Tách frontend/backend, 6 bài, lưu tiến độ | Đã xong |
| **2. Tự nhập dữ liệu** ✅ | `?data=&target=` + ô nhập; chuyển sang PostgreSQL trong Docker | Đã xong |
| **2b. Giao diện React** ✅ | React + TS + Tailwind, giao diện và animation theo trang gốc | Đã xong |
| **3. Thêm bài** ✅ | Merge Sort, Quick Sort, Stack, Queue, đệ quy (dùng lại `view.type = 'bars'`) | Đã xong |
| **4. Đồ thị và cây** ✅ | `view.type = 'graph'`, BFS, DFS, duyệt cây | Đã xong |
| **5. Luyện tập** ✅ | Câu hỏi giữa các bước, `POST /api/answers` | Đã xong |
| **6. Deploy** (đang làm) | ✅ Dockerfile, connection pool (psycopg_pool), mật khẩu DB qua `POSTGRES_PASSWORD`. `render.yaml` cho Render (web Docker + Postgres, gói free). Còn: đẩy lên GitHub và tạo Blueprint trên Render | Có link công khai chạy được |
| **7. Quy hoạch động** ✅ | `view.type = 'grid'`, 4 bài nhóm "Quy hoạch động" | Đã xong |
| **8. Thêm bài đợt 1** ✅ | 7 bài dùng hình cột; Big-O vẽ lại theo kiểu bệ + khối | Đã xong |
| **9. Thêm bài đợt 2** ✅ | Danh sách liên kết (đơn, đảo ngược, nhanh–chậm), sắp xếp tô-pô, Dijkstra, Kruskal | Đã xong |
| **10. Thêm bài đợt 3** ✅ | Bảng băm (nối chuỗi, dò tuyến tính), heap, BST, trie; `tree_layout` dùng chung để vẽ cây | Đã xong |
| **11. Thêm bài đợt 4** ✅ | Quay lui (tập con, hoán vị, N quân hậu, mê cung), knapsack, LIS; ô bảng hiện được ký hiệu (Q, #) | Đã xong |
| **12. Thêm bài đợt 5** ✅ | Tham lam (chọn hoạt động, nhảy tới cuối mảng), thao tác bit (đếm bit 1, XOR), Prim, Bellman–Ford | Đã xong |
| **13+. Thêm bài các đợt sau** | Mỗi đợt một nhóm chủ đề, nội dung tự viết | Mỗi bài có test kết quả cuối |

## 4. Chạy thử
```
docker compose up -d                                       # PostgreSQL ở localhost:5434
pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload --port 8765   # API + bản build ở http://localhost:8765

cd frontend
npm install
npm run dev        # dev có hot reload ở http://localhost:5173 (chuyển /api sang 8765)
npm run build      # tạo frontend/dist để backend phục vụ
npm test; npm run typecheck; npm run lint

python -m pytest backend                                   # từ thư mục gốc

POSTGRES_PASSWORD=... docker compose --profile app up -d --build   # cả app trong Docker ở http://localhost:8766
```
