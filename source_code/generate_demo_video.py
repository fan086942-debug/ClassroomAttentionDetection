from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


ROOT_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = ROOT_DIR / "docs" / "assets"
RUN_DIR = ROOT_DIR / "runs" / "classroom_yolo11n_60e"
OUTPUT_DIR = ROOT_DIR / "docs" / "video"
OUTPUT_PATH = OUTPUT_DIR / "课堂抬头率检测系统_功能演示_无旁白.mp4"

WIDTH = 1280
HEIGHT = 720
FPS = 12

INK = (16, 24, 40)
MUTED = (102, 112, 133)
BLUE = (46, 116, 181)
GREEN = (42, 166, 88)
ORANGE = (217, 119, 36)
RED = (155, 28, 28)
PANEL = (244, 246, 249)
RULE = (184, 188, 196)
WHITE = (255, 255, 255)


def font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def fit_image(source: Image.Image, box: tuple[int, int, int, int], cover: bool = False):
    x1, y1, x2, y2 = box
    target_w = x2 - x1
    target_h = y2 - y1
    image = source.convert("RGB")
    if cover:
        scale = max(target_w / image.width, target_h / image.height)
    else:
        scale = min(target_w / image.width, target_h / image.height)
    resized = image.resize(
        (max(1, round(image.width * scale)), max(1, round(image.height * scale))),
        Image.Resampling.LANCZOS,
    )
    if cover:
        left = max(0, (resized.width - target_w) // 2)
        top = max(0, (resized.height - target_h) // 2)
        resized = resized.crop((left, top, left + target_w, top + target_h))
        return resized, (x1, y1)
    return resized, (x1 + (target_w - resized.width) // 2, y1 + (target_h - resized.height) // 2)


def rounded_panel(draw: ImageDraw.ImageDraw, box, fill=PANEL, outline=RULE, radius=8, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def add_text(draw, xy, text, size, color=INK, bold=False, anchor=None, spacing=8):
    draw.multiline_text(xy, text, font=font(size, bold), fill=color, anchor=anchor, spacing=spacing)


def base_slide(title: str, subtitle: str | None = None):
    image = Image.new("RGB", (WIDTH, HEIGHT), WHITE)
    draw = ImageDraw.Draw(image)
    add_text(draw, (42, 36), title, 48, INK, True)
    if subtitle:
        add_text(draw, (42, 112), subtitle, 23, MUTED)
    return image, draw


def title_slide(detection: Image.Image):
    image = Image.new("RGB", (WIDTH, HEIGHT), WHITE)
    draw = ImageDraw.Draw(image)
    add_text(draw, (42, 42), "课程项目陈述", 28, BLUE, True)
    add_text(draw, (42, 185), "基于 YOLO 的\n课堂抬头率检测与\n课堂状态分析系统", 55, INK, True, spacing=12)
    add_text(draw, (42, 490), "两人小组｜真实训练｜可运行应用", 24, MUTED)
    add_text(draw, (42, 535), "【成员A姓名】 · 【成员B姓名】", 22, MUTED)
    rounded_panel(draw, (660, 42, 1238, 630), fill=(234, 245, 251))
    fitted, position = fit_image(detection, (675, 120, 1223, 550), cover=False)
    image.paste(fitted, position)
    add_text(draw, (42, 650), "2026 年 7 月", 18, MUTED)
    return image


def input_slide(original: Image.Image):
    image, draw = base_slide("输入：一张课堂图片", "内置真实样例，也支持本地 JPG / PNG 上传")
    rounded_panel(draw, (55, 175, 1225, 630))
    fitted, position = fit_image(original, (70, 190, 1210, 615), cover=False)
    image.paste(fitted, position)
    return image


def architecture_slide(architecture: Image.Image):
    image, draw = base_slide(
        "双模型分工，补足手机标注缺口",
        "自训练 YOLO11n 负责课堂状态；COCO YOLO11n 负责手机目标，手机不计入学生总人数",
    )
    rounded_panel(draw, (55, 182, 1225, 625))
    fitted, position = fit_image(architecture, (80, 205, 1200, 600), cover=False)
    image.paste(fitted, position)
    return image


def detection_slide(detection: Image.Image):
    image, draw = base_slide("实际样例：19 人，抬头率 68.4%", "跨类别 NMS 去重后统计")
    rounded_panel(draw, (42, 175, 865, 635))
    fitted, position = fit_image(detection, (55, 190, 852, 620), cover=False)
    image.paste(fitted, position)
    add_text(draw, (925, 205), "19", 60, BLUE, True)
    add_text(draw, (1008, 232), "名学生状态", 22, MUTED)
    stats = [
        ("抬头", "13 人", GREEN),
        ("低头学习", "2 人", ORANGE),
        ("转头", "4 人", (182, 122, 19)),
        ("风险提示", "21.1%", RED),
    ]
    y = 315
    for label, value, color in stats:
        add_text(draw, (925, y), label, 20, MUTED)
        add_text(draw, (1080, y - 4), value, 27, color, True)
        y += 70
    return image


def training_slide(results: Image.Image):
    image, draw = base_slide(
        "60 轮迁移学习稳定收敛",
        "YOLO11n｜640 × 640｜batch 16｜AdamW｜RTX 4070 Laptop 8GB",
    )
    rounded_panel(draw, (42, 180, 860, 625))
    fitted, position = fit_image(results, (55, 195, 847, 610), cover=False)
    image.paste(fitted, position)
    metrics = [
        ("0.802", "总体 mAP50", BLUE),
        ("0.929", "抬头 mAP50", GREEN),
        ("5.2 ms", "验证单图推理", ORANGE),
    ]
    y = 205
    for value, label, color in metrics:
        rounded_panel(draw, (900, y, 1225, y + 112), fill=PANEL, outline=(220, 223, 228))
        add_text(draw, (925, y + 18), value, 37, color, True)
        add_text(draw, (925, y + 72), label, 18, MUTED)
        y += 135
    return image


def features_slide(detection: Image.Image):
    image, draw = base_slide("系统无需代码操作即可完成演示", "一键启动 → 选择图片 → 调整阈值 → 查看结果")
    rounded_panel(draw, (42, 185, 665, 615))
    fitted, position = fit_image(detection, (55, 200, 652, 600), cover=False)
    image.paste(fitted, position)
    features = ["内置真实样例", "本地图片上传", "置信度调节", "中文检测框与指标", "检测明细表", "缺少权重时给出提示"]
    y = 205
    for item in features:
        draw.ellipse((735, y + 4, 759, y + 28), outline=BLUE, width=3)
        draw.line((741, y + 16, 747, y + 22), fill=BLUE, width=3)
        draw.line((747, y + 22, 755, y + 10), fill=BLUE, width=3)
        add_text(draw, (780, y), item, 24, INK)
        y += 66
    return image


def boundary_slide():
    image, draw = base_slide("边界说清楚，系统才可信", "辅助观察，不做自动评价")
    cards = [
        ("数据范围", "验证集 37 张\n跨学校泛化仍需测试", BLUE),
        ("手机口径", "检测的是物体\n不等同于“正在看手机”", ORANGE),
        ("隐私原则", "知情同意 · 最小留存\n匿名汇总 · 禁止惩罚", RED),
    ]
    x = 42
    for title, detail, color in cards:
        rounded_panel(draw, (x, 235, x + 378, 575), fill=PANEL, outline=(225, 228, 232))
        add_text(draw, (x + 30, 285), title, 29, color, True)
        add_text(draw, (x + 30, 365), detail, 24, INK, spacing=12)
        x += 410
    add_text(draw, (42, 645), "抬头率反映外显姿态，不等同于理解程度或教学质量。", 20, RED, True)
    return image


def team_slide():
    image, draw = base_slide("两人分工覆盖算法链路与应用链路", "最终贡献比：成员 A：成员 B = 5.1：4.9")
    rounded_panel(draw, (60, 210, 585, 590), fill=(234, 245, 251), outline=(150, 190, 220))
    rounded_panel(draw, (695, 210, 1220, 590), fill=(239, 248, 242), outline=(155, 205, 172))
    add_text(draw, (100, 255), "成员 A｜算法与数据", 31, BLUE, True)
    add_text(draw, (100, 330), "数据恢复与清洗\n类别设计与训练集构建\nYOLO11n 训练与评估\n误差分析", 24, INK, spacing=13)
    add_text(draw, (735, 255), "成员 B｜应用与交付", 31, GREEN, True)
    add_text(draw, (735, 330), "Streamlit 与双模型融合\n统计、中文可视化与测试\n报告、PPT 与演示视频\n提交材料整理", 24, INK, spacing=13)
    return image


def closing_slide():
    image = Image.new("RGB", (WIDTH, HEIGHT), WHITE)
    draw = ImageDraw.Draw(image)
    add_text(draw, (42, 42), "结论", 24, BLUE, True)
    add_text(draw, (42, 205), "可运行、可复现、\n可继续扩展", 68, INK, True, spacing=14)
    add_text(draw, (42, 545), "真实数据与训练权重\n完整系统与课程材料\n边界清楚，改进方向明确", 24, MUTED, spacing=12)
    return image


def write_frame(writer, image: Image.Image):
    array = np.asarray(image.convert("RGB"))
    writer.write(cv2.cvtColor(array, cv2.COLOR_RGB2BGR))


def add_hold(writer, image: Image.Image, seconds: float):
    for _ in range(round(seconds * FPS)):
        write_frame(writer, image)


def add_transition(writer, first: Image.Image, second: Image.Image, seconds: float = 0.55):
    frame_count = max(2, round(seconds * FPS))
    for index in range(frame_count):
        alpha = (index + 1) / frame_count
        write_frame(writer, Image.blend(first, second, alpha))


def main():
    original = Image.open(ASSETS_DIR / "demo_original.jpg").convert("RGB")
    detection = Image.open(ASSETS_DIR / "demo_detection.jpg").convert("RGB")
    architecture = Image.open(ASSETS_DIR / "system_architecture.png").convert("RGB")
    results = Image.open(RUN_DIR / "results.png").convert("RGB")

    slides = [
        title_slide(detection),
        input_slide(original),
        architecture_slide(architecture),
        detection_slide(detection),
        training_slide(results),
        features_slide(detection),
        boundary_slide(),
        team_slide(),
        closing_slide(),
    ]
    durations = [3.0, 2.7, 3.1, 3.8, 3.4, 3.2, 3.2, 3.1, 3.0]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(
        str(OUTPUT_PATH),
        cv2.VideoWriter_fourcc(*"mp4v"),
        FPS,
        (WIDTH, HEIGHT),
    )
    if not writer.isOpened():
        raise RuntimeError("OpenCV could not initialize the MP4 writer")
    try:
        for index, (slide, duration) in enumerate(zip(slides, durations)):
            add_hold(writer, slide, duration)
            if index < len(slides) - 1:
                add_transition(writer, slide, slides[index + 1])
    finally:
        writer.release()

    preview_indices = [0, 3, 8]
    for preview_number, slide_index in enumerate(preview_indices, start=1):
        slides[slide_index].save(OUTPUT_DIR / f"演示视频预览_{preview_number}.jpg", quality=92)

    total_duration = sum(durations) + (len(slides) - 1) * 0.55
    print(f"Video: {OUTPUT_PATH}")
    print(f"Duration: {total_duration:.1f}s")
    print(f"Resolution: {WIDTH}x{HEIGHT}, FPS: {FPS}")


if __name__ == "__main__":
    main()
