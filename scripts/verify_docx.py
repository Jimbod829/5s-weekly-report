"""Quick verification of an unpacked DOCX directory or packed .docx file."""
import os
import re
import zipfile
import sys

def verify_docx(path):
    """Verify structure and print summary of a .docx file or unpacked directory."""
    if os.path.isdir(path):
        _verify_unpacked(path)
    else:
        _verify_packed(path)

def _verify_packed(docx_path):
    with zipfile.ZipFile(docx_path, 'r') as z:
        xml = z.read('word/document.xml').decode('utf-8')
        rels = z.read('word/_rels/document.xml.rels').decode('utf-8')
        media = [f for f in z.namelist() if 'media/' in f]
        _print_summary(xml, rels, media)

def _verify_unpacked(unpacked_dir):
    with open(os.path.join(unpacked_dir, 'word', 'document.xml'), 'r', encoding='utf-8') as f:
        xml = f.read()
    with open(os.path.join(unpacked_dir, 'word', '_rels', 'document.xml.rels'), 'r', encoding='utf-8') as f:
        rels = f.read()
    media_dir = os.path.join(unpacked_dir, 'word', 'media')
    media = []
    if os.path.exists(media_dir):
        media = ['media/' + f for f in os.listdir(media_dir)]
    _print_summary(xml, rels, media)

def _print_summary(xml, rels, media):
    """Print key content from document.xml and rels."""
    from collections import Counter

    # Find sections
    sections = re.findall(r'(?:二、清理整顿情况|三、|四、|5S管理周会|班后5分钟|设备检查和自主维护)', xml)
    print("=== Sections found ===")
    for s in sections:
        print(f"  [{s}]")

    # Extract all text
    texts = re.findall(r'<w:t[^>]*>([^<]+)</w:t>', xml)
    lines = []
    current = []
    for t in texts:
        if t.strip():
            current.append(t.strip())
        elif current:
            lines.append(''.join(current))
            current = []
    if current:
        lines.append(''.join(current))

    print(f"\n=== Text lines ({len(lines)}) ===")
    for i, line in enumerate(lines[:30]):  # first 30
        print(f"  {i}: [{line[:80]}]")

    # Image rIds
    rids_in_xml = set(re.findall(r'rId(\d+)', xml))
    print(f"\n=== Image mappings ===")
    for rid in sorted(rids_in_xml, key=int):
        m = re.search(r'Relationship Id="rId' + rid + r'"[^>]*>', rels)
        if m:
            t = re.search(r'Target="([^"]+)', m.group())
            print(f"  rId{rid} -> {t.group(1) if t else '?'}")

    # Media files
    print(f"\n=== Media files ({len(media)}) ===")
    for m in sorted(media):
        print(f"  {m}")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python verify_docx.py <docx_or_unpacked_dir>")
        sys.exit(1)
    verify_docx(sys.argv[1])
