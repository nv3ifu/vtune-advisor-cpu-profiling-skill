# VTune + Advisor CPU Profiling Skill (Windows)

面向 Windows 平台的 Intel VTune Profiler 与 Intel Advisor 命令行性能分析 Skill。
专注 CPU 端瓶颈分析，提供采集、报告导出与自动诊断建议。

## 核心能力
- VTune CLI 一键采集（performance-snapshot / hotspots / threading / uarch-exploration / memory-access 等）
  - **注意**：`uarch-exploration` 与 `memory-access` 需要**管理员权限**运行。
- Advisor CLI 一键采集（survey / tripcounts / dependencies / vectorization 等）
- 自动导出 CSV，并生成 Markdown + JSON 诊断报告
- 适配 Windows 路径与 PowerShell 工作流

## 系统要求
- Windows 10/11 或 Windows Server
- Intel VTune Profiler 2025.4+（CLI: `vtune`）
- Intel Advisor 2025.1+（CLI: `advisor`）
- Python 3.8+（用于解析 CSV，可选）

## 快速开始
1. 环境检查
```powershell
powershell -ExecutionPolicy Bypass -File check_env.ps1
```

2. 一键采集 + 生成报告
```powershell
powershell -ExecutionPolicy Bypass -File examples\auto_profile.ps1 -App .\your_app.exe -AppArgs "--size" "1024"
```

3. 手动解析 CSV
```powershell
python tools\vtune_advisor_report.py --input-dir .\analysis_output --out-md .\analysis_output\analysis\report.md --out-json .\analysis_output\analysis\report.json
```

## 输出目录
```
analysis_output/
├── vtune_reports/          # VTune 结果与 CSV
├── advisor_reports/        # Advisor 结果与 CSV
└── analysis/               # 自动诊断报告
```

## 常用 VTune CLI 示例
```powershell
# 采集 Hotspots
vtune -collect hotspots -result-dir .\vtune_reports\hs -- .\your_app.exe

# 导出 CSV 报告
vtune -report hotspots -r .\vtune_reports\hs -format csv -report-output .\vtune_reports\hotspots.csv
```

## 常用 Advisor CLI 示例
```powershell
# Survey 采集
advisor --collect=survey --project-dir=.\advisor_reports\adv --search-dir src:=.\src -- .\your_app.exe

# 导出 Survey CSV
advisor --report=survey --project-dir=.\advisor_reports\adv --format=csv --report-output .\advisor_reports\survey.csv
```

## 项目结构
```
vtune-advisor-cpu-profiling-skill/
├── README.md
├── SKILL.md
├── AGENTS_COMPATIBILITY.md
├── LICENSE
├── install.ps1
├── check_env.ps1
├── examples/
│   ├── README.md
│   └── auto_profile.ps1
└── tools/
    ├── vtune_advisor_report.py
    └── configs/thresholds.json
```

## 说明
- 本项目命令与选项基于 VTune 2025.4 CLI 章节与 Advisor CLI 参考。
- 诊断规则采取保守阈值，避免过度结论化。

## 致谢
本项目思路来自 [ncu-cuda-profiling-skill](https://github.com/maxiaosong1124/ncu-cuda-profiling-skill)。
