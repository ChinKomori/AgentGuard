# 第三方软件与资料说明

## 第三方 Python 包

本项目源码调用下列第三方 Python 包，但项目不重新分发其安装 wheel：PyTorch、NumPy、Matplotlib、python-docx、python-pptx、psutil、requests。安装时以各项目官方许可证为准。

## 参考资料与标准

项目引用的论文、NIST 标准、MITRE/OWASP 页面等仅通过文献表和链接引用，未把其内容或数据冒充本项目原创。

## 自建演示数据

`data/demo/` 由项目脚本以固定种子生成，元数据明确标注为合成工程基准；`data/upload_logs/02_*`、`03_*`、`04_*` 为本地生成或脱敏后的演示样例，不属于第三方数据。

## LogHub 数据（BGL / HDFS）

本项目使用 LogHub 的 BGL 与 HDFS 公开日志样本，仅用于演示真实系统日志格式接入与格式验证。相关说明如下：

- **来源**：https://github.com/logpai/loghub
- **数据集**：
  - **BGL**（BlueGene/L 超级计算机日志，BGL_2k 样本）：原始数据来自 LLNL，参见 Oliner & Stearley, "What Supercomputers Say: A Study of Five System Logs", DSN 2007。
  - **HDFS**（Hadoop HDFS 日志，HDFS_2k 样本）：参见 Xu et al., "Detecting large-scale system problems by mining console logs", SOSP 2009。
- **许可**：LogHub 数据集仅按 LogHub 官方许可用于 **research or academic work**。如使用或分发这些数据，需要引用 LogHub 仓库（https://github.com/logpai/loghub）和 LogHub 论文（Loghub: A Large Collection of System Log Datasets for AI-driven Log Analytics, ISSRE 2023），并按要求引用各数据集原始论文（BGL：DSN 2007；HDFS：SOSP 2009）。
- **注意**：LogHub 的数据许可与其代码仓库的软件许可不是一回事，不要把数据许可与 MIT/Apache 等代码许可证混为一谈。
- **本项目公开仓库不直接随代码分发这些第三方原始日志**，也不分发包含原始日志内容的派生 JSONL。仓库提供 `scripts/download_loghub_data.py`，用户需要自行按 LogHub 官方来源下载原始数据，再通过 `scripts/convert_loghub_bgl.py` / `scripts/convert_loghub_hdfs.py` 在本地转换使用。
