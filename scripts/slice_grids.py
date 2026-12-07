import math
from pathlib import Path
from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "raw_grids"
OUT_DIR = BASE_DIR / "assets"

# Dimensões finais otimizadas para GitHub Pages
TARGET_SIZES = {
    "chars": (256, 256),
    "cloths": (256, 256),
    "skills": (512, 288),  # 16:9 compacto para banner de golpe
}

# Remove 3% de cada borda da célula para evitar linhas/vazamentos do grid
TRIM_MARGIN = 0.03


def process_grid(category: str, file_path: Path) -> int:
    ids = [part.strip().lower() for part in file_path.stem.split("__") if part.strip()]
    count = len(ids)
    grid_side = int(math.isqrt(count))

    if grid_side * grid_side != count or grid_side not in (2, 3):
        print(f"[PULADO] {file_path.name}: esperado 4 (2x2) ou 9 (3x3) IDs, encontrado {count}.")
        return 0

    target_size = TARGET_SIZES.get(category, (256, 256))
    out_cat_dir = OUT_DIR / category
    out_cat_dir.mkdir(parents=True, exist_ok=True)

    saved = 0
    with Image.open(file_path) as raw_im:
        im = raw_im.convert("RGBA")
        w, h = im.size
        cell_w = w / grid_side
        cell_h = h / grid_side

        for idx, asset_id in enumerate(ids):
            row = idx // grid_side
            col = idx % grid_side

            pad_x = cell_w * TRIM_MARGIN
            pad_y = cell_h * TRIM_MARGIN

            left = int(col * cell_w + pad_x)
            top = int(row * cell_h + pad_y)
            right = int((col + 1) * cell_w - pad_x)
            bottom = int((row + 1) * cell_h - pad_y)

            crop = im.crop((left, top, right, bottom))
            crop = crop.resize(target_size, Image.Resampling.LANCZOS)

            out_path = out_cat_dir / f"{asset_id}.webp"
            crop.save(out_path, "WEBP", quality=85, method=6)
            print(f"[OK] {out_path.relative_to(BASE_DIR)}")
            saved += 1

    return saved


def main():
    total_saved = 0
    for category in ("chars", "cloths", "skills"):
        cat_dir = RAW_DIR / category
        if not cat_dir.exists():
            print(f"[INFO] Pasta de entrada não encontrada: {cat_dir.relative_to(BASE_DIR)}")
            continue

        for file_path in sorted(cat_dir.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
                total_saved += process_grid(category, file_path)

    print(f"Fatiamento concluído. Total de WebPs gerados: {total_saved}")


if __name__ == "__main__":
    main()
