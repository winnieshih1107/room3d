# Room3D — 照片 → 3D 虛擬空間

用一張普通室內照片，透過 AI 深度估算，在瀏覽器內建立可互動的 3D 虛擬空間。

![demo](https://raw.githubusercontent.com/winnieshih1107/room3d/main/screenshot.png)

## 功能

| 模式 | 操作 | 說明 |
|------|------|------|
| **視差模式** | 移動滑鼠 | 近景/遠景不同速移動，產生立體景深感 |
| **3D 位移** | 拖曳旋轉 / 滾輪縮放 | 以深度圖驅動 256×256 頂點網格，可繞行觀看 |
| **物件移動** | 左鍵拖移 / 右鍵旋轉 | 深度圖自動切出 5 個圖層（背景→前景），每層可拖到任意位置 |

## 使用方式

### 快速啟動（一鍵）

```bash
python start.py
```

會自動啟動本機 HTTP 伺服器並開啟瀏覽器。

### 手動

```bash
python -m http.server 8080
# 開啟 http://localhost:8080/viewer.html
```

> **注意：** `viewer.html` 必須透過 HTTP 伺服器開啟（importmap 在 `file://` 下不支援）

### 操作步驟

1. 開啟後點「**選擇照片**」或直接拖曳一張室內 JPG/PNG
2. AI 自動估算深度（首次下載模型約 50 MB，之後快取在本機）
3. 選擇模式：**視差** / **3D 位移** / **物件移動**
4. 物件移動模式：點底部圖層面板選取圖層，拖移至任意位置

---

## 安裝需求

```
Python 3.8+   ← 用於啟動本機伺服器（內建）
Chrome 113+   ← 支援 WebGPU 加速深度估算（較舊版本自動降為 WASM）
```

不需安裝 Node.js 或任何前端套件。

---

## 高品質深度圖（Python 版）

瀏覽器內估算使用 WASM，品質可接受但略低於 Python 直接推理。  
若已安裝 PyTorch，可用 `gen_depth.py` 生成更精細的深度圖：

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install transformers pillow

python gen_depth.py 你的照片.jpg
# 輸出：你的照片_depth.png
```

生成後在 `viewer.html` 選「**分開載入**」，分別選取照片與深度圖即可享受高品質效果。

---

## 技術架構

```
照片 (JPG/PNG)
    │
    ▼
Depth-Anything-V2-Small          ← AI 深度估算
(transformers.js / HuggingFace)
    │
    ▼ depth map (grayscale PNG)
    │
    ├─► [視差模式]  GLSL Shader — UV 偏移 × 深度 × 滑鼠位移
    │
    ├─► [3D 位移]  Three.js PlaneGeometry(256×256) + DisplacementMap
    │
    └─► [物件移動]  Canvas 像素遮罩 → 5 個 Three.js Mesh
                   Three.js DragControls 拖移
```

### 使用的開源套件

| 套件 | 版本 | 用途 |
|------|------|------|
| [@huggingface/transformers](https://github.com/huggingface/transformers.js) | 3.3.3 | 瀏覽器內 AI 深度估算 |
| [Three.js](https://threejs.org/) | 0.160.0 | 3D 場景渲染、位移網格、拖移控制 |
| [depth-anything/Depth-Anything-V2-Small-hf](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf) | — | 深度估算模型 |

---

## 檔案結構

```
room3d/
├── viewer.html     ← 主要工具（單一 HTML 檔，完全自含）
├── gen_depth.py    ← Python 高品質深度圖生成
├── start.py        ← 一鍵啟動本機伺服器
└── PROMPT_LOG.md   ← 開發過程 Prompt 紀錄
```

---

## 授權

MIT License — 個人與學術用途自由使用。
