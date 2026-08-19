from __future__ import annotations

import json
import re
from pathlib import Path

from _bootstrap import ROOT


REQUIRED_FILES = (
    "README.md",
    "requirements.txt",
    "setup_env.ps1",
    "setup_env.sh",
    "run_all.ps1",
    "run_all.sh",
    "run_demo.ps1",
    "run_demo.sh",
    "configs/default.json",
    "src/agentguard/__init__.py",
    "src/agentguard/adapters.py",
    "src/agentguard/baselines.py",
    "src/agentguard/data.py",
    "src/agentguard/engine.py",
    "src/agentguard/metrics.py",
    "src/agentguard/model.py",
    "src/agentguard/schema.py",
    "src/agentguard/synthetic.py",
    "scripts/analyze.py",
    "scripts/analyze_stream.py",
    "scripts/collect_local_normal.py",
    "scripts/convert_csv.py",
    "scripts/convert_loghub_bgl.py",
    "scripts/convert_loghub_hdfs.py",
    "scripts/download_loghub_data.py",
    "scripts/evaluate.py",
    "scripts/evaluate_baselines.py",
    "scripts/generate_controlled_security_logs.py",
    "scripts/generate_demo_data.py",
    "scripts/serve.py",
    "scripts/summarize_supplemental_inputs.py",
    "scripts/train.py",
    "scripts/verify_project.py",
    "docs/02_系统设计说明书.md",
    "docs/03_数据接入与真实验证指南.md",
    "docs/04_文献综述与真实来源.md",
    "docs/05_作品报告正文.md",
    "docs/09_模型权重与依赖说明.md",
    "docs/10_前沿方案对照与补强路线.md",
    "docs/12_三类真实补充数据输入输出说明.md",
    "docs/13_最终项目文档与部署说明.md",
    "docs/user-guide.md",
    "configs/otel_span_mapping.example.json",
    "configs/osquery_process_mapping.example.json",
    "configs/wazuh_alert_mapping.example.json",
    "tests/test_benchmark_quality.py",
    "tests/test_core.py",
    "tests/test_documentation_evidence.py",
    "tests/test_engine_reliability.py",
    "tests/test_headless_rendering.py",
    "tests/test_project_integrity.py",
    "tests/test_security_boundaries.py",
    "tests/test_supplemental_data_scripts.py",
    "tests/test_windowing.py",
    "web/index.html",
    "artifacts/agentguard.pt",
    "artifacts/vocabulary.json",
)

JSON_FILES = (
    "configs/default.json",
    "configs/otel_span_mapping.example.json",
    "configs/osquery_process_mapping.example.json",
    "configs/wazuh_alert_mapping.example.json",
    "data/demo/metadata.json",
    "artifacts/training_result.json",
    "artifacts/evaluation/metrics.json",
    "artifacts/evaluation/baselines.json",
)

EXACT_REQUIREMENTS = {
    "numpy": "2.5.1",
    "torch": "2.13.0",
    "python-docx": "1.2.0",
    "python-pptx": "1.0.2",
    "matplotlib": "3.11.1",
    "psutil": "7.2.2",
    "requests": "2.34.2",
}


def check_required_files(root: Path) -> list[str]:
    """返回缺失的项目相对路径。"""
    return [relative for relative in REQUIRED_FILES if not (root / relative).is_file()]


def check_json_files(root: Path) -> list[str]:
    errors = []
    for relative in JSON_FILES:
        path = root / relative
        if not path.is_file():
            errors.append(f"JSON 缺失：{relative}")
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            errors.append(f"JSON 无法解析：{relative}（{exc}）")
    return errors


def check_exact_requirements(root: Path) -> list[str]:
    path = root / "requirements.txt"
    actual = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "==" in line:
            name, version = line.split("==", 1)
            actual[name] = version
    return [
        f"依赖版本未精确固定：{name}=={version}"
        for name, version in EXACT_REQUIREMENTS.items()
        if actual.get(name) != version
    ]


def check_sensitive_filenames(root: Path) -> list[str]:
    risky = []
    name_pattern = re.compile(r"^(?:\.env(?:\..+)?|.*\.(?:pem|key|p12|pfx)|cookies?\.txt)$", re.I)
    for path in root.rglob("*"):
        if path.is_file() and ".venv" not in path.parts and name_pattern.match(path.name):
            risky.append(f"疑似敏感文件：{path.relative_to(root)}")
    return risky


def verify(root: Path) -> dict:
    missing = check_required_files(root)
    errors = [f"文件缺失：{relative}" for relative in missing]
    errors.extend(check_json_files(root))
    errors.extend(check_exact_requirements(root))
    errors.extend(check_sensitive_filenames(root))
    return {
        "status": "pass" if not errors else "fail",
        "required_file_count": len(REQUIRED_FILES),
        "errors": errors,
    }


def main() -> None:
    result = verify(ROOT)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()