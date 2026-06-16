"""Unpack a .docx file into a directory for editing."""
import zipfile
import os
import sys

def unpack_docx(docx_path, out_dir):
    """Extract all contents of a .docx to out_dir."""
    os.makedirs(out_dir, exist_ok=True)
    with zipfile.ZipFile(docx_path, 'r') as z:
        z.extractall(out_dir)
    # List media files
    media_dir = os.path.join(out_dir, 'word', 'media')
    if os.path.exists(media_dir):
        for f in sorted(os.listdir(media_dir)):
            fp = os.path.join(media_dir, f)
            print(f"  media/{f} ({os.path.getsize(fp):,} bytes)")
    print(f"Unpacked to: {out_dir}")

if __name__ == '__main__':
    docx_path = sys.argv[1]
    out_dir = sys.argv[2] if len(sys.argv) > 2 else 'unpacked'
    unpack_docx(docx_path, out_dir)
