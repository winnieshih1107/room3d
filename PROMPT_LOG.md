# PROMPT_LOG — Room3D 開發過程紀錄

> 本文件記錄與 AI 協作建立此工具的完整 Prompt 對話摘要與技術決策。

---

## 2026-06-26

### Prompt 1 — 初始需求

**用戶：**
> 建議小工具，我要將平面照片轉成3D虛擬空間
> 參考 github：
> 1. 後端核心：EnfuseSurround 或 HorizonNet（sunghoonim/HorizonNet）
> 2. 前端渲染與互動：Pano-to-Mesh（tsengyushiang/pano-to-mesh）

**AI 回應與技術決策：**

指出關鍵限制：**HorizonNet 和 pano-to-mesh 僅支援 360° 全景照片**，一般手機拍的平面照片需要不同技術路線。

提出兩條路徑：
- 路線 A（普通照片）：ZoeDepth / MiDaS 深度估算 → Three.js 視差/位移效果
- 路線 B（360° 全景）：HorizonNet → pano-to-mesh → WebGL 環顧空間

---

### Prompt 2 — 確認照片類型

**用戶：**
> 普通手機照片 `C:\Users\admin\Downloads\cimg0628_orig.jpg`

**照片內容：** 旅館雙床房，有圖案壁紙、兩張床、冷氣、藝術畫作。

**技術決策：走路線 A（普通照片 + 深度估算）**

確認環境：
- `onnxruntime 1.27.0` ✓
- `numpy 2.4.3` ✓
- `PIL` ✓
- `torch` ✗（未安裝）

**選擇深度模型：** `depth-anything/Depth-Anything-V2-Small-hf`
- 可在瀏覽器內透過 `@huggingface/transformers`（transformers.js）執行
- 不需 Python torch，首次使用下載約 50 MB 後快取

---

### Prompt 3 — 建立工具

**AI 建立的檔案：**

1. **`viewer.html`**（第一版）
   - 使用 importmap 引入 Three.js + @huggingface/transformers
   - 支援照片拖曳 / 檔案選取
   - 瀏覽器內 AI 深度估算（WebGPU 優先，降級 WASM）
   - 視差模式（GLSL shader：UV 偏移 × 深度 × 滑鼠）
   - 3D 位移模式（PlaneGeometry 256×256 + DisplacementMap）
   - 手動載入深度圖（搭配 Python 高品質版本）

2. **`gen_depth.py`**
   - 使用 transformers + Depth-Anything-V2-Small-hf
   - 輸出 `原檔名_depth.png`
   - 含清楚的安裝說明

3. **`start.py`**
   - 啟動 Python `http.server` 在 port 8080
   - 自動開啟瀏覽器

**技術說明（視差 GLSL Shader）：**
```glsl
// 核心公式：
float relDepth = depth - focus;      // 相對焦點平面的深度差
vec2 offset = mouse * relDepth * strength;  // 偏移量
vec2 uv2 = clamp(vUv - offset, 0.001, 0.999);
// 近景（高 depth）偏移多 → 視覺上「浮出」
// 遠景（低 depth）偏移少 → 視覺上「退後」
```

---

### Prompt 4 — 新增「物件移動」功能

**用戶：**
> 裡面物件要可以移動，使用者可以任意移動物件位置

**技術決策：深度圖層切割 + DragControls**

問題分析：
- 真正的物件分割需要 SAM（Segment Anything Model），依賴較重
- 替代方案：以深度值為基準切割 5 個圖層（背景→前景）
- 每個圖層為獨立的 Three.js Mesh，可用 DragControls 拖移

**實作細節：**

```
深度範圍    圖層名稱    代表內容（此照片）
0.0 – 0.2   背景        遠角牆壁、天花板
0.2 – 0.4   遠景        花紋壁紙主體
0.4 – 0.6   中景        後方床鋪、床頭燈
0.6 – 0.8   近景        前方床鋪主體
0.8 – 1.0   前景        毛巾、最近景物件
```

圖層遮罩生成（Canvas 像素操作）：
```javascript
for (let i = 0; i < W * H; i++) {
    const d = depthData[i * 4] / 255;    // 深度值 0-1
    let alpha = 1;
    // Feathering：邊界 ±0.03 範圍內漸變透明
    if (d < minD) alpha = Math.max(0, 1 - (minD - d) / 0.03);
    if (d > maxD) alpha = Math.max(0, 1 - (d - maxD) / 0.03);
    imageData[i*4+3] = Math.round(alpha * 255);
}
```

**控制方案：**
- `DragControls`：左鍵拖移物件（XY 平面，Z 鎖定不變）
- `OrbitControls`：右鍵旋轉視角（dragstart 時暫停）
- 底部圖層面板：縮圖預覽 + 眼睛圖示顯示/隱藏 + 前後深度滑桿
- 重置按鈕：恢復所有圖層原始位置

**`viewer.html`（第二版）新增內容：**
- 第三個模式按鈕「物件移動」
- `buildLayerMeshes()` 非同步函式（點擊模式時才執行）
- `DragControls` import（動態，避免初始載入）
- 底部 `#layer-panel` UI（CSS + JS）
- 大圖優化：自動降採樣到 1200px 以內再做像素操作

---

## 架構總覽

```
使用者上傳照片
      │
      ▼
transformers.js (WebGPU/WASM)
Depth-Anything-V2-Small
      │
      ▼ grayscale depth map
      │
      ├─► 視差模式
      │   PlaneGeometry(1段) + ShaderMaterial
      │   GLSL: UV shift = mouse × (depth - focus) × strength
      │
      ├─► 3D 位移模式
      │   PlaneGeometry(256×256) + MeshStandardMaterial
      │   displacementMap = depth, OrbitControls
      │
      └─► 物件移動模式
          Canvas像素遮罩 → 5個 CanvasTexture
          5個 PlaneGeometry Mesh（不同Z位置）
          DragControls（XY）+ OrbitControls（旋轉）
```

---

## 已知限制與未來改進方向

| 限制 | 改進方向 |
|------|----------|
| 深度圖層切割依深度值，同深度的不同物件無法分離 | 整合 SAM（Segment Anything）做語意分割 |
| 移動物件後背景留下「洞」 | 背景 inpainting（如 LaMa 或 SD-Inpaint） |
| 物件移動時無地板碰撞偵測 | 根據透視估算地板平面，限制拖移軌跡 |
| 瀏覽器 WASM 版本深度品質較低 | 已提供 `gen_depth.py` Python 版作為替代 |
| viewer.html 需要 HTTP 伺服器（importmap 限制） | 打包為 Electron 桌面應用 |
