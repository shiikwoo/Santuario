import os
import math
from pathlib import Path
from PIL import Image

RAW_DIR = Path("raw_grids")
OUT_DIR = Path("assets")

# Dimensões finais otimizadas para GitHub Pages
TARGET_SIZES = {
    "chars": (256, 256),
    "cloths": (256, 256),
    "skills": (512, 288), # 16:9 compacto para banner de golpe
}

# Remove 3% de cada borda da célula para evitar linhas/vazamentos do grid
TRIM_MARGIN = 0.03

def process_grid(category: str, file_path: Path):
    ids = file_path.stem.split("__")
    count = len(ids)
    grid_side = int(math.isqrt(count))

    if grid_side * grid_side != count or grid_side not in (2, 3):
        print(f"[PULADO] {file_path.name}: esperado 4 (2x2) ou 9 (3x3) IDs, encontrado {count}.")
        return

    img = Image.open(file_path).convert("RGBA")
    w, h = img.size
    cell_w = w / grid_side
    cell_h = h / grid_side
    target_size = TARGET_SIZES.get(category, (256, 256))

    out_cat_dir = OUT_DIR / category
    out_cat_dir.mkdir(parents=True, exist_ok=True)

    for idx, asset_id in enumerate(ids):
        row = idx // grid_side
        col = idx % grid_side

        pad_x = cell_w * TRIM_MARGIN
        pad_y = cell_h * TRIM_MARGIN

        left = int(col * cell_w + pad_x)
        top = int(row * cell_h + pad_y)
        right = int((col + 1) * cell_w - pad_x)
        bottom = int((row + 1) * cell_h - pad_y)

        crop = img.crop((left, top, right, bottom))
        crop = crop.resize(target_size, Image.Resampling.LANCZOS)

        out_path = out_cat_dir / f"{asset_id.strip().lower()}.webp"
        crop.save(out_path, "WEBP", quality=85, method=6)
        print(f"[OK] {out_path}")

def main():
    for category in ("chars", "cloths", "skills"):
        cat_dir = RAW_DIR / category
        if not cat_dir.exists():
            continue
        for file_path in cat_dir.iterdir():
            if file_path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                process_grid(category, file_path)

if __name__ == "__main__":
    main()
