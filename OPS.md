# 运维手册

先回答最常见的一个问题：**没人需要“每天手动上传”。** 日报是 GitHub 自己的服务器跑出来的，不是本地电脑跑完再传。

## 到底是谁在跑

```
GitHub Actions（云端虚拟机，免费额度足够）
   ↓ 拉取 trending 页面
scripts/trending.py（纯标准库）
   ↓ 生成 digests/xxx.md，重建 INDEX.md，更新 README 前十
bot 自动 commit + push 回同一个仓库
```

所以：电脑关机、人出差、构建机重装都不影响。只要仓库还在，它自己会跑。

## 三个节奏（都是北京时间）

| 频率 | 文件 | 产出 | 时间 |
|---|---|---|---|
| 每日 | `.github/workflows/daily.yml` | `digests/2026-12-26.md` | 每天 08:30 |
| 每周 | `.github/workflows/weekly.yml` | `digests/2026-W52.md` | 每周一 09:00 |
| 每月 | `.github/workflows/monthly.yml` | `digests/2026-12.md` | 每月 1 日 09:00 |

三个任务共用一个脚本，只是 `--since daily|weekly|monthly` 不同。周榜、月榜不看 README（README 只展示最新一期日榜），只进 `digests/INDEX.md`。

## 平时需要看什么

**每周扫一眼 Actions 页就够了。** 绿色就是正常，不用打开、不用确认、不用点任何东西。

真实会出的三种状况：

1. **任务变黄（未运行）** —— 仓库超过 60 天完全没活动，GitHub 会自动暂停定时任务。手动进一次 Actions 页点 **Enable workflow** 就恢复；平时有 commit（包括 bot 自己提的）一般不会踩。
2. **任务变红（运行失败）** —— 看日志首行：
   - `抓取失败：...` → 网络或 GitHub 限流，重跑一次通常就好；
   - `解析结果为 0 条` → trending 页面结构变了，只改 `scripts/trending.py` 里的 `parse()`，不用动其它文件；
   - `git push` 失败 → 去 Settings → Actions → General 确认 **Workflow permissions** 是 *Read and write permissions*。
3. **当天条目比平时少（比如 15 条而不是 25 条）** —— 源站当天就返回这么多，不是脚本出错，**不要拿前一天的凑**。

## 不出 GitHub 也能手跑

```bash
python3 scripts/trending.py            # 用当前日期生成日榜
python3 scripts/trending.py --since weekly
```

任何一台装了 Python 3.10+ 的机器都行，零依赖。本地跑完 commit 上去，和 Actions 跑出来的结果一致。

## 几条不要踩的坑

- **不要手改 `digests/INDEX.md`**，脚本每次运行会重建它。
- **不要删 `digests/` 目录**，删了 INDEX 会变成空壳；真要删某一天，连 INDEX 一起交给脚本重跑。
- **不要在同一天重跑多次日榜**，会覆盖当天文件。周榜月榜无所谓。
- **不要为了让条目变多去改 UA 或加 cookie**；源站返回多少就是多少，编不得。
- **仓库体积不用管**：每天约 5KB，一年不到 2MB。

## 以后要加什么

- 换分类口径 → 改 `SCENES.md`，不动脚本。
- 加语言榜（如只看 Python/Rust）→ 在 URL 后面拼 `&language=python`，脚本加个参数就行。
- 改成中文简介 → 得接模型 API，那就不是零依赖了，不建议在这个仓库里做。
