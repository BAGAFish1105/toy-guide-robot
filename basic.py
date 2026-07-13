import os
from pathlib import Path
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI


# ========== 基础设置 ==========
load_dotenv()

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

st.set_page_config(
    page_title="智能玩具导购机器人",
    page_icon="🧸",
    layout="wide"
)


# ========== 读取玩具知识库 ==========
@st.cache_data
def load_catalog():
    catalog_path = Path("data/mock_toy_catalog.csv")

    if not catalog_path.exists():
        return None

    df = pd.read_csv(catalog_path, encoding="utf-8-sig")

    df["age_min"] = df["age_min"].astype(int)
    df["age_max"] = df["age_max"].astype(int)
    df["price_min"] = df["price_min"].astype(int)
    df["price_max"] = df["price_max"].astype(int)

    return df


catalog = load_catalog()

if catalog is None:
    st.error("没有找到知识库文件：data/mock_toy_catalog.csv")
    st.stop()


# ========== 页面状态 ==========
if "mode" not in st.session_state:
    st.session_state.mode = "首页"

if "filtered_result" not in st.session_state:
    st.session_state.filtered_result = None

if "guide_text" not in st.session_state:
    st.session_state.guide_text = ""

if "selected_demo_toy_id" not in st.session_state:
    st.session_state.selected_demo_toy_id = None

if "previous_mode" not in st.session_state:
    st.session_state.previous_mode = "首页"

if "selected_detail_toy_id" not in st.session_state:
    st.session_state.selected_detail_toy_id = None

if "recognized_toy_id" not in st.session_state:
    st.session_state.recognized_toy_id = None

if "recognition_status" not in st.session_state:
    st.session_state.recognition_status = "未开始"

if "voice_status" not in st.session_state:
    st.session_state.voice_status = "待机中"

if "voice_question" not in st.session_state:
    st.session_state.voice_question = ""

if "voice_answer" not in st.session_state:
    st.session_state.voice_answer = ""

if "qa_messages" not in st.session_state:
    st.session_state.qa_messages = []

def get_toy_icon(category):
    icon_map = {
        "积木拼搭": "🧱",
        "益智认知": "🧩",
        "科学探索": "🔬",
        "艺术手工": "🎨",
        "车辆模型": "🚗",
        "毛绒陪伴": "🧸",
        "角色扮演": "🏠",
        "音乐玩具": "🎹",
        "运动户外": "🏀",
        "智能科技": "🤖",
    }

    return icon_map.get(category, "🎁")
# ========== 工具函数 ==========
def go_to_detail_page(toy):
    st.session_state.previous_mode = st.session_state.mode
    st.session_state.selected_detail_toy_id = toy["product_id"]
    st.session_state.mode = "商品详情"
    st.rerun()

def show_toy_card(toy):
    icon = get_toy_icon(toy["category"])

    img_col, info_col = st.columns([0.8, 1.6])

    with img_col:
        st.markdown(
            f"""
            <div style="
                border: 1px solid #e5e7eb;
                border-radius: 16px;
                padding: 24px;
                text-align: center;
                background: #f8fafc;
                min-height: 220px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
            ">
                <div style="font-size: 72px;">{icon}</div>
                <div style="font-size: 16px; font-weight: 600; margin-top: 12px;">
                    商品图片占位
                </div>
                <div style="font-size: 13px; color: #64748b; margin-top: 6px;">
                    后续可替换为真实商品图
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with info_col:
        st.markdown(f"### {toy['toy_name']}")
        st.write(f"**分类：** {toy['category']} / {toy['sub_category']}")
        st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
        st.write(f"**价格范围：** {toy['price_min']} - {toy['price_max']} 元")
        st.write(f"**能力培养：** {toy['ability_focus']}")
        st.write(f"**推荐理由：** {toy['selling_points']}")
        st.write(f"**安全提示：** {toy['safety_notes']}")
        st.write(f"**货架位置：** {toy['shelf_area']}")

    st.markdown("---")

    if st.button(
        "🎬 查看玩法演示",
        key=f"demo_{toy['product_id']}_{st.session_state.mode}"
    ):
        st.session_state.previous_mode = st.session_state.mode
        st.session_state.selected_demo_toy_id = toy["product_id"]
        st.session_state.mode = "玩法演示"
        st.rerun()
def generate_guide_response(user_need, candidate_toys):
    toy_text_list = []

    for _, toy in candidate_toys.iterrows():
        toy_text = f"""
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
兴趣标签：{toy['interests']}
能力培养：{toy['ability_focus']}
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
现场演示话术：{toy['demo_script']}
"""
        toy_text_list.append(toy_text)

    toys_text = "\n".join(toy_text_list)

    prompt = f"""
你是商场里的智能玩具导购机器人。

用户需求：
{user_need}

下面是系统从玩具清单中筛选出的候选玩具。
你只能基于这些候选玩具进行讲解，不能编造新玩具、品牌、库存或精确价格。

候选玩具：
{toys_text}

请生成一段自然的现场导购回答：
1. 先确认用户需求。
2. 推荐 2-3 个最合适的玩具。
3. 说明为什么适合。
4. 提醒安全注意事项。
5. 告诉用户货架位置。
6. 语气亲切、简洁，像商场导购机器人。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个专业、亲切、可信的中文玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content


def answer_question_by_catalog(question):
    # 简单关键词匹配：先找和问题相关的玩具
    result = catalog.copy()

    matched = result[
        result["toy_name"].str.contains(question, na=False) |
        result["category"].str.contains(question, na=False) |
        result["sub_category"].str.contains(question, na=False) |
        result["interests"].str.contains(question, na=False) |
        result["tags"].str.contains(question, na=False)
    ]

    # 如果直接匹配不到，就给模型前 8 个代表商品做参考
    if len(matched) == 0:
        matched = catalog.head(8)

    context_list = []
    for _, toy in matched.head(6).iterrows():
        context_list.append(
            f"""
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
"""
        )

    context = "\n".join(context_list)

    prompt = f"""
你是智能玩具导购机器人。请只基于下面玩具清单信息回答用户问题。

用户问题：
{question}

相关玩具信息：
{context}

回答要求：
1. 不要编造清单外商品。
2. 如果信息不足，就说需要工作人员进一步确认。
3. 回答要简洁、自然，适合现场导购。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个基于商品清单回答问题的玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content

def answer_question_by_catalog_with_history(question, qa_messages):
    # 取最近几轮对话，帮助模型理解“这个、那个、哪个”等追问
    history_text_list = []

    for msg in qa_messages[-6:]:
        if msg["role"] == "user":
            history_text_list.append(f"用户：{msg['content']}")
        elif msg["role"] == "assistant":
            history_text_list.append(f"机器人：{msg['content']}")

    history_text = "\n".join(history_text_list)

    # 简单从当前问题 + 历史对话里找关键词
    search_text = question + "\n" + history_text

    common_keywords = [
        "恐龙", "积木", "小车", "工程车", "科学", "实验", "绘画", "娃娃",
        "机器人", "音乐", "拼图", "户外", "遥控", "毛绒", "篮球", "跳绳",
        "魔方", "电路", "天文", "火山", "考古", "安全", "便宜", "生日",
        "亲子", "益智", "男孩", "女孩"
    ]

    hit_keywords = []
    for kw in common_keywords:
        if kw in search_text:
            hit_keywords.append(kw)

    matched = catalog.copy()

    if hit_keywords:
        condition = False

        for kw in hit_keywords:
            condition = (
                condition |
                matched["toy_name"].str.contains(kw, na=False) |
                matched["category"].str.contains(kw, na=False) |
                matched["sub_category"].str.contains(kw, na=False) |
                matched["interests"].str.contains(kw, na=False) |
                matched["tags"].str.contains(kw, na=False) |
                matched["selling_points"].str.contains(kw, na=False)
            )

        matched = matched[condition]

    # 如果没有匹配到，就给一些代表商品作为参考
    if len(matched) == 0:
        matched = catalog.head(10)

    context_list = []

    for _, toy in matched.head(8).iterrows():
        context_list.append(
            f"""
玩具名称：{toy['toy_name']}
分类：{toy['category']} / {toy['sub_category']}
适合年龄：{toy['age_min']} - {toy['age_max']} 岁
价格范围：{toy['price_min']} - {toy['price_max']} 元
兴趣标签：{toy['interests']}
能力培养：{toy['ability_focus']}
卖点：{toy['selling_points']}
安全提示：{toy['safety_notes']}
货架位置：{toy['shelf_area']}
"""
        )

    context = "\n".join(context_list)

    prompt = f"""
你是智能玩具导购机器人。请基于玩具清单和最近对话，连续回答用户问题。

最近对话：
{history_text if history_text else "暂无历史对话"}

用户当前问题：
{question}

相关玩具信息：
{context}

回答要求：
1. 如果用户说“这个、那个、哪个”，要结合最近对话理解。
2. 只能基于相关玩具信息回答，不要编造清单外商品。
3. 如果信息不足，就说需要工作人员进一步确认。
4. 回答要自然、简洁，适合商场现场导购。
5. 如果涉及购买或查找，要告诉用户货架位置。
"""

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {
                "role": "system",
                "content": "你是一个可以连续对话的中文玩具导购机器人。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response.choices[0].message.content

# ========== 左侧主菜单 ==========
st.sidebar.header("功能入口")

st.sidebar.write(f"当前功能：**{st.session_state.mode}**")

if st.sidebar.button("🏠 首页", use_container_width=True):
    st.session_state.mode = "首页"
    st.rerun()

if st.sidebar.button("🔍 识别玩具", use_container_width=True):
    st.session_state.mode = "识别玩具"
    st.rerun()

if st.sidebar.button("🎁 帮我选玩具", use_container_width=True):
    st.session_state.mode = "选购玩具"
    st.rerun()

if st.sidebar.button("💬 问机器人", use_container_width=True):
    st.session_state.mode = "提问咨询"
    st.rerun()

if st.sidebar.button("🔥 热门玩具", use_container_width=True):
    st.session_state.mode = "热门玩具"
    st.rerun()


# ========== 首页 ==========
if st.session_state.mode == "首页":
    st.markdown(
        """
        <div style="
            padding: 34px 28px;
            border-radius: 24px;
            background: linear-gradient(135deg, #fff7ed 0%, #eff6ff 100%);
            border: 1px solid #e5e7eb;
            margin-bottom: 24px;
        ">
            <div style="font-size: 42px; font-weight: 900; margin-bottom: 10px;">
                🧸 您好，我是智能玩具导购机器人
            </div>
            <div style="font-size: 20px; color: #475569; line-height: 1.8;">
                我可以帮您识别玩具、挑选礼物、解答玩法和安全问题，也可以带您找到货架位置。
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("## 请选择您想使用的功能")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown(
            """
            <div style="
                border: 1px solid #e5e7eb;
                border-radius: 20px;
                padding: 24px;
                background: #ffffff;
                min-height: 180px;
            ">
                <div style="font-size: 36px;">🎁</div>
                <div style="font-size: 24px; font-weight: 800; margin-top: 8px;">
                    帮我选玩具
                </div>
                <div style="font-size: 15px; color: #64748b; line-height: 1.7; margin-top: 8px;">
                    根据孩子年龄、预算、兴趣、购买用途，推荐合适的玩具。
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("进入：帮我选玩具", use_container_width=True):
            st.session_state.mode = "选购玩具"
            st.rerun()

    with col2:
        st.markdown(
            """
            <div style="
                border: 1px solid #e5e7eb;
                border-radius: 20px;
                padding: 24px;
                background: #ffffff;
                min-height: 180px;
            ">
                <div style="font-size: 36px;">🔍</div>
                <div style="font-size: 24px; font-weight: 800; margin-top: 8px;">
                    识别玩具
                </div>
                <div style="font-size: 15px; color: #64748b; line-height: 1.7; margin-top: 8px;">
                    通过摄像头拍摄玩具，展示识别结果、商品详情和货架引导。
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("进入：识别玩具", use_container_width=True):
            st.session_state.mode = "识别玩具"
            st.rerun()

    col3, col4 = st.columns(2)

    with col3:
        st.markdown(
            """
            <div style="
                border: 1px solid #e5e7eb;
                border-radius: 20px;
                padding: 24px;
                background: #ffffff;
                min-height: 180px;
                margin-top: 18px;
            ">
                <div style="font-size: 36px;">💬</div>
                <div style="font-size: 24px; font-weight: 800; margin-top: 8px;">
                    问机器人
                </div>
                <div style="font-size: 15px; color: #64748b; line-height: 1.7; margin-top: 8px;">
                    可以连续提问玩具玩法、适龄、安全性、价格范围和货架位置。
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("进入：问机器人", use_container_width=True):
            st.session_state.mode = "提问咨询"
            st.rerun()

    with col4:
        st.markdown(
            """
            <div style="
                border: 1px solid #e5e7eb;
                border-radius: 20px;
                padding: 24px;
                background: #ffffff;
                min-height: 180px;
                margin-top: 18px;
            ">
                <div style="font-size: 36px;">🔥</div>
                <div style="font-size: 24px; font-weight: 800; margin-top: 8px;">
                    热门玩具
                </div>
                <div style="font-size: 15px; color: #64748b; line-height: 1.7; margin-top: 8px;">
                    快速查看当前热门推荐玩具，适合不知道买什么时浏览。
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        if st.button("进入：热门玩具", use_container_width=True):
            st.session_state.mode = "热门玩具"
            st.rerun()

    st.divider()

    st.markdown("## 机器人可以做什么？")

    info_col1, info_col2, info_col3 = st.columns(3)

    with info_col1:
        st.success("✅ 基于玩具清单推荐商品")

    with info_col2:
        st.success("✅ 展示商品详情、玩法和安全提示")

    with info_col3:
        st.success("✅ 引导用户找到对应货架")

# ========== 热门玩具 ==========
elif st.session_state.mode == "热门玩具":
    st.subheader("🔥 热门玩具")

    st.write("这里展示适合作为礼物、亲子互动和日常购买的热门玩具。")

    # 当前没有真实销量数据，先用“生日礼物”场景模拟热门玩具
    popular_toys = catalog[
        catalog["purchase_scenarios"].str.contains("生日礼物", na=False)
    ].head(8)

    if len(popular_toys) == 0:
        st.warning("暂时没有热门玩具数据。")
    else:
        st.write(f"当前展示 **{len(popular_toys)}** 个热门推荐玩具。")

        for index, toy in popular_toys.iterrows():
            with st.expander(f"🔥 {toy['toy_name']}", expanded=False):
                st.write(f"**分类：** {toy['category']} / {toy['sub_category']}")
                st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
                st.write(f"**价格范围：** {toy['price_min']} - {toy['price_max']} 元")
                st.write(f"**推荐理由：** {toy['selling_points']}")

                if st.button(
                    "查看商品详情",
                    key=f"popular_detail_{toy['product_id']}",
                    use_container_width=True
                ):
                    go_to_detail_page(toy)
# ========== 商品详情页 ==========
elif st.session_state.mode == "商品详情":
    st.subheader("📦 商品详情")

    toy_id = st.session_state.selected_detail_toy_id

    if toy_id is None:
        st.warning("还没有选择商品。")

        if st.button("返回首页"):
            st.session_state.mode = "首页"
            st.rerun()

    else:
        toy_data = catalog[catalog["product_id"] == toy_id]

        if len(toy_data) == 0:
            st.error("没有找到该商品信息。")

            if st.button("返回首页"):
                st.session_state.mode = "首页"
                st.rerun()

        else:
            toy = toy_data.iloc[0]

            st.markdown(f"## {toy['toy_name']}")

            show_toy_card(toy)

            st.divider()

            detail_col1, detail_col2 = st.columns(2)

            with detail_col1:
                if st.button("🎬 查看玩法演示", use_container_width=True, key=f"detail_demo_{toy['product_id']}"):
                    st.session_state.previous_mode = "商品详情"
                    st.session_state.selected_demo_toy_id = toy["product_id"]
                    st.session_state.mode = "玩法演示"
                    st.rerun()

            with detail_col2:
                if st.button("返回上一页", use_container_width=True, key=f"detail_back_{toy['product_id']}"):
                    st.session_state.mode = st.session_state.previous_mode
                    st.rerun()

# ========== 玩法演示页面 ==========
elif st.session_state.mode == "玩法演示":
    st.subheader("🎬 玩法演示")

    toy_id = st.session_state.selected_demo_toy_id

    if toy_id is None:
        st.warning("还没有选择要演示的玩具。")

        if st.button("返回首页"):
            st.session_state.mode = "首页"
            st.rerun()

    else:
        toy_data = catalog[catalog["product_id"] == toy_id]

        if len(toy_data) == 0:
            st.error("没有找到该玩具的演示信息。")

            if st.button("返回首页"):
                st.session_state.mode = "首页"
                st.rerun()

        else:
            toy = toy_data.iloc[0]

            top_col1, top_col2 = st.columns([1, 1.3])

            with top_col1:
                icon = get_toy_icon(toy["category"])

                st.markdown(
                    f"""
                    <div style="
                        border: 1px solid #e5e7eb;
                        border-radius: 18px;
                        padding: 36px;
                        text-align: center;
                        background: #f8fafc;
                        min-height: 260px;
                        display: flex;
                        flex-direction: column;
                        justify-content: center;
                        align-items: center;
                    ">
                        <div style="font-size: 96px;">{icon}</div>
                        <div style="font-size: 18px; font-weight: 700; margin-top: 12px;">
                            {toy['toy_name']}
                        </div>
                        <div style="font-size: 14px; color: #64748b; margin-top: 6px;">
                            商品演示占位图
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with top_col2:
                st.markdown(f"## {toy['toy_name']}")
                st.write(f"**分类：** {toy['category']} / {toy['sub_category']}")
                st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
                st.write(f"**能力培养：** {toy['ability_focus']}")
                st.write(f"**货架位置：** {toy['shelf_area']}")

            st.divider()

            st.markdown("## ▶️ 图文玩法演示")

            st.info("当前版本暂无真实商品视频，先使用图文讲解替代。后续可替换为商品短视频或 3D 展示。")

            st.markdown(
                f"""
                <div style="
                    border: 1px solid #fed7aa;
                    border-radius: 18px;
                    padding: 22px;
                    background: #fff7ed;
                    margin-top: 12px;
                ">
                    <div style="font-size: 18px; font-weight: 800; margin-bottom: 10px;">
                        现场演示建议
                    </div>
                    <div style="font-size: 16px; line-height: 1.9;">
                        {toy['demo_script']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown("## 🛒 购买与货架引导")
            st.success(f"如果您想找这款商品，可以前往：{toy['shelf_area']}")

            back_col1, back_col2 = st.columns([1, 1])

            with back_col1:
                if st.button("返回上一页"):
                    st.session_state.mode = st.session_state.previous_mode
                    st.rerun()

            with back_col2:
                if st.button("返回首页"):
                    st.session_state.mode = "首页"
                    st.rerun()

# ========== 模块一：识别玩具 ==========
elif st.session_state.mode == "识别玩具":
    st.subheader("🔍 玩具识别")

    st.write("请将玩具放到摄像头前，拍照后系统会显示识别结果。")

    camera_col, result_col = st.columns([1, 1.2])

    with camera_col:
        st.markdown("## 📷 摄像头识别入口")

        camera_image = st.camera_input("请拍摄玩具照片")

        if camera_image is None:
            st.info("等待拍摄玩具照片。")

            if st.session_state.recognition_status == "识别成功":
                st.success("已存在上一次识别结果，可在右侧查看。")
        else:
            st.image(camera_image, caption="已拍摄的玩具照片", use_container_width=True)

            st.markdown("### 当前识别状态")
            st.write("状态：**等待确认模拟结果**")

            st.warning("当前演示版本暂未接入真实视觉模型，下面使用下拉框模拟识别结果。")

            simulated_toy_name = st.selectbox(
                "模拟识别结果",
                catalog["toy_name"].tolist(),
                key="simulated_toy_name"
            )

            confirm_col, fail_col = st.columns(2)

            with confirm_col:
                confirm_button = st.button("确认识别结果", key="confirm_recognition", use_container_width=True)

            with fail_col:
                fail_button = st.button("模拟识别失败", key="fail_recognition", use_container_width=True)

            if confirm_button:
                toy = catalog[catalog["toy_name"] == simulated_toy_name].iloc[0]

                st.session_state.recognized_toy_id = toy["product_id"]
                st.session_state.recognition_status = "识别成功"

                st.success(f"已确认识别结果：{toy['toy_name']}")

            if fail_button:
                st.session_state.recognized_toy_id = None
                st.session_state.recognition_status = "识别失败"

                st.warning("已模拟识别失败。")

    with result_col:
        st.markdown("## 🧾 识别结果")

        if st.session_state.recognition_status == "未开始":
            st.info("请先在左侧拍摄玩具照片。")

        elif st.session_state.recognition_status == "识别失败":
            st.error("没有识别到明确玩具，请调整角度或重新拍摄。")

            st.write("可能原因：")
            st.write("- 玩具没有完全出现在画面中")
            st.write("- 光线过暗或反光明显")
            st.write("- 玩具和背景太接近")
            st.write("- 当前商品暂未录入识别库")

            retry_col, home_col = st.columns(2)

            with retry_col:
                if st.button("重新识别", key="retry_after_fail", use_container_width=True):
                    st.session_state.recognized_toy_id = None
                    st.session_state.recognition_status = "未开始"
                    st.rerun()

            with home_col:
                if st.button("返回首页", key="back_home_after_fail", use_container_width=True):
                    st.session_state.recognized_toy_id = None
                    st.session_state.recognition_status = "未开始"
                    st.session_state.mode = "首页"
                    st.rerun()
                    
        elif st.session_state.recognition_status == "识别成功":
            toy_id = st.session_state.recognized_toy_id
            toy_data = catalog[catalog["product_id"] == toy_id]

            if len(toy_data) == 0:
                st.error("没有找到该玩具的信息。")
            else:
                toy = toy_data.iloc[0]

                st.success(f"识别成功：{toy['toy_name']}")

                st.markdown("## 商品详情")
                st.write(f"**商品名称：** {toy['toy_name']}")
                st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
                st.write(f"**推荐理由：** {toy['selling_points']}")
                st.write(f"**货架位置：** {toy['shelf_area']}")

                if st.button("进入商品详情页", key=f"recognized_detail_{toy['product_id']}", use_container_width=True):
                    go_to_detail_page(toy)

                st.markdown("## 🛒 货架引导")
                st.success(f"这款商品位于：{toy['shelf_area']}")

                st.markdown("## 🤖 机器人讲解")
                st.write(f"这个是 **{toy['toy_name']}**。")
                st.write(toy["selling_points"])
                st.warning(toy["safety_notes"])

                if st.button("重新识别", key="reset_recognition"):
                    st.session_state.recognized_toy_id = None
                    st.session_state.recognition_status = "未开始"
                    st.rerun()

        else:
            st.info("请在左侧确认识别结果。")

# ========== 模块二：选购玩具 ==========
elif st.session_state.mode == "选购玩具":
    st.subheader("🎁 选购玩具")

    left_col, right_col = st.columns([1, 1.3])

    with left_col:
        st.markdown("## 需求询问")

        child_age = st.slider(
            "孩子年龄",
            min_value=0,
            max_value=12,
            value=5,
            step=1
        )

        max_budget = st.slider(
            "最高预算 / 元",
            min_value=20,
            max_value=500,
            value=150,
            step=10
        )

        purpose = st.selectbox(
            "购买用途",
            ["生日礼物", "益智学习", "亲子互动", "日常玩具", "节日礼物", "户外活动"]
        )

        all_categories = sorted(catalog["category"].unique().tolist())

        selected_categories = st.multiselect(
            "玩具分类",
            all_categories,
            default=[]
        )

        interest_keyword = st.text_input(
            "兴趣关键词",
            placeholder="例如：恐龙、积木、小车、科学实验"
        )

        gender_preference = st.radio(
            "偏好",
            ["不限", "偏男孩", "偏女孩"]
        )

        filter_button = st.button("生成推荐结果")

    with right_col:
        st.markdown("## 推荐结果")

        if filter_button:
            result = catalog.copy()

            # 年龄筛选
            result = result[
                (result["age_min"] <= child_age) &
                (result["age_max"] >= child_age)
            ]

            # 预算筛选
            result = result[result["price_min"] <= max_budget]

            # 分类筛选
            if selected_categories:
                result = result[result["category"].isin(selected_categories)]

            # 兴趣关键词筛选
            if interest_keyword.strip():
                keyword = interest_keyword.strip()
                result = result[
                    result["interests"].str.contains(keyword, na=False) |
                    result["tags"].str.contains(keyword, na=False) |
                    result["toy_name"].str.contains(keyword, na=False)
                ]

            # 性别偏好筛选
            if gender_preference != "不限":
                result = result[
                    (result["gender_preference"] == gender_preference) |
                    (result["gender_preference"] == "不限")
                ]

            # 保存筛选结果
            st.session_state.filtered_result = result
            st.session_state.guide_text = ""

            # 如果筛选到商品，自动生成导购讲解
            if len(result) > 0:
                user_need = f"""
孩子年龄：{child_age} 岁
最高预算：{max_budget} 元
购买用途：{purpose}
分类选择：{', '.join(selected_categories) if selected_categories else '不限'}
兴趣关键词：{interest_keyword if interest_keyword else '未指定'}
偏好：{gender_preference}
"""

                with st.spinner("正在生成智能导购讲解..."):
                    try:
                        guide_text = generate_guide_response(
                            user_need=user_need,
                            candidate_toys=result.head(3)
                        )
                        st.session_state.guide_text = guide_text

                    except Exception as e:
                        st.session_state.guide_text = ""
                        st.error("智能导购讲解生成失败，请检查 DeepSeek API Key、网络或余额。")
                        st.write(e)

        result = st.session_state.filtered_result

        if result is None:
            st.info("请先填写左侧需求，然后点击“生成推荐结果”。")

        elif len(result) == 0:
            st.warning("暂时没有完全匹配的玩具，可以放宽预算、分类或兴趣关键词。")

        else:
            st.write(f"共找到 **{len(result)}** 个符合条件的玩具。")

            # 先显示 AI 导购讲解
            if st.session_state.guide_text:
                st.markdown("## 🤖 智能导购讲解")
                st.markdown(st.session_state.guide_text)
                st.divider()

            # 再显示商品候选
            st.markdown("## 📦 推荐商品详情")

            for _, toy in result.head(3).iterrows():
                with st.expander(f"{toy['toy_name']}", expanded=True):
                    st.write(f"**分类：** {toy['category']} / {toy['sub_category']}")
                    st.write(f"**适合年龄：** {toy['age_min']} - {toy['age_max']} 岁")
                    st.write(f"**价格范围：** {toy['price_min']} - {toy['price_max']} 元")
                    st.write(f"**推荐理由：** {toy['selling_points']}")
                    st.write(f"**货架位置：** {toy['shelf_area']}")

                    if st.button(
                        "查看商品详情",
                        key=f"recommend_detail_{toy['product_id']}",
                        use_container_width=True
                    ):
                        go_to_detail_page(toy)
# ========== 模块三：提问咨询 ==========
elif st.session_state.mode == "提问咨询":
    st.subheader("💬 提问咨询")

    st.write("你可以连续询问：这个玩具适合几岁？哪个更安全？哪个更便宜？货架在哪里？")

    input_col, chat_col = st.columns([1, 1.5])

    # ========== 左侧：输入区 ==========
    with input_col:
        st.markdown("## 🎤 语音提问")

        status = st.session_state.voice_status

        if status == "待机中":
            st.info("状态：待机中。点击下方按钮开始语音提问。")
        elif status == "正在聆听":
            st.warning("状态：正在聆听，请说出你的问题。")
        elif status == "识别中":
            st.warning("状态：正在识别语音内容。")
        elif status == "回答中":
            st.warning("状态：正在生成回答。")
        elif status == "回答完成":
            st.success("状态：回答完成。")
        elif status == "听不清":
            st.error("状态：没有听清楚，请重试。")

        if st.button("🎤 开始语音提问", use_container_width=True):
            st.session_state.voice_status = "正在聆听"
            st.rerun()

        if st.session_state.voice_status == "正在聆听":
            voice_text = st.text_input(
                "模拟语音识别内容",
                placeholder="例如：有没有适合5岁孩子的恐龙玩具？",
                key="voice_text_input"
            )

            voice_btn_col1, voice_btn_col2 = st.columns(2)

            with voice_btn_col1:
                if st.button("识别完成并回答", use_container_width=True):
                    if not voice_text.strip():
                        st.session_state.voice_status = "听不清"
                        st.rerun()
                    else:
                        question = voice_text.strip()

                        st.session_state.voice_status = "回答中"

                        st.session_state.qa_messages.append({
                            "role": "user",
                            "content": question
                        })

                        with st.spinner("正在生成回答..."):
                            answer = answer_question_by_catalog_with_history(
                                question,
                                st.session_state.qa_messages
                            )

                        st.session_state.qa_messages.append({
                            "role": "assistant",
                            "content": answer
                        })

                        st.session_state.voice_status = "回答完成"
                        st.rerun()

            with voice_btn_col2:
                if st.button("听不清，重新提问", use_container_width=True):
                    st.session_state.voice_status = "听不清"
                    st.rerun()

        st.divider()

        st.markdown("## ⌨️ 文字提问")

        with st.form("text_qa_form", clear_on_submit=True):
            text_question = st.text_input(
                "请输入你的问题",
                placeholder="例如：那哪个更安全？哪个更适合作为生日礼物？"
            )

            submitted = st.form_submit_button("发送问题", use_container_width=True)

        if submitted:
            if not text_question.strip():
                st.warning("请先输入问题。")
            else:
                question = text_question.strip()

                st.session_state.voice_status = "回答中"

                st.session_state.qa_messages.append({
                    "role": "user",
                    "content": question
                })

                with st.spinner("正在回答..."):
                    answer = answer_question_by_catalog_with_history(
                        question,
                        st.session_state.qa_messages
                    )

                st.session_state.qa_messages.append({
                    "role": "assistant",
                    "content": answer
                })

                st.session_state.voice_status = "回答完成"
                st.rerun()

        st.divider()

        if st.button("清空对话", use_container_width=True):
            st.session_state.voice_status = "待机中"
            st.session_state.qa_messages = []
            st.rerun()

    # ========== 右侧：对话展示区 ==========
    with chat_col:
        st.markdown("## 🖥️ 连续对话窗口")

        if len(st.session_state.qa_messages) == 0:
            st.info("对话内容会显示在这里。你可以先问：有没有适合5岁孩子的恐龙玩具？")
        else:
            for msg in st.session_state.qa_messages:
                if msg["role"] == "user":
                    with st.chat_message("user"):
                        st.markdown(msg["content"])
                elif msg["role"] == "assistant":
                    with st.chat_message("assistant"):
                        st.markdown(msg["content"])