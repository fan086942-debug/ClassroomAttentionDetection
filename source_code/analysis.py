"""Business metrics and user-facing analysis for classroom detections.

The model observes posture in a frame.  It cannot infer a student's internal
attention or learning outcome, so the metric names in this module deliberately
describe only what can be observed.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping


STATE_CLASSES = (
    "head_up",
    "head_down",
    "turn_head",
    "sleep",
    "writing",
    "raise_hand",
)
KNOWN_CLASSES = (*STATE_CLASSES, "phone")


def _percentage(numerator: int, denominator: int) -> float:
    return numerator / denominator * 100 if denominator else 0.0


def calculate_attention_stats(detections: Iterable[Mapping]) -> dict:
    """Count detections and calculate observable posture metrics.

    Phones are reported independently because a phone box is not yet associated
    with a particular student.  Adding phone boxes directly to posture alerts can
    double-count one student, so ``posture_alert_rate`` only uses student-state
    detections. ``risk_rate`` remains as a compatibility alias.
    """

    counts = {class_name: 0 for class_name in KNOWN_CLASSES}
    confidences: list[float] = []
    unknown = 0

    for item in detections:
        class_name = item.get("class_name")
        if class_name in counts:
            counts[class_name] += 1
        else:
            unknown += 1
        confidence = item.get("confidence")
        if isinstance(confidence, (int, float)):
            confidences.append(float(confidence))

    total = sum(counts[class_name] for class_name in STATE_CLASSES)
    learning_posture_count = (
        counts["head_up"]
        + counts["head_down"]
        + counts["writing"]
        + counts["raise_hand"]
    )
    posture_alert_count = counts["turn_head"] + counts["sleep"]
    head_up_rate = _percentage(counts["head_up"], total)
    learning_posture_rate = _percentage(learning_posture_count, total)
    posture_alert_rate = _percentage(posture_alert_count, total)

    return {
        "total": total,
        **counts,
        "unknown": unknown,
        "learning_posture_count": learning_posture_count,
        "posture_alert_count": posture_alert_count,
        "head_up_rate": head_up_rate,
        "attention_rate": head_up_rate,  # Backwards-compatible field name.
        "learning_posture_rate": learning_posture_rate,
        "posture_alert_rate": posture_alert_rate,
        "risk_rate": posture_alert_rate,  # Backwards-compatible field name.
        "average_confidence": (
            sum(confidences) / len(confidences) if confidences else 0.0
        ),
    }


def build_classroom_report(stats: Mapping) -> str:
    """Build a cautious, evidence-aligned classroom posture summary."""

    total = int(stats["total"])
    if total == 0:
        return "当前画面中未检测到有效学生姿态。请检查拍摄角度、清晰度和检测阈值后重试。"

    head_up_rate = float(stats["head_up_rate"])
    alert_rate = float(stats["posture_alert_rate"])
    phone_text = (
        f"另检测到 {stats['phone']} 个手机目标；手机尚未与具体学生关联，因此不并入姿态预警率。"
        if stats["phone"]
        else "当前画面未检测到手机目标。"
    )

    if head_up_rate >= 75:
        observation = "当前画面的抬头姿态占比较高"
        suggestion = "可保持授课节奏，并通过提问或随堂反馈确认实际学习效果。"
    elif head_up_rate >= 50:
        observation = "当前画面的抬头姿态占比处于中等区间"
        suggestion = "可结合互动、板书和任务阶段判断低头读写是否属于正常学习活动。"
    else:
        observation = "当前画面的抬头姿态占比较低"
        suggestion = "建议结合连续视频趋势观察，不宜仅凭单帧结果判断学生是否专注。"

    return (
        f"本帧识别到 {total} 个学生姿态：抬头 {stats['head_up']}、"
        f"低头读写 {stats['head_down']}、转头 {stats['turn_head']}、"
        f"睡觉 {stats['sleep']}。可观测抬头姿态比例为 {head_up_rate:.1f}%，"
        f"姿态预警比例为 {alert_rate:.1f}%。{phone_text}{observation}，{suggestion}"
        "以上仅为单帧可见姿态描述，不宜仅凭单帧结果评价专注度。"
    )
