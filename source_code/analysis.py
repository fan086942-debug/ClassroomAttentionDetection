def calculate_attention_stats(detections):
    counts = {
        "head_up": 0,
        "head_down": 0,
        "turn_head": 0,
        "phone": 0,
        "sleep": 0,
        "writing": 0,
        "raise_hand": 0,
    }

    for item in detections:
        class_name = item.get("class_name")
        if class_name in counts:
            counts[class_name] += 1

    total = (
        counts["head_up"]
        + counts["head_down"]
        + counts["turn_head"]
        + counts["sleep"]
        + counts["writing"]
        + counts["raise_hand"]
    )
    head_up = counts["head_up"]
    head_down = counts["head_down"]
    phone = counts["phone"]
    risk_count = min(total, phone + counts["turn_head"] + counts["sleep"])

    attention_rate = head_up / total * 100 if total else 0
    risk_rate = risk_count / total * 100 if total else 0

    return {
        "total": total,
        "head_up": head_up,
        "head_down": head_down,
        "turn_head": counts["turn_head"],
        "phone": phone,
        "sleep": counts["sleep"],
        "writing": counts["writing"],
        "raise_hand": counts["raise_hand"],
        "attention_rate": attention_rate,
        "risk_rate": risk_rate,
    }


def build_classroom_report(stats):
    total = stats["total"]
    if total == 0:
        return "当前画面中未检测到有效学生状态，建议更换清晰的课堂图片后重新检测。"

    attention_rate = stats["attention_rate"]
    risk_rate = stats["risk_rate"]

    if attention_rate >= 75:
        level = "较高"
        suggestion = "课堂整体专注度较好，可以继续保持当前授课节奏，并适当加入提问互动。"
    elif attention_rate >= 50:
        level = "中等"
        suggestion = "课堂专注度处于中等水平，建议教师增加互动、案例讲解或随堂练习。"
    else:
        level = "较低"
        suggestion = "课堂抬头率偏低，建议调整讲授节奏，增加课堂参与环节，并关注转头或使用手机的学生。"

    return (
        f"根据检测结果，当前画面共识别到 {total} 名学生状态，其中 "
        f"{stats['head_up']} 人处于抬头听课状态，{stats['head_down']} 人处于低头学习状态，"
        f"{stats['turn_head']} 人处于转头状态，检测到 {stats['phone']} 个手机目标。"
        f"课堂抬头率为 {attention_rate:.1f}%，"
        f"异常状态比例为 {risk_rate:.1f}%，整体专注度{level}。{suggestion}"
    )
