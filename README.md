# Academic website of Shuangcen LI

Website: https://shuangcenli-econ.github.io/

## 更新网页

编辑 `Shuangcen_Li_Color_Preview.html`，保存后在本项目的 Terminal 中运行：

```sh
push
```

该命令会生成 GitHub Pages 使用的 `index.html`，提交网页源码及网页引用的照片、PDF 等文件，再推送到 `origin/main`。预览文件中的 `noindex` 标记会在生成发布页时移除。

新开 Terminal 后即可使用 `push`。如果 Terminal 已经打开，先运行一次 `source ~/.zshrc`。该命令只在此项目目录及其子目录中生效。

可选命令：

```sh
push "Update research papers"  # 指定提交说明
push --check                   # 只生成并检查网页
push --dry-run                 # 检查网页及 GitHub 推送权限，不发布
```

继续编辑原来的预览文件即可；`index.html` 是自动生成的。当前照片为 `homepage-photo3.jpg`。主页的 CV 链接指向 `CV/Shuangcen_Li_CV.pdf`；更新 CV 时，从 `CV/main.tex` 重新生成这份 PDF，下一次 `push` 会自动将它一起上传。

GitHub CLI 安装在本地的 `.tools/gh/bin/gh`，凭据使用系统安全存储；工具目录和未使用的照片版本不上传。

## Google 网站归属验证

首页源码的 `<head>` 已加入 Google Search Console 提供的 `google-site-verification` 标签。运行 `push` 会将该标签一起发布到首页，无需单独上传验证文件。部署完成后，在 Google Search Console 选择“HTML 标记”方式并点击“验证”。验证成功后也保留该标签。
