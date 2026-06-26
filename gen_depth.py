"""
gen_depth.py — 高品質深度圖生成（Python 版，品質優於瀏覽器內估算）

依賴：
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    pip install transformers pillow

用法：
    python gen_depth.py 你的照片.jpg
    # 輸出：你的照片_depth.png（存在同一目錄）
"""

import sys
from pathlib import Path
from PIL import Image


def generate_depth(img_path: str, out_path: str | None = None) -> str:
    try:
        from transformers import pipeline
    except ImportError:
        print(
            "\n[錯誤] 找不到 transformers 套件。\n"
            "請執行以下指令安裝（CPU-only，不需要 GPU）：\n\n"
            "    pip install torch --index-url https://download.pytorch.org/whl/cpu\n"
            "    pip install transformers pillow\n\n"
            "安裝後再次執行本程式。\n\n"
            "或直接使用瀏覽器版（viewer.html → 選擇照片 → AI 自動估算）。"
        )
        sys.exit(1)

    print("載入 Depth-Anything-V2-Small 模型（首次執行會下載約 100 MB）...")
    pipe = pipeline(
        task="depth-estimation",
        model="depth-anything/Depth-Anything-V2-Small-hf",
    )

    img = Image.open(img_path).convert("RGB")
    orig_w, orig_h = img.size
    print(f"估算深度中（{orig_w} × {orig_h}）...")

    result = pipe(img)
    depth: Image.Image = result["depth"]

    # 確保輸出尺寸與原圖一致
    if depth.size != (orig_w, orig_h):
        depth = depth.resize((orig_w, orig_h), Image.LANCZOS)

    if out_path is None:
        p = Path(img_path)
        out_path = str(p.parent / (p.stem + "_depth.png"))

    depth.save(out_path)
    print(f"\n完成！深度圖已儲存：{out_path}")
    print("在 viewer.html 選擇「分開載入」，分別選取照片和深度圖即可查看高品質 3D 效果。")
    return out_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法：python gen_depth.py <照片路徑>")
        print("範例：python gen_depth.py room.jpg")
        sys.exit(0)
    generate_depth(sys.argv[1])
