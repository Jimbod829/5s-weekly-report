# 5S 周报自动化工具

热电部电气二 5S 管理周报（.docx）的自动化编辑工具集。

## 功能

- 解包/打包 .docx 文件进行底层 XML 编辑
- 整理整顿项的新增、删除、板块迁移
- 自查问题表的批量替换
- 整改照片的替换与管理（支持 HEIC 转换）
- 下周计划表的更新
- 文档结构验证

## 文件结构

```
5s-weekly-report/
├── SKILL.md              # WorkBuddy 技能描述文件
├── README.md             # 本文件
└── scripts/
    ├── unpack_docx.py    # 解包 .docx → 目录
    ├── pack_docx.py      # 打包目录 → .docx
    ├── verify_docx.py    # 验证文档结构
    └── heic_to_jpg.py    # HEIC → JPG 转换
```

## 快速开始

### 安装依赖

```bash
pip install pillow pillow-heif
```

### 编辑周报

```bash
# 1. 解包
python scripts/unpack_docx.py 周报.docx unpacked/

# 2. 编辑 word/document.xml 和 word/_rels/document.xml.rels
# 3. 添加/替换 word/media/ 中的图片

# 4. 验证
python scripts/verify_docx.py unpacked/

# 5. 打包
python scripts/pack_docx.py unpacked/ 新周报.docx
```

## 环境要求

- Python 3.8+
- 外部依赖：Pillow, pillow-heif（HEIC 转换时需要）
