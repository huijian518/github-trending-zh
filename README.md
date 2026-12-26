# GitHub Trending 中文速览（每日）

每天一份，把 GitHub 官方 Trending 今日榜翻成中文：**按「今日涨星」降序排列**，语言不限，附场景化分类和处置建议。

不搬运别人的榜单，只做两件事：

1. **把数据说准** —— 仓库名、主要语言、今日新增星标、总 star，全部来自 trending 页面本身，页面上没有的不编。
2. **把项目说清** —— 每个项目只说「是什么」和「适合什么场景」，不堆参数、不写长评。

## 最新一期

<!-- LATEST:START -->
_（首次运行后由 Actions 自动写入）_
<!-- LATEST:END -->

## 目录结构

```
.
├── scripts/trending.py        # 抓取 + 解析 + 生成日报（纯标准库，无依赖）
├── digests/                   # 每日日报，一天一个 md
│   ├── 2026-12-26.md
│   └── INDEX.md               # 全部日报索引（脚本自动重建）
└── .github/workflows/daily.yml # 每天 08:30（北京时间）自动抓取并提交
```

## 数据与解析口径

- 源：`https://github.com/trending?since=daily`（Date range = Today，Language = Any）。
- 按 `stars today`（今日新增星标）降序，不按总 star、不按语言。
- 仓库名只从每条的 `<h2>` 里取第一个 `href="/owner/repo"` —— 对整条直接取 href 会被 `sponsors/` 链接抢先命中，出现假仓库名。
- 总 star 取 `/stargazers` 链接后的数字；语言取 `itemprop="programmingLanguage"`。
- 页面当天返回条目数会浮动（正常 25 条，偶尔偏少），条目缺失属源站行为，不做补齐、不用历史数据冒充当天。

## 自己跑

```bash
git clone https://github.com/huijian518/github-trending-zh.git
cd github-trending-zh
python3 scripts/trending.py          # 生成 digests/今天.md 并重建 INDEX
git diff digests/                    # 看看有什么变化
```

Windows 上同样是 `python scripts/trending.py`，不需要装任何第三方包。

## 免责声明

- 所有项目信息以仓库页面为准，本仓库只做整理与翻译，不代表对项目的质量背书。
- 「能不能装/该不该用」的判断只针对通用桌面环境给出思路，落到你自己的机器请自行核实 License、宿主依赖和硬件要求。
- 榜单里可能出现成人内容、渗透测试、破解类项目，本仓库一律不推荐、不收录处置建议。

## License

代码 MIT；日报正文可自由转载，注明来源即可。
