# 参与汉化

只想报错或还没找到模组原文时，可以[提交 Issue](https://github.com/TBro1998/ASE-Translation/issues/new/choose)，注明模组链接、出现位置、原文和建议译文。游戏截图能帮助判断同名词条的含义。

## 修改已有译文

在 GitHub 仓库里搜索英文或中文片段，打开对应的 `.jsonl`，点铅笔编辑，只改 `zh`。每行一个完整 JSON 对象，使用 UTF-8。换行写 `\n`，双引号写 `\"`，反斜线写 `\\`。保留首尾空格、颜色标签、`{Current}`、`{0}`、`%s`、`%i` 等参数，按原顺序保留 printf 参数。

本体的 `key` 和 `hash` 来自游戏，少数键与源哈希不同。若能补齐 `en: null` 的原文，请在 Issue 里附来源。维护者核对源哈希和索引差异后才能更新 `build.py` 中的 `BASE_INDEX`。初始补丁有四条占位符历史差异，见 `LEGACY`。修正时请一并移除对应的旧译文例外。

## 添加创意工坊模组

1. 从模组页面的 `?id=` 取得数字 ID。在 [Mods](Mods/) 找到对应文件，或用 **Add file → Create new file** 创建 `数字ID.jsonl`，例如 `1234567890.jsonl`。PR 中附上模组名称和链接。
2. 从模组作者提供的本地化表或 Dev Kit 里的可本地化文本核对原文、命名空间和键。原文大小写、换行、空格都参与匹配。普通物品名称常用 `Content`，蓝图文字常用 `GraphLiteral`。以模组实际数据为准。
3. 每行填一对原文译文。以下为虚构示例，可替换成实际词条。

```jsonl
{"namespace":"Content","en":"Ember Seed Crate","zh":"余烬种子箱"}
{"namespace":"GraphLiteral","en":"Seeds: {Current}/{Max}","zh":"种子：{Current}/{Max}"}
{"namespace":"ExampleMod","key":"OpenCrate","en":"Open crate","zh":"打开箱子"}
```

`Content` 和 `GraphLiteral` 省略 `key` 时，构建器按 ASE 常见规则使用英文源哈希的十进制字符串。模组使用自定义键时填实际 `key`，其他命名空间必须提供键。相同命名空间内键必须唯一，冲突时构建日志会给出两处位置。请协调共用译文，同一个键只能在补丁中出现一次。

## 提交和实测

点击 **Commit changes → Propose changes → Create pull request**。在 PR 描述里写明修改位置、术语依据和实测情况。第一次向仓库贡献的工作流可能需要维护者批准运行。

可在 PR 的 Checks 打开对应 Actions 运行，下载 ASE-zh，按[安装步骤](README.md#获取和安装)测试。也可在本地执行 `python build.py`。启用对应模组后，检查名称、描述、换行、动态数值和颜色。若仍显示英文，请核对命名空间、键和原文，并确认该段文字经过游戏本地化系统。只提交有权贡献的译文与必要原文，构建产物留给 Actions。
