# 文档目录

本目录汇总项目说明类 Markdown（原仓库根目录下的 `.md` 已迁入此处，根目录保留 [`README.md`](../README.md) 作为项目入口）。

| 文档 | 说明 |
|------|------|
| [部署上线.md](./部署上线.md) | Git / GitHub 安全提交、Docker Compose 部署流程与检查清单 |
| [可优化建议.md](./可优化建议.md) | 功能与性能优化方向、分步实施与已实现记录 |
| [Chapter13-代码阅读清单.md](./Chapter13-代码阅读清单.md) | 第 13 章相关代码阅读指引 |

可选：在 `docs/` 下打包所有 Markdown：

```bash
cd docs && zip -r ../docs-md-bundle.zip *.md
```
