# 示例与脚本

## auto_profile.ps1
一键采集 VTune + Advisor，并导出 CSV 与诊断报告。

### 基本用法
```powershell
powershell -ExecutionPolicy Bypass -File auto_profile.ps1 -App .\your_app.exe -AppArgs "--size" "1024"
```

### 常用参数
- `-OutDir` 输出目录（默认 `./analysis_output`）
- `-VTuneAnalyses` 选择 VTune 分析类型（默认 `hotspots, threading, uarch-exploration, memory-access`）
- `-AdvisorAnalyses` 选择 Advisor 分析类型（默认 `survey, tripcounts, dependencies`）
- `-SearchDir` 源码/符号搜索目录
- `-FinalizationMode` VTune finalize 模式（fast/full/deferred/none）
- `-SkipVTune` / `-SkipAdvisor` 跳过某一工具
- `-NoParse` 不运行 Python 解析器
