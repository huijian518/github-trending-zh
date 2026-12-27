# GitHub Trending 中文速览（日更 / 周更 / 月更）

把 GitHub 官方 Trending 榜翻成中文：**按周期内新增星标降序**，语言不限，附一句话中文说明和场景化筛选。

- **日更** 每天 08:30（北京时间）自动生成，看今日榜；
- **周更** 每周一 09:00 自动生成，看本周榜；
- **月更** 每月 1 日 09:00 自动生成，看本月榜。

全程 GitHub Actions 在云端跑，本地电脑关机也照旧更新；怎么盯、出事怎么修看 [OPS.md](./OPS.md)。

不搬运别人的榜单，也不做排行榜背书，只做三件事：

1. **把数据说准** —— 仓库名、主要语言、周期新增星标、总 star，全部来自 trending 页面本身，页面上没有的不编。
2. **把项目说清** —— 每个项目只说「是什么」和「适合什么场景」，不堆参数、不写长文。
3. **把该不该装说透** —— 按七类日常场景（教学办公、校园 IT 运维、AI 应用、车机安卓、自驾户外、自建服务、游戏影音）每类最多挑一个，没合适就写「今日无」。口径见 [SCENES.md](./SCENES.md)。

## 最新一期

<!-- LATEST:START -->
### [2026-12-27](./digests/2026-12-27.md)

| # | 仓库 | 语言 | 今日涨星 | 总 star |
|---|---|---|---|---|
| 1 | [kalil0321/reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer) | Python | +1,380 | 13,231 |
| 2 | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Python | +1,299 | 173,267 |
| 3 | [Thysrael/Horizon](https://github.com/Thysrael/Horizon) | Python | +1,276 | 19,929 |
| 4 | [thesysdev/openui](https://github.com/thesysdev/openui) | TypeScript | +938 | 26,975 |
| 5 | [RxinnotRstar/Rxinns-video-museum](https://github.com/RxinnotRstar/Rxinns-video-museum) | JavaScript | +930 | 6,441 |
| 6 | [future-agi/future-agi](https://github.com/future-agi/future-agi) | Python | +906 | 6,613 |
| 7 | [google-gemini/demolab](https://github.com/google-gemini/demolab) | JavaScript | +740 | 10,894 |
| 8 | [0x0funky/agent-sprite-forge](https://github.com/0x0funky/agent-sprite-forge) | Python | +512 | 8,219 |
| 9 | [alibaba/open-code-review](https://github.com/alibaba/open-code-review) | Go | +433 | 61,992 |
| 10 | [anthropics/claude-code-action](https://github.com/anthropics/claude-code-action) | TypeScript | +253 | 11,081 |
<!-- LATEST:END -->

全部日/周/月报见 [digests/INDEX.md](./digests/INDEX.md)。

## 目录结构

```
.
├── scripts/trending.py          # 抓取 + 解析 + 生成日报（纯标准库，无依赖）
├── SCENES.md                    # 七类场景筛选与处置口径
├── OPS.md                       # 运维手册：谁在跑、出事怎么修
├── digests/                     # 日报，一天一个 md
│   ├── 2026-12-26.md            # 日榜
│   ├── 2026-W52.md              # 周榜
│   ├── 2026-12.md               # 月榜
│   └── INDEX.md                 # 全部日报索引（脚本自动重建）
└── .github/workflows/
    ├── daily.yml                # 每天 08:30
    ├── weekly.yml               # 每周一 09:00
    └── monthly.yml              # 每月 1 日 09:00
```

## 数据与解析口径

- 源：`https://github.com/trending?since=daily|weekly|monthly`（Date range 对应 Today / This week / This month，Language = Any）。
- 按周期内新增星标（`stars today` / `this week` / `this month`）降序，不按总 star、不按语言。
- 仓库名只从每条的 `<h2>` 里取第一个 `href="/owner/repo"` —— 对整条直接取 href 会被 `sponsors/` 链接抢先命中，出现假仓库名。
- 总 star 取 `/stargazers` 链接后的数字；语言取 `itemprop="programmingLanguage"`。
- 页面当天返回条目数会浮动（正常 25 条，偶尔偏少），条目缺失属源站行为，不做补齐、不用历史数据冒充当天。

## 自己跑

```bash
git clone https://github.com/huijian518/github-trending-zh.git
cd github-trending-zh
python3 scripts/trending.py                  # 今日榜
python3 scripts/trending.py --since weekly   # 本周榜
python3 scripts/trending.py --since monthly  # 本月榜
```

Windows 上同样是 `python scripts/trending.py`，不需要装任何第三方包。

## 免责声明

- 所有项目信息以仓库页面为准，本仓库只做整理与翻译，不代表对项目的质量背书。
- 「能不能装/该不该用」的判断只给处理思路，落到你自己的机器请自行核实 License、宿主依赖和硬件要求。
- 榜单里可能出现成人内容、渗透测试、破解类项目，本仓库一律不推荐。

## License

代码 MIT；日报正文可自由转载，注明来源即可。
