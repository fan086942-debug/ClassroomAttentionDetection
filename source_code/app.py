from __future__ import annotations

import hashlib
import io
import json
import os
import sys
import tempfile
import time
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image, ImageDraw, ImageFont


SOURCE_DIR = Path(__file__).resolve().parent
ROOT_DIR = SOURCE_DIR.parent
if str(SOURCE_DIR) not in sys.path:
    sys.path.insert(0, str(SOURCE_DIR))

from analysis import build_classroom_report, calculate_attention_stats

ULTRALYTICS_CONFIG_DIR = ROOT_DIR / ".ultralytics"
ULTRALYTICS_CONFIG_DIR.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR", str(ULTRALYTICS_CONFIG_DIR))

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None


DEFAULT_MODEL_PATH = ROOT_DIR / "weights" / "best.pt"
DEFAULT_PHONE_MODEL_PATH = ROOT_DIR / "weights" / "yolo11n.pt"
DEFAULT_DEMO_IMAGE_PATH = ROOT_DIR / "docs" / "assets" / "demo_original.jpg"
TEMP_DIR = ROOT_DIR / ".tmp"

CLASS_NAME_MAP = {
    "head_up": "抬头",
    "head_down": "低头读写",
    "turn_head": "转头",
    "phone": "手机",
    "sleep": "睡觉",
    "writing": "写字",
    "raise_hand": "举手",
}
CLASS_COLORS = {
    "head_up": (42, 166, 88),
    "head_down": (224, 104, 42),
    "turn_head": (210, 150, 35),
    "phone": (215, 55, 55),
    "sleep": (135, 80, 185),
    "writing": (45, 135, 190),
    "raise_hand": (45, 170, 175),
}


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .block-container {padding-top: 1.5rem; padding-bottom: 3rem; max-width: 1480px;}
        .hero {padding: 1.35rem 1.55rem; border-radius: 18px; margin-bottom: 1rem;
               background: linear-gradient(120deg, #0f3d5e 0%, #126b72 58%, #1d8a72 100%);
               color: white; box-shadow: 0 12px 32px rgba(15,61,94,.16);}
        .hero h1 {font-size: 2rem; margin: 0 0 .35rem 0; color: white;}
        .hero p {margin: 0; opacity: .88;}
        div[data-testid="stMetric"] {background: rgba(255,255,255,.72); border: 1px solid rgba(120,140,160,.2);
               padding: .85rem 1rem; border-radius: 14px; box-shadow: 0 4px 14px rgba(25,50,70,.05);}
        div[data-testid="stMetricValue"] {font-size: 1.75rem;}
        .status-ok {color: #16835b; font-weight: 650;}
        .status-warn {color: #b26a15; font-weight: 650;}
        .legend {display:flex; flex-wrap:wrap; gap:.55rem 1rem; margin:.2rem 0 1rem 0; color:#56616f;}
        .legend span::before {content:""; display:inline-block; width:.65rem; height:.65rem;
               border-radius:50%; margin-right:.35rem; background:var(--c);}
        </style>
        """,
        unsafe_allow_html=True,
    )


@lru_cache(maxsize=1)
def get_label_font():
    for font_path in (
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
    ):
        if font_path.exists():
            return ImageFont.truetype(str(font_path), 20)
    return ImageFont.load_default()


@st.cache_resource(show_spinner=False)
def load_model(model_path_text: str, modified_ns: int):
    del modified_ns  # Included in the cache key so replacing weights reloads the model.
    model_path = Path(model_path_text)
    if YOLO is None or not model_path.exists():
        return None
    return YOLO(str(model_path))


def get_model(path: Path):
    return load_model(str(path.resolve()), path.stat().st_mtime_ns) if path.exists() else None


@st.cache_data(show_spinner=False, max_entries=32)
def cached_image_detection(
    image_bytes: bytes,
    model_path_text: str,
    model_modified_ns: int,
    phone_model_path_text: str,
    phone_model_modified_ns: int,
    confidence: float,
    phone_confidence: float,
    enable_phone: bool,
    device: str | None,
    agnostic_nms: bool,
):
    """Cache model results so display-only UI changes do not repeat inference."""

    del model_modified_ns, phone_model_modified_ns
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    classroom_model = get_model(Path(model_path_text))
    phone_model = get_model(Path(phone_model_path_text)) if enable_phone else None
    settings = {
        "confidence": confidence,
        "phone_confidence": phone_confidence,
        "enable_phone": enable_phone,
        "device": device,
        "agnostic_nms": agnostic_nms,
        "demo_mode": False,
    }
    return detect_image(image, settings, classroom_model, phone_model)


def run_demo_detection(image: Image.Image):
    width, height = image.size
    return [
        {"class_name": "head_up", "confidence": 0.91, "box": [int(width * 0.18), int(height * 0.22), int(width * 0.32), int(height * 0.48)]},
        {"class_name": "head_down", "confidence": 0.86, "box": [int(width * 0.46), int(height * 0.25), int(width * 0.60), int(height * 0.51)]},
        {"class_name": "phone", "confidence": 0.82, "box": [int(width * 0.68), int(height * 0.24), int(width * 0.83), int(height * 0.52)]},
    ]


def run_yolo_detection(model, image: Image.Image, confidence=0.25, device=None, agnostic_nms=True):
    started = time.perf_counter()
    results = model.predict(
        np.array(image), conf=confidence, agnostic_nms=agnostic_nms,
        device=device, verbose=False,
    )
    detections = []
    for result in results:
        names = result.names
        for box in result.boxes:
            cls_id = int(box.cls[0])
            detections.append({
                "class_name": names.get(cls_id, str(cls_id)),
                "confidence": float(box.conf[0]),
                "box": box.xyxy[0].cpu().numpy().astype(int).tolist(),
            })
    return detections, (time.perf_counter() - started) * 1000


def run_phone_detection(model, image: Image.Image, confidence=0.25, device=None):
    names = model.names if isinstance(model.names, dict) else dict(enumerate(model.names))
    phone_class_ids = [class_id for class_id, name in names.items() if name == "cell phone"]
    if not phone_class_ids:
        return [], 0.0
    started = time.perf_counter()
    results = model.predict(
        np.array(image), conf=confidence, classes=phone_class_ids,
        device=device, verbose=False,
    )
    detections = [
        {"class_name": "phone", "confidence": float(box.conf[0]), "box": box.xyxy[0].cpu().numpy().astype(int).tolist()}
        for result in results for box in result.boxes
    ]
    return detections, (time.perf_counter() - started) * 1000


def draw_detections(image: Image.Image, detections, show_confidence=True, line_width=3):
    canvas = image.copy()
    draw = ImageDraw.Draw(canvas)
    font = get_label_font()
    for item in detections:
        x1, y1, x2, y2 = item["box"]
        class_name = item["class_name"]
        label = CLASS_NAME_MAP.get(class_name, class_name)
        if show_confidence:
            label += f" {item['confidence']:.2f}"
        color = CLASS_COLORS.get(class_name, (70, 140, 205))
        draw.rectangle((x1, y1, x2, y2), outline=color, width=line_width)
        text_box = draw.textbbox((0, 0), label, font=font)
        text_width, text_height = text_box[2] - text_box[0], text_box[3] - text_box[1]
        text_y = max(0, y1 - text_height - 8)
        draw.rectangle((x1, text_y, x1 + text_width + 10, text_y + text_height + 8), fill=color)
        draw.text((x1 + 5, text_y + 2), label, font=font, fill=(255, 255, 255))
    return canvas


def to_table(detections):
    return pd.DataFrame([
        {
            "序号": index,
            "类别": CLASS_NAME_MAP.get(item["class_name"], item["class_name"]),
            "置信度": round(item["confidence"], 3),
            "左上角X": item["box"][0], "左上角Y": item["box"][1],
            "右下角X": item["box"][2], "右下角Y": item["box"][3],
        }
        for index, item in enumerate(detections, start=1)
    ])


def image_to_jpeg_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=92)
    return buffer.getvalue()


def detect_image(image, settings, classroom_model, phone_model):
    if classroom_model is None:
        if settings["demo_mode"]:
            return run_demo_detection(image), 0.0, True
        raise RuntimeError("课堂行为模型不可用，请检查权重路径。")

    detections, classroom_ms = run_yolo_detection(
        classroom_model, image, settings["confidence"], settings["device"], settings["agnostic_nms"]
    )
    phone_ms = 0.0
    if settings["enable_phone"] and phone_model is not None:
        phone_detections, phone_ms = run_phone_detection(
            phone_model, image, settings["phone_confidence"], settings["device"]
        )
        detections.extend(phone_detections)
    return detections, classroom_ms + phone_ms, False


def render_legend():
    st.markdown(
        '<div class="legend">'
        '<span style="--c:#2aa658">抬头</span><span style="--c:#e0682a">低头读写</span>'
        '<span style="--c:#d29623">转头</span><span style="--c:#d73737">手机</span>'
        '</div>', unsafe_allow_html=True,
    )


def render_metrics(stats, elapsed_ms):
    values = [
        ("学生姿态数", stats["total"]),
        ("抬头姿态比例", f"{stats['head_up_rate']:.1f}%"),
        ("学习姿态比例", f"{stats['learning_posture_rate']:.1f}%"),
        ("姿态预警比例", f"{stats['posture_alert_rate']:.1f}%"),
        ("手机目标", stats["phone"]),
        ("推理耗时", f"{elapsed_ms:.0f} ms"),
    ]
    columns = [*st.columns(3), *st.columns(3)]
    for column, (label, value) in zip(columns, values):
        column.metric(label, value)


def render_image_analysis(settings, classroom_model, phone_model):
    source_mode = st.segmented_control("图片来源", ["内置示例", "上传图片", "摄像头拍摄"], default="内置示例")
    image = None
    image_name = "课堂示例"
    if source_mode == "上传图片":
        uploaded = st.file_uploader("拖入课堂图片", type=["jpg", "jpeg", "png", "bmp"], key="image_upload")
        if uploaded:
            image = Image.open(uploaded).convert("RGB")
            image_name = uploaded.name
    elif source_mode == "摄像头拍摄":
        captured = st.camera_input("拍摄课堂画面")
        if captured:
            image = Image.open(captured).convert("RGB")
            image_name = "camera.jpg"
    elif DEFAULT_DEMO_IMAGE_PATH.exists():
        image = Image.open(DEFAULT_DEMO_IMAGE_PATH).convert("RGB")

    if image is None:
        st.info("请上传或拍摄一张课堂图片后开始分析。")
        return

    image_bytes = image_to_jpeg_bytes(image)
    try:
        with st.spinner("正在分析课堂画面…"):
            if classroom_model is None:
                detections, elapsed_ms, simulated = detect_image(
                    image, settings, classroom_model, phone_model
                )
            else:
                model_path = settings["model_path"]
                phone_path = settings["phone_model_path"]
                detections, elapsed_ms, simulated = cached_image_detection(
                    image_bytes,
                    str(model_path.resolve()),
                    model_path.stat().st_mtime_ns,
                    str(phone_path.resolve()),
                    phone_path.stat().st_mtime_ns if phone_path.exists() else 0,
                    settings["confidence"],
                    settings["phone_confidence"],
                    settings["enable_phone"] and phone_model is not None,
                    settings["device"],
                    settings["agnostic_nms"],
                )
    except Exception as exc:
        st.error(f"检测失败：{exc}")
        return

    if simulated:
        st.warning("当前为模拟演示结果，不是模型推理结果。请补充有效权重后再用于报告或答辩。")

    stats = calculate_attention_stats(detections)
    annotated = draw_detections(image, detections, settings["show_confidence"], settings["line_width"])
    render_metrics(stats, elapsed_ms)
    render_legend()

    image_col, detail_col = st.columns([1.65, 1], gap="large")
    with image_col:
        view_mode = st.radio("画面", ["检测结果", "原图"], horizontal=True, label_visibility="collapsed")
        st.image(annotated if view_mode == "检测结果" else image, width="stretch")
    with detail_col:
        st.subheader("状态分布")
        chart = pd.DataFrame({
            "人数": [stats["head_up"], stats["head_down"], stats["turn_head"], stats["phone"]]
        }, index=["抬头", "低头读写", "转头", "手机"])
        st.bar_chart(chart, horizontal=True, color="#1d8a72", height=250)
        st.subheader("分析说明")
        st.info(build_classroom_report(stats), icon="📌")
        st.caption("提示：姿态识别只能描述画面中的可见行为，不等同于真实专注度或学习效果。")

    st.subheader("检测明细与导出")
    table = to_table(detections)
    st.dataframe(table, width="stretch", hide_index=True)
    report_data = {
        "source": image_name,
        "image_sha256": hashlib.sha256(image_bytes).hexdigest(),
        "stats": stats,
        "inference_ms": round(elapsed_ms, 2),
        "simulated": simulated,
        "detections": detections,
    }
    dl1, dl2, dl3 = st.columns(3)
    dl1.download_button("下载标注图片", image_to_jpeg_bytes(annotated), "课堂检测结果.jpg", "image/jpeg", width="stretch")
    dl2.download_button("下载检测明细 CSV", table.to_csv(index=False).encode("utf-8-sig"), "检测明细.csv", "text/csv", width="stretch")
    dl3.download_button("下载分析数据 JSON", json.dumps(report_data, ensure_ascii=False, indent=2).encode("utf-8"), "课堂分析.json", "application/json", width="stretch")


def analyze_video(uploaded, settings, classroom_model, phone_model, sample_seconds, max_samples):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    suffix = Path(uploaded.name).suffix or ".mp4"
    temp_path = None
    capture = None
    try:
        with tempfile.NamedTemporaryFile(dir=TEMP_DIR, suffix=suffix, delete=False) as handle:
            handle.write(uploaded.getbuffer())
            temp_path = Path(handle.name)
        capture = cv2.VideoCapture(str(temp_path))
        if not capture.isOpened():
            raise RuntimeError("视频无法读取，请转换为常见 MP4/H.264 格式后重试。")
        fps = float(capture.get(cv2.CAP_PROP_FPS)) or 25.0
        frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if frame_count else 0.0
        sample_step = max(1, int(round(fps * sample_seconds)))
        sample_indices = list(range(0, frame_count, sample_step))[:max_samples]
        if not sample_indices:
            raise RuntimeError("视频中没有可分析的画面。")

        progress = st.progress(0, text="准备分析视频…")
        preview = st.empty()
        rows, last_annotated = [], None
        for position, frame_index in enumerate(sample_indices, start=1):
            capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
            ok, frame = capture.read()
            if not ok:
                continue
            image = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            detections, elapsed_ms, simulated = detect_image(image, settings, classroom_model, phone_model)
            stats = calculate_attention_stats(detections)
            rows.append({
                "时间(秒)": round(frame_index / fps, 2), "学生姿态数": stats["total"],
                "抬头数": stats["head_up"], "低头读写数": stats["head_down"],
                "转头数": stats["turn_head"], "手机数": stats["phone"],
                "抬头姿态比例(%)": round(stats["head_up_rate"], 2),
                "姿态预警比例(%)": round(stats["posture_alert_rate"], 2),
                "推理耗时(ms)": round(elapsed_ms, 2), "模拟结果": simulated,
            })
            last_annotated = draw_detections(image, detections, settings["show_confidence"], settings["line_width"])
            preview.image(last_annotated, caption=f"分析进度：{frame_index / fps:.1f}s / {duration:.1f}s", width="stretch")
            progress.progress(position / len(sample_indices), text=f"已分析 {position}/{len(sample_indices)} 个采样画面")
        progress.empty()
        preview.empty()
        return pd.DataFrame(rows), last_annotated, duration
    finally:
        if capture is not None:
            capture.release()
        if temp_path and temp_path.exists():
            temp_path.unlink(missing_ok=True)


def render_video_analysis(settings, classroom_model, phone_model):
    st.caption("按时间间隔抽样分析视频，结果表示各时刻的画面姿态趋势，不进行人脸识别。")
    uploaded = st.file_uploader("上传课堂视频", type=["mp4", "mov", "avi", "mkv"], key="video_upload")
    controls = st.columns(2)
    sample_seconds = controls[0].slider("采样间隔（秒）", 0.5, 10.0, 2.0, 0.5)
    max_samples = controls[1].slider("最多分析画面数", 5, 120, 30, 5)
    if uploaded is None:
        st.info("上传视频后可生成抬头姿态与预警比例趋势。")
        return
    if st.button("开始视频分析", type="primary", width="stretch"):
        if classroom_model is None and not settings["demo_mode"]:
            st.error("课堂行为模型不可用，无法开始视频分析。")
            return
        try:
            table, last_frame, duration = analyze_video(
                uploaded, settings, classroom_model, phone_model, sample_seconds, max_samples
            )
        except Exception as exc:
            st.error(f"视频分析失败：{exc}")
            return
        if table.empty:
            st.warning("没有成功读取到可分析画面。")
            return

        avg_head_up = table["抬头姿态比例(%)"].mean()
        avg_alert = table["姿态预警比例(%)"].mean()
        avg_people = table["学生姿态数"].mean()
        avg_latency = table["推理耗时(ms)"].mean()
        metric_cols = st.columns(4)
        metric_cols[0].metric("视频时长", f"{duration:.1f} 秒")
        metric_cols[1].metric("平均画面人数", f"{avg_people:.1f}")
        metric_cols[2].metric("平均抬头姿态比例", f"{avg_head_up:.1f}%")
        metric_cols[3].metric("平均推理耗时", f"{avg_latency:.0f} ms")
        if bool(table["模拟结果"].any()):
            st.warning("本次视频分析使用了模拟结果，不能作为真实分析结论。")

        chart_col, frame_col = st.columns([1.5, 1], gap="large")
        with chart_col:
            st.subheader("课堂状态时间趋势")
            trend = table.set_index("时间(秒)")[["抬头姿态比例(%)", "姿态预警比例(%)"]]
            st.line_chart(trend, color=["#1d8a72", "#d29623"], height=360)
        with frame_col:
            st.subheader("最后采样画面")
            if last_frame:
                st.image(last_frame, width="stretch")
            st.info(f"平均姿态预警比例为 {avg_alert:.1f}%。请结合课程环节解释趋势，避免把姿态直接等同于专注度。")

        st.dataframe(table, width="stretch", hide_index=True)
        v1, v2 = st.columns(2)
        v1.download_button("下载视频趋势 CSV", table.to_csv(index=False).encode("utf-8-sig"), "视频姿态趋势.csv", "text/csv", width="stretch")
        summary = {"video": uploaded.name, "duration_seconds": duration, "sample_count": len(table),
                   "average_head_up_rate": avg_head_up, "average_posture_alert_rate": avg_alert,
                   "average_visible_students": avg_people, "samples": table.to_dict(orient="records")}
        v2.download_button("下载视频分析 JSON", json.dumps(summary, ensure_ascii=False, indent=2).encode("utf-8"), "视频分析.json", "application/json", width="stretch")


def sidebar_settings():
    with st.sidebar:
        st.title("检测控制台")
        st.caption("建议先使用默认参数，在误检或漏检明显时再调整。")
        confidence = st.slider("课堂姿态置信度", 0.10, 0.80, 0.25, 0.05)
        enable_phone = st.toggle("启用手机检测", value=True)
        phone_confidence = st.slider("手机置信度", 0.10, 0.80, 0.25, 0.05, disabled=not enable_phone)
        device_label = st.selectbox("推理设备", ["自动选择", "CPU", "GPU 0"])
        device = {"自动选择": None, "CPU": "cpu", "GPU 0": "0"}[device_label]
        with st.expander("高级设置"):
            model_path = Path(st.text_input("课堂模型权重", str(DEFAULT_MODEL_PATH)))
            phone_model_path = Path(st.text_input("手机模型权重", str(DEFAULT_PHONE_MODEL_PATH)))
            agnostic_nms = st.checkbox("跨类别重叠框去重", True)
            show_confidence = st.checkbox("显示置信度", True)
            line_width = st.slider("检测框粗细", 1, 6, 3)
            demo_mode = st.checkbox("模型缺失时使用模拟结果", False, help="仅用于界面演示，不能作为模型检测证据。")
        st.divider()
        model_ok = model_path.exists() and YOLO is not None
        phone_ok = phone_model_path.exists() and YOLO is not None
        st.markdown(f"课堂模型：<span class='{'status-ok' if model_ok else 'status-warn'}'>{'就绪' if model_ok else '不可用'}</span>", unsafe_allow_html=True)
        st.markdown(f"手机模型：<span class='{'status-ok' if phone_ok else 'status-warn'}'>{'就绪' if phone_ok else '不可用'}</span>", unsafe_allow_html=True)
        st.caption("隐私：系统默认不保存上传内容；请仅处理已获授权的课堂影像。")
    return {
        "confidence": confidence, "enable_phone": enable_phone,
        "phone_confidence": phone_confidence, "device": device,
        "model_path": model_path, "phone_model_path": phone_model_path,
        "agnostic_nms": agnostic_nms, "show_confidence": show_confidence,
        "line_width": line_width, "demo_mode": demo_mode,
    }


def main():
    st.set_page_config(page_title="课堂姿态分析系统", page_icon="📊", layout="wide", initial_sidebar_state="expanded")
    inject_styles()
    settings = sidebar_settings()
    st.markdown(
        '<section class="hero"><h1>课堂姿态检测与趋势分析</h1>'
        '<p>基于 YOLO 的可观测课堂行为检测 · 图片分析 · 视频趋势 · 可导出结果</p></section>',
        unsafe_allow_html=True,
    )

    try:
        classroom_model = get_model(settings["model_path"])
        phone_model = get_model(settings["phone_model_path"]) if settings["enable_phone"] else None
    except Exception as exc:
        classroom_model, phone_model = None, None
        st.error(f"模型加载失败：{exc}")

    mode = st.segmented_control(
        "功能导航",
        ["图片分析", "视频趋势", "使用与指标说明"],
        default="图片分析",
        label_visibility="collapsed",
    )
    if mode == "图片分析":
        render_image_analysis(settings, classroom_model, phone_model)
    elif mode == "视频趋势":
        render_video_analysis(settings, classroom_model, phone_model)
    else:
        st.subheader("如何理解检测结果")
        st.markdown(
            """
            - **抬头姿态比例**：当前画面中抬头类别占全部学生姿态的比例。
            - **学习姿态比例**：抬头、低头读写、写字和举手姿态之和，仅描述可见行为。
            - **姿态预警比例**：转头和睡觉姿态占比；手机目标独立显示，避免重复计算同一学生。
            - 单帧检测不能代表持续专注度，建议以视频趋势、课程环节和人工观察综合判断。
            """
        )
        st.warning("系统不进行身份识别，也不应作为评价单个学生、纪律处分或高风险自动决策的唯一依据。")


if __name__ == "__main__":
    main()
