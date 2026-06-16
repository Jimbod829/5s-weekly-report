"""Convert HEIC images to JPEG for DOCX embedding."""
from PIL import Image
import pillow_heif
import os
import sys

pillow_heif.register_heif_opener()

def convert_heic(src, dst=None, quality=95):
    """Convert a HEIC file to JPEG. If dst is omitted, replaces .heic with .jpg."""
    if dst is None:
        dst = os.path.splitext(src)[0] + '.jpg'
    img = Image.open(src)
    img.save(dst, 'JPEG', quality=quality)
    size = os.path.getsize(dst)
    print(f"{os.path.basename(src)} -> {os.path.basename(dst)} ({img.size[0]}x{img.size[1]}, {size:,} bytes)")
    return dst

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python heic_to_jpg.py <file.heic> [output.jpg]")
        sys.exit(1)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) > 2 else None
    convert_heic(src, dst)
