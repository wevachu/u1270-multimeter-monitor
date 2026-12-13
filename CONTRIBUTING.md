# 贡献指南

感谢你愿意参与！这个项目很小，任何形式的帮助都欢迎。

## 可以帮什么

- 🐛 **报 Bug**：请附上万用表型号、固件版本（表内 Setup → MENU 5 → REVISION）、Windows 版本，以及复现步骤
- 💡 **提需求**：说明使用场景，而不是只给结论
- 📝 **改代码**：fork → 新建分支 → 提交 PR
- 🌍 **翻译**：目前只有中文界面，欢迎英文/繁体
- 📷 **截图**：不同档位的界面截图对文档很有帮助

## 快速上手

- 型号兼容性：见 [docs/compatibility.md](docs/compatibility.md)，测完请在 Issue #10 反馈
- 英文文档：`README.en.md`
- 协议说明：`README.md` 的「技术细节」一节

## 提交前先本地自查

```bat
check.bat          :: Windows
```

会依次跑：语法检查 → 单元测试（114 个）→ ruff。CI 里跑的就是这三步。

## 开发约定

- 单文件为主（`src/U1270_Monitor.py`），不引入重型依赖
- 新增功能请尽量保持"不改变原始读数"的原则（只做显示层处理）
- 提交前请自测：连接、切档、记录、导出四条主路径

## 提交 PR

```bash
git checkout -b feat/your-feature
# 修改代码
git commit -m "feat: 简短说明"
git push origin feat/your-feature
```

然后在 GitHub 上发起 Pull Request，描述里写清"改了什么、为什么改、怎么验证"。

## 行为准则

保持友善、就事论事。技术分歧用数据说话。

## 维护者 PR 审核清单

合并前逐条过一遍（CI 未启用时尤其重要）：

1. **改动范围** —— `gh pr diff <编号>`，确认只动了该动的文件，没有夹带格式化噪音
2. **workflow 文件** —— 任何对 `.github/workflows/` 的修改都要单独审查，这类文件能读取仓库 Secrets
3. **依赖变更** —— `requirements.txt` 有改动时，确认包名、版本、来源，警惕同名投毒包
4. **外部链接** —— 新增 URL / 图片外链要确认指向可信域名
5. **可执行内容** —— 检查是否有 `subprocess`、`eval`、`exec`、下载后执行等异常代码
6. **本地验证** —— 至少跑一遍：连接 → 切档 → 记录 → 导出
7. **合并方式** —— 建议 Squash merge，保持主干历史干净

## 安全

发现安全问题请勿公开提 Issue，见 [SECURITY.md](SECURITY.md)。

---

<sub>© 2026 **wevachu** · <https://wevachu.com> · 1107672@qq.com</sub>
<sub>本文档受版权保护，转载请注明作者与出处；禁止未授权的商业售卖。</sub>
