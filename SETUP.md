# REACHFOR / ASCII IDENTITY v1.0

## 发布到 GitHub 个人主页

1. 在 https://github.com/new 创建公开仓库，Owner 为 `4444Hao`，Repository name 为 `4444Hao`。如果已有同名仓库，则直接使用它。无需启用 GitHub Pages。
2. 解压 ZIP，将其中的 `README.md`、`assets/`、`scripts/` 等文件直接上传到该仓库根目录，不要再套一层目录。网页上传入口：Add file → Upload files。
3. Commit changes（提交到默认分支）。
4. 打开 https://github.com/4444Hao 检查个人主页。非空的根目录 README 应显示在置顶仓库上方。

## 素材

- `assets/avatar-original.png`：原始头像。
- `assets/avatar-ascii.txt`、`.svg`、`.png`：第一轮选定的 06 版本，原样保留。
- `assets/terminal.png`：主页实际引用的高清主视觉（1920 × 1040，设计尺寸 960 × 520）。使用 PNG 固定字符字形与间距。
- `assets/terminal.svg`：同布局的可编辑矢量备选。SVG 的字形可能随客户端字体变化；若想试用 SVG，可在 README 中将 `terminal.png` 改为 `terminal.svg`。

## 本地修改

在仓库根目录执行：

```powershell
python -m pip install -r requirements.txt
python scripts/generate.py
```

编辑 `scripts/generate.py` 内的标签、位置和颜色即可重新生成主视觉。可以通过 `--font` 指定本机等宽字体。头像资产本身是固定的 06 版本；修改 TXT 不会自动重新生成头像图片。

此版本不需要 GitHub Actions、API token、服务器、JavaScript 或第三方实时图片服务。原有头像与置顶仓库由 GitHub 自己管理，未被修改。
