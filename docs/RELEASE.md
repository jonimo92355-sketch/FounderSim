# Publish FounderSim on GitHub · 发布指南

**FounderSim** · [MIT License](../LICENSE) · **Fail here before you fail out there.**

The single archive, FounderSim.zip, expands into `foundersim/` for compatibility with Agent Skills. Open that folder in a terminal. The GitHub repository name is **FounderSim**. Keep the original ZIP outside the folder. It contains the tracked source, examples, tests, model evidence, documentation, workflows and license. It excludes Git history, model weights, dependencies and private game saves.

解压后，在含有 `README.md`、`LICENSE`、`SKILL.md` 和 `.github/` 的 `foundersim` 目录执行命令。GitHub 仓库名使用 **FounderSim**。请保留隐藏的 `.github/` 和 `.gitignore`。发布时上传目录中的源码，原 ZIP 可另附到 GitHub Release。

## 1. Check the package · 本地验证

Use Python 3.10 or later. Install jsonschema for the optional full schema checks in a development environment. On Windows, substitute `py -3` for `python3` if needed.

```sh
python3 -m pip install "jsonschema>=4.18,<5"
python3 -m unittest discover -s tests -v
python3 scripts/play.py check examples/exit.json
python3 examples/review.py
python3 evaluations/score.py
```

The scorer checks recorded answers offline. No model download or account is needed. Review [test coverage](QA.md) and [model limitations](MODELS.md) before describing compatibility.

## 2. Create the repository · 首次上传

Install [Git](https://git-scm.com/downloads) and [GitHub CLI](https://cli.github.com/). For a newly extracted folder, initialize Git and review the staged file list. Confirm that no credentials or personal saves are present. If Git asks for author details, use your GitHub commit identity.

```sh
git init -b main
git add .
git status --short
git commit -m "Initial release of FounderSim"
gh auth login
gh repo create FounderSim --public --source=. --remote=origin --push
```

The final command makes the project public and pushes the main branch. To review privately first, replace `--public` with `--private`. If the account already owns a repository named FounderSim, check its contents before attempting any push. Never force-push over an existing project.

最后一条命令将创建公开仓库并推送源码。如需先私下检查，将 `--public` 换成 `--private`。如果尚未安装 GitHub CLI，也可以在 [GitHub 新建仓库](https://github.com/new)，填写 FounderSim，保留仓库为空，不要让 GitHub 额外生成 README、.gitignore 或许可证。完成上面的本地 Git 提交后，按仓库页面提示添加远端并推送已有仓库。两种建库方式选一种即可。

## 3. Check CI and release · 检查并发布

1. Open **Actions → Local engine**. Check that Python 3.10, 3.12 and 3.13 complete successfully. Verify the homepage renders and GitHub recognizes the MIT License.
2. In **Releases → Draft a new release**, choose a new tag on the verified commit. A suggested first tag is `v0.2.0`, matching the current save rules. Use **FounderSim** as the release title. Attach the verified FounderSim.zip if the commit still matches the archive.
3. Publish when ready. Update [launch copy](LAUNCH.md) with the repository and case links. Keep model limitations visible.

在 Actions 中确认三项检查通过，并核实仓库显示 MIT 许可证。可在 Releases 中创建标签，附上完整 ZIP 和下方说明。GitHub 自动生成的源码归档根目录会带上标签，作为 Skill 安装时应将目录改名为 `foundersim`。

### Suggested release notes · 可复制的发布说明

> **FounderSim — Fail here before you fail out there.**
>
> Rehearse pricing, hiring, cash collection and fundraising in six startup scenarios. Play in English or Chinese. Use the Agent Skill with the local Python ledger for reproducible outcomes, or try the standalone prompt for an approximate chat experience. Fork a week, try a different decision and compare the results.
>
> 支持六种创业情境、自由行动、按周结算、分支复盘和匿名成绩单。推荐使用本地 Python 引擎核对账目。纯聊天模式可能出现计算与记忆错误。所有情境均为教学模拟。
>
> MIT License · Python 3.10+ · No third-party runtime packages required.

## Maintenance · 后续维护

From a clean Git checkout, run `python3 scripts/package.py ../output/release`. Only tracked files from HEAD are included. Check `sha256sum -c SHA256SUMS` in that output directory. Keep the notice in LICENSE with redistributed copies. The 0.1 and 0.2 identifiers in saves refer to replay rules.

Other owners can use the same GitHub repository name. A [GitHub name search](https://github.com/search?q=foundersim+in%3Aname&type=repositories) on 2026-12-17 UTC found existing repositories such as [amuralit/FounderSim](https://github.com/amuralit/FounderSim) and [XSNATTACK/FounderSim](https://github.com/XSNATTACK/FounderSim). Use the full owner/repository URL when sharing. This search did not establish trademark rights.
