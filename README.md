# 智能玩具导购机器人

一个面向商场与零售场景的视觉导购 Demo：用户上传玩具图片或描述需求，系统完成商品识别、图库匹配和个性化推荐，并通过 React 前端展示结果。

> 项目主线位于 [`toy-guide-react/`](toy-guide-react/)，根目录中的 `app.py`、`basic.py` 等文件保留为早期原型与实验记录。

## 项目亮点

- **视觉商品匹配**：使用 SigLIP 提取图像向量，与 Unitail-OCR 商品图库进行相似度检索。
- **前后端解耦**：React + Vite 前端通过 FastAPI HTTP API 调用识别、推荐、问答和导航能力。
- **可扩展导购流程**：商品属性筛选与可选的 DeepSeek 文案生成结合，支持从“识别”继续到“推荐”。
- **真实业务接口形态**：提供图片上传、商品目录、推荐问答和机器人导航任务等 API，便于后续接入门店系统或真实底盘。

## 功能

| 能力 | 说明 | 主要入口 |
| --- | --- | --- |
| 玩具识别 | 上传图片，返回最相似的商品候选及匹配分数 | `POST /api/vision/recognize` |
| 图片匹配 | 将查询图片与 Unitail-OCR gallery 做向量相似度检索 | `backend/recognition/` |
| 智能推荐 | 根据年龄、预算、兴趣等条件筛选商品，并生成导购建议 | `POST /api/recommend` |
| 导购问答 | 基于商品目录回答用户的玩具选购问题 | `POST /api/ask` |
| 前后端架构 | React 页面通过 API 与 FastAPI 服务通信 | `frontend/` + `backend/` |
| 导航演示 | 创建、查询、取消导航任务，当前默认使用 mock 模式 | `/api/navigation/*` |

## 核心流程

```mermaid
flowchart LR
    U[用户上传图片或输入需求] --> F[React 前端]
    F --> A[FastAPI API]
    A --> V[SigLIP 图像编码]
    V --> M[Unitail-OCR 商品图库匹配]
    M --> R[商品识别结果]
    A --> C[商品目录与属性筛选]
    C --> S[推荐结果与导购文案]
    A --> N[导航任务接口]
```

## 技术栈

- **前端**：React、TypeScript、Vite、Tailwind CSS、React Router
- **后端**：Python、FastAPI、Pydantic、Uvicorn
- **视觉模型**：SigLIP、PyTorch、Transformers、Pillow
- **数据与检索**：Unitail-OCR 示例数据、NumPy、Pandas
- **可选大模型服务**：DeepSeek API，用于生成中文导购文案与问答
- **测试**：Pytest；前端使用 TypeScript/Vite 构建检查

## 项目结构

```text
.
├── toy-guide-react/
│   ├── backend/
│   │   ├── main.py                    # FastAPI 应用与 API 路由
│   │   ├── recognition/               # SigLIP 编码与 Unitail 匹配
│   │   ├── data/                      # 商品目录、导航路由和演示数据
│   │   ├── scripts/                   # Unitail 数据准备、索引构建与评估
│   │   ├── services/                  # 导航服务
│   │   ├── clients/                   # 底盘客户端适配层
│   │   ├── tests/                     # 后端测试
│   │   └── requirements.txt
│   ├── frontend/
│   │   ├── src/pages/                 # 首页、识别、推荐、问答等页面
│   │   ├── src/components/            # 页面布局和复用组件
│   │   └── package.json
│   └── README.md                      # React + FastAPI 版本说明
├── data/                              # 根目录示例商品数据
├── .gitignore                         # 环境、缓存、权重和本地配置排除规则
└── README.md
```

## 快速开始

以下命令以 Windows PowerShell 为例。需要 Python 3.10+、Node.js 18+ 和 npm。

### 1. 启动后端

```powershell
cd toy-guide-react\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload --port 8000
```

### 2. 启动前端

在另一个终端执行：

```powershell
cd toy-guide-react\frontend
copy .env.example .env
npm install
npm run dev
```

访问：<http://localhost:5173>

## 配置说明

| 变量 | 必需 | 用途 |
| --- | --- | --- |
| `VITE_API_BASE_URL` | 是 | 前端访问 FastAPI 的地址，默认 `http://localhost:8000` |
| `SIGLIP_MODEL_PATH` | 视觉匹配时是 | 指向本地 SigLIP 模型目录；不设置时使用 `backend/models/siglip-base-patch16-224` |
| `DEEPSEEK_API_KEY` | 否 | 生成导购文案与问答；未配置时仍可使用目录筛选结果 |
| `NAVIGATION_MODE` | 否 | 默认 `mock`，可切换到真实底盘适配流程 |
| `CHASSIS_BASE_URL` | 否 | 真实底盘服务地址 |

## 模型与 Unitail-OCR 数据准备

模型权重和生成的向量索引不会提交到 GitHub。首次启用视觉匹配时，需要准备完整的本地 SigLIP 模型目录，其中包含 `model.safetensors` 及对应的配置、处理器文件。

默认目录：

```text
toy-guide-react/backend/models/siglip-base-patch16-224/
```

如果模型放在其他位置，可以设置：

```powershell
$env:SIGLIP_MODEL_PATH = "D:\models\siglip-base-patch16-224"
```

准备好模型和演示图库后，在 `backend` 目录生成 gallery 向量索引：

```powershell
python scripts/build_unitail_index.py
```

如果需要从原始 Unitail-OCR 压缩包重新准备演示数据：

```powershell
python scripts/prepare_unitail_demo.py <path-to-unitail-ocr.zip>
python scripts/build_unitail_index.py
```

请在公开展示或二次发布前确认 Unitail-OCR 数据、商品图片和模型权重的许可证及使用范围。

## 开发验证

后端测试：

```powershell
cd toy-guide-react\backend
pytest
```

前端构建检查：

```powershell
cd toy-guide-react\frontend
npm run build
```

## 当前状态与边界

- 图片匹配链路已经接入本地 SigLIP 与 Unitail-OCR 演示图库，但模型权重和 `gallery_index.npz` 需要在本地准备。
- 商品推荐基于示例商品目录的属性筛选；DeepSeek 生成能力通过环境变量按需启用。
- 导航能力默认使用 mock 客户端，真实底盘接入需要配置对应服务地址和适配逻辑。
- 当前仓库用于研究与工程演示，尚未提供线上部署配置、完整评测报告和自动化 CI。

## 公开展示建议

导师评审时可以按以下顺序演示：

1. 从前端“识别玩具”页面上传一张图片。
2. 展示 SigLIP 返回的候选商品、匹配分数和商品详情。
3. 使用年龄、预算或兴趣条件触发推荐接口。
4. 展示 FastAPI 文档：<http://localhost:8000/docs>。
5. 说明模型权重、数据授权和真实底盘接入是后续工程化工作。

## 开源说明

本仓库已通过 `.gitignore` 排除虚拟环境、`node_modules`、模型权重、缓存、日志和本地密钥。当前仓库尚未附带正式 `LICENSE` 文件；如果计划长期公开维护，建议补充许可证、贡献指南和数据来源说明。
