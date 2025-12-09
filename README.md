# GenAI Studio (Banana Project)

A full-stack web application designed for advanced image and text generation, utilizing **Google Gemini 3 Pro** and providing compatibility with **OpenAI** interfaces.

## 🚀 Key Features

*   **Multi-Provider Support**: Seamlessly switch between **Google Gemini** (Native) and **External OpenAI Provider**.
*   **Gemini 3 Pro Integration**:
    *   **Thinking Process**: Visualize the model's "Thinking Process" logs.
    *   **Google Search Grounding**: Enable real-world grounding for more accurate generations.
    *   **Multi-File Context**: Upload multiple images or files (PDF, Video, etc.) as reference context.
*   **Advanced Configuration**:
    *   **Safety Filters**: Granular control (`Off`, `Low`, `Default`, `Strict`).
    *   **Model Selection**: Toggle between `Gemini 3 Pro` (Quality) and `Gemini 2.5 Flash` (Speed).
    *   **Aspect Ratio & Resolution**: Full range of ratios (1:1, 16:9, 21:9) and resolutions (1K-4K).
    *   **Batch Generation**: Generate 1-4 images in a single request.
*   **OpenAI Compatible Endpoint**: Built-in `/v1/images/generations` endpoint to drop in as a replacement for DALL-E clients.

## 🛠 Prerequisites

*   **Python 3.10+** (managed by `uv`)
*   **Node.js 18+** (for frontend)
*   **Google API Key** or **Cloud Project ID**

## 📦 Installation

### 1. Backend Setup (FastAPI)

1.  Navigate to the project root:
    ```bash
    cd d:/rag/Banana
    ```

2.  Configure `.env` file:
    ```env
    # Google GenAI Credentials
    GOOGLE_API_KEY=your_gemini_api_key

    # (Optional) External OpenAI Provider
    OPENAI_API_KEY=your_openai_key
    OPENAI_BASE_URL=https://your-custom-openai-endpoint/v1
    ```

3.  Install and Run:
    ```bash
    uv run uvicorn backend.main:app --reload --port 8000
    ```

### 2. Frontend Setup (React + Vite)

1.  Navigate to frontend:
    ```bash
    cd frontend
    ```

2.  Install and Run:
    ```bash
    npm install
    npm run dev
    ```
    Access the UI at `http://localhost:5173`.

## 🖥 Usage Guide

1.  **Select Provider**: Choose "Google Gemini" for native features or "External OpenAI" for specific third-party models.
2.  **Upload Context**: Click "Select Files" to upload multiple reference images or documents.
3.  **Configure**:
    *   Open "Configuration & Controls".
    *   Set **Safety Filter** (e.g., "Block None").
    *   Enable **Thinking Process** to see how the model reasons.
    *   Enable **Search Grounding** for factual accuracy.
    *   Adjust **Image Count** and **Resolution**.
4.  **Generate**: Enter your prompt and click Generate.

## 📂 Project Structure

*   `backend/main.py`: Core FastAPI service with unified `/generate` endpoint logic.
*   `frontend/src/App.jsx`: React UI with advanced settings panel and state management.
*   `generated_images/`: Local storage for all generated artifacts.
*   `verify_genai_features.py`: Script to validate backend upgrades.
