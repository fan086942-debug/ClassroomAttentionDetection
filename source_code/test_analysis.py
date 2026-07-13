import unittest

from analysis import build_classroom_report, calculate_attention_stats


class AttentionStatsTests(unittest.TestCase):
    def test_empty_detections(self):
        stats = calculate_attention_stats([])
        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["head_up_rate"], 0.0)
        self.assertEqual(stats["posture_alert_rate"], 0.0)

    def test_observable_posture_metrics(self):
        detections = [
            *({"class_name": "head_up", "confidence": 0.9} for _ in range(3)),
            {"class_name": "head_down", "confidence": 0.8},
            {"class_name": "turn_head", "confidence": 0.7},
            {"class_name": "phone", "confidence": 0.6},
        ]
        stats = calculate_attention_stats(detections)
        self.assertEqual(stats["total"], 5)
        self.assertEqual(stats["phone"], 1)
        self.assertAlmostEqual(stats["head_up_rate"], 60.0)
        self.assertAlmostEqual(stats["learning_posture_rate"], 80.0)
        self.assertAlmostEqual(stats["posture_alert_rate"], 20.0)
        self.assertAlmostEqual(stats["average_confidence"], 0.8)

    def test_phone_does_not_inflate_posture_alert(self):
        stats = calculate_attention_stats([
            {"class_name": "head_up"},
            {"class_name": "phone"},
            {"class_name": "phone"},
        ])
        self.assertEqual(stats["total"], 1)
        self.assertEqual(stats["phone"], 2)
        self.assertEqual(stats["posture_alert_rate"], 0.0)

    def test_unknown_class_is_visible_to_diagnostics(self):
        stats = calculate_attention_stats([{"class_name": "new_state"}])
        self.assertEqual(stats["unknown"], 1)
        self.assertEqual(stats["total"], 0)

    def test_report_uses_cautious_language(self):
        stats = calculate_attention_stats([
            {"class_name": "head_up"},
            {"class_name": "head_down"},
        ])
        report = build_classroom_report(stats)
        self.assertIn("可观测抬头姿态比例", report)
        self.assertIn("不宜仅凭单帧", report)


if __name__ == "__main__":
    unittest.main()
