# AgentGuard

AgentGuard 是一个基于行为序列建模的 AI Agent 异常检测系统：把 AI Agent 的输入、工具调用、记忆和权限行为，与主机进程、网络、文件、注册表事件统一编码为行为序列，使用轻量 Transformer 与透明顺序规则融合生成告警，并为每条告警输出关键事件、原始日志证据和自然语言解释。

## Features

- **行为序列异常检测**：将跨 Agent 与主机的离散事件按实体与时间组织为重叠窗口，检测上下文层面的异常行为链。
- **Transformer 多任务建模**：轻量 Transformer 同时执行窗口异常分类与下一事件预测。
- **透明规则基线**：内置只识别严格顺序高风险行为链的透明规则，作为可解释的非学习基线。
- **混合告警**：实际告警取 `max(模型分数, 规则分数)`，并分别保留两种分数来源。
- **证据链解释**：每条告警输出按注意力/惊异度排序的关键事件、自然语言解释与原始日志证据。
- **JSONL / LogHub 数据接入**：支持 AgentGuard JSONL、Loghub BGL、Loghub HDFS 原始日志的自动识别与转换。

## Architecture

核心数据流：

```text
schema  ->  data  ->  model  ->  engine  ->  metrics
```

- `schema`：统一事件结构 `BehaviorEvent` 与字段校验。
- `data`：行为词表、滑窗（长度 24 / 步长 8）、序列数据集。
- `model`：轻量可解释 Transformer（窗口分类 + 下一事件预测）。
- `engine`：训练、checkpoint 安全加载、推理、告警解释与证据生成。
- `metrics`：检出率 / 误报率 / F1 / ROC-AUC 计算与阈值选择。

Web 服务入口：`scripts/serve.py` 提供本地演示台（`web/index.html`），默认监听 `127.0.0.1:8080`，通过 `/api/health`、`/api/demo`、`/api/upload-log`、`/api/analyze` 等接口对外提供检测能力。

## Quick Start

```powershell
# Windows PowerShell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup_env.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_demo.ps1
```

```bash
# macOS
./setup_env.sh
./run_demo.sh
```

浏览器访问 `http://127.0.0.1:8080`。

## Usage

- **本地 Web Demo**：`run_demo.ps1` / `run_demo.sh` 启动本地演示台，支持运行演示检测、本机快照、可控安全测试与上传日志分析。
- **CLI 分析**：`python scripts/analyze.py input.jsonl` 对单文件执行混合检测。
- **流式分析**：`python scripts/analyze_stream.py data/local/test.jsonl --max-active-entities 10000 --output artifacts/local_alerts.jsonl`，对活跃实体数量设置上限并按 LRU 回收。

## Input Format

每行一个 JSON 事件，最低必填字段为 `timestamp`、`entity_id`、`event_type`、`action`：

```json
{"timestamp":"2026-06-01T09:00:00Z","entity_id":"agent-01","source":"agent","event_type":"tool","action":"read","object_type":"file","object_name":"project.md","result":"success"}
```

标签（`label`、`scenario`、`risk_hint`）仅用于训练与评测，线上检测不依赖它们。

## Evaluation

以下数字严格取自 `artifacts/evaluation/metrics.json` 与 `artifacts/evaluation/baselines.json`，未做任何修改。测试集为 400 个行为序列（100 个异常、300 个正常），划分采用实体隔离与场景留出。

| 方法 | 检出率 | 误报率 | F1 | ROC-AUC |
|---|---:|---:|---:|---:|
| Token lookup baseline（异常专属词元查表） | 0.00% | 0.00% | 0.000 | 0.500 |
| Transformer only | 65.00% | 15.33% | 0.616 | 0.834 |
| Transparent rules（透明顺序规则） | 84.00% | 0.00% | 0.913 | 0.920 |
| Hybrid system（混合告警链路） | **97.00%** | **15.33%** | **0.798** | **0.971** |

**特别说明：97.00% 是 Transformer 与透明规则融合后的混合系统结果，不是 Transformer 单模型结果。** Transformer 单模型检出率为 65.00%，透明顺序规则为 84.00%；系统在告警中分别保留模型分数、规则分数与混合分数，避免归因混淆。

混合方式为 `max(Transformer 分数, 顺序规则分数)`。该结果来自自建可复现工程基准，用于证明代码、训练、评测与演示链路可复现，不代表真实生产环境效果。

## Results

| 方法 | 检出率 | 误报率 | F1 | ROC-AUC |
|---|---:|---:|---:|---:|
| Token lookup baseline | 0.00% | 0.00% | 0.000 | 0.500 |
| Transformer only | 65.00% | 15.33% | 0.616 | 0.834 |
| Transparent rules | 84.00% | 0.00% | 0.913 | 0.920 |
| Hybrid system | **97.00%** | **15.33%** | **0.798** | **0.971** |

- 测试序列：400（异常 100 / 正常 300）
- 混合系统在测试集上：检出 97 个异常、漏报 3 个，误报 46 个正常序列，精确率 67.83%
- 全部指标与告警证据见 `artifacts/evaluation/metrics.json`、`artifacts/evaluation/baselines.json`、`artifacts/evaluation/alerts.jsonl`

## Data

- `data/demo/`：固定随机种子（2026）生成的自建可复现工程基准，含困难负样本与场景留出；元数据见 `data/demo/metadata.json`。
- `data/local/`：本机正常行为快照与隔离环境可控安全测试日志（实体已加盐匿名化，仅保留进程名等脱敏字段）。
- `data/public/`：本地生成的 LogHub 派生 JSONL 目录（已加入 `.gitignore`）。**本仓库不直接分发 LogHub BGL/HDFS 原始日志**，也不分发包含原始日志内容的派生文件。
- `data/downloaded_loghub/`：`scripts/download_loghub_data.py` 下载的 LogHub 原始日志存放目录（已加入 `.gitignore`，不进入 Git）。
- `data/upload_logs/`：可直接上传演示的 `.log` 样例（可控异常链、本机正常快照、混合测试日志），均为本项目自生成/脱敏样例。

> 第三方数据说明：`data/public` 使用的 BGL / HDFS 样本来自 [logpai/loghub](https://github.com/logpai/loghub)，仅按 LogHub 许可用于 research or academic work，使用或分发需引用 LogHub 仓库与论文（详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)）。本仓库不随代码分发这些数据，请先自行下载并转换：

```powershell
python scripts/download_loghub_data.py
python scripts/convert_loghub_bgl.py data/downloaded_loghub/BGL_2k.log
python scripts/convert_loghub_hdfs.py data/downloaded_loghub/HDFS_2k.log
```

## Documentation

- [作品报告正文](docs/05_作品报告正文.md)
- [用户指南](docs/user-guide.md)
- [模型权重与依赖说明](docs/09_模型权重与依赖说明.md)
- [三类真实补充数据输入输出说明](docs/12_三类真实补充数据输入输出说明.md)
- [最终项目文档与部署说明](docs/13_最终项目文档与部署说明.md)

## Limitations

- **模型规模较小**：为 CPU 可部署的轻量 Transformer，表达能力有限。
- **当前属于原型**：面向工程闭环验证，尚未经过大规模真实环境部署。
- **真实生产环境需要进一步验证**：需在授权环境接入真实 Agent 轨迹，按角色重新校准阈值，并补充漂移监测、审计与脱敏治理。
- **演示数据结果不能视为生产环境准确率**：本项目指标来自自建可复现工程基准与公共样本格式验证，不代表真实部署效果。

## Project Structure

```text
configs/          模型与训练配置、数据接入映射模板
data/             自建基准、本地快照、公共样本与演示日志
docs/             设计、数据、文献、使用与部署文档
scripts/          生成、训练、评估、服务与工具脚本
src/agentguard/   数据、模型、训练、推理与解释核心代码
tests/            自动化测试
web/              本地可视化演示台
artifacts/        模型、指标、告警与实验图
```

## Third-party Notices

本项目依赖与第三方资料声明见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。