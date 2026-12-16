"""API của AlgoBước. Chạy: uvicorn backend.main:app --reload (từ thư mục gốc dự án)."""
import os
from contextlib import asynccontextmanager
from pathlib import Path
from uuid import UUID

from fastapi import FastAPI, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from psycopg_pool import ConnectionPool
from pydantic import BaseModel

from .lessons import BY_ID, LESSONS, add_quizzes

ROOT = Path(__file__).resolve().parent.parent
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://algo:algo@localhost:5434/algo")  # mặc định chỉ cho máy dev
pool: ConnectionPool | None = None


def db():
    """Mượn một kết nối từ pool; ra khỏi `with` thì commit (hoặc rollback nếu lỗi) và trả kết nối về pool."""
    return pool.connection()


@asynccontextmanager
async def lifespan(_):
    global pool
    pool = ConnectionPool(DATABASE_URL, min_size=1, max_size=10, open=True)
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS progress (
            user_id UUID NOT NULL,
            lesson_id TEXT NOT NULL,
            done_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            PRIMARY KEY (user_id, lesson_id))""")
        conn.execute("""CREATE TABLE IF NOT EXISTS answers (
            user_id UUID NOT NULL,
            lesson_id TEXT NOT NULL,
            step INT NOT NULL,
            correct BOOLEAN NOT NULL,
            answered_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            PRIMARY KEY (user_id, lesson_id, step))""")
    yield
    pool.close()


app = FastAPI(title="AlgoBước API", lifespan=lifespan)


@app.get("/api/lessons")
def list_lessons():
    return [{"id": l["id"], "group": l["group"], "title": l["title"]} for l in LESSONS]


MIN_LEN, MAX_LEN, MIN_VAL, MAX_VAL = 2, 20, 1, 99  # giá trị dương, nhỏ để vẽ cột được


def parse_data(raw: str) -> list[int]:
    try:
        nums = [int(x) for x in raw.split(",") if x.strip()]
    except ValueError:
        raise HTTPException(422, "Mảng chỉ được chứa số nguyên, cách nhau bởi dấu phẩy")
    if not MIN_LEN <= len(nums) <= MAX_LEN:
        raise HTTPException(422, f"Mảng cần từ {MIN_LEN} đến {MAX_LEN} phần tử")
    if not all(MIN_VAL <= n <= MAX_VAL for n in nums):
        raise HTTPException(422, f"Mỗi số phải từ {MIN_VAL} đến {MAX_VAL}")
    return nums


@app.get("/api/lessons/{lesson_id}")
def get_lesson(lesson_id: str, data: str | None = None, target: int | None = None):
    lesson = BY_ID.get(lesson_id)
    if not lesson:
        raise HTTPException(404, "Không có bài học này")
    args = dict(lesson["inputs"])
    if data is not None and "data" in args:
        args["data"] = parse_data(data)
    if target is not None and "target" in args:
        if not MIN_VAL <= target <= MAX_VAL:
            raise HTTPException(422, f"Giá trị cần tìm phải từ {MIN_VAL} đến {MAX_VAL}")
        args["target"] = target
    return {"id": lesson["id"], "group": lesson["group"], "title": lesson["title"],
            "tag": lesson["tag"], "code": lesson["code"], "inputs": args, "steps": add_quizzes(lesson_id, lesson["steps"](**args))}


# Người dùng ẩn danh: frontend tự tạo UUID và lưu trong localStorage.
@app.get("/api/progress/{user_id}")
def get_progress(user_id: UUID):
    with db() as conn:
        rows = conn.execute("SELECT lesson_id FROM progress WHERE user_id = %s ORDER BY done_at", (user_id,)).fetchall()
    return [r[0] for r in rows]


@app.put("/api/progress/{user_id}/{lesson_id}", status_code=204)
def mark_done(user_id: UUID, lesson_id: str):
    if lesson_id not in BY_ID:
        raise HTTPException(404, "Không có bài học này")
    with db() as conn:
        conn.execute("INSERT INTO progress (user_id, lesson_id) VALUES (%s, %s) ON CONFLICT DO NOTHING", (user_id, lesson_id))
    return Response(status_code=204)


class Answer(BaseModel):
    user_id: UUID
    lesson_id: str
    step: int
    answer: str
    data: str | None = None  # cùng dữ liệu người học đang dùng, để sinh lại đúng các bước
    target: int | None = None


@app.post("/api/answers")
def post_answer(a: Answer):
    steps = get_lesson(a.lesson_id, a.data, a.target)["steps"]
    if not 0 <= a.step < len(steps) or not steps[a.step]["quiz"]:
        raise HTTPException(422, "Bước này không có câu hỏi")
    expected = steps[a.step + 1]["title"]
    correct = a.answer == expected
    with db() as conn:
        # Chỉ lần trả lời đầu tiên được tính điểm.
        conn.execute("INSERT INTO answers (user_id, lesson_id, step, correct) VALUES (%s, %s, %s, %s) ON CONFLICT DO NOTHING",
                     (a.user_id, a.lesson_id, a.step, correct))
        right, total = conn.execute("SELECT count(*) FILTER (WHERE correct), count(*) FROM answers WHERE user_id = %s AND lesson_id = %s",
                                    (a.user_id, a.lesson_id)).fetchone()
    return {"correct": correct, "expected": expected, "score": {"correct": right, "total": total}}


# Phục vụ bản build của React (npm run build). Mount sau cùng để các route /api được ưu tiên.
app.mount("/", StaticFiles(directory=ROOT / "frontend" / "dist", html=True), name="frontend")
