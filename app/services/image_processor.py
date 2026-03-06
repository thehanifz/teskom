# CATATAN: Module ini TIDAK digunakan oleh doc_renderer.py (dead code).
# doc_renderer.py punya implementasi _process() sendiri.
# Jika ingin refactor, gunakan module ini sebagai pengganti logika inline di doc_renderer.py.
import os
from PIL import Image
from docxtpl import InlineImage
from docx.shared import Mm
from app.config import (
    IMG_QUALITY,
    IMG_WIDTH_OT,
    IMG_WIDTH_SINGLE,
    IMG_WIDTH_BERT,
)

# Slot type → (max_px_width, word_mm_width)
SLOT_CONFIG = {
    "ot":     (1200, IMG_WIDTH_OT),      # kolom berdampingan O|T → 7 cm
    "single": (2000, IMG_WIDTH_SINGLE),  # 1 kolom terminating    → 14 cm
    "bert":   (2200, IMG_WIDTH_BERT),    # full width BERT        → 16 cm
}

def process_image(
    src_path: str,
    dest_path: str,
    slot_type: str,
    tpl
) -> InlineImage:
    """
    Resize + compress gambar, kembalikan InlineImage docxtpl.

    Args:
        src_path  : path file upload mentah
        dest_path : path output setelah diproses
        slot_type : "ot" | "single" | "bert"
        tpl       : DocxTemplate instance

    Returns:
        InlineImage siap pakai di context docxtpl
    """
    max_px, word_mm = SLOT_CONFIG.get(slot_type, SLOT_CONFIG["ot"])

    with Image.open(src_path) as img:
        # Convert ke RGB — handle PNG transparan, WEBP, Palette, CMYK, Grayscale
        if img.mode in ("RGBA", "LA"):
            background = Image.new("RGB", img.size, (255, 255, 255))
            img_rgba = img.convert("RGBA")
            background.paste(img_rgba, mask=img_rgba.split()[3])
            img = background
        elif img.mode == "P":
            # Palette image — cek apakah ada transparency
            if "transparency" in img.info:
                img_rgba = img.convert("RGBA")
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img_rgba, mask=img_rgba.split()[3])
                img = background
            else:
                img = img.convert("RGB")
        elif img.mode in ("CMYK", "L", "YCbCr", "LAB", "HSV"):
            img = img.convert("RGB")
        elif img.mode != "RGB":
            img = img.convert("RGB")

        # Resize — jaga aspect ratio, hanya scale down jika perlu
        w, h = img.size
        if w > max_px:
            ratio  = max_px / w
            new_w  = max_px
            new_h  = int(h * ratio)
            img = img.resize((new_w, new_h), Image.LANCZOS)

        # Simpan sebagai JPEG
        img.save(dest_path, format="JPEG", quality=IMG_QUALITY, optimize=True)

    return InlineImage(tpl, dest_path, width=Mm(word_mm))


async def save_upload_and_process(
    upload_file,
    filename: str,
    tmp_dir: str,
    slot_type: str,
    tpl
) -> InlineImage:
    """
    Terima UploadFile FastAPI → simpan raw → proses → kembalikan InlineImage.
    """
    raw_path  = os.path.join(tmp_dir, f"raw_{filename}")
    proc_path = os.path.join(tmp_dir, f"proc_{filename}.jpg")

    # Simpan file upload mentah
    content = await upload_file.read()
    with open(raw_path, "wb") as f:
        f.write(content)

    # Proses resize & compress
    inline = process_image(raw_path, proc_path, slot_type, tpl)

    # Hapus file raw, simpan ruang
    os.remove(raw_path)

    return inline
