# 🚀 VTune + Advisor CPU Profiling Skill

**专为 AI Agent 设计的 Intel VTune & Advisor 自动化 CPU 性能分析 Skill（Windows）**

![Windows](https://img.shields.io/badge/Platform-Windows-blue) ![VTune](https://img.shields.io/badge/VTune-2025.4+-green) ![Advisor](https://img.shields.io/badge/Advisor-2025.1+-green) ![License](https://img.shields.io/badge/License-MIT-yellow)

安装后，你的 AI 助手（Claude Code、Cursor、Codex、Kimi 等）将自动掌握 **CPU 性能分析能力**，一键诊断瓶颈并给出优化建议。

---

## ✨ 核心能力

安装本 Skill 后，你的 AI 助手将能够：

```
你: 帮我分析这个程序的 CPU 性能瓶颈

AI: [自动识别 vtune-advisor-cpu-profiling skill]
    
    我来帮你分析这个程序的性能：
    
    1️⃣ 首先运行 VTune 采集性能数据...
    $ vtune -collect hotspots -result-dir vtune_result\hotspots -- .\app.exe
    
    2️⃣ 诊断结果：
    ┌─────────────────────────────────────┐
    │ 主要瓶颈: CPU_TIME_BOUND            │
    │ 热点函数: matrix_multiply (45.2%)   │
    │ L3 Cache Miss: 32% 🔴 (偏高)        │
    └─────────────────────────────────────┘
    
    3️⃣ 优化建议：
    • 优化数据访问模式，提高缓存命中率
    • 考虑使用 SIMD 向量化加速计算
    
    预期性能提升: 2-3x 🚀
```

---

## 🤖 支持的 AI 工具

| AI 工具 | 安装命令 | 自动识别 | 状态 |
|---------|----------|----------|------|
| **Claude Code** | `.\install.ps1 -Claude` | ✅ 自动识别 | ⭐ 推荐 |
| **Cursor** | `.\install.ps1 -Cursor` | ✅ Rules 自动应用 | ✅ 支持 |
| **Codex** | `.\install.ps1 -Codex` | ✅ 自动识别 | ✅ 支持 |
| **Kimi Code** | `.\install.ps1 -Kimi` | ✅ 启动即加载 | ✅ 支持 |

---

## 🚀 安装（30 秒）

### 方式一：安装到所有 AI 工具
```powershell
git clone https://github.com/nv3ifu/vtune-advisor-cpu-profiling-skill.git
cd vtune-advisor-cpu-profiling-skill
.\install.ps1 -AllAgents
```

### 方式二：安装到特定工具
```powershell
.\install.ps1 -Claude    # Claude Code
.\install.ps1 -Cursor    # Cursor
.\install.ps1 -Codex     # Codex
.\install.ps1 -Kimi      # Kimi Code
```

---

## 💡 使用示例

安装完成后，直接在你的 AI 工具中询问：

### 示例 1：热点分析
```
你: 分析这个程序为什么慢

AI: 正在使用 VTune 分析...
    
    📊 诊断报告：
    • 瓶颈类型: CPU_HOTSPOT
    • 热点函数: calculate_sum (占用 68%)
    • CPI Rate: 1.8 🔴 (偏高，存在流水线停顿)
    
    🔧 建议：
    • 检查循环内的分支预测
    • 考虑数据预取优化
```

### 示例 2：线程瓶颈
```
你: 我的多线程程序性能不理想

AI: 正在分析线程行为...
    
    📈 线程分析结果:
    ┌─────────────┬──────────┬─────────┐
    │ 指标        │ 当前值   │ 状态    │
    ├─────────────┼──────────┼─────────┤
    │ 等待时间    │ 45%      │ 🔴 高   │
    │ 锁竞争      │ 检测到   │ 🔴      │
    │ 并行效率    │ 35%      │ 🟡 偏低 │
    └─────────────┴──────────┴─────────┘
    
    🔧 建议：减少锁粒度，考虑无锁数据结构
```

### 示例 3：向量化分析
```
你: 帮我检查这个循环能否向量化

AI: 正在使用 Advisor 分析...
    
    📊 向量化报告:
    • 循环位置: main.cpp:125
    • 当前状态: 未向量化 ❌
    • 原因: 存在数据依赖
    
    🔧 修改建议：
    添加 #pragma omp simd 并重构依赖关系
    预期加速: 4-8x (AVX-512)
```

---

## 📊 诊断能力

本 Skill 支持自动识别多种瓶颈类型：

| 瓶颈类型 | 识别条件 | 优化策略 | 预期收益 |
|----------|----------|----------|----------|
| **CPU_HOTSPOT** | 单函数占比 > 30% | 算法优化、内联 | 2-5x |
| **MEMORY_BOUND** | L3 Miss > 20% | 缓存优化、预取 | 1.5-3x |
| **THREADING_WAIT** | 等待时间 > 20% | 减少锁竞争 | 1.5-2x |
| **VECTORIZATION** | 效率 < 50% | SIMD 优化 | 2-8x |
| **UARCH_BOUND** | CPI > 1.5 | 流水线优化 | 1.2-2x |

---

## 📖 系统要求

| 项目 | 要求 |
|------|------|
| 操作系统 | Windows 10/11 或 Windows Server |
| VTune | Intel VTune Profiler 2025.4+ |
| Advisor | Intel Advisor 2025.1+ |
| Python | 3.8+（用于报告生成，可选） |

### 检查环境
```powershell
powershell -ExecutionPolicy Bypass -File check_env.ps1
```

---

## ⚠️ 注意事项

以下分析类型需要 **管理员权限** 运行：
- `uarch-exploration` - 微架构探索
- `memory-access` - 内存访问分析

---

## 📁 项目结构

```
vtune-advisor-cpu-profiling-skill/
├── README.md                    # 本文件
├── SKILL.md                     # ⭐ AI Agent 核心知识库
├── AGENTS_COMPATIBILITY.md      # 多 Agent 兼容性文档
├── LICENSE                      # MIT 许可证
├── install.ps1                  # ⭐ 一键安装脚本
├── check_env.ps1                # 环境检查
├── examples/                    # 示例和工具
│   ├── README.md
│   └── auto_profile.ps1         # 自动化采集脚本
└── tools/
    ├── vtune_advisor_report.py  # Python 报告生成器
    └── configs/thresholds.json  # 诊断阈值配置
```

---

## 📄 许可证

MIT License - 自由使用和修改

---

## 🙏 致谢

本项目思路来自 [ncu-cuda-profiling-skill](https://github.com/maxiaosong1124/ncu-cuda-profiling-skill)
