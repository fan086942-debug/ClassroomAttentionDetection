$ErrorActionPreference = "Stop"

$root = [System.IO.Path]::GetFullPath((Split-Path -Parent $MyInvocation.MyCommand.Path))
$outputRoot = Join-Path $root "提交包"
$stage = Join-Path $outputRoot "课堂抬头率检测系统_提交材料"
$zipPath = Join-Path $outputRoot "课堂抬头率检测系统_课程大作业_提交包.zip"

$resolvedStage = [System.IO.Path]::GetFullPath($stage)
if (-not $resolvedStage.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) {
    throw "Unsafe staging path: $resolvedStage"
}

if (Test-Path -LiteralPath $stage) {
    Remove-Item -LiteralPath $stage -Recurse -Force
}
if (Test-Path -LiteralPath $zipPath) {
    Remove-Item -LiteralPath $zipPath -Force
}

$sourceDir = Join-Path $stage "01_源代码与权重"
$reportDir = Join-Path $stage "02_课程报告"
$pptDir = Join-Path $stage "03_陈述PPT"
$videoDir = Join-Path $stage "04_演示视频与讲解稿"
$logsDir = Join-Path $stage "05_实习实训日志"
$evidenceDir = Join-Path $stage "06_训练与演示证据"
$testDir = Join-Path $stage "07_自主测试证明"

@($sourceDir, $reportDir, $pptDir, $videoDir, $logsDir, $evidenceDir, $testDir) | ForEach-Object {
    New-Item -ItemType Directory -Force -Path $_ | Out-Null
}

$sourceCodeDir = Join-Path $sourceDir "source_code"
New-Item -ItemType Directory -Force -Path $sourceCodeDir | Out-Null
Get-ChildItem -LiteralPath (Join-Path $root "source_code") -File | Copy-Item -Destination $sourceCodeDir

$weightsDir = Join-Path $sourceDir "weights"
New-Item -ItemType Directory -Force -Path $weightsDir | Out-Null
Copy-Item -LiteralPath (Join-Path $root "weights\best.pt") -Destination $weightsDir
Copy-Item -LiteralPath (Join-Path $root "weights\yolo11n.pt") -Destination $weightsDir
Copy-Item -LiteralPath (Join-Path $root "README.md") -Destination $sourceDir
Copy-Item -LiteralPath (Join-Path $root "requirements.txt") -Destination $sourceDir
Copy-Item -LiteralPath (Join-Path $root "启动系统.bat") -Destination $sourceDir

$sourceDataDir = Join-Path $sourceDir "data"
New-Item -ItemType Directory -Force -Path $sourceDataDir | Out-Null
Copy-Item -LiteralPath (Join-Path $root "data\classroom.yaml") -Destination $sourceDataDir
Copy-Item -LiteralPath (Join-Path $root "data\README.md") -Destination $sourceDataDir

$sourceAssetsDir = Join-Path $sourceDir "docs\assets"
New-Item -ItemType Directory -Force -Path $sourceAssetsDir | Out-Null
Copy-Item -LiteralPath (Join-Path $root "docs\assets\demo_original.jpg") -Destination $sourceAssetsDir
Copy-Item -LiteralPath (Join-Path $root "docs\assets\demo_detection.jpg") -Destination $sourceAssetsDir
Copy-Item -LiteralPath (Join-Path $root "docs\assets\demo_stats.json") -Destination $sourceAssetsDir

Copy-Item -LiteralPath (Join-Path $root "docs\report\课堂抬头率检测系统_课程报告.docx") -Destination $reportDir
Copy-Item -LiteralPath (Join-Path $root "docs\ppt\课堂抬头率检测系统_项目陈述.pptx") -Destination $pptDir
Copy-Item -LiteralPath (Join-Path $root "docs\video\课堂抬头率检测系统_功能演示_无旁白.mp4") -Destination $videoDir
Copy-Item -LiteralPath (Join-Path $root "docs\video\功能演示与录制流程.md") -Destination $videoDir
Copy-Item -LiteralPath (Join-Path $root "docs\video\双人讲解稿与答辩问答.md") -Destination $videoDir
Copy-Item -LiteralPath (Join-Path $root "docs\logs\成员A_实习实训日志.docx") -Destination $logsDir
Copy-Item -LiteralPath (Join-Path $root "docs\logs\成员B_实习实训日志.docx") -Destination $logsDir

Copy-Item -LiteralPath (Join-Path $root "runs\classroom_yolo11n_60e\results.png") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "runs\classroom_yolo11n_60e\confusion_matrix_normalized.png") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "runs\classroom_yolo11n_60e\BoxPR_curve.png") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "runs\classroom_yolo11n_60e\args.yaml") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "runs\classroom_yolo11n_60e\results.csv") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "docs\assets\demo_original.jpg") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "docs\assets\demo_detection.jpg") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "docs\assets\demo_stats.json") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "docs\report\训练结果.md") -Destination $evidenceDir
Copy-Item -LiteralPath (Join-Path $root "docs\提交清单.md") -Destination $stage

Copy-Item -LiteralPath (Join-Path $root "docs\report\项目完成证明与自主测试报告.docx") -Destination $testDir
Copy-Item -LiteralPath (Join-Path $root "docs\report\自主测试执行清单.md") -Destination $testDir
$smokeEvidence = Join-Path $root "docs\test_evidence\自动化烟雾测试结果.json"
if (Test-Path -LiteralPath $smokeEvidence) {
    Copy-Item -LiteralPath $smokeEvidence -Destination $testDir
}

$datasetNote = @(
    "数据集名称：SCBehavior Dataset",
    "公开来源：https://github.com/CCNUZFW/SCBehavior",
    "本项目使用公开仓库快照中实际恢复并校验的 400 张图片。",
    "筛选后数据：329 张训练图片、37 张验证图片、7,091 个三类目标框。",
    "提交包不包含数据集，请按 README 和课程报告中的说明恢复与准备数据。"
) -join [System.Environment]::NewLine
Set-Content -LiteralPath (Join-Path $stage "数据集来源说明.txt") -Value $datasetNote -Encoding UTF8

Compress-Archive -LiteralPath $stage -DestinationPath $zipPath -CompressionLevel Optimal
Write-Output "提交包已生成：$zipPath"
