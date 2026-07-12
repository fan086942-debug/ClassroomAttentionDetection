# 模型权重说明

本仓库包含系统运行所需的两个 YOLO11n 权重：

```text
best.pt      自训练课堂状态模型：head_up / head_down / turn_head
yolo11n.pt   COCO 预训练模型：系统只使用其中的 cell phone 类别
```

系统默认读取：

```text
weights/best.pt
weights/yolo11n.pt
```

`best.pt` 在 SCBehavior 筛选数据上训练 60 个 epoch，验证集 `mAP50=0.802`、`mAP50-95=0.582`。两个权重均小于 GitHub 单文件限制，因此直接纳入仓库，无需 Git LFS。

当前文件 SHA256：

```text
best.pt:    0CB14603C091ADEE0D209EB7D99FCB09D71EE9FEDAE4F08B2B1EB4604208961D
yolo11n.pt: 0EBBC80D4A7680D14987A577CD21342B65ECFD94632BD9A8DA63AE6417644EE1
```
