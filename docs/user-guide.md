# AgentGuard 用户指南

AgentGuard 是一个基于行为序列建模的 AI Agent 异常检测系统：把 Agent 工具调用与主机进程、网络、文件、注册表等事件统一编码为行为序列，用轻量 Transformer 与透明顺序规则融合检测异常行为，并为每条告警输出关键事件、原始日志证据和自然语言解释。

## 1. 环境与安装

支持 Windows 10/11 与 macOS（Intel / Apple Silicon），推荐 Python 3.11 或 3.12；CPU 即可运行，建议 8 GB 内存。

- Windows：执行 `setup_env.ps1`
- macOS：执行 `setup_env.sh`

```powershell
# Windows PowerShell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup_env.ps1
```

```bash
# macOS
./setup_env.sh
```

脚本会创建项目本地 `.venv`，并按 `requirements.txt` 安装精确版本依赖。

完整复现（数据生成 → 基线 → 训练 → 评测 → 测试 → 材料生成 → 打包）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_all.ps1
```

```bash
./run_all.sh
```

## 2. 启动本地演示台

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_demo.ps1
```

```bash
./run_demo.sh
```

浏览器访问 `http://127.0.0.1:8080`（服务默认只监听本机）。页面加载模型、指标和告警数据后，点击“运行演示检测”即可。

端口被占用时：

```powershell
.\.venv\Scripts\python.exe scripts\serve.py --host 127.0.0.1 --port 8081
```

```bash
.venv/bin/python scripts/serve.py --host 127.0.0.1 --port 8081
```

![系统启动与主界面](../artifacts/evaluation/dashboard.png)

## 3. 输入日志格式

自有日志采用 UTF-8 JSONL，每个实体的事件按 `timestamp` 排序，适配层再切分为长度 24、步长 8 的行为窗口。每行一个 JSON 事件，最低必填字段为 `timestamp`、`entity_id`、`event_type`、`action`：

```json
{"timestamp":"2026-06-01T09:00:00Z","entity_id":"agent-01","source":"agent","event_type":"tool","action":"read","object_type":"file","object_name":"project.md","result":"success"}
```

![日志输入示例](../artifacts/evaluation/guide_input_example.png)

命令行分析：

```bash
python scripts/analyze.py input.jsonl
```

输入仅限已授权且已脱敏的数据；不要在日志中写入 API Key、Token、Cookie 或个人身份信息。

## 4. 告警结果

告警同时保留实体、严重等级、风险分、解释和关键事件，可从 `artifacts/evaluation/alerts.jsonl` 回查原始证据。

![告警结果页面](../artifacts/evaluation/guide_alert_result.png)

## 5. 上传日志演示

页面支持直接上传 `.log`、`.jsonl` 或 `.txt` 文件，可自动识别：

- AgentGuard JSONL；
- Loghub BGL 原始日志；
- Loghub HDFS 原始日志。

上传状态条会显示当前文件名、解析器、事件数、告警数和失败原因；上传完一个日志后可点击“更换日志”继续选择其它文件。

![上传日志后的状态反馈与更换日志入口](../artifacts/evaluation/upload_log_feedback.png)

`data/upload_logs/` 提供三个示例（Loghub BGL/HDFS 公共样本需先按 `docs/12_三类真实补充数据输入输出说明.md` 的下载→转换流程获取后上传）：

| 文件 | 内容 |
|---|---|
| `02_controlled_security_chain.log` | 可控异常行为链 |
| `03_local_normal_snapshot.log` | 本机正常行为快照 |
| `04_demo_mixed_dataset.log` | 混合测试日志（多实体、多场景） |

## 6. 模型分、规则分与证据链

- 模型分：反映行为序列相对训练基线的上下文偏离；
- 规则分：反映透明、严格有序的高风险行为链命中；
- 混合分：用于最终告警决策。

当前 97% 检出率是模型与规则融合后的混合系统结果，不是 Transformer 单模型成绩。

![模型分、规则分与证据链](../artifacts/evaluation/guide_score_evidence.png)

## 7. 自有数据训练与故障处理

把已授权且脱敏的 `train.jsonl` / `validation.jsonl` / `test.jsonl` 放入 `data/local`，然后运行：

```bash
python scripts/train.py
python scripts/evaluate.py
```

常见问题：

- 端口占用：使用 `serve.py --port 8081`；
- 模型缺失：先运行 `generate_demo_data.py`、`train.py`；
- 字段错误：检查 `timestamp`、`entity_id`、`event_type`、`action`；
- 断网/离线环境不影响核心功能。

## 8. 部署安全边界

服务默认仅监听本机 `127.0.0.1`。真实部署前应补充：身份认证与访问控制、TLS、上传大小与频率限制、日志脱敏与敏感字段过滤、访问审计与模型漂移监测。当前自建工程基准结果不能直接外推到生产环境。