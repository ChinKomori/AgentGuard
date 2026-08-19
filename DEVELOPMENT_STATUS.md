# AgentGuard 开发状态

更新时间：2026-08-19

## 已完成

- 修复一键脚本退出码、PowerShell 5.1 解析、最佳模型快照、checkpoint 安全加载、ROC-AUC 内存复杂度、无界面绘图和服务输入上限。
- 离线与流式窗口统一；流式路径增加活跃实体 LRU 上限。
- 自建数据增加困难正常样本、实体隔离和横向移动场景留出；生成元信息包含文件 SHA-256。
- 查表、顺序规则、Transformer 和实际混合链路分层评测；CLI、流式分析和 Web 均使用相同混合入口。
- 依赖已精确锁定；模型权重来源说明与项目概览文档已建立，可供新开发者快速接手并从零部署。
- 完整流水线已验证：数据生成、基线、训练、评测、测试、项目验收全部成功。
- 开源化整理：删除遗留目录与流程，历史脚本与文档归档至 `legacy/`；根文档去比赛化并重命名；README 重构为开源项目主页。

## 当前指标

数据范围：自建可复现增强工程基准，400 个测试序列，不代表真实部署效果。

| 方法 | 检出率 | 误报率 | F1 | ROC-AUC |
|---|---:|---:|---:|---:|
| 异常专属词元查表 | 0.00% | 0.00% | 0.000 | 0.500 |
| Transformer 单模型 | 65.00% | 15.33% | 0.616 | 0.834 |
| 透明顺序规则 | 84.00% | 0.00% | 0.913 | 0.920 |
| 实际混合告警链路 | 97.00% | 15.33% | 0.798 | 0.971 |

## 当前验收

1. `scripts/verify_project.py`：`pass`，56 个必需文件全部存在，0 个错误。
2. `python -m unittest discover -s tests -v`：35 项测试全部通过。
3. 一键流程（数据生成 → 基线 → 训练 → 评测 → 测试）退出码为 0。

## 关键文件与哈希

- 模型：`artifacts/agentguard.pt`
  - SHA-256：`5D41A57783A42855D6188709583268385E8D59297EA4236B63B87E22AA4D7679`
  - 参数量：75,940（与实际加载 checkpoint 统计一致）
- 指标：`artifacts/evaluation/metrics.json`
  - SHA-256：`6E6A59754018A102416CDCD233BBD050BA7C984A6A24F8CF3212028A4ABC528E`
- 数据元信息：`data/demo/metadata.json`
  - SHA-256：`62F651416733AFA69B0022BAEB83270AB28FBF946A13DA9B93E726356D1CC57D`

## 复现命令

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\setup_env.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\run_all.ps1
```

第二条命令会依次完成数据、基线、训练、评测与测试。