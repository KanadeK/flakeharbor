# FlakeHarbor

FlakeHarbor 用于捕获 flaky 测试失败时的随机种子、执行顺序、环境白名单、依赖版本和失败片段，并生成可在本地重放的最小证据包。

## 快速开始

```bash
python -m pip install -e ".[dev]"
flakeharbor capture examples/flakes/pytest-random-order.xml --out tmp/bundles --env-file examples/flakes/env.txt
flakeharbor cluster examples/flakes/pytest-random-order.xml examples/flakes/jest-timezone.log
```

## 核心价值

- 从 pytest、Jest、cargo test 的 JUnit 或日志中解析真实失败。
- 生成 `manifest.json`、`replay.sh`、`replay.ps1`。
- 默认脱敏 token、cookie、密码、API key 等敏感信息。
- 按测试名、标准化堆栈和环境差异聚类重复 flake。

## 非目标

本项目不负责自动隔离测试、不替代 CI 重试系统、不上传用户数据，也不承诺重现所有非确定性问题。

## 验证

```bash
make verify
make demo
make package
make release-check
```

没有 `make` 时可运行 `scripts/*.ps1` 中的等价脚本。

## 隐私边界

证据包只保存在本地。默认只记录 `CI`、`TZ`、`PYTHONHASHSEED`、`PYTEST_RANDOMLY_SEED` 和 `RUST_TEST_THREADS` 等白名单变量。

