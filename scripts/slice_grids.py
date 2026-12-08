import re
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "assets"

TARGET_SIZES = {
    "chars": (256, 256),
    "cloths": (256, 256),
    "skills": (512, 288),
}

# Remove 3% de cada borda do quadrante para eliminar as linhas pretas divisórias
TRIM_MARGIN = 0.03
VALID_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def clean_name(text: str) -> str:
    """Remove caracteres invisíveis (como zero-width space) e normaliza o texto."""
    return re.sub(r"[\u200b-\u200d\ufeff]", "", text).strip().lower()


def find_dir_resilient(parent: Path, target_name: str) -> Path | None:
    """Encontra uma subpasta mesmo que tenha caracteres invisíveis no nome."""
    if not parent.exists():
        return None
    for item in parent.iterdir():
        if item.is_dir() and clean_name(item.name) == target_name:
            return item
    return None


def slice_grid_2x2(category: str, file_path: Path) -> int:
    raw_stem = clean_name(file_path.stem)
    parts = [p.strip() for p in raw_stem.split("__") if p.strip()]

    # Se o nome tiver exatamente 4 partes separadas por __, usa elas.
    # Caso contrário, gera nomes seguros com _1 a _4 para não perder imagens.
    if len(parts) == 4:
        asset_ids = parts
    else:
        print(f"[AVISO] {file_path.name}: encontrado {len(parts)} nome(s) com '__'. Usando sufixos _1 a _4.")
        asset_ids = [f"{raw_stem}_{i + 1}" for i in range(4)]

    target_size = TARGET_SIZES.get(category, (256, 256))
    out_cat_dir = OUT_DIR / category
    out_cat_dir.mkdir(parents=True, exist_ok=True)

    saved = 0
    with Image.open(file_path) as raw_im:
        im = raw_im.convert("RGBA")
        w, h = im.size
        cell_w = w / 2
        cell_h = h / 2

        # Ordem: 0 = Sup. Esq | 1 = Sup. Dir | 2 = Inf. Esq | 3 = Inf. Dir
        for idx, asset_id in enumerate(asset_ids):
            row = idx // 2
            col = idx % 2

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
            print(f"[OK] {out_path.relative_to(REPO_ROOT)}")
            saved += 1

    return saved


def main():
    raw_root = find_dir_resilient(REPO_ROOT, "raw_grids")
    if not raw_root:
        print(f"[ERRO] Pasta 'raw_grids' não encontrada em {REPO_ROOT}.")
        print("Pastas encontradas na raiz:", [p.name for p in REPO_ROOT.iterdir() if p.is_dir()])
        return

    print(f"[INFO] Pasta de entrada localizada: {repr(raw_root.name)}")

    total_grids = 0
    total_saved = 0

    for category in ("chars", "cloths", "skills"):
        cat_dir = find_dir_resilient(raw_root, category)
        if not cat_dir:
            print(f"[INFO] Subpasta '{category}' não encontrada dentro de raw_grids.")
            continue

        for file_path in sorted(cat_dir.iterdir()):
            if file_path.is_file() and file_path.suffix.lower() in VALID_EXTS:
                total_grids += 1
                total_saved += slice_grid_2x2(category, file_path)

    print(f"Fatiamento concluído: {total_grids} grids processados -> {total_saved} imagens .webp geradas.")


if __name__ == "__main__":
    main()
