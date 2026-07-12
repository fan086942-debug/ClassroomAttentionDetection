# 数据集说明

本项目使用公开的 [SCBehavior Dataset](https://github.com/CCNUZFW/SCBehavior)。课程提交包不包含数据集本体，只提交数据来源、处理脚本和训练配置。

## 本项目实际数据

- 从公开仓库快照恢复并校验 400 张高分辨率课堂图片。
- 筛选后使用 329 张训练图片、37 张验证图片。
- 三类目标框共 7,091 个：`head_up` 4,480、`head_down` 1,600、`turn_head` 1,011。

类别映射：

```text
lookup       -> head_up
write + read -> head_down
turn_head    -> turn_head
```

数据筛选和 YOLO 标签转换由 `source_code/prepare_scbehavior_dataset.py` 完成。

## 本地目录

将恢复后的筛选数据放在：

```text
data/
├─ classroom.yaml
└─ dataset/
   ├─ images/
   │  ├─ train/
   │  └─ val/
   └─ labels/
      ├─ train/
      └─ val/
```

`classroom.yaml` 采用相对于配置文件目录的路径，项目移动到其他磁盘后无需修改绝对路径。运行训练或评估前，确认 `data/dataset/` 已按上述结构恢复。

## 隐私与提交

不要在课程压缩包中附带完整数据集，也不要加入未经授权的额外课堂人脸图片。报告中写明公开来源、类别映射和筛选统计即可。
