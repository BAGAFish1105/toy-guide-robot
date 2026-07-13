# 智能玩具导购机器人

智能玩具导购机器人是一个面向玩具识别与选购场景的开源项目，提供从图片识别、商品匹配到智能推荐的前后端应用示例。

## 技术栈

- 前端：React、Vite、TypeScript
- 后端：FastAPI、Python
- 视觉模型：SigLIP
- 商品匹配数据与流程：Unitail-OCR

## 功能

- **玩具识别**：上传玩具图片，识别可能对应的商品或类别。
- **图片匹配**：使用 SigLIP 图像向量与 Unitail-OCR 商品图库进行相似度匹配。
- **智能推荐**：根据识别结果、商品信息和用户需求返回推荐结果。
- **前后端架构**：React 前端通过 HTTP API 调用 FastAPI 后端，便于独立开发和部署。

## 项目结构

```text
.
├── toy-guide-react/
│   ├── frontend/       # React + Vite 前端
│   └── backend/        # FastAPI 后端、识别与匹配服务
├── data/               # 示例商品数据
├── app.py              # 原始原型代码
└── README.md
```

## 本地运行

### 1. 启动后端

```powershell
cd toy-guide-react\backend
copy .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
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

前端默认地址：`http://localhost:5173`

## 模型与数据说明

模型权重、虚拟环境、前端依赖、运行日志、缓存和本地配置不会提交到 Git。首次运行前，请按项目代码需要准备 SigLIP 权重，并通过 `SIGLIP_MODEL_PATH` 指向本地模型目录。

## 开源说明

本项目适合作为玩具识别、视觉商品匹配和智能导购应用的学习与二次开发基础。使用数据集、模型和商品图片时，请遵守对应的许可证与使用条款。
