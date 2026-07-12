from __future__ import annotations

import hashlib
from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

from generate_course_materials import (
    BLACK,
    BLUE,
    BLUE_DARK,
    MUTED,
    NAVY,
    PALE_BLUE,
    PANEL,
    RED,
    add_body,
    add_code_block,
    add_heading,
    add_page_field,
    add_table,
    configure_section,
    configure_styles,
    set_page_number_start,
    set_run_font,
    set_style_font,
    shade_paragraph,
)


ROOT_DIR = Path(__file__).resolve().parents[1]
OUTPUT_PATH = ROOT_DIR / "docs" / "report" / "项目完成证明与自主测试报告.docx"
MODEL_PATH = ROOT_DIR / "weights" / "best.pt"


TEST_CASES = [
    {
        "id": "T01",
        "title": "环境与 GPU 检查",
        "purpose": "证明本人能够定位项目环境，并判断 PyTorch、CUDA 和显卡是否可用。",
        "steps": "在项目根目录打开 PowerShell，执行环境检查命令，完整保留终端输出。",
        "command": r".\.venv\Scripts\python.exe .\source_code\check_environment.py",
        "expected": "输出项目绝对路径、PyTorch 版本、CUDA available: True、RTX 4070 Laptop GPU 名称及显存信息。",
        "evidence": "T01_环境检查.png；截图必须同时包含命令、项目路径和 GPU 输出。",
    },
    {
        "id": "T02",
        "title": "自动化烟雾测试",
        "purpose": "一次性验证关键文件、统计公式、训练数据、真实模型推理、跨类别去重和手机检测分支。",
        "steps": "执行项目自带测试脚本，不修改脚本中的预期值；测试结束后打开自动生成的 JSON。",
        "command": r".\.venv\Scripts\python.exe .\source_code\smoke_test.py --device 0",
        "expected": "所有检查项显示 PASS，Overall: PASS；生成 docs/test_evidence/自动化烟雾测试结果.json。",
        "evidence": "T02_烟雾测试终端.png、T02_自动化烟雾测试结果.json。",
    },
    {
        "id": "T03",
        "title": "系统独立启动",
        "purpose": "证明本人知道系统入口、服务地址和正常停止方式。",
        "steps": "双击启动系统.bat，或在 PowerShell 中执行该文件；浏览器打开后记录首页，测试结束按 Ctrl+C 停止服务。",
        "command": r".\启动系统.bat",
        "expected": "Streamlit 服务运行于 http://localhost:8501；页面标题、侧边栏、示例图片和统计区均正常显示。",
        "evidence": "T03_启动终端.png、T03_系统首页.png。",
    },
    {
        "id": "T04",
        "title": "默认样例真实推理",
        "purpose": "证明页面使用的是 best.pt 真实推理，而非演示模式伪结果。",
        "steps": "保持权重路径为 weights/best.pt、置信度为 0.25、图片来源为内置示例；确认页面没有“当前使用演示检测结果”警告。",
        "command": None,
        "expected": "总人数 19、抬头 13、低头 2、转头 4、手机 0、抬头率 68.4%、异常比例 21.1%。允许因依赖版本变化出现极小浮动，但必须说明原因。",
        "evidence": "T04_默认样例全屏.png，画面同时包含权重路径、置信度、检测框和统计面板。",
    },
    {
        "id": "T05",
        "title": "本地图片上传",
        "purpose": "证明文件上传、图像读取、推理、绘框和明细表形成完整闭环。",
        "steps": "切换到“上传图片”，先上传 docs/assets/demo_original.jpg，再上传一张本人准备的清晰课堂测试图。",
        "command": None,
        "expected": "两张图片都能完成推理；结果图、统计卡片和检测明细同步更新，页面不报错。",
        "evidence": "T05_上传文件名.png、T05_上传后结果.png；不得使用未经授权的人脸图片。",
    },
    {
        "id": "T06",
        "title": "置信度阈值变化",
        "purpose": "证明本人理解置信度阈值对检测数量和误检漏检的影响。",
        "steps": "在同一张内置图片上依次设置 0.25 和 0.50，分别记录总人数与检测明细。",
        "command": None,
        "expected": "阈值提高后，低置信度框被过滤，检测框数量通常不增加；能够解释高阈值降低误检但可能增加漏检。",
        "evidence": "T06_阈值025.png、T06_阈值050.png，并在文件名或记录表中写明人数差异。",
    },
    {
        "id": "T07",
        "title": "手机检测与统计口径",
        "purpose": "证明手机由独立 COCO 模型检测，且“手机目标数”不被当成“看手机人数”或学生总人数。",
        "steps": "上传本人拍摄的清晰手机照片或经授权的含手机图片；必要时将阈值调到 0.20。对照总人数和手机目标数。",
        "command": None,
        "expected": "能检测到至少 1 个手机目标时，手机数独立变化，不直接增加学生总人数；口头说明单帧手机框不能证明某学生正在看手机。",
        "evidence": "T07_手机分支.png；优先使用无人物或本人授权图片。",
    },
    {
        "id": "T08",
        "title": "缺失权重与演示模式兜底",
        "purpose": "证明系统遇到错误路径时能给出可理解提示，本人也会恢复正确配置。",
        "steps": "暂时将课堂权重路径改为 weights/not_found.pt，取消勾选演示模式并观察提示；随后恢复 weights/best.pt。不要移动或删除真实权重。",
        "command": None,
        "expected": "页面提示未找到可用权重，并保留原图；恢复路径后可重新得到真实检测结果。",
        "evidence": "T08_错误路径提示.png、T08_恢复后页面.png。",
    },
    {
        "id": "T09",
        "title": "独立验证集评估",
        "purpose": "证明本人会在验证集上复核模型，而不是只引用训练结束时的最好数字。",
        "steps": "关闭其他占用显卡的任务，运行 evaluate.py；保留命令行末尾指标和 runs/evaluation 图表。",
        "command": r".\.venv\Scripts\python.exe .\source_code\evaluate.py --device 0",
        "expected": "mAP50 约为 0.802，mAP50-95 约为 0.582；在相同环境下建议容差为 ±0.01。",
        "evidence": "T09_评估终端.png、T09_results.png、T09_混淆矩阵.png。",
    },
    {
        "id": "T10",
        "title": "训练产物与权重指纹",
        "purpose": "证明本人能把最终权重与训练配置、曲线和结果表对应起来，并防止提交时错放模型。",
        "steps": "查看 runs/classroom_yolo11n_60e/args.yaml、results.csv 和 results.png，再计算 best.pt 的 SHA256。",
        "command": (
            r"Get-FileHash .\weights\best.pt -Algorithm SHA256" "\n"
            r"Get-Content .\runs\classroom_yolo11n_60e\args.yaml" "\n"
            r"Get-Content .\runs\classroom_yolo11n_60e\results.csv -Tail 3"
        ),
        "expected": "能够指出 60 epochs、imgsz=640、batch=16、三类数据配置，并使 SHA256 与本报告基线一致。",
        "evidence": "T10_权重哈希.png、T10_训练参数.png、T10_训练末轮.png。",
    },
    {
        "id": "T11",
        "title": "数据来源与类别映射复核",
        "purpose": "证明本人理解数据从哪里来、为何是 400 张原图，以及如何得到三类训练标签。",
        "steps": "打开 README、data/classroom.yaml 和 prepare_scbehavior_dataset.py；结合烟雾测试 JSON 复核样本与目标框统计。",
        "command": None,
        "expected": "能说明 SCBehavior 来源；lookup→head_up，write+read→head_down，turn_head→turn_head；筛选后 329 张训练、37 张验证、7,091 框。",
        "evidence": "T11_数据配置.png、T11_JSON数据统计.png，并在答辩中说明数据集不随提交包上传。",
    },
    {
        "id": "T12",
        "title": "一键打包与压缩包验收",
        "purpose": "证明本人能生成最终交付物，并理解哪些大文件和隐私数据不应提交。",
        "steps": "执行生成提交包.ps1，打开生成的 ZIP，逐项核对源码、权重、报告、PPT、视频、日志和训练证据。",
        "command": r".\生成提交包.ps1",
        "expected": "提交包生成成功；不含 .venv、downloads、完整数据集和 QA 临时文件；ZIP 可正常打开且关键文件非 0 字节。",
        "evidence": "T12_打包终端.png、T12_ZIP目录.png。",
    },
    {
        "id": "T13",
        "title": "源码讲解与现场修改",
        "purpose": "证明本人不是只会播放成品，而是能读懂关键代码并完成小改动。",
        "steps": "现场打开 app.py 和 analysis.py，讲解 run_yolo_detection、run_phone_detection、calculate_attention_stats；将页面标题末尾临时加“现场测试”，刷新后再恢复。",
        "command": None,
        "expected": "能准确解释 agnostic_nms=True、手机不计入总人数、抬头率和异常比例公式；小改动能在页面生效且最终源码已恢复。",
        "evidence": "T13_源码讲解录屏.mp4；录屏中必须同时出现编辑器、刷新后的页面和口头解释。",
    },
    {
        "id": "T14",
        "title": "五分钟无稿独立演示",
        "purpose": "用连续操作证明本人掌握从启动到结果解释的完整流程。",
        "steps": "不开讲稿连续录屏：启动系统→默认样例→上传图片→改阈值→解释统计→展示训练曲线→停止服务。",
        "command": None,
        "expected": "五分钟内独立完成，操作无剪辑或仅保留必要等待；能说清模型、数据、指标、局限性和本人分工。",
        "evidence": "T14_本人独立演示.mp4。该视频可作为争优讲解视频中的个人证据片段。",
    },
]


ORAL_QUESTIONS = [
    (
        "为什么选 YOLO11n？",
        "模型体积小、推理快，适合课程项目本地部署；又能从 COCO 预训练权重迁移到课堂三分类。",
    ),
    (
        "原数据为什么是 400 张，而训练只用了 366 张？",
        "恢复 400 张有效原图后，筛选掉不含目标三类或不适合当前映射的图片，最终 329 张训练、37 张验证。",
    ),
    (
        "为什么把 read 和 write 合并？",
        "两者在单帧图像中都表现为低头学习，合并后更贴合本项目“抬头/低头/转头”的统计目标，也缓解类别过细。",
    ),
    (
        "mAP50 和 mAP50-95 有什么区别？",
        "mAP50 只在 IoU=0.50 下评价；mAP50-95 对多个更严格 IoU 阈值取平均，更能反映定位质量。",
    ),
    (
        "为什么转头类最弱？",
        "转头样本较少，侧脸目标尺度小且遮挡多；本项目转头类 mAP50 为 0.666、Recall 为 0.576。",
    ),
    (
        "agnostic_nms=True 解决什么问题？",
        "让高度重叠但类别不同的候选框参与同一次 NMS，减少同一学生同时被计为抬头和转头等重复统计。",
    ),
    (
        "手机为什么不能直接算看手机人数？",
        "COCO 分支只检测手机物体，没有建立手机与学生的归属和注视关系，因此只能报告手机目标数。",
    ),
    (
        "抬头率和异常比例如何计算？",
        "抬头率=head_up/有效学生状态总数；异常比例=min(总人数, 手机+转头+睡觉)/总人数。当前三分类模型没有睡觉标签。",
    ),
    (
        "系统最大的局限是什么？",
        "单帧检测缺少时序、遮挡和远距离小目标会影响结果，且不能据此对个人学习态度作确定判断。",
    ),
    (
        "下一步如何改进？",
        "补充跨教室和不同视角数据、引入跟踪与时序平滑、建立手机与人的关联，同时做匿名化和权限控制。",
    ),
]


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def set_compact_reference_styles(doc: Document) -> None:
    """Apply compact_reference_guide tokens with an A4 academic-report override."""
    configure_styles(doc)
    styles = doc.styles
    normal = styles["Normal"]
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.25

    heading_tokens = {
        "Heading 1": (16, BLUE, 18, 10),
        "Heading 2": (13, BLUE, 14, 7),
        "Heading 3": (12, BLUE_DARK, 10, 5),
    }
    for style_name, (size, color, before, after) in heading_tokens.items():
        style = styles[style_name]
        set_style_font(style, "微软雅黑", "Arial", size, color)
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    for list_style_name in ("List Bullet", "List Number"):
        style = styles[list_style_name]
        set_style_font(style, "宋体", "Calibri", 11, BLACK)
        style.paragraph_format.left_indent = Cm(0.95)
        style.paragraph_format.first_line_indent = Cm(-0.48)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.25


def configure_running_header(section) -> None:
    configure_section(section, with_header=True)
    header = section.header.paragraphs[0]
    header.clear()
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("自主测试与完成证明  |  基于 YOLO 的课堂抬头率检测系统")
    set_run_font(run, east_asia="微软雅黑", size=8.5, color=MUTED)


def add_label_paragraph(
    doc: Document,
    label: str,
    text: str,
    *,
    keep: bool = False,
    keep_with_next: bool = False,
):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Pt(0)
    p.paragraph_format.keep_together = keep
    p.paragraph_format.keep_with_next = keep_with_next
    lead = p.add_run(f"{label}：")
    set_run_font(lead, east_asia="微软雅黑", bold=True, color=NAVY)
    body = p.add_run(text)
    set_run_font(body)
    return p


def add_callout(doc: Document, label: str, text: str, *, warning: bool = False):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.35)
    p.paragraph_format.right_indent = Cm(0.35)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.2
    shade_paragraph(p, "FDECEC" if warning else PALE_BLUE, RED if warning else BLUE)
    lead = p.add_run(f"{label}  ")
    set_run_font(lead, east_asia="微软雅黑", bold=True, color=RED if warning else BLUE_DARK)
    body = p.add_run(text)
    set_run_font(body, size=10.5)
    return p


def add_numbered_item(doc: Document, text: str):
    p = doc.add_paragraph(style="List Number")
    p.paragraph_format.left_indent = Cm(0.95)
    p.paragraph_format.first_line_indent = Cm(-0.48)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.25
    run = p.add_run(text)
    set_run_font(run)
    return p


def add_test_case(doc: Document, case: dict) -> None:
    heading = doc.add_paragraph(style="Heading 2")
    heading.paragraph_format.keep_with_next = True
    run = heading.add_run(f"{case['id']}  {case['title']}")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=13, color=BLUE, bold=True)
    add_label_paragraph(
        doc, "测试目的", case["purpose"], keep=True, keep_with_next=True
    )
    add_label_paragraph(
        doc, "本人操作", case["steps"], keep=True, keep_with_next=True
    )
    if case["command"]:
        code = add_code_block(doc, case["command"])
        code.paragraph_format.keep_with_next = True
    callout = add_callout(doc, "通过标准", case["expected"])
    callout.paragraph_format.keep_with_next = True
    add_label_paragraph(
        doc, "留存证据", case["evidence"], keep=True, keep_with_next=True
    )
    status = doc.add_paragraph()
    status.paragraph_format.space_before = Pt(2)
    status.paragraph_format.space_after = Pt(10)
    status.paragraph_format.keep_together = True
    run = status.add_run("本人记录：□ 通过  □ 未通过  □ 复测通过    日期：____年__月__日    签字：__________")
    set_run_font(run, east_asia="微软雅黑", size=10, color=MUTED)


def add_cover(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(18)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("北京交通大学  ·  计算机与信息技术学院")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=14, color=NAVY, bold=True)

    kicker = doc.add_paragraph()
    kicker.alignment = WD_ALIGN_PARAGRAPH.CENTER
    kicker.paragraph_format.space_before = Pt(58)
    kicker.paragraph_format.space_after = Pt(14)
    run = kicker.add_run("2026 暑期课程项目  |  测试与答辩证据")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=12, color=BLUE, bold=True)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(14)
    run = title.add_run("项目完成证明与\n自主测试报告")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=28, color=NAVY, bold=True)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.paragraph_format.space_after = Pt(54)
    run = subtitle.add_run("基于 YOLO 的课堂抬头率检测与课堂状态分析系统")
    set_run_font(run, east_asia="微软雅黑", latin="Arial", size=14, color=MUTED)

    add_table(
        doc,
        ["项目字段", "请填写内容"],
        [
            ["课程名称", "【请填写课程正式名称】"],
            ["课程编号", "【请填写课程编号】"],
            ["测试执行人", "【姓名】    学号：【学号】"],
            ["小组成员", "【成员A】、【成员B】"],
            ["测试日期", "2026 年 ____ 月 ____ 日"],
            ["测试地点", "【请填写】"],
        ],
        [4.0, 11.8],
    )

    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    note.paragraph_format.space_before = Pt(34)
    run = note.add_run("版本 1.0  |  用于本人复现、现场演示与答辩留证")
    set_run_font(run, east_asia="微软雅黑", size=9.5, color=MUTED)


def build_report() -> Path:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    set_compact_reference_styles(doc)
    configure_section(doc.sections[0], with_header=False)
    add_cover(doc)

    body_section = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_running_header(body_section)
    set_page_number_start(body_section, 1)

    add_heading(doc, "这份报告能证明什么", 1, numbered=True)
    add_body(
        doc,
        "本报告用于记录由测试执行人亲自完成的环境检查、模型推理、功能操作、评估复核、源码讲解和交付验收。它能够证明执行人具备运行、解释、复现和维护本项目的能力，但任何单份自动化结果都不能替代真实开发记录，也不能单独证明全部代码均由某一人独立原创。",
        indent=False,
    )
    add_callout(
        doc,
        "诚信要求",
        "只在本人实际完成对应测试、保存原始证据后勾选“通过”。两名成员应分别保留自己的终端截图、录屏和口头讲解，不要共用同一份个人声明。",
        warning=True,
    )

    model_hash = file_sha256(MODEL_PATH) if MODEL_PATH.exists() else "【生成时未找到 best.pt】"
    display_hash = (
        " ".join(model_hash[index : index + 8] for index in range(0, len(model_hash), 8))
        if MODEL_PATH.exists()
        else model_hash
    )
    add_heading(doc, "项目验证基线", 2, numbered=True)
    add_table(
        doc,
        ["基线项", "本项目固定值"],
        [
            ["数据来源", "SCBehavior Dataset（公开仓库）"],
            ["筛选数据", "329 张训练图、37 张验证图、7,091 个目标框"],
            ["三类映射", "head_up 4,480；head_down 1,600；turn_head 1,011"],
            ["训练配置", "YOLO11n；60 epochs；imgsz=640；batch=16"],
            ["验证指标", "P=0.716；R=0.766；mAP50=0.802；mAP50-95=0.582"],
            ["默认样例", "总人数 19；抬头 13；低头 2；转头 4；手机 0"],
            ["默认样例比例", "抬头率 68.4%；异常比例 21.1%"],
            ["best.pt SHA256", display_hash],
        ],
        [4.0, 11.8],
    )

    add_heading(doc, "最低证明组合", 2, numbered=True)
    for item in [
        "从项目根目录启动系统，画面中同时出现终端命令和可运行页面。",
        "运行 smoke_test.py 并保存 PASS 终端截图及原始 JSON。",
        "使用默认样例复核固定统计值，再上传一张本人准备的测试图片。",
        "把置信度从 0.25 调到 0.50，解释检测数量为什么变化。",
        "运行 evaluate.py 复核 mAP，并展示训练曲线和混淆矩阵。",
        "打开关键源码讲解统计公式、跨类别 NMS、双模型与手机统计边界。",
        "生成最终 ZIP 并当场核对交付目录。",
    ]:
        add_numbered_item(doc, item)

    doc.add_page_break()
    add_heading(doc, "测试准备与证据规则", 1, numbered=True)
    add_heading(doc, "建议测试环境", 2, numbered=True)
    add_table(
        doc,
        ["项目", "建议或当前基线"],
        [
            ["操作系统", "Windows 10/11 64 位"],
            ["项目目录", r"E:\创新综合实训\课堂抬头率检测系统"],
            ["Python 环境", r"项目内 .venv\Scripts\python.exe"],
            ["GPU", "NVIDIA GeForce RTX 4070 Laptop GPU（本项目训练环境）"],
            ["浏览器", "Edge 或 Chrome，访问 http://localhost:8501"],
            ["隐私要求", "只使用公开数据、本人拍摄或已获授权图片"],
        ],
        [4.0, 11.8],
    )

    add_heading(doc, "证据命名与录制要求", 2, numbered=True)
    for item in [
        "按 T01、T02……编号保存，示例：T04_默认样例全屏.png。",
        "截图必须包含足够上下文：命令、项目路径、页面设置和结果不能只截一个数字。",
        "保留原始 PNG、JSON 和 MP4，不要只把图片粘贴进 Word 后删除原文件。",
        "录屏中口述本人姓名、日期、正在执行的测试编号和预期结果。",
        "测试失败也应保留记录，写明原因、修复方法和复测结果。",
        "两名成员分别执行核心测试；分工不同可以强调不同模块，但都应会启动和解释系统。",
    ]:
        add_numbered_item(doc, item)
    add_callout(
        doc,
        "最有说服力的证据",
        "一段连续录屏比零散截图更强：从打开项目目录开始，现场输入命令、启动系统、修改参数、查看源码并解释结果。",
    )

    doc.add_page_break()
    add_heading(doc, "本人测试用例", 1, numbered=True)
    for case in TEST_CASES:
        add_test_case(doc, case)

    add_heading(doc, "测试证据登记表", 1, numbered=True)
    add_body(
        doc,
        "执行完成后填写下表。若某项不适用，应写明原因，不要直接留空。原始证据建议统一放在 docs/test_evidence/个人姓名/ 下。",
        indent=False,
    )
    evidence_rows = []
    for case in TEST_CASES:
        evidence_rows.append(
            [
                case["id"],
                case["title"],
                "□通过\n□复测通过\n□未通过",
                "____/____",
                f"{case['id']}_",
            ]
        )
    add_table(
        doc,
        ["编号", "测试项目", "状态", "日期", "证据文件/备注"],
        evidence_rows,
        [1.4, 4.5, 2.6, 2.1, 5.2],
    )
    add_callout(
        doc,
        "建议通过条件",
        "T01-T04、T09-T14 必须通过；T05-T08 至少完成一次有效操作并说明结果。若 T07 因测试图片不清晰未检出手机，应更换清晰授权图片后复测。",
    )

    add_heading(doc, "答辩口头抽测题", 1, numbered=True)
    add_body(
        doc,
        "以下问题应能够脱离讲稿回答。建议两名成员交叉提问，并把回答录入 T14 的独立演示视频。",
        indent=False,
    )
    for index, (question, answer) in enumerate(ORAL_QUESTIONS, start=1):
        p = doc.add_paragraph(style="Heading 3")
        p.paragraph_format.keep_with_next = True
        question_run = p.add_run(f"Q{index}  {question}")
        set_run_font(
            question_run,
            east_asia="微软雅黑",
            latin="Arial",
            size=11.5,
            bold=True,
            color=NAVY,
        )
        answer_p = doc.add_paragraph()
        answer_p.paragraph_format.left_indent = Cm(0.95)
        answer_p.paragraph_format.space_after = Pt(7)
        answer_run = answer_p.add_run(f"回答要点：{answer}")
        set_run_font(answer_run, size=10.5, color=BLACK)

    add_heading(doc, "测试结论与本人声明", 1, numbered=True)
    add_heading(doc, "测试结论", 2, numbered=True)
    add_table(
        doc,
        ["汇总项", "填写内容"],
        [
            ["计划测试数", "14 项"],
            ["首次通过", "____ 项"],
            ["复测通过", "____ 项"],
            ["未通过/不适用", "____ 项，原因：________________________________"],
            ["最终判断", "□ 项目可独立运行  □ 核心功能通过  □ 材料完整  □ 仍需整改"],
        ],
        [4.0, 11.8],
    )

    add_heading(doc, "本人声明", 2, numbered=True)
    declaration = (
        "本人确认：本报告中勾选为通过的测试均由本人实际操作；所附截图、JSON、视频和终端输出未伪造，失败项和复测过程已如实记录。"
        "本人能够解释本项目的数据来源、类别映射、训练方法、评价指标、系统实现、统计口径和局限性，并认可课程报告中填写的本人分工与贡献比例。"
    )
    add_body(doc, declaration, indent=False)
    sign = doc.add_paragraph()
    sign.paragraph_format.space_before = Pt(28)
    sign.paragraph_format.space_after = Pt(18)
    sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = sign.add_run("测试执行人签字：________________    日期：2026 年 ____ 月 ____ 日")
    set_run_font(run, size=11)

    reviewer = doc.add_paragraph()
    reviewer.paragraph_format.space_before = Pt(18)
    reviewer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = reviewer.add_run("组员复核签字：__________________    日期：2026 年 ____ 月 ____ 日")
    set_run_font(run, size=11)

    add_callout(
        doc,
        "提交位置",
        "本报告是补充证明材料，不替代正式课程报告。建议把填写后的 PDF/Word、个人证据目录和 T14 录屏放入最终提交包的“自主测试证明”目录。",
    )

    doc.save(OUTPUT_PATH)
    return OUTPUT_PATH


if __name__ == "__main__":
    generated = build_report()
    print(f"Generated: {generated}")
    print(f"Date: {date.today().isoformat()}")
