# 方舟：生存进化 · 简体中文汉化补丁

这里共同维护 Steam 版 ARK: Survival Evolved（ASE）的本体和创意工坊模组翻译。初版收录 18,514 条，来自方舟玩家工具与 Ark Server Commander 使用的简体中文补丁。感谢历代社区译者。游戏文本和模组内容归各自权利人所有。

- [修正本体译文](Base/) · 例如在[石头这一行](Base/Content/020.jsonl#L204)编辑 `zh`。
- [贡献模组汉化](CONTRIBUTING.md) · 一个创意工坊 ID 对应[一个文件](Mods/)，通过审核合并后随本体一起构建。
- [反馈错译或申请汉化](https://github.com/TBro1998/ASE-Translation/issues/new/choose) · 请附游戏截图、原文和模组链接。

## 获取和安装

登录 GitHub，打开 [Actions](https://github.com/TBro1998/ASE-Translation/actions/workflows/build.yml?query=branch%3Amain)，选择 main 最近一次成功的构建，在 Artifacts 下载 **ASE-zh** 并解压。正式版本发布后也可从 [Releases](https://github.com/TBro1998/ASE-Translation/releases) 获取 `ShooterGame.locres`。

1. 退出游戏。用过玩家工具「一键汉化」时，先在工具里还原。Steam 库中右键 ARK，选择「管理 → 浏览本地文件」。
2. 打开 `ShooterGame/Content/Localization/Game/zh`，将原有的 `ShooterGame.locres` 备份到游戏目录外。将解压出的同名文件复制进去。
3. 用简体中文启动游戏。需要还原时退出游戏并放回备份，或通过 Steam 验证游戏文件。游戏更新或验证文件可能覆盖补丁。

本仓库构建的是完整替换文件。玩家工具和 Commander 的现有 ASE 功能使用各自内置的版本，仅合并本地已有且匹配的词条。测试新增模组词条请使用上面的手动安装方法。模组需使用游戏本地化系统，硬编码字符串或服务器直接下发的文字可能仍显示英文。

## 本地构建

安装 Python 3.10 或更新版本，在仓库目录运行以下命令。只用 Python 标准库。

```sh
python -m unittest
python build.py
```

输出为 `dist/ShooterGame.locres` 和 `dist/SHA256SUMS`。PR 和 main 推送自动校验、构建测试包。维护者推送 `v` 开头的版本标签时，工作流将这两个文件发布到 GitHub Releases。

## 词条来源

[Base](Base/) 保留补丁原有的 9 个命名空间、键、源哈希和记录顺序，按每份最多 500 行拆分。初次整理时，18,351 条英文对照通过了游戏源哈希校验，来自 ASE 随附的本地化资源。另有 163 条以 `"en": null` 标出，保留已有译文。初次构建的 SHA-256 为 `c7ef7e19724313748437cbf567ea263c72746a541e4ec35d331caa52e26fe6f4`。

生存飞升（ASA）使用独立的 [ASA-Translation](https://github.com/TBro1998/ASA-Translation)。
