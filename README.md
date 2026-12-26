# X Capture

iPhone 快捷指令，将 X 帖子整理为 AI 可分享的 JSON 或离线图文 Markdown。

## 当前版本

v1.6（个人使用测试版，2026-12-20）。使用 FxTwitter 第三方公开接口，无需增加付费服务。无法保证所有私密、受限、删除或特殊类型的帖子都可获取。

- **JSON**：取得完整接口响应，写为 JSON 文件并通过系统预览的分享按钮选择支持文件的 AI App。v1.6 的该分支自动校验读回文件及帖子编号；该版本尚未重新逐个实测 ChatGPT、Gemini、Muse。
- **Obsidian**：生成一个 Markdown 文件，图片下载后以 Base64 内嵌 JPEG，按日期、正文开头及帖子 ID 自动命名。通过 Obsidian URI 和本机剪贴板创建笔记，可选择 X Capture、知识库默认目录或输入其他库内目录。
- **文件 App**：生成同样的单个 Markdown 文件，并使用系统文件夹选择器存储。
- 可保留正文、作者、原帖时间、原帖链接以及接口提供的引用帖资料；视频本体不下载。JSON 中可能包含媒体地址等元数据。

## 安装与使用

1. 从 GitHub Releases 下载签名后的 `X Capture v1.6.shortcut`，在 iPhone 的「文件」中打开并添加到快捷指令。
2. 在 X 分享菜单选择 X Capture v1.6，或复制单条 X 帖子链接后运行。
3. 从三个菜单选项中选择用途。首次可能需要允许联网、文件访问或 Obsidian 读取剪贴板。
4. 本版本 Obsidian 知识库名固定为 `obsidian-iCloud`，当前仅为作者设备定制。若使用其他知识库，须调整相应 URI 或通过构建脚本修改后重新签名。Obsidian 路径会替换当前剪贴板内容。
5. Markdown 阅读器需要支持 HTML 中的 data URI 图片；已在 iPhone Obsidian 实测，文件 App 自身预览及 WPS 不保证能显示。归档内容内嵌图片，不依赖在线图床。

## 版本与开发

- `src/build.py`：v1.6 快捷指令生成器。
- `src/helpers.py`：复用原模板动作的生成辅助代码。
- `src/extracted/Shortcut.wflow`：私有原始模板，供复现使用。模板授权尚未明确，公开前须处理。
- `src/X Capture v1.6.workflow.plist`：本次实际签名版本的可读源文件。
- `archive/`：v1.0–v1.5 历史安装包和未签名工作流，仅供回退。
- `releases/`：v1.6 已验证的签名包与校验和。
- `docs/TESTING.md`：实机验收及回归测试要求。
- [离线核对图文导出](docs/OFFLINE_EXPORT.md)，支持单文件、旧版分离附件和合成回归测试。

在 Mac 上运行（需要 Python 3，签名需 Apple 快捷指令）：

```sh
python3 src/build.py
shortcuts sign --mode anyone --input 'dist/X Capture v1.6 unsigned.shortcut' --output 'dist/X Capture v1.6.shortcut'
python3 tests/check_workflow.py
```

生成时 UUID 会变化，归档的已签名安装包才是实际验收版本。Git 使用 main 分支和版本标签，更新在 CHANGELOG 中记录。不要提交实际知识库、用户截图、设备日志、API 响应或凭据。

## 公开前

移除个人知识库配置，支持在手机端设置或输入知识库名；补充英文说明与各 AI App 分享回归；核实原模板及其他参考项目的许可，再选定开源许可。私有仓库阶段不对外发布授权未确认内容。
