# 基于 YOLO 的课堂抬头率检测与学习状态分析系统

本项目用于课程大作业，可对课堂图片和视频中的可见学生姿态进行检测，识别抬头、低头读写、转头等行为，并通过独立的 COCO 预训练模型检测手机目标。系统统计抬头姿态比例、学习姿态比例和姿态预警比例，生成时间趋势与谨慎的课堂画面分析说明。

![课堂状态检测效果](docs/assets/demo_detection.jpg)

| 快速浏览 | 文件 |
|---|---|
| 课程报告 | [课堂抬头率检测系统_课程报告.docx](docs/report/课堂抬头率检测系统_课程报告.docx) |
| 项目陈述 | [课堂抬头率检测系统_项目陈述.pptx](docs/ppt/课堂抬头率检测系统_项目陈述.pptx) |
| 功能演示 | [课堂抬头率检测系统_功能演示_无旁白.mp4](docs/video/课堂抬头率检测系统_功能演示_无旁白.mp4) |
| 自主测试报告 | [项目完成证明与自主测试报告.docx](docs/report/项目完成证明与自主测试报告.docx) |
| 自动化测试证据 | [自动化烟雾测试结果.json](docs/test_evidence/自动化烟雾测试结果.json) |

## 已实现功能

- 内置课堂示例、图片上传和摄像头拍摄
- 视频抽样分析、抬头姿态与预警比例时间趋势
- YOLO11n 课堂行为检测：抬头、低头学习、转头
- YOLO11n COCO 手机目标检测
- 学生姿态数、分类人数、抬头姿态比例和姿态预警统计
- 中文检测框、双模型独立阈值、设备选择和检测明细表
- 标注图片、CSV 和 JSON 结果导出
- 自动生成课堂画面分析文字，并明确单帧姿态不等同于专注度
- 训练、评估、数据恢复与数据筛选脚本
- 报告、PPT、实习实训日志和提交清单模板
- 可重复运行的自动化烟雾测试与个人完成证明报告

## 模型结构

系统采用双模型融合：

```text
课堂图片
├─ 自训练 YOLO11n -> head_up / head_down / turn_head
└─ COCO YOLO11n  -> cell phone
                  ↓
         统计、可视化与状态分析
```

手机框只表示手机目标，不重复计入学生总人数，也不直接并入姿态预警率。手机尚未与具体学生关联，避免同一学生因“转头 + 手机”被重复计算。

## 数据集与训练结果

课堂行为数据来自公开的 [SCBehavior Dataset](https://github.com/CCNUZFW/SCBehavior)。原始 Git LFS 图片和标签已通过项目脚本恢复并完成可读性校验。

筛选后的数据包括 329 张训练图片、37 张验证图片和 7091 个目标框：

```text
lookup       -> head_up       4480 个框
write + read -> head_down     1600 个框
turn_head    -> turn_head     1011 个框
```

YOLO11n 在 RTX 4070 Laptop GPU 上训练 60 个 epoch，在原始数据划分上的基线结果：

| 指标 | 结果 |
|---|---:|
| Precision | 0.716 |
| Recall | 0.766 |
| mAP50 | 0.802 |
| mAP50-95 | 0.582 |

详细分项见 `docs/report/训练结果.md`。

> 数据审计发现原训练集与验证集中存在同机位近似场景。上述指标适合作为当前基线，不应视为跨教室泛化结论。重新训练前应按教室、摄像机或连续序列进行分组划分，并保留独立场景测试集。

### 训练可视化

![训练过程指标曲线](docs/assets/training_results.png)

![归一化混淆矩阵](docs/assets/training_confusion_matrix.png)

![验证集预测示例](docs/assets/validation_predictions.jpg)

## 目录结构

```text
课堂抬头率检测系统/
├─ source_code/              系统、训练、评估和数据处理代码
├─ data/                     数据说明、训练配置和本地数据集
├─ weights/
│  ├─ best.pt               自训练课堂行为模型
│  └─ yolo11n.pt            COCO 手机检测模型
├─ runs/                     本地训练输出，Git 中仅保留精选展示图
├─ docs/
│  ├─ assets/                演示图、训练曲线和混淆矩阵
│  ├─ report/                课程报告与自主测试报告
│  ├─ ppt/                   项目陈述 PPT
│  ├─ video/                 演示视频与双人讲解稿
│  └─ logs/                  两名成员的实习实训日志
├─ requirements.txt
└─ README.md
```

## 本机运行

项目环境已经安装在 `.venv`，直接运行：

```powershell
.\.venv\Scripts\python.exe -m streamlit run .\source_code\app.py
```

浏览器访问：

```text
http://localhost:8501
```

系统默认使用内置示例和真实模型，也可切换为上传图片。

在未配置环境的新电脑上，先在项目根目录执行：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

安装完成后运行 `启动系统.bat`。没有 NVIDIA CUDA 环境时可使用 CPU 推理，速度会慢一些；模型权重和默认示例已包含在提交包的源码目录中。

## 自主测试与完成证明

先运行自动化烟雾测试：

```powershell
.\.venv\Scripts\python.exe .\source_code\smoke_test.py --device 0
```

脚本会检查关键文件、统计公式、训练数据、默认样例真实推理、跨类别 NMS 去重和手机检测分支，并生成：

```text
docs/test_evidence/自动化烟雾测试结果.json
```

运行轻量单元测试：

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s .\source_code -p "test_*.py" -v
```

检查 YOLO 标签以及训练/验证集近似场景泄漏：

```powershell
.\.venv\Scripts\python.exe .\source_code\audit_dataset_split.py `
  --output .\docs\test_evidence\数据集划分审计.json
```

审计脚本发现可疑近似场景时会返回非零退出码，便于在自动化流程中阻止不可靠的数据划分进入训练。

本人现场测试、证据命名和答辩抽测题见：

```text
docs/report/项目完成证明与自主测试报告.docx
docs/report/自主测试执行清单.md
```

## 重新训练

```powershell
.\.venv\Scripts\python.exe .\source_code\prepare_scbehavior_dataset.py
.\.venv\Scripts\python.exe .\source_code\train.py --model .\weights\yolo11n.pt --epochs 60 --batch 16 --device 0
.\.venv\Scripts\python.exe .\source_code\evaluate.py --device 0
```

训练完成后，最优权重会自动复制到 `weights/best.pt`。

## 两人分工建议

同学 A：数据集恢复与清洗、类别设计、YOLO 模型训练、评估和效果优化。

同学 B：系统界面、双模型融合、统计分析模块、课程报告、PPT 和演示视频。

贡献比可根据实际工作记录填写，例如：

```text
同学A：同学B = 5.1：4.9
```

课程提交时不需要打包 `.venv`、`downloads`、`data/raw` 和完整训练数据集；报告中写明数据来源即可。

完成姓名、学号和课程信息替换后，可在项目根目录运行 `生成提交包.ps1`，压缩包会生成到 `提交包/`。
