# 智能玩具导购机器人 React 版

这是从原 Streamlit 项目迁移出的 React + FastAPI 版本。原根目录 `app.py` 保留不动。

## 启动后端

```powershell
cd toy-guide-react\backend
copy .env.example .env
# 在 .env 中填写 DEEPSEEK_API_KEY
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## 启动前端

```powershell
cd toy-guide-react\frontend
copy .env.example .env
npm install
npm run dev
```

访问：

```text
http://localhost:5173
```

## 当前 placeholder

- 玩具识别仍是模拟识别，不接真实视觉模型。
- 摄像头区域是占位入口，不展示已拍摄图片预览。
- 商品图片使用图标和占位卡片。
- 发送到手机使用二维码占位块。
- 呼叫店员是演示流程，未接入真实门店系统。
