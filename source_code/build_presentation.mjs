import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";

const TOOL_WORKSPACE = "C:/Users/LENOVO/AppData/Local/Temp/codex-presentations/classroom-yolo";
const ROOT = "E:/创新综合实训/课堂抬头率检测系统";
const ASSETS = `${ROOT}/docs/assets`;
const RUNS = `${ROOT}/runs/classroom_yolo11n_60e`;
const OUTPUT = `${TOOL_WORKSPACE}/output`;

const artifactTool = await import(
  pathToFileURL(`${TOOL_WORKSPACE}/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs`).href
);
const { Presentation, PresentationFile, layers, shape, table, text } = artifactTool;
const { buildSlide07 } = await import(pathToFileURL(`${TOOL_WORKSPACE}/slide-07.mjs`).href);
const { buildSlide08 } = await import(pathToFileURL(`${TOOL_WORKSPACE}/slide-08.mjs`).href);
const { buildSlide09 } = await import(pathToFileURL(`${TOOL_WORKSPACE}/slide-09.mjs`).href);
const { buildSlide10 } = await import(pathToFileURL(`${TOOL_WORKSPACE}/slide-10.mjs`).href);
const { buildSlide19 } = await import(pathToFileURL(`${TOOL_WORKSPACE}/slide-19.mjs`).href);
const { buildSlide26 } = await import(pathToFileURL(`${TOOL_WORKSPACE}/slide-26.mjs`).href);

const FONT = "Microsoft YaHei";
const INK = "#101828";
const MUTED = "#667085";
const BLUE = "#2E74B5";
const BLUE_STRONG = "#3D8DFF";
const GREEN = "#2AA658";
const ORANGE = "#D97724";
const GOLD = "#B67A13";
const RED = "#9B1C1C";

function rich(textValue, size = 24, options = {}) {
  return {
    runs: [
      {
        run: textValue,
        textStyle: {
          fontSize: `${size}px`,
          typeface: FONT,
          color: options.color ?? INK,
          bold: options.bold ?? false,
        },
      },
    ],
    spaceAfter: options.spaceAfter ?? 600,
    paragraphStyle: {
      lineSpacingPercent: options.lineSpacingPercent ?? 112000,
    },
  };
}

function title(textValue, size = 48) {
  return rich(textValue, size, {
    bold: true,
    color: INK,
    spaceAfter: 200,
    lineSpacingPercent: 100000,
  });
}

function sectionLabel(textValue, color = BLUE) {
  return rich(textValue, 20, {
    bold: true,
    color,
    spaceAfter: 500,
  });
}

function body(textValue, size = 23, color = INK) {
  return rich(textValue, size, {
    color,
    spaceAfter: 700,
    lineSpacingPercent: 116000,
  });
}

function stat(textValue, color = INK) {
  return rich(textValue, 48, {
    bold: true,
    color,
    spaceAfter: 200,
    lineSpacingPercent: 100000,
  });
}

function asArrayBuffer(buffer) {
  return buffer.buffer.slice(buffer.byteOffset, buffer.byteOffset + buffer.byteLength);
}

async function addEvidenceImage(slide, imagePath, contentType, fit = "contain") {
  const bytes = await fs.readFile(imagePath);
  slide.images.add({
    blob: asArrayBuffer(bytes),
    contentType,
    alt: path.basename(imagePath),
    fit,
    position: { left: 658.17, top: 41.62, width: 581.6, height: 588.14 },
    geometry: "roundRect",
    borderRadius: "rounded-md",
  });
}

async function buildEvidenceImageSlide(
  presentation,
  { titleText, subtitleText, imagePath, contentType, pageNumber },
) {
  const slide = presentation.slides.add();
  slide.compose(
    layers(
      { name: "classroom-project#full-evidence", width: "fill", height: "fill" },
      [
        text([title(titleText, 48)], {
          name: "full-evidence-title",
          position: { left: 41.33, top: 36.12 },
          width: 1197.33,
          height: 82,
          style: {
            fontSize: "48px",
            typeface: FONT,
            color: INK,
            alignment: "left",
            verticalAlignment: "top",
            autoFit: "shrinkText",
            insets: { top: 0, right: 0, bottom: 0, left: 0 },
          },
        }),
        text([body(subtitleText, 22, MUTED)], {
          name: "full-evidence-subtitle",
          position: { left: 41.33, top: 118 },
          width: 1197.33,
          height: 64,
          style: {
            fontSize: "22px",
            typeface: FONT,
            color: MUTED,
            alignment: "left",
            autoFit: "shrinkText",
            insets: { top: 0, right: 0, bottom: 0, left: 0 },
          },
        }),
        shape({
          name: "full-evidence-backing",
          geometry: "roundRect",
          fill: "#F4F6F9",
          line: { style: "solid", width: 1, fill: "#B8BCC4" },
          position: { left: 55, top: 190 },
          width: 1170,
          height: 430,
        }),
        text([rich(String(pageNumber), 13, { color: INK, spaceAfter: 0 })], {
          name: "full-evidence-footer",
          position: { left: 1184.18, top: 659.24 },
          width: 54.48,
          height: 25.33,
          style: {
            fontSize: "13px",
            typeface: FONT,
            color: INK,
            alignment: "right",
            verticalAlignment: "bottom",
            autoFit: "none",
            insets: { top: 0, right: 0, bottom: 0, left: 0 },
          },
        }),
      ],
    ),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
  const bytes = await fs.readFile(imagePath);
  slide.images.add({
    blob: asArrayBuffer(bytes),
    contentType,
    alt: path.basename(imagePath),
    fit: "contain",
    position: { left: 70, top: 205, width: 1140, height: 400 },
  });
  return slide;
}

function buildMetricsTableSlide(presentation, pageNumber) {
  const slide = presentation.slides.add();
  slide.compose(
    layers(
      { name: "classroom-project#metrics-table", width: "fill", height: "fill" },
      [
        text([title("转头类别仍是下一轮优化重点")], {
          name: "metrics-table-title",
          position: { left: 41.33, top: 36.12 },
          width: 1197.33,
          height: 92,
          style: {
            fontSize: "48px",
            typeface: FONT,
            color: INK,
            alignment: "left",
            verticalAlignment: "top",
            autoFit: "shrinkText",
            insets: { top: 0, right: 0, bottom: 0, left: 0 },
          },
        }),
        text(
          [
            sectionLabel("分类指标"),
            body("抬头和低头已形成较稳定区分；转头受样本量、侧脸尺度和遮挡影响，Recall 为 0.576。", 22, MUTED),
          ],
          {
            name: "metrics-table-intro",
            position: { left: 41.33, top: 122 },
            width: 1197.33,
            height: 110,
            style: {
              fontSize: "22px",
              typeface: FONT,
              color: INK,
              alignment: "left",
              autoFit: "shrinkText",
              insets: { top: 0, right: 0, bottom: 0, left: 0 },
            },
          },
        ),
        shape({
          name: "table-backing",
          geometry: "rect",
          fill: "#F4F6F9",
          line: { style: "solid", width: 1, fill: "#B8BCC4" },
          position: { left: 41.33, top: 200 },
          width: 1197.33,
          height: 302,
        }),
        table({
          name: "validation-metrics-table",
          rows: 4,
          columns: 5,
          values: [
            ["类别", "Precision", "Recall", "mAP50", "mAP50-95"],
            ["抬头 head_up", "0.797", "0.936", "0.929", "0.680"],
            ["低头 head_down", "0.717", "0.787", "0.811", "0.585"],
            ["转头 turn_head", "0.633", "0.576", "0.666", "0.480"],
          ],
          columnWidths: [357.33, 210, 210, 210, 210],
          position: { left: 41.33, top: 200 },
          width: 1197.33,
          height: 300,
        }),
        text([rich(String(pageNumber), 13, { color: INK, spaceAfter: 0 })], {
          name: "metrics-table-footer",
          position: { left: 1184.18, top: 659.24 },
          width: 54.48,
          height: 25.33,
          style: {
            fontSize: "13px",
            typeface: FONT,
            color: INK,
            alignment: "right",
            verticalAlignment: "bottom",
            autoFit: "none",
            insets: { top: 0, right: 0, bottom: 0, left: 0 },
          },
        }),
      ],
    ),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
  return slide;
}

function buildTimelineSlide(presentation, tokens) {
  const slide = presentation.slides.add();
  const textStyle = {
    fontSize: "32px",
    typeface: FONT,
    color: INK,
    alignment: "left",
    autoFit: "shrinkText",
    insets: { top: 0, right: 0, bottom: 0, left: 0 },
  };
  slide.compose(
    layers(
      { name: "classroom-project#timeline", width: "fill", height: "fill" },
      [
        text([tokens.footer1], {
          name: "timeline-footer",
          position: { left: 1184.18, top: 659.24 },
          width: 54.48,
          height: 25.33,
          style: { ...textStyle, fontSize: "13.33px", alignment: "right", verticalAlignment: "bottom" },
        }),
        text([tokens.title], {
          name: "timeline-title",
          position: { left: 41.33, top: 36.12 },
          width: 1197.33,
          height: 109.97,
          style: { ...textStyle, fontSize: "48px", verticalAlignment: "top" },
        }),
        shape({
          name: "timeline-rule",
          geometry: "straightConnector1",
          fill: "none",
          line: { style: "solid", width: 1, fill: INK },
          position: { left: 41.33, top: 354.2 },
          width: 1197.33,
          height: 0.03,
        }),
        ...[41.33, 452.67, 864.28].map((left, index) =>
          shape({
            name: `timeline-dot-${index + 1}`,
            geometry: "ellipse",
            fill: INK,
            position: { left, top: 348.58 },
            width: 11.24,
            height: 11.24,
          }),
        ),
        ...[
          [tokens.label1, 41.33],
          [tokens.label2, 452.67],
          [tokens.label3, 864.28],
        ].map(([content, left], index) =>
          text([content], {
            name: `timeline-label-${index + 1}`,
            position: { left, top: 298.51 },
            width: 260,
            height: 34,
            style: { ...textStyle, fontSize: "21.33px" },
          }),
        ),
        ...[
          [tokens.body1, 41.33],
          [tokens.body2, 452.67],
          [tokens.body3, 864.28],
        ].map(([content, left], index) =>
          text([content.titleHere, content.loremIpsumDolorSitAmetConsecteturAdipiscing], {
            name: `timeline-body-${index + 1}`,
            position: { left, top: 401.33 },
            width: 331.35,
            height: 190,
            style: textStyle,
          }),
        ),
      ],
    ),
    { frame: { left: 0, top: 0, width: 1280, height: 720 }, baseUnit: 1 },
  );
  return slide;
}

async function buildDeck() {
  await fs.mkdir(OUTPUT, { recursive: true });
  const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });

  const cover = buildSlide08(presentation, {
    title: title("课程项目陈述", 46),
    body1: {
      titleHere: title("基于 YOLO 的\n课堂抬头率检测与\n课堂状态分析系统", 50),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body(
        "两人小组｜真实训练｜可运行应用\n【成员A姓名】 · 【成员B姓名】\n2026 年 7 月",
        24,
        MUTED,
      ),
    },
    footer1: "1",
  });
  await addEvidenceImage(cover, `${ASSETS}/demo_detection.jpg`, "image/jpeg", "contain");

  buildSlide09(presentation, {
    title: title("把课堂观察变成可复核的画面级状态数据", 47),
    body1: {
      topic: sectionLabel("项目目标"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body(
        "输入一张课堂图片，定位每名学生的外显姿态，输出抬头率、状态分布与风险提示。",
        23,
        MUTED,
      ),
      loremIpsumDolorSitAmetConsecteturAdipiscing2: body("指标用于辅助观察，不替代教学评价。", 22, RED),
    },
    body2: {
      titleHere: sectionLabel("检测"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("抬头、低头学习、转头三类状态", 22),
    },
    body3: {
      titleHere: sectionLabel("统计"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("人数、抬头率、风险提示比例", 22),
    },
    body4: {
      titleHere: sectionLabel("交付"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("网页系统、权重、报告、PPT 与日志", 22),
    },
    footer1: "2",
  });

  buildTimelineSlide(presentation, {
    title: title("最难的一步，是把公开数据变成可用训练集", 47),
    label1: sectionLabel("01 · 恢复"),
    label2: sectionLabel("02 · 映射"),
    label3: sectionLabel("03 · 构建"),
    body1: {
      titleHere: sectionLabel("400 张图片"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("解析 Git LFS 指针\n逐张校验可读性", 22, MUTED),
    },
    body2: {
      titleHere: sectionLabel("3 类状态"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("lookup → 抬头\nread + write → 低头\nturn_head → 转头", 22, MUTED),
    },
    body3: {
      titleHere: sectionLabel("7,091 个框"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("329 张训练图\n37 张验证图", 22, MUTED),
    },
    footer1: "3",
  });

  buildSlide07(presentation, {
    title: title("三类定义兼顾可解释性与可训练性", 48),
    body1: rich("抬头 head_up\n\n4,480 个框\n核心统计类别", 25, { bold: true, color: GREEN }),
    body2: rich("低头 head_down\n\n1,600 个框\n合并阅读与书写", 25, { bold: true, color: ORANGE }),
    body3: rich("转头 turn_head\n\n1,011 个框\n少数且姿态变化大", 25, { bold: true, color: GOLD }),
    footer1: "4",
  });

  await buildEvidenceImageSlide(presentation, {
    titleText: "双模型分工，补足手机标注缺口",
    subtitleText: "自训练 YOLO11n 负责三类课堂状态；COCO YOLO11n 只检测手机目标。手机不计入学生总人数。",
    imagePath: `${ASSETS}/system_architecture.png`,
    contentType: "image/png",
    pageNumber: 5,
  });

  await buildEvidenceImageSlide(presentation, {
    titleText: "60 轮迁移学习稳定收敛",
    subtitleText: "YOLO11n｜640 × 640｜60 epochs｜batch 16｜AdamW｜RTX 4070 Laptop 8GB；约 30 轮后主要指标进入稳定区间。",
    imagePath: `${RUNS}/results.png`,
    contentType: "image/png",
    pageNumber: 6,
  });

  buildSlide19(presentation, {
    title: title("核心抬头类别达到 0.929 mAP50", 48),
    body1: {
      topic: sectionLabel("独立验证结果"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body(
        "整体 mAP50 为 0.802；抬头 Recall 达到 0.936，满足抬头率统计的核心需求。",
        23,
        MUTED,
      ),
    },
    stat1: stat("0.802", BLUE_STRONG),
    stat2: stat("0.929", GREEN),
    stat3: stat("5.2 ms", ORANGE),
    body2: body("总体 mAP50", 22),
    body3: body("抬头 mAP50", 22),
    body4: body("验证单图推理\n不含界面绘制", 21),
    footer1: "7",
  });

  buildMetricsTableSlide(presentation, 8);

  const demo = buildSlide08(presentation, {
    title: title("真实样例完成检测与统计", 42),
    body1: {
      titleHere: sectionLabel("去重后演示结果"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: rich(
        "19 名学生状态\n13 人抬头\n2 人低头学习\n4 人转头\n\n抬头率 68.4%\n风险提示 21.1%",
        27,
        { bold: true, color: INK, lineSpacingPercent: 120000 },
      ),
    },
    footer1: "9",
  });
  await addEvidenceImage(demo, `${ASSETS}/demo_detection.jpg`, "image/jpeg", "contain");

  buildSlide10(presentation, {
    title: title("系统无需代码操作即可完成现场演示", 47),
    body1: sectionLabel("一键启动 → 选择图片 → 调整阈值 → 查看结果"),
    body2: {
      loremIpsumDolorSitAmetConsecteturAdipiscing: body(
        "默认加载真实课堂样例，也支持本地 JPG/PNG。检测完成后，左侧显示中文检测框，右侧同步更新人数与抬头率。",
        24,
        MUTED,
      ),
      loremIpsumDolorSitAmetConsecteturAdipiscing2: body("底部明细表保留类别、置信度和坐标，便于复核。", 24, MUTED),
    },
    label1: body("内置真实样例", 23),
    label2: body("本地图片上传", 23),
    label3: body("置信度调节", 23),
    label4: body("中文检测框与指标", 23),
    label5: body("一键启动与缺权重兜底", 23),
    footer1: "10",
  });

  buildSlide09(presentation, {
    title: title("边界说清楚，系统才可信", 48),
    body1: {
      topic: sectionLabel("辅助观察，不做自动评价"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body(
        "抬头是一种外显姿态，不等于理解程度；所有指标只对应当前画面和当前阈值。",
        23,
        MUTED,
      ),
      loremIpsumDolorSitAmetConsecteturAdipiscing2: body("实际部署必须取得授权并优先本地推理。", 22, RED),
    },
    body2: {
      titleHere: sectionLabel("数据范围"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("验证集 37 张，跨学校泛化仍需测试", 21),
    },
    body3: {
      titleHere: sectionLabel("手机口径"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("检测的是物体，不等同于“正在看手机”", 21),
    },
    body4: {
      titleHere: sectionLabel("隐私原则"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("知情同意、最小留存、匿名汇总、禁止惩罚", 21),
    },
    footer1: "11",
  });

  buildTimelineSlide(presentation, {
    title: title("两人分工覆盖算法链路与应用链路", 47),
    label1: sectionLabel("成员 A · 5.1"),
    label2: sectionLabel("共同 · 复核"),
    label3: sectionLabel("成员 B · 4.9"),
    body1: {
      titleHere: sectionLabel("算法与数据"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("数据恢复与清洗\n训练与评估\n误差分析", 22, MUTED),
    },
    body2: {
      titleHere: sectionLabel("交叉协作"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("类别设计\n统计口径\n联调与答辩", 22, MUTED),
    },
    body3: {
      titleHere: sectionLabel("应用与交付"),
      loremIpsumDolorSitAmetConsecteturAdipiscing: body("Streamlit 与双模型\n测试与演示\n报告、PPT、视频", 22, MUTED),
    },
    footer1: "12",
  });

  buildSlide26(presentation, {
    title: sectionLabel("结论"),
    title2: title("可运行、可复现、\n可继续扩展", 76),
    title3: {
      loremIpsumDetails: body("真实数据与训练权重", 25),
      loremIpsumDetails2: body("完整系统与课程材料", 25),
      loremIpsumDetails3: body("边界清楚，改进方向明确", 25, BLUE),
    },
  });

  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    const png = await presentation.export({ slide, format: "png", scale: 1 });
    await fs.writeFile(`${OUTPUT}/${stem}.png`, new Uint8Array(await png.arrayBuffer()));
    const layout = await slide.export({ format: "layout" });
    await fs.writeFile(`${OUTPUT}/${stem}.layout.json`, await layout.text());
  }

  const montage = await presentation.export({ format: "webp", montage: true, scale: 1 });
  await fs.writeFile(`${OUTPUT}/deck-montage.webp`, new Uint8Array(await montage.arrayBuffer()));
  const snapshot = await presentation.inspect({
    kind: "slide,textbox,shape,image,table,chart",
    maxChars: 50000,
  });
  await fs.writeFile(`${OUTPUT}/deck-inspect.ndjson`, snapshot.ndjson, "utf8");
  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(`${OUTPUT}/classroom-yolo-presentation.pptx`);
}

buildDeck().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
