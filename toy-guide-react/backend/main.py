import os
import io
import json
from pathlib import Path
from typing import Literal

import pandas as pd
from dotenv import load_dotenv
from PIL import Image, UnidentifiedImageError
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from openai import OpenAI
from pydantic import BaseModel

from recognition.matcher import UnitailMatcher
from clients.chassis_client import ChassisError
from models.navigation import CreateNavigationTaskRequest, NavigationActionResponse, NavigationHealth, NavigationTask
from services.navigation_service import NavigationService


load_dotenv()

app = FastAPI(title="Toy Guide API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CATALOG_PATH = Path(__file__).parent / "data" / "mock_toy_catalog.csv"
UNITAIL_DATA_PATH = Path(__file__).parent / "data" / "unitail_demo"
UNITAIL_CATALOG_PATH = UNITAIL_DATA_PATH / "catalog.json"
UNITAIL_INDEX_PATH = UNITAIL_DATA_PATH / "gallery_index.npz"
MAX_IMAGE_BYTES = 10 * 1024 * 1024
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP", "BMP"}
vision_matcher = UnitailMatcher(UNITAIL_DATA_PATH)
navigation_service = NavigationService(Path(__file__).parent / "data" / "navigation_routes.json")

UNITAIL_DATA_PATH.mkdir(parents=True, exist_ok=True)
app.mount("/unitail-data", StaticFiles(directory=UNITAIL_DATA_PATH), name="unitail-data")


def load_catalog() -> pd.DataFrame:
    if not CATALOG_PATH.exists():
        raise FileNotFoundError(f"Catalog not found: {CATALOG_PATH}")

    df = pd.read_csv(CATALOG_PATH, encoding="utf-8-sig")
    for column in ["age_min", "age_max", "price_min", "price_max"]:
        df[column] = df[column].astype(int)
    return df


catalog = load_catalog()


class Message(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str


class RecommendRequest(BaseModel):
    child_age: int
    max_budget: int
    purpose: str = ""
    categories: list[str] = []


class AskRequest(BaseModel):
    question: str
    history: list[Message] = []


class RecognizeRequest(BaseModel):
    mock_product_id: str


def rows_to_records(df: pd.DataFrame) -> list[dict]:
    records = df.fillna("").to_dict(orient="records")
    for record in records:
        area = str(record.get("shelf_area", "")).strip()
        prefix = area[:1].upper()
        record["shelf_id"] = f"shelf_{prefix}01" if prefix in "ABCDEFGHIJ" else None
    return records


def get_toy_or_404(product_id: str) -> dict:
    matched = catalog[catalog["product_id"] == product_id]
    if len(matched) == 0:
        raise HTTPException(status_code=404, detail="Toy not found")
    return rows_to_records(matched)[0]


def call_deepseek(messages: list[dict]) -> tuple[str, str | None]:
    api_key = os.getenv("DEEPSEEK_API_KEY")
    if not api_key:
        return "", "DEEPSEEK_API_KEY is not configured."

    try:
        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        response = client.chat.completions.create(
            model="deepseek-v4-flash",
            messages=messages,
        )
        return response.choices[0].message.content or "", None
    except Exception as exc:
        return "", str(exc)


def toy_context(df: pd.DataFrame, limit: int = 8) -> str:
    lines = []
    for _, toy in df.head(limit).iterrows():
        lines.append(
            f"""
商品ID：{toy['product_id']}
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
兴趣标签：{toy['interests']}
能力培养：{toy['ability_focus']}
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
玩法说明：{toy['demo_script']}
"""
        )
    return "\n".join(lines)


def match_related_toys(question: str, history: list[Message] | None = None, limit: int = 8) -> pd.DataFrame:
    history_text = "\n".join(message.content for message in (history or [])[-6:])
    search_text = f"{question}\n{history_text}"

    keywords = [
        "恐龙", "积木", "磁力片", "小车", "工程车", "科学", "实验", "绘画",
        "娃娃", "机器人", "音乐", "拼图", "户外", "遥控", "毛绒", "篮球",
        "跳绳", "魔方", "电路", "天文", "火山", "考古", "生日", "亲子",
        "益智", "男孩", "女孩", "安全", "便宜", "货架",
    ]
    hit_keywords = [word for word in keywords if word in search_text]
    matched = catalog.copy()

    if hit_keywords:
        condition = pd.Series(False, index=matched.index)
        for word in hit_keywords:
            condition = (
                condition
                | matched["toy_name"].str.contains(word, na=False, regex=False)
                | matched["category"].str.contains(word, na=False, regex=False)
                | matched["sub_category"].str.contains(word, na=False, regex=False)
                | matched["interests"].str.contains(word, na=False, regex=False)
                | matched["tags"].str.contains(word, na=False, regex=False)
                | matched["selling_points"].str.contains(word, na=False, regex=False)
            )
        matched = matched[condition]

    if len(matched) == 0:
        matched = catalog.head(limit)

    return matched.head(limit)


@app.get("/api/toys")
def get_toys():
    return {"toys": rows_to_records(catalog)}


@app.get("/api/toys/{product_id}")
def get_toy(product_id: str):
    return {"toy": get_toy_or_404(product_id)}


@app.get("/api/hot-toys")
def get_hot_toys():
    return {"toys": rows_to_records(catalog.head(8))}


@app.post("/api/recommend")
def recommend(payload: RecommendRequest):
    result = catalog[
        (catalog["age_min"] <= payload.child_age)
        & (catalog["age_max"] >= payload.child_age)
        & (catalog["price_min"] <= payload.max_budget)
    ]

    if payload.categories:
        result = result[result["category"].isin(payload.categories)]

    result = result.head(6)
    user_need = f"""
孩子年龄：{payload.child_age} 岁
最高预算：{payload.max_budget} 元
购买用途：{payload.purpose or "未指定"}
分类选择：{", ".join(payload.categories) if payload.categories else "不限"}
"""

    if len(result) == 0:
        return {"toys": [], "guide_text": "暂时没有完全匹配的玩具，可以放宽预算、分类或年龄条件。"}

    top_toys = result.head(3)
    top_names = [str(name) for name in top_toys["toy_name"].tolist()]
    other_count = max(len(result) - 1, 0)
    ranked_names = "、".join(top_names)

    answer, error = call_deepseek(
        [
            {"role": "system", "content": "你是一个专业、亲切、可信的中文玩具导购机器人。"},
            {
                "role": "user",
                "content": f"""
用户需求：
{user_need}

候选玩具：
{toy_context(result, 6)}

请严格使用下面的口语化句式输出为一个自然段，不要使用冒号、编号或换行，也不要添加开场白、价格、年龄、安全提示、货架位置、分隔线或综合建议：
我最推荐<第一名玩具名称>，因为<只用一句话简短说明第一名为什么适合，不超过45个汉字>。另外还有{other_count}款玩具也很合适，比如{ranked_names}等。

只能基于候选玩具回答，前三名的名称和顺序必须与上面给出的内容完全一致，总字数控制在100字以内。
""",
            },
        ]
    )

    first_toy = top_toys.iloc[0]
    short_reason = str(first_toy["selling_points"]).strip()[:45].rstrip("，。；; ") + "。"
    fallback = (
        f"我最推荐{top_names[0]}，因为{short_reason}"
        f"另外还有{other_count}款玩具也很合适，比如{ranked_names}等。"
    )
    return {"toys": rows_to_records(result), "guide_text": answer or fallback, "error": error}


@app.post("/api/ask")
def ask(payload: AskRequest):
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is required")

    related = match_related_toys(question, payload.history, 8)
    history_text = "\n".join(f"{item.role}：{item.content}" for item in payload.history[-6:])
    related_names = [str(name) for name in related.head(3)["toy_name"].tolist()]
    top_name = related_names[0] if related_names else "合适的玩具"
    other_count = max(len(related) - 1, 0)
    example_names = "、".join(related_names[1:]) or top_name
    answer, error = call_deepseek(
        [
            {"role": "system", "content": "你是一个可以连续对话的中文玩具导购机器人。"},
            {
                "role": "user",
                "content": f"""
最近对话：
{history_text or "暂无历史对话"}

用户当前问题：
{question}

相关玩具信息：
{toy_context(related, 8)}

请只基于相关玩具回答，并严格遵守以下规则：
1. 如果用户在询问推荐、选购或“有什么合适的玩具”，只输出一个简短自然段，不要使用列表、Markdown、标题、冒号、换行、开场白或结尾追问。
2. 推荐类问题使用这种口语化句式：我最推荐{top_name}，因为……。另外还有{other_count}款玩具也很合适，比如{example_names}等。
3. 推荐理由只说一个最重要的特点，不超过35个汉字；整段不超过100个汉字。
4. 不要逐款介绍，不要主动展开年龄、价格、货架位置或安全提示，除非用户明确询问这些信息。
5. 非推荐类问题直接简短回答，总字数不超过100个汉字。
""",
            },
        ]
    )

    fallback = f"我最推荐{top_name}。另外还有{other_count}款玩具也很合适，比如{example_names}等。"
    return {"answer": answer or fallback, "related_toys": rows_to_records(related.head(3)), "error": error}


@app.post("/api/recognize")
def recognize(payload: RecognizeRequest):
    toy = get_toy_or_404(payload.mock_product_id)
    answer, error = call_deepseek(
        [
            {"role": "system", "content": "你是商场里的智能玩具导购机器人。"},
            {
                "role": "user",
                "content": f"""
摄像头模拟识别到了这款玩具：
{toy_context(pd.DataFrame([toy]), 1)}

请生成一段亲切的现场识别讲解，包含适龄、能力培养、玩法亮点、安全提示和货架位置。
""",
            },
        ]
    )
    fallback = f"识别成功：{toy['toy_name']}。这款玩具适合 {toy['age_min']} - {toy['age_max']} 岁儿童，位置在 {toy['shelf_area']}。"
    return {"toy": toy, "intro_text": answer or fallback, "error": error}


def load_unitail_catalog() -> list[dict]:
    if not UNITAIL_CATALOG_PATH.is_file():
        return []
    try:
        return json.loads(UNITAIL_CATALOG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []


def navigation_error(exc: ChassisError) -> HTTPException:
    return HTTPException(
        status_code=exc.status_code,
        detail={"success": False, "message": str(exc), "error_code": exc.code},
    )


@app.post("/api/navigation/tasks", response_model=NavigationActionResponse)
async def create_navigation_task(payload: CreateNavigationTaskRequest):
    get_toy_or_404(payload.product_id)
    try:
        task = await navigation_service.create(payload.product_id, payload.shelf_id)
    except KeyError:
        raise HTTPException(
            status_code=404,
            detail={"success": False, "message": f"未配置货架 {payload.shelf_id} 的导航路线", "error_code": "SHELF_NOT_FOUND"},
        ) from None
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail={"success": False, "message": str(exc), "error_code": "ROUTES_UNAVAILABLE"}) from exc
    except ChassisError as exc:
        raise navigation_error(exc) from exc
    return NavigationActionResponse(success=True, task_id=task.task_id, status=task.status, message=task.message)


@app.get("/api/navigation/tasks/{task_id}", response_model=NavigationTask)
async def get_navigation_task(task_id: str):
    try:
        task = await navigation_service.get(task_id)
    except ChassisError as exc:
        raise navigation_error(exc) from exc
    if task is None:
        raise HTTPException(status_code=404, detail={"success": False, "message": "导航任务不存在", "error_code": "TASK_NOT_FOUND"})
    return task


@app.post("/api/navigation/tasks/{task_id}/cancel", response_model=NavigationActionResponse)
async def cancel_navigation_task(task_id: str):
    try:
        task = await navigation_service.cancel(task_id)
    except ChassisError as exc:
        raise navigation_error(exc) from exc
    if task is None:
        raise HTTPException(status_code=404, detail={"success": False, "message": "导航任务不存在", "error_code": "TASK_NOT_FOUND"})
    return NavigationActionResponse(success=True, task_id=task.task_id, status=task.status, message=task.message)


@app.post("/api/navigation/emergency-stop", response_model=NavigationActionResponse)
async def emergency_stop():
    try:
        affected = await navigation_service.emergency_stop()
    except ChassisError as exc:
        raise navigation_error(exc) from exc
    return NavigationActionResponse(success=True, status="emergency_stopped", message=f"紧急停止已执行，影响 {len(affected)} 个任务")


@app.get("/api/navigation/health", response_model=NavigationHealth)
async def navigation_health():
    try:
        return await navigation_service.health()
    except ChassisError as exc:
        raise navigation_error(exc) from exc


@app.get("/api/vision/status")
def vision_status():
    unitail_catalog = load_unitail_catalog()
    index_exists = UNITAIL_INDEX_PATH.is_file()
    return {
        "ready": bool(unitail_catalog) and index_exists,
        "backend": "siglip",
        "class_count": len(unitail_catalog),
        "index_exists": index_exists,
    }


@app.get("/api/vision/samples")
def vision_samples():
    samples = []
    for item in load_unitail_catalog():
        if item.get("query_files"):
            samples.append({
                "label": str(item["label"]),
                "name": item["name"],
                "image_url": f"/unitail-data/{item['query_files'][0]}",
            })
        if len(samples) == 12:
            break
    return {"samples": samples}


@app.post("/api/vision/recognize")
async def recognize_image(image: UploadFile = File(...)):
    if not vision_matcher.ready:
        raise HTTPException(status_code=503, detail="Unitail SigLIP index is not ready")
    content = await image.read(MAX_IMAGE_BYTES + 1)
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image must not exceed 10 MB")
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded image is empty")
    try:
        with Image.open(io.BytesIO(content)) as uploaded:
            uploaded.verify()
        with Image.open(io.BytesIO(content)) as uploaded:
            if uploaded.format not in ALLOWED_IMAGE_FORMATS:
                raise HTTPException(status_code=415, detail="Supported formats: JPEG, PNG, WebP, BMP")
            rgb_image = uploaded.convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(status_code=415, detail="Invalid or unsupported image") from None
    try:
        return vision_matcher.match(rgb_image, top_k=3)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
