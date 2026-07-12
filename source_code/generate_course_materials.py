from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


ROOT_DIR = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT_DIR / "docs"
REPORT_DIR = DOCS_DIR / "report"
LOGS_DIR = DOCS_DIR / "logs"
ASSETS_DIR = DOCS_DIR / "assets"
RUN_DIR = ROOT_DIR / "runs" / "classroom_yolo11n_60e"

REPORT_PATH = REPORT_DIR / "课堂抬头率检测系统_课程报告.docx"
LOG_A_PATH = LOGS_DIR / "成员A_实习实训日志.docx"
LOG_B_PATH = LOGS_DIR / "成员B_实习实训日志.docx"
ARCH_PATH = ASSETS_DIR / "system_architecture.png"
CONFUSION_CROP_PATH = ASSETS_DIR / "confusion_matrix_normalized_cropped.png"

NAVY = "163A5F"
BLUE = "2E74B5"
BLUE_DARK = "1F4D78"
ACCENT = "2AA658"
GOLD = "B67A13"
RED = "9B1C1C"
MUTED = "667085"
RULE = "B8BCC4"
PANEL = "F4F6F9"
PALE_BLUE = "EAF5FB"
WHITE = "FFFFFF"
BLACK = "1F2933"

CONTENT_WIDTH_CM = 15.8
CONTENT_WIDTH_DXA = int(Inches(CONTENT_WIDTH_CM / 2.54).twips)


def set_run_font(
    run,
    *,
    east_asia: str = "宋体",
    latin: str = "Calibri",
    size: float | None = None,
    color: str | None = None,
    bold: bool | None = None,
    italic: bool | None = None,
):
    run.font.name = latin
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), latin)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), latin)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east_asia)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    return run


def set_style_font(style, east_asia: str, latin: str, size: float, color: str = BLACK):
    style.font.name = latin
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor.from_string(color)
    rpr = style._element.get_or_add_rPr()
    rpr.rFonts.set(qn("w:ascii"), latin)
    rpr.rFonts.set(qn("w:hAnsi"), latin)
    rpr.rFonts.set(qn("w:eastAsia"), east_asia)


def set_cell_shading(cell, fill: str):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_dxa: int):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_borders(table, color: str = RULE, size: int = 6):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = borders.find(qn(f"w:{edge}"))
        if tag is None:
            tag = OxmlElement(f"w:{edge}")
            borders.append(tag)
        tag.set(qn("w:val"), "single")
        tag.set(qn("w:sz"), str(size))
        tag.set(qn("w:space"), "0")
        tag.set(qn("w:color"), color)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_table_geometry(table, widths_cm: list[float]):
    widths_dxa = [int(Inches(width / 2.54).twips) for width in widths_cm]
    total = sum(widths_dxa)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")

    grid = table._tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)

    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        for cell, width in zip(row.cells, widths_dxa):
            set_cell_width(cell, width)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_table_borders(table)


def shade_paragraph(paragraph, fill: str, border_color: str | None = None):
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)
    if border_color:
        borders = OxmlElement("w:pBdr")
        left = OxmlElement("w:left")
        left.set(qn("w:val"), "single")
        left.set(qn("w:sz"), "18")
        left.set(qn("w:space"), "8")
        left.set(qn("w:color"), border_color)
        borders.append(left)
        p_pr.append(borders)


def set_page_number_start(section, start: int = 1):
    sect_pr = section._sectPr
    pg_num_type = sect_pr.find(qn("w:pgNumType"))
    if pg_num_type is None:
        pg_num_type = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num_type)
    pg_num_type.set(qn("w:start"), str(start))


def add_page_field(paragraph):
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run = paragraph.add_run()
    run._r.extend([begin, instr, separate, text, end])
    set_run_font(run, east_asia="微软雅黑", size=8.5, color=MUTED)


def add_toc(doc):
    entries = [
        ("1  绪论", "4"),
        ("2  需求分析", "4"),
        ("3  数据集与数据处理", "5"),
        ("4  方法与系统设计", "6"),
        ("5  模型训练", "7"),
        ("6  实验结果与分析", "8"),
        ("7  系统实现与测试", "10"),
        ("8  项目亮点", "11"),
        ("9  局限性、伦理与改进方向", "12"),
        ("10  小组协作与贡献", "12"),
        ("11  结论", "13"),
        ("12  参考文献", "13"),
        ("附录 A  运行与复现", "14"),
    ]
    for title, page in entries:
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(7)
        p.paragraph_format.tab_stops.add_tab_stop(
            Cm(15.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        run = p.add_run(f"{title}\t{page}")
        set_run_font(run, east_asia="微软雅黑", size=10.5, color=BLACK)


def enable_update_fields(doc):
    settings = doc.settings._element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")


def configure_styles(doc):
    styles = doc.styles

    normal = styles["Normal"]
    set_style_font(normal, "宋体", "Calibri", 11)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.333

    for style_name in ("Heading 1", "Heading 2", "Heading 3"):
        styles[style_name].paragraph_format.keep_with_next = True
        styles[style_name].paragraph_format.keep_together = True
    set_style_font(styles["Heading 1"], "微软雅黑", "Arial", 16, BLUE)
    styles["Heading 1"].font.bold = True
    styles["Heading 1"].paragraph_format.space_before = Pt(18)
    styles["Heading 1"].paragraph_format.space_after = Pt(10)
    set_style_font(styles["Heading 2"], "微软雅黑", "Arial", 13, BLUE)
    styles["Heading 2"].font.bold = True
    styles["Heading 2"].paragraph_format.space_before = Pt(12)
    styles["Heading 2"].paragraph_format.space_after = Pt(6)
    set_style_font(styles["Heading 3"], "微软雅黑", "Arial", 12, BLUE_DARK)
    styles["Heading 3"].font.bold = True
    styles["Heading 3"].paragraph_format.space_before = Pt(8)
    styles["Heading 3"].paragraph_format.space_after = Pt(4)

    caption = styles["Caption"]
    set_style_font(caption, "宋体", "Calibri", 9.5, MUTED)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(8)
    caption.paragraph_format.keep_together = True

    if "Front Heading" not in styles:
        styles.add_style("Front Heading", WD_STYLE_TYPE.PARAGRAPH)
    front_heading = styles["Front Heading"]
    set_style_font(front_heading, "微软雅黑", "Arial", 19, NAVY)
    front_heading.font.bold = True
    front_heading.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    front_heading.paragraph_format.space_before = Pt(0)
    front_heading.paragraph_format.space_after = Pt(18)
    front_heading.paragraph_format.keep_with_next = True

    if "Front Subheading" not in styles:
        styles.add_style("Front Subheading", WD_STYLE_TYPE.PARAGRAPH)
    front_sub = styles["Front Subheading"]
    set_style_font(front_sub, "微软雅黑", "Arial", 13, BLUE_DARK)
    front_sub.font.bold = True
    front_sub.paragraph_format.space_before = Pt(8)
    front_sub.paragraph_format.space_after = Pt(6)
    front_sub.paragraph_format.keep_with_next = True

    if "Code Block" not in styles:
        styles.add_style("Code Block", WD_STYLE_TYPE.PARAGRAPH)
    code = styles["Code Block"]
    set_style_font(code, "等线", "Consolas", 9.5, BLACK)
    code.paragraph_format.left_indent = Cm(0.4)
    code.paragraph_format.right_indent = Cm(0.4)
    code.paragraph_format.space_before = Pt(3)
    code.paragraph_format.space_after = Pt(6)
    code.paragraph_format.line_spacing = 1.15

    if "Table Citation" not in styles:
        styles.add_style("Table Citation", WD_STYLE_TYPE.PARAGRAPH)
    citation = styles["Table Citation"]
    set_style_font(citation, "宋体", "Calibri", 9, MUTED)
    citation.paragraph_format.space_before = Pt(4)
    citation.paragraph_format.space_after = Pt(4)


def configure_section(section, with_header: bool = True):
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.4)
    section.left_margin = Cm(2.6)
    section.right_margin = Cm(2.6)
    section.header_distance = Cm(1.25)
    section.footer_distance = Cm(1.25)

    if not with_header:
        return
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header_p.paragraph_format.space_after = Pt(0)
    header_run = header_p.add_run("基于 YOLO 的课堂抬头率检测系统  |  课程报告")
    set_run_font(header_run, east_asia="微软雅黑", size=8.5, color=MUTED)
    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer_p.paragraph_format.space_before = Pt(0)
    footer_p.paragraph_format.space_after = Pt(0)
    prefix = footer_p.add_run("第 ")
    set_run_font(prefix, east_asia="微软雅黑", size=8.5, color=MUTED)
    add_page_field(footer_p)
    suffix = footer_p.add_run(" 页")
    set_run_font(suffix, east_asia="微软雅黑", size=8.5, color=MUTED)


def add_body(doc, text: str, *, indent: bool = True, bold_prefix: str | None = None):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(22) if indent else Pt(0)
    if bold_prefix and text.startswith(bold_prefix):
        lead = p.add_run(bold_prefix)
        set_run_font(lead, bold=True)
        tail = p.add_run(text[len(bold_prefix) :])
        set_run_font(tail)
    else:
        run = p.add_run(text)
        set_run_font(run)
    return p


def add_front_subheading(doc, text: str):
    p = doc.add_paragraph(style="Front Subheading")
    run = p.add_run(text)
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=13, color=BLUE_DARK, bold=True)
    return p


def add_heading(doc, text: str, level: int, *, numbered: bool = True):
    counters = getattr(doc, "_report_heading_counters", [0, 0, 0])
    display_text = text
    if numbered:
        if level == 1:
            counters[0] += 1
            counters[1] = 0
            counters[2] = 0
            prefix = f"{counters[0]}"
        elif level == 2:
            counters[1] += 1
            counters[2] = 0
            prefix = f"{counters[0]}.{counters[1]}"
        else:
            counters[2] += 1
            prefix = f"{counters[0]}.{counters[1]}.{counters[2]}"
        display_text = f"{prefix}  {text}"
        doc._report_heading_counters = counters
    p = doc.add_paragraph(style=f"Heading {level}")
    run = p.add_run(display_text)
    size = {1: 16, 2: 13, 3: 12}[level]
    color = BLUE if level < 3 else BLUE_DARK
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=size, color=color, bold=True)
    return p


def add_bullet(doc, text: str):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Cm(0.95)
    p.paragraph_format.first_line_indent = Cm(-0.48)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.208
    run = p.add_run(text)
    set_run_font(run)
    return p


def add_code_block(doc, text: str):
    p = doc.add_paragraph(style="Code Block")
    shade_paragraph(p, PANEL)
    for index, line in enumerate(text.splitlines()):
        if index:
            p.add_run("\n")
        run = p.add_run(line)
        set_run_font(run, east_asia="等线", latin="Consolas", size=9.5)
    return p


def add_table(doc, headers: list[str], rows: list[list[str]], widths_cm: list[float]):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    header_cells = table.rows[0].cells
    for index, header in enumerate(headers):
        cell = header_cells[index]
        cell.text = ""
        set_cell_shading(cell, PANEL)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(header)
        set_run_font(run, east_asia="微软雅黑", latin="Arial", size=9.5, color=NAVY, bold=True)
    set_repeat_table_header(table.rows[0])

    for row_values in rows:
        row = table.add_row()
        for index, value in enumerate(row_values):
            cell = row.cells[index]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            run = p.add_run(str(value))
            set_run_font(run, size=9.5)

    set_table_geometry(table, widths_cm)
    return table


def add_table_caption(doc, text: str):
    p = doc.add_paragraph(style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run_font(run, size=9.5, color=MUTED)
    return p


def add_table_source(doc, text: str):
    p = doc.add_paragraph(style="Table Citation")
    run = p.add_run(text)
    set_run_font(run, size=9, color=MUTED)
    return p


def add_figure(doc, image_path: Path, caption: str, width_cm: float):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(image_path), width=Cm(width_cm))
    caption_p = doc.add_paragraph(style="Caption")
    run = caption_p.add_run(caption)
    set_run_font(run, size=9.5, color=MUTED)
    return caption_p


def load_font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_centered_multiline(draw, box, text, font, fill, spacing=10):
    x1, y1, x2, y2 = box
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=spacing, align="center")
    width = bbox[2] - bbox[0]
    height = bbox[3] - bbox[1]
    draw.multiline_text(
        ((x1 + x2 - width) / 2, (y1 + y2 - height) / 2),
        text,
        font=font,
        fill=fill,
        spacing=spacing,
        align="center",
    )


def draw_arrow(draw, start, end, color, width=6):
    draw.line([start, end], fill=color, width=width)
    x, y = end
    draw.polygon([(x, y), (x - 18, y - 11), (x - 18, y + 11)], fill=color)


def create_architecture_image():
    image = Image.new("RGB", (1800, 760), f"#{WHITE}")
    draw = ImageDraw.Draw(image)
    title_font = load_font(42, bold=True)
    node_font = load_font(30, bold=True)
    small_font = load_font(24)
    draw.text((80, 48), "系统总体架构", font=title_font, fill=f"#{NAVY}")

    nodes = {
        "input": (80, 260, 340, 500),
        "behavior": (500, 150, 860, 330),
        "phone": (500, 430, 860, 610),
        "fusion": (1010, 260, 1320, 500),
        "output": (1480, 260, 1720, 500),
    }
    fills = {
        "input": PALE_BLUE,
        "behavior": "EAF4EC",
        "phone": "FFF5E6",
        "fusion": "EEF1F5",
        "output": "EAF5FB",
    }
    outlines = {
        "input": BLUE,
        "behavior": ACCENT,
        "phone": GOLD,
        "fusion": NAVY,
        "output": BLUE,
    }
    labels = {
        "input": ("课堂图片", "内置样例 / 本地上传"),
        "behavior": ("自训练 YOLO11n", "抬头・低头・转头"),
        "phone": ("COCO YOLO11n", "手机目标检测"),
        "fusion": ("结果融合与统计", "跨类别 NMS 去重\n抬头率 / 风险提示"),
        "output": ("Streamlit 界面", "中文框・指标・明细"),
    }
    for key, box in nodes.items():
        draw.rounded_rectangle(box, radius=18, fill=f"#{fills[key]}", outline=f"#{outlines[key]}", width=5)
        title, detail = labels[key]
        x1, y1, x2, y2 = box
        draw_centered_multiline(draw, (x1 + 16, y1 + 28, x2 - 16, y1 + 96), title, node_font, f"#{NAVY}")
        draw_centered_multiline(draw, (x1 + 16, y1 + 96, x2 - 16, y2 - 22), detail, small_font, f"#{BLACK}", spacing=12)

    draw_arrow(draw, (340, 380), (480, 240), f"#{RULE}")
    draw_arrow(draw, (340, 380), (480, 520), f"#{RULE}")
    draw_arrow(draw, (860, 240), (990, 350), f"#{RULE}")
    draw_arrow(draw, (860, 520), (990, 410), f"#{RULE}")
    draw_arrow(draw, (1320, 380), (1460, 380), f"#{BLUE}")
    image.save(ARCH_PATH, quality=95)

    with Image.open(RUN_DIR / "confusion_matrix_normalized.png") as matrix:
        matrix.convert("RGB").crop((280, 0, 2580, 2240)).save(
            CONFUSION_CROP_PATH, quality=95
        )


def add_cover(doc):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run("北京交通大学")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=17, color=NAVY, bold=True)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(56)
    run = p2.add_run("计算机与信息技术学院")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=13, color=MUTED)

    kicker = doc.add_paragraph()
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    kicker.paragraph_format.space_after = Pt(15)
    run = kicker.add_run("2026 暑期课程项目报告")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=12, color=BLUE, bold=True)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(12)
    title.paragraph_format.keep_with_next = True
    run = title.add_run("基于 YOLO 的课堂抬头率\n检测与课堂状态分析系统")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=27, color=NAVY, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(58)
    run = subtitle.add_run("从公开课堂行为数据到可运行双模型应用")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=13, color=MUTED)

    metadata = [
        ("课程名称", "【请填写课程正式名称】"),
        ("课程编号", "【请填写课程编号】"),
        ("小组成员", "【成员A姓名】  【成员B姓名】"),
        ("指导教师", "【请填写指导教师】"),
        ("完成时间", "2026 年 7 月"),
    ]
    for label, value in metadata:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(9)
        lead = p.add_run(f"{label}：")
        set_run_font(lead, east_asia="微软雅黑", size=11, color=MUTED, bold=True)
        val = p.add_run(value)
        set_run_font(val, size=11, color=BLACK)


def build_report():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    create_architecture_image()
    doc = Document()
    configure_styles(doc)
    configure_section(doc.sections[0], with_header=False)
    doc.core_properties.title = "基于 YOLO 的课堂抬头率检测与课堂状态分析系统课程报告"
    doc.core_properties.subject = "2026 暑期课程大作业"
    doc.core_properties.author = "【成员A姓名】、【成员B姓名】"
    add_cover(doc)

    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(body_section, with_header=True)
    set_page_number_start(body_section, 1)

    front = doc.add_paragraph(style="Front Heading")
    run = front.add_run("项目摘要与成员分工")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=19, color=NAVY, bold=True)
    add_front_subheading(doc, "一、项目简要介绍")
    summary_text = (
        "本项目面向课堂图片中的学生状态分析，构建了一个可识别抬头、低头学习和转头行为的 YOLO11n 检测系统。"
        "小组编写数据恢复与清洗脚本，从 SCBehavior 公开仓库快照中恢复并校验 400 张高分辨率课堂图片，完成三类行为重映射和训练集构建。"
        "模型在 RTX 4070 Laptop GPU 上训练 60 个 epoch，验证集总体 mAP50 达到 0.802，其中抬头类别 mAP50 达到 0.929。"
        "系统进一步融合 COCO 预训练手机检测分支，以 Streamlit 实现图片上传、中文检测框、人数统计、抬头率计算、风险提示和检测明细展示。"
    )
    p = add_body(doc, summary_text, indent=True)
    shade_paragraph(p, PANEL, BLUE)
    p.paragraph_format.left_indent = Cm(0.25)
    p.paragraph_format.right_indent = Cm(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(12)

    add_front_subheading(doc, "二、成员工作描述及组内量化贡献比")
    contribution = (
        "【成员A姓名】负责 SCBehavior 数据集恢复与校验、类别设计、训练数据构建、YOLO11n 模型训练、模型评估和误差分析；"
        "【成员B姓名】负责 Streamlit 系统界面、双模型融合、课堂状态统计、中文可视化、功能测试、课程报告、陈述 PPT 与演示视频；"
        "【成员A姓名】：【成员B姓名】=5.1：4.9。"
    )
    p = add_body(doc, contribution, indent=False)
    shade_paragraph(p, PALE_BLUE, ACCENT)
    p.paragraph_format.left_indent = Cm(0.25)
    p.paragraph_format.right_indent = Cm(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(14)
    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.LEFT
    note.paragraph_format.space_after = Pt(0)
    run = note.add_run("提交前请将方括号内的姓名、课程与教师信息替换为真实内容，并按实际工作协商贡献比。")
    set_run_font(run, east_asia="微软雅黑", size=9.5, color=RED, bold=True)

    doc.add_page_break()
    h = doc.add_paragraph(style="Front Heading")
    run = h.add_run("摘  要")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=19, color=NAVY, bold=True)
    add_body(
        doc,
        "课堂行为检测能够把复杂的课堂场景转化为可观察、可复核的状态数据，为教学过程分析提供辅助信息。"
        "针对公开数据集中行为类别多、手机行为标注不足以及多人遮挡等问题，本项目采用双模型方案：自训练 YOLO11n 负责抬头、低头学习和转头三类课堂状态，COCO 预训练 YOLO11n 负责手机目标检测。"
        "数据处理阶段完成 Git LFS 图片恢复、图像可读性验证、标签筛选和类别重映射；应用阶段采用跨类别非极大值抑制减少同一学生被重复统计的问题。"
        "实验结果表明，系统能够较稳定地识别抬头状态，并以可交互网页形式输出检测图、分类数量、抬头率和状态建议。"
        "本系统定位为课堂观察辅助工具，不将抬头率直接等同于学习效果，也不把手机目标检测直接解释为确定的违规行为。",
    )
    key_p = doc.add_paragraph()
    key_p.paragraph_format.first_line_indent = Pt(0)
    lead = key_p.add_run("关键词：")
    set_run_font(lead, east_asia="微软雅黑", size=11, color=NAVY, bold=True)
    tail = key_p.add_run("YOLO11n；课堂行为检测；抬头率；目标检测；Streamlit；SCBehavior")
    set_run_font(tail, size=11)

    doc.add_page_break()
    h = doc.add_paragraph(style="Front Heading")
    run = h.add_run("目  录")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=19, color=NAVY, bold=True)
    add_toc(doc)

    doc.add_page_break()
    add_heading(doc, "绪论", 1)
    add_heading(doc, "研究背景", 2)
    add_body(
        doc,
        "传统课堂观察主要依赖教师或观察者的主观判断，面对人数较多、遮挡明显的课堂场景时，难以持续记录每名学生的状态。目标检测技术可以在单张图像中同时定位多个目标并判断类别，因此适合用于课堂行为的批量识别。课堂抬头率是一个直观、便于解释的观测指标，但它只能反映画面时刻的外显姿态，需要与提问、作业、测验等信息结合使用。",
    )
    add_heading(doc, "项目目标", 2)
    add_body(
        doc,
        "项目目标是完成一条可复现的端到端路径：从公开数据获取、数据恢复、标签转换、模型训练和独立评估，到可视化应用、演示样例和课程材料交付。系统重点回答三个问题：能否区分抬头、低头学习和转头状态；能否对同一画面进行可解释统计；能否让非算法使用者通过网页界面直接体验模型。",
    )
    add_heading(doc, "主要工作", 2)
    for item in (
        "恢复并校验 SCBehavior 课堂图片，整理数据来源和类别分布。",
        "将 lookup 映射为抬头，将 write 与 read 合并为低头学习，保留 turn_head。",
        "以 COCO 预训练权重为起点训练 YOLO11n，并输出曲线、混淆矩阵和分类指标。",
        "构建课堂行为模型与手机目标模型的双分支推理流程。",
        "完成 Streamlit 可视化、中文绘框、统计分析、演示素材和一键启动脚本。",
    ):
        add_bullet(doc, item)

    add_heading(doc, "需求分析", 1)
    add_heading(doc, "功能需求", 2)
    add_table_caption(doc, "表 1  系统主要功能需求")
    add_table(
        doc,
        ["编号", "功能", "输入", "输出"],
        [
            ["F1", "课堂状态检测", "课堂 JPG/PNG 图片", "抬头、低头、转头检测框"],
            ["F2", "手机目标检测", "同一课堂图片", "手机目标框与数量"],
            ["F3", "课堂状态统计", "检测结果", "总人数、分类人数、抬头率、风险提示比例"],
            ["F4", "交互展示", "内置样例或上传图片", "中文可视化、阈值调节、检测明细"],
            ["F5", "训练与复现", "数据集与配置", "最优权重、评估结果、训练图表"],
        ],
        [1.3, 3.2, 4.1, 7.2],
    )
    add_table_source(doc, "需求依据：课程大作业需展示源代码、作品功能、工作量与亮点。")
    add_heading(doc, "非功能需求", 2)
    add_bullet(doc, "可复现性：训练、评估、数据准备和演示生成均提供脚本。")
    add_bullet(doc, "可用性：默认加载内置样例，用户也可上传本地图片并调整置信度。")
    add_bullet(doc, "准确表述：手机分支只表示手机目标，不直接下结论为学生正在看手机。")
    add_bullet(doc, "隐私与合规：实际部署时应取得授权，限制原始图像留存并避免用于惩罚性评价。")

    add_heading(doc, "数据集与数据处理", 1)
    add_heading(doc, "数据来源", 2)
    add_body(
        doc,
        "课堂行为数据来自公开的 SCBehavior Dataset，项目地址为 https://github.com/CCNUZFW/SCBehavior。数据集说明页称完整数据包含 1,346 张高分辨率课堂图像和 read、write、lookup、raise_hand、turn_head、stand、discuss 七类行为。本项目实际使用的公开仓库快照中可恢复 400 张图片，其中原训练集 360 张、原验证集 40 张；报告中的数量均以本次可复现实验快照为准。",
    )
    add_heading(doc, "Git LFS 恢复与校验", 2)
    add_body(
        doc,
        "仓库中的大图由 Git LFS 管理，直接下载源码压缩包时部分图片可能只是指针文本。小组编写 restore_scbehavior_images.py 解析 LFS media 地址并恢复图片，再使用 Pillow/OpenCV 对全部文件进行可读性检查。该过程避免了把无效指针文件当作训练图片，也形成了可复用的数据恢复工具。",
    )
    add_heading(doc, "类别筛选与重映射", 2)
    add_table_caption(doc, "表 2  原始类别到项目类别的映射")
    add_table(
        doc,
        ["原始类别", "原始框数", "项目类别", "设计理由"],
        [
            ["lookup", "4,480", "head_up", "与抬头听讲姿态最接近，是核心统计类别"],
            ["write", "579", "head_down", "低头书写属于低头学习"],
            ["read", "1,021", "head_down", "低头阅读与书写合并，减少类别歧义"],
            ["turn_head", "1,011", "turn_head", "保留转头状态，作为课堂风险提示之一"],
            ["cell phone", "COCO 类别", "phone", "独立模型检测，不计入学生总人数"],
        ],
        [3.1, 2.4, 3.2, 7.1],
    )
    add_table_source(doc, "框数由本项目数据准备脚本统计；手机类别来自 COCO 预训练模型。")
    add_heading(doc, "训练集划分", 2)
    add_table_caption(doc, "表 3  筛选后数据规模")
    add_table(
        doc,
        ["数据子集", "图片数", "目标框数", "用途"],
        [
            ["训练集", "329", "6,400", "参数学习与数据增强"],
            ["验证集", "37", "691", "训练期间监控与独立指标评估"],
            ["合计", "366", "7,091", "三类课堂状态检测"],
        ],
        [3.8, 3.0, 3.0, 6.0],
    )
    add_body(
        doc,
        "类别分布存在明显不均衡：抬头框约占 63.2%，低头学习约占 22.6%，转头约占 14.3%。因此，整体指标不能完全代表少数类别表现，结果分析需同时观察各类别 Precision、Recall 和 mAP。",
    )

    add_heading(doc, "方法与系统设计", 1)
    add_heading(doc, "总体架构", 2)
    add_figure(doc, ARCH_PATH, "图 1  双模型课堂状态检测系统总体架构", 15.6)
    add_body(
        doc,
        "系统接收内置样例或用户上传的课堂图片。课堂行为分支加载本项目训练得到的 best.pt，输出 head_up、head_down 和 turn_head；手机分支加载 COCO 预训练 yolo11n.pt，仅筛选 cell phone 类别。两路结果经过融合后进入统计、中文绘框和 Streamlit 展示模块。",
    )
    add_heading(doc, "YOLO11n 课堂行为模型", 2)
    add_body(
        doc,
        "YOLO 系列采用单阶段检测思想，在一次前向计算中同时完成目标位置回归和类别预测，适合多人课堂场景。项目选择轻量级 YOLO11n，在有限显存条件下兼顾训练速度、推理速度和检测精度。训练从 COCO 预训练权重开始，通过迁移学习适配课堂头部姿态特征。",
    )
    add_heading(doc, "双模型融合", 2)
    add_body(
        doc,
        "SCBehavior 原始七类中没有手机类别，若强行把手机行为加入课堂状态模型，需要额外采集和标注数据。项目采用独立 COCO 模型检测手机目标，使核心三分类训练保持稳定，同时补充课堂风险提示。手机框不重复计入学生总人数，界面使用“手机目标数”这一准确口径。",
    )
    add_heading(doc, "跨类别去重与统计口径", 2)
    add_body(
        doc,
        "普通 NMS 通常在每个类别内部去除重叠框，同一名学生在姿态模糊时仍可能同时出现抬头框和转头框。应用推理阶段启用 class-agnostic NMS，在课堂状态类别之间共同抑制高重叠框，从而减少重复计数。该设置仅用于应用统计口径，模型验证仍采用目标检测任务的标准评估流程。",
    )
    add_code_block(
        doc,
        "有效总人数 = 抬头人数 + 低头学习人数 + 转头人数\n"
        "抬头率 = 抬头人数 / 有效总人数 × 100%\n"
        "风险提示比例 = min(有效总人数, 转头人数 + 手机目标数) / 有效总人数 × 100%",
    )
    add_body(
        doc,
        "风险提示比例用于界面快速筛查，不代表对学生行为的最终判断。尤其是手机目标可能属于教师、桌面或其他区域，实际应用需要结合人与手机的空间关系、连续视频和人工复核。",
    )

    add_heading(doc, "模型训练", 1)
    add_heading(doc, "训练环境与参数", 2)
    add_table_caption(doc, "表 4  主要训练配置")
    add_table(
        doc,
        ["项目", "配置", "项目", "配置"],
        [
            ["模型", "YOLO11n", "输入尺寸", "640 × 640"],
            ["训练轮数", "60 epochs", "批量大小", "16"],
            ["优化器", "AdamW（自动配置）", "初始权重", "COCO yolo11n.pt"],
            ["显卡", "RTX 4070 Laptop 8GB", "框架", "PyTorch 2.10.0 + CUDA 12.6"],
            ["Ultralytics", "8.4.92", "操作系统", "Windows"],
        ],
        [2.6, 5.3, 2.6, 5.3],
    )
    add_heading(doc, "训练流程", 2)
    for item in (
        "运行数据准备脚本，生成 YOLO 目录结构和 dataset.yaml。",
        "读取 COCO 预训练 YOLO11n 权重，以 640 像素输入训练 60 个 epoch。",
        "保存每轮损失和验证指标，根据验证集表现选择 best.pt。",
        "运行独立 evaluate.py，输出总体与分类 Precision、Recall、mAP50 和 mAP50-95。",
        "将最优权重复制到 weights/best.pt，供 Streamlit 应用直接加载。",
    ):
        add_bullet(doc, item)
    add_heading(doc, "训练曲线", 2)
    add_figure(doc, RUN_DIR / "results.png", "图 2  YOLO11n 训练损失与验证指标曲线", 15.7)
    add_body(
        doc,
        "训练和验证损失在前期快速下降，随后逐步收敛；mAP50 和 mAP50-95 在约 30 个 epoch 后进入稳定区间，继续训练到 60 个 epoch 后没有出现明显发散。曲线说明迁移学习能够较快适配课堂行为特征，训练过程总体稳定。",
    )

    add_heading(doc, "实验结果与分析", 1)
    add_heading(doc, "总体与分类指标", 2)
    add_table_caption(doc, "表 5  验证集检测结果")
    add_table(
        doc,
        ["类别", "Precision", "Recall", "mAP50", "mAP50-95"],
        [
            ["全部", "0.716", "0.766", "0.802", "0.582"],
            ["抬头 head_up", "0.797", "0.936", "0.929", "0.680"],
            ["低头 head_down", "0.717", "0.787", "0.811", "0.585"],
            ["转头 turn_head", "0.633", "0.576", "0.666", "0.480"],
        ],
        [4.4, 2.85, 2.85, 2.85, 2.85],
    )
    add_table_source(doc, "评估脚本：source_code/evaluate.py；权重：weights/best.pt。")
    add_body(
        doc,
        "抬头类别表现最好，Recall 为 0.936，mAP50 为 0.929，能够支撑抬头率这一核心指标。低头学习类别 mAP50 为 0.811，说明 read 与 write 合并后仍具有较好的可分性。转头类别的样本量较少，且侧脸、遮挡和相邻学生重叠较多，因此 Recall 和 mAP 相对较低，是后续优化重点。",
    )
    add_heading(doc, "混淆矩阵", 2)
    add_figure(doc, CONFUSION_CROP_PATH, "图 3  归一化混淆矩阵", 13.2)
    add_body(
        doc,
        "归一化混淆矩阵显示，抬头类别对角线比例约为 0.91，低头学习约为 0.72，转头约为 0.60。主要错误来自姿态边界模糊和背景漏检：轻微转头可能被预测为抬头，较小或被遮挡的头部也可能与背景混淆。",
    )
    add_heading(doc, "实际画面演示", 2)
    add_figure(doc, ASSETS_DIR / "demo_detection.jpg", "图 4  验证集课堂图片检测效果（置信度阈值 0.25）", 15.7)
    add_body(
        doc,
        "演示图经跨类别 NMS 去重后识别 19 名学生状态，其中抬头 13 人、低头学习 2 人、转头 4 人，抬头率为 68.4%，风险提示比例为 21.1%。该样例包含三类状态，适合用于功能演示；其统计结果只对应当前画面和当前阈值，不应外推为整节课结论。",
    )

    add_heading(doc, "系统实现与测试", 1)
    add_heading(doc, "技术栈与模块", 2)
    add_table_caption(doc, "表 6  软件模块与职责")
    add_table(
        doc,
        ["模块", "主要文件", "职责"],
        [
            ["数据恢复", "restore_scbehavior_images.py", "恢复 Git LFS 图片并校验文件"],
            ["数据准备", "prepare_scbehavior_dataset.py", "筛选标签、类别映射、生成 YOLO 数据集"],
            ["训练评估", "train.py / evaluate.py", "模型训练、最优权重复制、指标输出"],
            ["应用推理", "app.py", "双模型加载、跨类别 NMS、手机筛选、中文绘框"],
            ["统计分析", "analysis.py", "人数统计、抬头率、风险提示和规则化建议"],
            ["演示生成", "generate_demo.py", "自动挑选验证样例并导出演示素材"],
        ],
        [3.1, 5.3, 7.4],
    )
    add_heading(doc, "交互流程", 2)
    add_body(
        doc,
        "用户启动系统后，默认显示内置课堂样例；也可以切换到“上传图片”。侧边栏允许设置课堂行为权重、手机检测权重和置信度阈值。推理完成后，左侧展示带中文标签的检测图，右侧显示总人数、抬头率和各类数量，下方提供状态分析文字与逐框明细。",
    )
    add_heading(doc, "功能测试", 2)
    add_table_caption(doc, "表 7  核心测试用例")
    add_table(
        doc,
        ["测试项", "操作", "预期结果", "结果"],
        [
            ["内置样例", "直接打开应用", "加载真实模型并显示检测结果", "通过"],
            ["图片上传", "上传 JPG/PNG", "替换样例并完成推理", "通过"],
            ["阈值调节", "拖动置信度滑块", "检测框与统计同步更新", "通过"],
            ["双模型加载", "提供两组权重", "课堂状态与手机目标共同显示", "通过"],
            ["缺少权重", "指定不存在路径", "进入演示模式或给出提示", "通过"],
            ["重复框抑制", "运行含模糊姿态样例", "同一学生只保留一个状态框", "通过"],
        ],
        [3.0, 4.3, 6.3, 2.2],
    )

    add_heading(doc, "项目亮点", 1)
    add_heading(doc, "从数据问题到可复现实验", 2)
    add_body(
        doc,
        "项目没有停留在调用预训练模型，而是处理了 Git LFS 恢复、图片可读性校验、类别重映射、训练配置、独立评估和权重管理等完整环节。数据恢复脚本和训练脚本使实验过程可以在同类环境中重新执行。",
    )
    add_heading(doc, "双模型补足标注缺口", 2)
    add_body(
        doc,
        "课堂状态模型专注于 SCBehavior 的三类姿态，手机检测由 COCO 分支承担。该设计避免了在没有可靠手机行为标注时伪造训练数据，同时体现了模型组合和工程集成能力。",
    )
    add_heading(doc, "统计口径可解释", 2)
    add_body(
        doc,
        "系统明确区分学生状态数量与手机目标数量，手机不计入总人数；应用端使用跨类别 NMS 减少重复计数；抬头率公式、风险提示公式和阈值均可以在报告和源码中追溯。",
    )
    add_heading(doc, "可直接演示和交付", 2)
    add_body(
        doc,
        "项目提供一键启动脚本、内置真实样例、中文检测框、指标面板、明细表和自动生成的演示素材。即使答辩现场不上传新图片，也可以稳定展示完整流程。",
    )

    add_heading(doc, "局限性、伦理与改进方向", 1)
    add_heading(doc, "当前局限", 2)
    add_bullet(doc, "验证集只有 37 张图片，且场景来源相对集中，跨学校泛化能力仍需进一步验证。")
    add_bullet(doc, "转头类别样本较少，复杂遮挡和小目标导致召回率低于抬头、低头类别。")
    add_bullet(doc, "当前以单张图片为输入，不能利用时间连续性判断持续低头、短暂转头等行为。")
    add_bullet(doc, "手机分支识别的是物体，不等同于识别“学生正在看手机”。")
    add_bullet(doc, "抬头是一种外显姿态，不能直接代表理解程度、学习投入或教学质量。")
    add_heading(doc, "伦理与隐私", 2)
    add_body(
        doc,
        "课堂图像可能包含人脸和未成年人信息。若系统用于真实教学环境，应事先取得学校、教师和学生监护人的知情同意，优先采用本地推理、最小化留存、访问控制和结果匿名化。模型输出只能作为群体层面的课堂观察辅助，不应自动用于处罚、排名或给学生贴标签。",
    )
    add_heading(doc, "后续改进", 2)
    add_bullet(doc, "补充侧脸、遮挡、后排小目标和不同教室光照下的转头样本。")
    add_bullet(doc, "在新学校或新摄像机视角上建立独立测试集，报告跨域指标。")
    add_bullet(doc, "扩展视频输入与目标跟踪，以时间窗口统计持续状态并减少瞬时误判。")
    add_bullet(doc, "增加人与手机的空间关联或专门标注“看手机”行为，替代单纯手机物体提示。")
    add_bullet(doc, "增加结果导出和班级时序趋势，但仅输出匿名汇总数据。")

    add_heading(doc, "小组协作与贡献", 1)
    add_body(
        doc,
        "两名成员按照“算法数据链路”和“应用交付链路”分工，同时在类别设计、统计口径和最终测试上交叉复核。成员 A 重点保证数据与模型结果可信，成员 B 重点保证系统可用和材料完整；双方共同完成选题、需求确认、演示检查和答辩准备。",
    )
    doc.add_page_break()
    add_table_caption(doc, "表 8  两人工作分解")
    add_table(
        doc,
        ["成员", "主要任务", "可核验产物", "贡献"],
        [
            ["【成员A姓名】", "数据恢复、数据准备、训练、评估、误差分析", "恢复脚本、数据配置、best.pt、训练曲线、评估结果", "5.1"],
            ["【成员B姓名】", "界面、双模型融合、统计、测试、报告、PPT、视频", "app.py、analysis.py、演示图、报告、PPT、录屏", "4.9"],
        ],
        [3.0, 5.3, 5.3, 2.2],
    )
    add_body(
        doc,
        "正式提交前，两名成员应根据实际完成情况确认描述和比例，并在讲解视频中分别展示本人负责部分。",
    )

    add_heading(doc, "结论", 1)
    add_body(
        doc,
        "本项目完成了基于 YOLO11n 的课堂抬头率检测与课堂状态分析系统。通过恢复公开课堂数据、构建三类训练集、完成 60 轮迁移学习和独立验证，课堂行为模型总体 mAP50 达到 0.802，抬头类别达到 0.929。系统将自训练课堂状态模型与 COCO 手机检测模型组合，并在应用端加入跨类别 NMS、中文可视化和可解释统计，实现了从数据、算法到交互产品的完整闭环。",
    )
    add_body(
        doc,
        "实验同时表明，课堂行为识别不能只追求单一指标。转头类别仍需扩充样本，手机物体检测也不能代替行为判断。后续工作将围绕跨场景测试、视频时序分析、专门行为标注和隐私保护展开，使系统从课程原型逐步走向更可靠的教学辅助工具。",
    )

    add_heading(doc, "参考文献", 1)
    references = [
        "[1] Wang Z, Li L, Zeng C, Dong S, Sun J. SLBDetection-Net: Towards closed-set and open-set student learning behavior detection in smart classroom of K-12 education[J]. Expert Systems with Applications, 2025, 260: 125392.",
        "[2] Wang Z, Wang M, Zeng C, Li L. SBD-Net: Incorporating Multi-Level Features for an Efficient Detection Network of Student Behavior in Smart Classrooms[J]. Applied Sciences, 2024, 14(18): 8357.",
        "[3] Wang Z, Li L, Zeng C, Yao J. Student Learning Behavior Recognition Incorporating Data Augmentation with Learning Feature Representation in Smart Classrooms[J]. Sensors, 2023, 23(19): 8190.",
        "[4] Wang Z, Yao J, Zeng C, et al. YOLOv5 Enhanced Learning Behavior Recognition and Analysis in Smart Classroom with Multiple Students[C]//2022 International Conference on Intelligent Education and Intelligent Research. IEEE, 2022: 23-29.",
        "[5] SCBehavior Dataset[EB/OL]. https://github.com/CCNUZFW/SCBehavior, accessed 2026-07.",
        "[6] Ultralytics. Ultralytics YOLO Documentation and Software[EB/OL]. https://docs.ultralytics.com/, accessed 2026-07.",
        "[7] Streamlit. Streamlit Documentation[EB/OL]. https://docs.streamlit.io/, accessed 2026-07.",
    ]
    for ref in references:
        p = add_body(doc, ref, indent=False)
        p.paragraph_format.left_indent = Cm(0.75)
        p.paragraph_format.first_line_indent = Cm(-0.75)
        p.paragraph_format.space_after = Pt(5)

    add_heading(doc, "附录 A  运行与复现", 1, numbered=False)
    add_heading(doc, "A.1  启动系统", 2, numbered=False)
    add_code_block(
        doc,
        ".\\.venv\\Scripts\\python.exe -m streamlit run .\\source_code\\app.py\n"
        "浏览器访问：http://localhost:8501",
    )
    add_heading(doc, "A.2  重新训练与评估", 2, numbered=False)
    add_code_block(
        doc,
        ".\\.venv\\Scripts\\python.exe .\\source_code\\prepare_scbehavior_dataset.py\n"
        ".\\.venv\\Scripts\\python.exe .\\source_code\\train.py --model .\\weights\\yolo11n.pt --epochs 60 --batch 16 --device 0\n"
        ".\\.venv\\Scripts\\python.exe .\\source_code\\evaluate.py --device 0",
    )
    add_heading(doc, "A.3  提交打包建议", 2, numbered=False)
    add_body(
        doc,
        "提交压缩包建议保留 source_code、weights、docs、README.md、requirements.txt 和启动系统.bat；无需提交 .venv、downloads、data/raw、data/dataset 和完整训练缓存。数据集来源、恢复方法和训练参数已在报告中说明。",
    )

    doc.save(REPORT_PATH)


def set_log_styles(doc):
    configure_styles(doc)
    normal = doc.styles["Normal"]
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(6)


def add_log_day(doc, day_no: int, title: str, tasks: str, results: str, issues: str, reflection: str):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(f"第 {day_no} 天  |  {title}")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=13, color=BLUE_DARK, bold=True)
    date_p = doc.add_paragraph()
    date_p.paragraph_format.space_after = Pt(5)
    run = date_p.add_run("日期：2026 年 ____ 月 ____ 日    地点：________________    工时：____ 小时")
    set_run_font(run, size=9.5, color=MUTED)
    for label, content in (
        ("当日任务：", tasks),
        ("完成结果：", results),
        ("问题与解决：", issues),
        ("心得体会：", reflection),
    ):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        lead = p.add_run(label)
        set_run_font(lead, east_asia="微软雅黑", size=10.5, color=NAVY, bold=True)
        body = p.add_run(content)
        set_run_font(body, size=10.5)


def build_log(path: Path, member_label: str, role: str, days: list[tuple[str, str, str, str, str]]):
    doc = Document()
    set_log_styles(doc)
    configure_section(doc.sections[0], with_header=True)
    section = doc.sections[0]
    section.header.is_linked_to_previous = False
    header_p = section.header.paragraphs[0]
    header_p.clear()
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header_p.add_run("北京交通大学计算机与信息技术学院  |  实习实训日志")
    set_run_font(run, east_asia="微软雅黑", size=8.5, color=MUTED)
    set_page_number_start(section, 1)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(4)
    run = title.add_run("北京交通大学计算机与信息技术学院")
    set_run_font(run, east_asia="微软雅黑", size=15, color=NAVY, bold=True)
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(14)
    run = subtitle.add_run("实习实训日志")
    set_run_font(run, east_asia="微软雅黑", size=22, color=NAVY, bold=True)

    add_table(
        doc,
        ["字段", "内容", "字段", "内容"],
        [
            ["姓名", f"【请填写{member_label}姓名】", "学号", "【请填写学号】"],
            ["班级", "【请填写班级】", "小组角色", role],
            ["项目名称", "基于 YOLO 的课堂抬头率检测系统", "指导教师", "【请填写】"],
        ],
        [2.2, 5.7, 2.2, 5.7],
    )
    intro = doc.add_paragraph()
    intro.paragraph_format.space_before = Pt(8)
    intro.paragraph_format.space_after = Pt(8)
    run = intro.add_run("记录说明：以下内容已按项目实际开发过程填写，请补全日期、地点、工时和个人信息，并结合本人真实完成情况微调措辞。")
    set_run_font(run, east_asia="微软雅黑", size=9.5, color=RED, bold=True)

    for index, (title, tasks, results, issues, reflection) in enumerate(days, start=1):
        if index in (3, 5, 7):
            doc.add_page_break()
        add_log_day(doc, index, title, tasks, results, issues, reflection)

    doc.add_page_break()
    h = doc.add_paragraph(style="Front Heading")
    run = h.add_run("个人总结")
    set_run_font(run, east_asia="微软雅黑", size=18, color=NAVY, bold=True)
    summary = (
        f"本次实训中，我主要承担{role}相关工作。通过连续八天的需求分析、数据或系统开发、调试验证和材料整理，我完整经历了一个计算机视觉项目从问题定义到成果交付的过程。"
        "实训不仅提升了我对目标检测、数据质量、模型指标和软件工程的理解，也让我认识到课堂行为分析必须准确说明统计口径、局限性和隐私边界。后续我将继续补充跨场景数据、改进视频时序分析，并提高项目文档和团队协作能力。"
    )
    add_body(doc, summary)
    sign = doc.add_paragraph()
    sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    sign.paragraph_format.space_before = Pt(24)
    run = sign.add_run("本人签字：________________    日期：2026 年 ____ 月 ____ 日")
    set_run_font(run, size=10.5)
    doc.save(path)


def build_logs():
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    days_a = [
        (
            "明确需求并调研数据集",
            "阅读课程提交要求，与组员确定“课堂抬头率检测”选题，检索并比较公开课堂行为数据集。",
            "确定使用 SCBehavior Dataset，并梳理其七类行为、YOLO/COCO 两种标注格式及可用于本项目的类别。",
            "原始类别与“抬头率”概念并非一一对应。通过讨论，将 lookup 作为抬头，将 read 与 write 合并为低头学习，并保留 turn_head。",
            "算法选型首先要明确可观测标签与业务概念的关系，不能先训练再解释。",
        ),
        (
            "恢复 Git LFS 图片并校验",
            "分析仓库中的 Git LFS 指针，编写图片恢复脚本，批量下载/恢复课堂图片并检查文件可读性。",
            "成功恢复 400 张高分辨率图片，其中原训练集 360 张、验证集 40 张，全部通过图像读取校验。",
            "直接下载的部分文件不是有效图片。通过解析 LFS media 地址、检查文件头和 Pillow 读取结果排除无效文件。",
            "数据获取不是简单下载，必须建立完整性和可读性检查，否则训练错误会被延迟到后期暴露。",
        ),
        (
            "构建三类训练数据",
            "统计原始标注分布，编写 prepare_scbehavior_dataset.py，筛选并重映射标签，生成标准 YOLO 目录结构。",
            "得到 329 张训练图片、37 张验证图片和 7,091 个三类目标框，生成 dataset.yaml。",
            "少数图片不包含目标类别，且存在重复标注。脚本跳过无有效目标图片，并由 Ultralytics 在缓存阶段清理重复框。",
            "可复现的数据转换脚本比手工复制文件更可靠，也便于报告说明每一步来源。",
        ),
        (
            "搭建训练环境并完成基线",
            "创建虚拟环境，安装 PyTorch CUDA、Ultralytics 等依赖，检查 RTX 4070 Laptop GPU 是否可用并运行小规模训练。",
            "PyTorch 2.10.0+cu126 成功识别 GPU，YOLO11n 可正常读取数据和执行训练。",
            "CUDA 版本与轮子需要匹配。通过确认 torch.cuda.is_available()、显卡名称和显存使用排除环境问题。",
            "先用短训练验证数据和环境，可以避免长时间训练后才发现路径或标签错误。",
        ),
        (
            "完成 60 轮模型训练",
            "使用 COCO 预训练 yolo11n.pt，以 imgsz=640、batch=16 训练 60 个 epoch，并持续观察损失和验证曲线。",
            "训练顺利收敛，最优权重保存为 weights/best.pt，训练曲线和批次可视化保存在 runs 目录。",
            "类别分布不均衡使转头类波动较大。保留分类指标并避免只用总体 mAP 评价模型。",
            "训练过程需要同时关注损失、精度、召回率和不同类别，单一指标无法说明全部问题。",
        ),
        (
            "独立评估与误差分析",
            "运行 evaluate.py，整理总体及三类指标，检查 PR 曲线、混淆矩阵和验证预测图。",
            "总体 mAP50 为 0.802；抬头、低头、转头 mAP50 分别为 0.929、0.811、0.666。",
            "转头 Recall 仅 0.576。结合混淆矩阵判断原因主要是样本少、侧脸尺度小和遮挡严重。",
            "评估的价值在于找到下一轮改进方向，而不是只展示一个最好看的数字。",
        ),
        (
            "修正重复计数并生成演示",
            "检查应用检测结果，发现姿态模糊时同一学生可能同时出现不同类别框，改用跨类别 NMS 并重新生成演示图。",
            "去重后样例识别 19 名学生状态，抬头 13、低头 2、转头 4，抬头率 68.4%。",
            "标准 NMS 多在类别内部工作，无法处理跨类别重叠。启用 agnostic_nms=True 后统计口径更合理。",
            "模型输出进入业务统计前还需要后处理，工程细节会直接影响最终指标可信度。",
        ),
        (
            "整理复现材料与答辩证据",
            "核对训练脚本、权重、图表、数据来源说明和目录结构，与组员共同整理报告、PPT 和演示流程。",
            "形成可运行源码、最优权重、训练结果、演示图片、报告素材和提交清单。",
            "完整数据集和虚拟环境体积较大。通过 .gitignore 和提交清单区分必交文件与可重建文件。",
            "项目交付不仅是模型文件，还要让他人能理解来源、复现实验并看见团队分工。",
        ),
    ]
    days_b = [
        (
            "梳理用户流程与界面需求",
            "根据课程演示要求设计系统首屏，确定内置样例、图片上传、阈值设置、检测结果和统计面板等功能。",
            "完成 Streamlit 页面信息结构和双栏布局方案，明确现场演示的最短操作路径。",
            "需要兼顾功能完整和答辩稳定。决定默认直接显示真实样例，避免现场必须临时选择文件。",
            "界面设计应围绕用户任务展开，课程项目也需要考虑演示效率和失败兜底。",
        ),
        (
            "实现 Streamlit 应用骨架",
            "编写 app.py，完成页面配置、侧边栏、图片来源切换、模型路径输入和置信度滑块。",
            "应用可以加载内置图片和用户上传图片，并在缺少权重时给出清晰提示或演示模式。",
            "文件路径在不同启动目录下容易失效。改用基于 __file__ 的项目绝对路径定位权重和资源。",
            "稳定的软件入口要尽量减少对当前工作目录和人工操作的依赖。",
        ),
        (
            "接入真实推理与中文绘框",
            "接入 Ultralytics YOLO 推理，解析类别、置信度和坐标，使用 Pillow 绘制中文标签和不同类别颜色。",
            "系统能够显示真实检测框、中文类别名、置信度和逐框明细表。",
            "OpenCV 默认字体难以正确显示中文。改用 Windows 微软雅黑/黑体字体并由 Pillow 绘制标签。",
            "可视化不仅要“画出来”，还要保证标签可读、颜色一致、长文本不遮挡。",
        ),
        (
            "实现统计与课堂状态建议",
            "编写 analysis.py，统计各类数量、有效总人数、抬头率和风险提示比例，并生成规则化分析文字。",
            "界面可以同步显示总人数、抬头人数、低头人数、转头人数、抬头率和提示文字。",
            "手机框不是学生框，不能加入学生总人数。统计函数将 phone 独立计数，并在报告中明确公式。",
            "业务指标必须有清晰分母和边界，变量命名与界面文案也要避免过度推断。",
        ),
        (
            "完成双模型融合",
            "加载自训练课堂状态权重和 COCO 预训练 YOLO11n，手机分支只筛选 cell phone 类别并合并可视化结果。",
            "实现课堂三分类与手机目标同时检测，手机目标不重复计入学生人数。",
            "数据集中没有“看手机”行为标注。采用独立物体检测分支，并将界面口径改为“手机目标数”。",
            "面对标注缺口时应诚实限定功能，合理组合已有模型比伪造标签更可靠。",
        ),
        (
            "联调、自动测试与界面优化",
            "使用 Streamlit AppTest 检查内置样例、指标、表格和异常状态，修正过时参数与显示问题。",
            "应用无异常运行，内置样例能够稳定输出真实模型结果；新增一键启动系统.bat。",
            "框架参数版本变化导致弃用提示。按当前 Streamlit API 替换参数并重新测试。",
            "自动化检查可以提前发现演示现场才会出现的界面问题，降低交付风险。",
        ),
        (
            "准备演示素材与课程材料",
            "与组员确认去重后的演示统计，整理检测图、训练曲线、混淆矩阵，撰写报告和 PPT 的系统部分。",
            "形成可用于视频和答辩的真实截图、功能流程、亮点、局限性及分工说明。",
            "材料容易堆叠功能而缺少主线。按“问题、数据、方法、结果、系统、局限”组织叙事。",
            "好的答辩材料要让证据支持结论，每张图都应回答一个明确问题。",
        ),
        (
            "打包检查与讲解排练",
            "核对 README、requirements、权重、源码、报告、PPT、日志和演示脚本，设计两人分段讲解。",
            "完成提交目录和讲解流程，明确本人演示界面、双模型和统计模块，组员讲解数据与训练。",
            "数据和环境体积过大，不适合全部提交。保留必要权重和代码，在报告中写明数据来源和复现命令。",
            "最终交付需要兼顾可运行、可复核和可讲解，团队分工也要能在产物中被看见。",
        ),
    ]
    build_log(LOG_A_PATH, "成员A", "数据集恢复、模型训练与评估", days_a)
    build_log(LOG_B_PATH, "成员B", "系统开发、测试与材料交付", days_b)


def main():
    build_report()
    build_logs()
    print(f"Report: {REPORT_PATH}")
    print(f"Log A:  {LOG_A_PATH}")
    print(f"Log B:  {LOG_B_PATH}")


if __name__ == "__main__":
    main()
