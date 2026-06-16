---
name: 5s-weekly-report
description: 热电部电气二5S管理周报（.docx）的编辑与更新流程。当用户需要修改5S周报内容时触发——包括更新日期、替换自查问题表、调整下周计划、增删现场整理整顿项（配整改前/后照片）、替换各小节照片、移动板块内容等。适用于涉及 热电部电气二5s管理周报*.docx 文件的任何编辑任务。
agent_created: true
---

# 5S 周报编辑技能

## 概述

本技能用于编辑热电部电气二 5S 管理周报（.docx 文件）。核心工作流：**解包 DOCX → 编辑 XML → 更新资源 → 重新打包**。

周报默认输出到 `E:/5S/周报/`，命名格式为 `热电部电气二5s管理周报YYYYMMDD.docx`。

**完成后不要发送邮件**，直接将 DOCX 交付给用户即可。

---

## 工作流程

### 1. 解包 DOCX

```bash
python scripts/unpack_docx.py "E:/5S/周报/热电部电气二5s管理周报20260610.docx" unpacked_weekly
```

解包后关键文件：
| 文件 | 用途 |
|------|------|
| `word/document.xml` | 文档正文（主要编辑目标） |
| `word/_rels/document.xml.rels` | 图片 rId → 文件映射 |
| `word/media/` | 所有嵌入图片 |

### 2. 编辑 document.xml

**基础规则**：
- 用 Python 字符串操作 + 正则编辑 XML，**禁止**使用 lxml/ElementTree（会破坏命名空间）
- 用 `xml.find("关键词")` 定位，用 `<w:t[^>]*>([^<]+)</w:t>` 提取文字
- 文字替换用 `xml.replace(old, new)`，注意 `<w:t>` 可能将一句话拆成多个 run

**段落操作**：
- 每个 `<w:p>...</w:p>` 是一个段落
- 复制段落时**必须删除 `w14:paraId` 属性**（否则报 "value out of range 0x7FFFFFFF"）
- 用 `re.sub(r'\s*w14:paraId="[^"]+"\s*', ' ', para_xml)` 清除

---

## 各板块操作指南

### 板块一：整理整顿项管理

每个整理项由 3 个段落组成：

1. **文字段**（`<w:p>`）：编号 + 描述，pStyle="a3"
2. **图片段**（`<w:p>`）：含 `wp:anchor`（整改后/左图）和 `wp:inline`（整改前/右图）
3. **间距段**（`<w:p>`）：空段落

#### 新增整理项

从已有项复制 3 段模板 → 替换文字和 rId → 添加图片到 media/ → 更新 rels。

#### 替换已有项的照片

如果只是替换照片（不新增项），直接覆盖 `media/` 中的图片文件，无需修改 XML 的 rId 引用。如果新增图片文件，需要同步更新 rels 中的 rId 映射。

**图片 descr/name 检查清单**：
- `wp:docPr` 的 `name` 和 `descr`
- `pic:cNvPr` 的 `descr`
- Anchor（大图/左图）通常标记为"整改后"，Inline（小图/右图）标记为"整改前"

### 板块二：设备检查和自主维护

此板块与整理整顿结构不同——每个项目可能只有 1 个文字段 + 1 个图片段。

**重要**：设备检查板块的具体项目内容必须由用户指定，不要擅自添加或假定。

### 板块移动（板块间迁移）

当用户要求将某个项目从整理整顿移动到设备检查时：

```python
# 1. 精确找到完整项目块（文字段 + 图片段 + 间距段）
# 2. 切割：removed = xml[:block_start] + xml[block_end:]
# 3. 插入到目标位置
# 4. 验证长度不变（len(new) == len(original)）
```

### 计划表更新

**核心规则：计划表数据必须由用户明确提供，绝不沿用旧数据。**

### 自查问题表

从用户提供的 Excel 缺陷汇总文件中读取数据，替换表格中的行数据。

### 照片替换（已存在项目）

直接覆盖 `media/` 文件：
```bash
cp 新照片.jpg unpacked_weekly/word/media/image20.jpeg
```

如需新增 rId（新增图片文件而非覆盖），在 rels 的 `</Relationships>` 前添加：
```xml
<Relationship Id="rId28" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/image28.jpeg"/>
```

修改 document.xml 中对应绘图块的 `r:embed` 引用。

---

## 图片处理

### HEIC → JPG 转换

```python
from PIL import Image
import pillow_heif
pillow_heif.register_heif_opener()
img = Image.open("photo.heic")
img.save("photo.jpg", "JPEG", quality=95)
```

或用脚本：`python scripts/heic_to_jpg.py photo.heic photo.jpg`

### 添加到 DOCX

```bash
cp photo.jpg unpacked_weekly/word/media/image13.jpeg
```

---

## 重新打包

```bash
python scripts/pack_docx.py unpacked_weekly/ "E:/5S/周报/热电部电气二5s管理周报20260616.docx"
```

若 Word 占用目标文件，先存到工作目录再手动覆盖。

---

## 验证

```bash
python scripts/verify_docx.py "E:/5S/周报/热电部电气二5s管理周报20260616.docx"
```

检查要点：
- 新增文字是否存在
- 旧文字是否删除
- 图片 rId 与 rels Target 对应
- "整改前/后"标签未颠倒
- 段落长度变化是否合理

---

## 常见错误与教训

### ❌ 错误1：计划表数据擅自沿用
计划表的新数据必须由用户提供，不能假设旧数据仍然有效。

### ❌ 错误2：设备检查板块多加了项目
设备检查的具体内容由用户指定，不要自作主张添加。

### ❌ 错误3：图片替换后 descr 不一致
替换图片段后检查所有 descr/name 属性，确保没有残留旧描述。

### ❌ 错误4：板块移动时插入位置错误
移动段落时精确计算插入点，移动后验证文本顺序是否正确。

### ❌ 错误5：paraId 超范围
复制段落时移除 `w14:paraId` 属性。

### ❌ 错误6：HEIC 格式不兼容
安装 `pillow-heif` 并注册 opener。

### ❌ 错误7：Word 文件被锁定
另存为 `_updated.docx`，关闭 Word 后手动替换。

---

## 周报结构速查

| 定位关键词 | 板块 | 编辑类型 |
|-----------|------|---------|
| 标题日期 `2026xxxx` | 封面标题 | 文字替换 |
| `流水号` | 自查问题表 | 表格行替换 |
| `1、现场整理、整顿` | 整理整顿 | 增删项 + 照片 |
| `2、设备检查和自主维护` | 设备检查 | 文字 + 照片 |
| `班后5分钟` | 班后5分钟 | 照片替换 |
| `5S管理周会` | 周会照片 | 照片替换 |
| `1、电气专业` | 下周计划 | 表格更新 |
