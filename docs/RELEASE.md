# FounderSim release review · 发布前检查

Local candidate only. No GitHub repository, release, package or social post has been created for this project. 发布必须经创始人确认。

## Name search · 2026-12-17 UTC

GitHub repository-name search [foundersim in:name](https://github.com/search?q=foundersim+in%3Aname&type=repositories) returned existing public repositories including [amuralit/FounderSim](https://github.com/amuralit/FounderSim), [XSNATTACK/FounderSim](https://github.com/XSNATTACK/FounderSim), [sidhantpande/FounderSim](https://github.com/sidhantpande/FounderSim) and [Shivam-Aggrahari/FounderSim-AI](https://github.com/Shivam-Aggrahari/FounderSim-AI). Observed via the GitHub connector on that date. This establishes a discoverability conflict only. No claim of affiliation, infringement or trademark availability.

保留 FounderSim 作为本地暂名。建议公开前选择有区分度的品牌，或至少使用带组织前缀和用途的仓库名，例如 `<owner>/foundersim-skill`。该候选未核名。域名、包名、商标和不同法域均未核验。改名时同步 Skill 小写目录、入口、文案、示例与测试。

## License recommendation · 许可建议

Recommend [MIT](https://spdx.org/licenses/MIT.html) for code, original rules, examples and prompts. A single permissive notice makes classroom adaptation, translation and commercial integrations straightforward. For an explicit patent grant and termination terms, consider [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html). Third-party data and brands require their own rights review.

建议统一采用 MIT，便于教学、翻译、再分发和集成。若更重视明确的专利授权，可考虑 Apache-2.0。当前仅是建议，尚未放入生效的 LICENSE。创始人确认权利主体、年份和范围后，放入完整条款并更新两份首页和 Skill 元数据。未授权前不要声称已按 MIT 开源。

## Release checklist

- [x] Local Git project, two homepages, contribution guide, standalone prompt, lowercase skill packaging, anonymized examples and release copy.
- [x] Local engine, CLI, schema, branch and distribution checks. See [QA](QA.md).
- [x] CI definition for Python 3.10, 3.12 and 3.13. Remote execution pending.
- [ ] Owner confirms public name, license, copyright holder and public release.
- [x] Test two local models and record raw short answers, longitudinal trials and [remaining gaps](MODELS.md).
- [ ] Verify each target host before claiming its support. A direct model test cannot certify tool routing or filesystem permissions.
- [x] Check tracked paths and common credential patterns. Use only fictional, local evaluation data.
- [ ] Replace draft links with the final public URLs after repository creation and choose a release tag.
- [ ] Only with explicit approval, create the remote, run CI, publish approved artifacts and decide where to post.

The local source directory is FounderSim. A strict Agent Skills host needs the package root named foundersim. One archive, FounderSim.zip, serves both uses. Its lowercase root contains the complete project. Tests and model evidence are for maintainers and are never required context for play. Model weights, evaluation runtime, chat logs from real players and local saves are excluded. The 0.1 and 0.2 identifiers describe the replay rules stored inside saves.

Maintainers can package a reviewed Git commit using `python3 scripts/package.py ../output/release`. Only files in HEAD are bundled. Verify with `sha256sum -c SHA256SUMS` inside the output directory.
