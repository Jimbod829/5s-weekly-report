"""Pack an unpacked directory back into a .docx file."""
import zipfile
import os
import sys

def pack_docx(src_dir, dest_path):
    """Compress src_dir back into a .docx file at dest_path."""
    with zipfile.ZipFile(dest_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(src_dir):
            for f in files:
                fp = os.path.join(root, f)
                arcname = os.path.relpath(fp, src_dir)
                # Normalize path separators for ZIP
                arcname = arcname.replace('\\', '/')
                z.write(fp, arcname)
    size = os.path.getsize(dest_path)
    print(f"Packed: {size:,} bytes -> {dest_path}")

if __name__ == '__main__':
    src_dir = sys.argv[1]
    dest = sys.argv[2]
    pack_docx(src_dir, dest)
