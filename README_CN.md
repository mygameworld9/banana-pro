# GenAI Studio (Banana Project)

GenAI Studio 是一个全栈 Web 应用程序，专为利用 **Google Gemini 3 Pro** 模型进行高级图像和文本生成而设计，并完全兼容 **OpenAI** 接口。

## 🚀 核心功能

*   **多服务商支持 (Multi-Provider)**: 无缝切换 **Google Gemini** (原生) 和 **外部 OpenAI 服务商** (自定义代理)。
*   **Gemini 3 Pro 深度集成**:
    *   **思考过程可视 (Thinking Process)**: 查看模型的推理链路和“思考日志”。
    *   **联网搜索 (Grounding)**: 开启 Google 搜索以基于实时信息生成内容。
    *   **多文件上下文**: 支持同时上传多张参考图片或文件 (PDF, 视频等)。
*   **高级配置**:
    *   **安全过滤**: 自由调节安全等级 (`关闭`, `低`, `默认`, `严格`)。
    *   **模型切换**: 选择 `Gemini 3 Pro` (高质量) 或 `Gemini 2.5 Flash` (高速度)。
    *   **尺寸与比例**: 支持 1K-4K 分辨率，以及 1:1, 16:9, 21:9 等多种比例。
    *   **批量生成**: 单次请求生成 1-4 张图片。
*   **OpenAI 兼容接口**: 内置 `/v1/images/generations` 接口，可直接替代 DALL-E 客户端。

## 🛠 环境要求

*   **Python 3.10+** (推荐使用 `uv` 管理)
*   **Node.js 18+** (前端运行)
*   **Google API Key** 或 **Google Cloud Project ID**

## 📦 安装指南

### 1. 后端设置 (FastAPI)

1.  进入项目根目录:
    ```bash
    cd d:/rag/Banana
    ```

2.  配置 `.env` 文件:
    ```env
    # Google GenAI 凭证
    GOOGLE_API_KEY=your_gemini_api_key

    # (可选) 外部 OpenAI 服务商配置
    OPENAI_API_KEY=your_openai_key
    OPENAI_BASE_URL=https://your-custom-openai-endpoint/v1
    ```

3.  安装依赖并启动:
    ```bash
    uv run uvicorn backend.main:app --reload --port 8000
    ```

### 2. 前端设置 (React + Vite)

1.  进入前端目录:
    ```bash
    cd frontend
    ```

2.  安装依赖并启动:
    ```bash
    npm install
    npm run dev
    ```
    访问地址: `http://localhost:5173`.

## 🖥 使用指南

1.  **选择服务商**: 选择 "Google Gemini" 使用原生功能，或 "External OpenAI" 使用第三方模型。
2.  **上传素材**: 点击 "Select Files" 上传参考图片或文档。
3.  **高级配置**:
    *   展开 "Configuration & Controls" 面板。
    *   设置 **Safety Filter (安全过滤)** (例如 "Block None")。
    *   开启 **Thinking Process** 查看推理过程。
    *   开启 **Search Grounding** 增强真实性。
    *   调整 **生成数量** 和 **分辨率**。
4.  **生成**: 输入提示词并点击生成。

## 📂 项目结构

*   `backend/main.py`: 核心 FastAPI 服务，包含统一的 `/generate` 逻辑。
*   `frontend/src/App.jsx`: React 前端，包含全新的高级设置面板和状态管理。
*   `generated_images/`: 本地存储生成结果的目录。
*   `verify_genai_features.py`: 后端功能验证脚本。
