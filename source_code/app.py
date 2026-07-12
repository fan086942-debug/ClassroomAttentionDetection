import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont

SOURCE_DIR = Path(__file__).resolve().parent
ROOT_DIR = SOURCE_DIR.parent
if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

from analysis import build_classroom_report, calculate_attention_stats

os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT_DIR / ".ultralytics"))

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None

DEFAULT_MODEL_PATH = ROOT_DIR / "weights" / "best.pt"
DEFAULT_PHONE_MODEL_PATH = ROOT_DIR / "weights" / "yolo11n.pt"
DEFAULT_DEMO_IMAGE_PATH = ROOT_DIR / "docs" / "assets" / "demo_original.jpg"

CLASS_NAME_MAP = {
    "head_up": "抬头",
    "head_down": "低头",
    "turn_head": "转头",
    "phone": "手机",
    "sleep": "睡觉",
    "writing": "写字",
    "raise_hand": "举手",
}


@lru_cache(maxsize=1)
def get_label_font():
    for font_path in (
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
    ):
        if font_path.exists():
            return ImageFont.truetype(str(font_path), 20)
    return ImageFont.load_default()


@st.cache_resource
def load_model(model_path: Path):
    if YOLO is None or not model_path.exists():
        return None
    return YOLO(str(model_path))


def run_demo_detection(image: Image.Image):
    width, height = image.size
    boxes = [
        {
            "class_name": "head_up",
            "confidence": 0.91,
            "box": [int(width * 0.18), int(height * 0.22), int(width * 0.32), int(height * 0.48)],
        },
        {
            "class_name": "head_down",
            "confidence": 0.86,
            "box": [int(width * 0.46), int(height * 0.25), int(width * 0.60), int(height * 0.51)],
        },
        {
            "class_name": "phone",
            "confidence": 0.82,
            "box": [int(width * 0.68), int(height * 0.24), int(width * 0.83), int(height * 0.52)],
        },
    ]
    return boxes


def run_yolo_detection(model, image: Image.Image, confidence=0.25):
    results = model.predict(
        np.array(image),
        conf=confidence,
        agnostic_nms=True,
        verbose=False,
    )
    detections = []

    for result in results:
        names = result.names
        for box in result.boxes:
            cls_id = int(box.cls[0])
            class_name = names.get(cls_id, str(cls_id))
            confidence = float(box.conf[0])
            xyxy = box.xyxy[0].cpu().numpy().astype(int).tolist()
            detections.append(
                {
                    "class_name": class_name,
                    "confidence": confidence,
                    "box": xyxy,
                }
            )

    return detections


def run_phone_detection(model, image: Image.Image, confidence=0.25):
    phone_class_ids = [
        class_id
        for class_id, name in model.names.items()
        if name == "cell phone"
    ]
    if not phone_class_ids:
        return []

    results = model.predict(
        np.array(image),
        conf=confidence,
        classes=phone_class_ids,
        verbose=False,
    )
    detections = []
    for result in results:
        for box in result.boxes:
            detections.append(
                {
                    "class_name": "phone",
                    "confidence": float(box.conf[0]),
                    "box": box.xyxy[0].cpu().numpy().astype(int).tolist(),
                }
            )
    return detections


def draw_detections(image: Image.Image, detections):
    canvas = image.copy()
    draw = ImageDraw.Draw(canvas)
    font = get_label_font()
    colors = {
        "head_up": (42, 166, 88),
        "head_down": (224, 104, 42),
        "turn_head": (210, 150, 35),
        "phone": (215, 55, 55),
        "sleep": (135, 80, 185),
        "writing": (45, 135, 190),
        "raise_hand": (45, 170, 175),
    }

    for item in detections:
        x1, y1, x2, y2 = item["box"]
        class_name = item["class_name"]
        label = CLASS_NAME_MAP.get(class_name, class_name)
        confidence = item["confidence"]
        color = colors.get(class_name, (70, 140, 205))

        draw.rectangle((x1, y1, x2, y2), outline=color, width=3)
        text = f"{label} {confidence:.2f}"
        text_box = draw.textbbox((0, 0), text, font=font)
        text_width = text_box[2] - text_box[0]
        text_height = text_box[3] - text_box[1]
        text_y = max(0, y1 - text_height - 8)
        draw.rectangle(
            (x1, text_y, x1 + text_width + 10, text_y + text_height + 8),
            fill=color,
        )
        draw.text((x1 + 5, text_y + 2), text, font=font, fill=(255, 255, 255))

    return np.array(canvas)


def to_table(detections):
    rows = []
    for index, item in enumerate(detections, start=1):
        rows.append(
            {
                "序号": index,
                "类别": CLASS_NAME_MAP.get(item["class_name"], item["class_name"]),
                "置信度": round(item["confidence"], 3),
                "检测框": item["box"],
            }
        )
    return pd.DataFrame(rows)


def main():
    st.set_page_config(page_title="课堂抬头率检测系统", layout="wide")
    st.title("课堂抬头率检测与学习状态分析系统")

    with st.sidebar:
        st.header("模型设置")
        model_path_text = st.text_input("YOLO 权重路径", value=str(DEFAULT_MODEL_PATH))
        model_path = Path(model_path_text)
        phone_model_path = Path(
            st.text_input("手机检测权重路径", value=str(DEFAULT_PHONE_MODEL_PATH))
        )
        confidence = st.slider("检测置信度", 0.10, 0.80, 0.25, 0.05)
        demo_mode = st.checkbox("没有权重时使用演示模式", value=True)
        st.caption("best.pt 识别课堂状态，yolo11n.pt 识别手机目标。")

    source_mode = st.segmented_control(
        "图片来源",
        options=["内置示例", "上传图片"],
        default="内置示例",
    )
    if source_mode == "上传图片":
        uploaded_file = st.file_uploader(
            "上传课堂图片", type=["jpg", "jpeg", "png", "bmp"]
        )
        if uploaded_file is None:
            st.info("请选择一张课堂图片。")
            return
        image = Image.open(uploaded_file).convert("RGB")
    else:
        if not DEFAULT_DEMO_IMAGE_PATH.exists():
            st.warning("内置示例图片不存在，请切换到上传图片。")
            return
        image = Image.open(DEFAULT_DEMO_IMAGE_PATH).convert("RGB")

    model = load_model(model_path)

    if model is None:
        if not demo_mode:
            st.warning("未找到可用模型权重，请先训练 YOLO 模型或开启演示模式。")
            st.image(image, caption="原始图片", width="stretch")
            return
        detections = run_demo_detection(image)
        st.warning("当前使用演示检测结果。放入 weights/best.pt 后会自动使用 YOLO 模型。")
    else:
        detections = run_yolo_detection(model, image, confidence)
        phone_model = load_model(phone_model_path)
        if phone_model is not None:
            detections.extend(run_phone_detection(phone_model, image, confidence))

    stats = calculate_attention_stats(detections)
    report = build_classroom_report(stats)
    result_image = draw_detections(image, detections)

    left, right = st.columns([1.3, 1])

    with left:
        st.subheader("检测结果")
        st.image(result_image, width="stretch")

    with right:
        st.subheader("课堂状态统计")
        metric_cols = st.columns(2)
        metric_cols[0].metric("总人数", stats["total"])
        metric_cols[1].metric("抬头率", f"{stats['attention_rate']:.1f}%")
        metric_cols[0].metric("抬头人数", stats["head_up"])
        metric_cols[1].metric("低头学习人数", stats["head_down"])
        metric_cols[0].metric("转头人数", stats["turn_head"])
        metric_cols[1].metric("手机目标数", stats["phone"])
        metric_cols[0].metric("异常比例", f"{stats['risk_rate']:.1f}%")

        st.subheader("课堂状态分析建议")
        st.write(report)

    st.subheader("检测明细")
    st.dataframe(to_table(detections), width="stretch", hide_index=True)


if __name__ == "__main__":
    main()
