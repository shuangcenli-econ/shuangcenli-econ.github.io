#!/usr/bin/env python3
"""Build and publish the academic homepage from its existing preview file."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "Shuangcen_Li_Color_Preview.html"
REMOTE = "https://github.com/shuangcenli-econ/shuangcenli-econ.github.io.git"
SITE_URL = "https://shuangcenli-econ.github.io/"
GH = ROOT / ".tools/gh/bin/gh"
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0")


def run(*args, capture=False):
    return subprocess.run(
        args, cwd=ROOT, env=ENV, check=True,
        stdout=subprocess.PIPE if capture else None,
        text=True,
    ).stdout


class AssetLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {"src", "href", "poster"} and value:
                self.urls.add(value)


def build():
    html = SOURCE.read_text(encoding="utf-8")
    html = re.sub(
        r"(?mi)^[ \t]*<meta\s+name=[\"']robots[\"']\s+"
        r"content=[\"']noindex[\"']\s*/?>[ \t]*\n",
        "", html,
    )
    links = AssetLinks()
    links.feed(html)
    assets = set()
    for url in sorted(links.urls):
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        asset = (ROOT / unquote(parsed.path).lstrip("/")).resolve()
        try:
            relative = asset.relative_to(ROOT)
        except ValueError:
            raise RuntimeError(f"网页引用了项目目录外的文件：{url}")
        if any(part.startswith(".") for part in relative.parts):
            raise RuntimeError(f"网页引用了隐藏文件：{url}")
        if not asset.is_file():
            if relative.as_posix() == "Shuangcen_Li_CV.pdf":
                print("提示：CV PDF 尚未放入文件夹，现有 CV 链接暂时无法打开。", flush=True)
                continue
            raise RuntimeError(f"缺少网页引用的文件：{relative}")
        assets.add(relative.as_posix())
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    return sorted(assets)


def main():
    parser = argparse.ArgumentParser(description="更新学术网页并推送到 GitHub。")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="只生成并检查网页，不提交或推送")
    mode.add_argument("--dry-run", action="store_true", help="检查网页和远程推送权限，不提交或推送")
    parser.add_argument("message", nargs="*", help="可选的 Git 提交说明")
    args = parser.parse_args()

    if run("git", "remote", "get-url", "origin", capture=True).strip() != REMOTE:
        raise RuntimeError("origin 不是已配置的学术网页仓库，请先检查远程地址。")
    if run("git", "branch", "--show-current", capture=True).strip() != "main":
        raise RuntimeError("请切回 main 分支后运行 push。")

    assets = build()
    source_files = [
        SOURCE.name, "index.html", ".nojekyll", ".gitignore",
        "README.md", "scripts/push-site.py",
    ]
    publish_files = [*source_files, *assets]
    print(f"网页检查通过，已生成 index.html；包含 {len(assets)} 个已引用的本地文件。", flush=True)
    if args.check:
        return

    if not GH.is_file():
        raise RuntimeError("缺少本地 GitHub CLI：.tools/gh/bin/gh")
    auth = subprocess.run(
        [str(GH), "auth", "status", "--active", "--hostname", "github.com"],
        cwd=ROOT, env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if auth.returncode:
        raise RuntimeError("GitHub 登录已失效，请运行 .tools/gh/bin/gh auth login --hostname github.com --git-protocol https")

    if args.dry_run:
        run("git", "push", "--dry-run", "origin", "main")
        print("推送权限检查通过；未创建提交或推送更新。", flush=True)
        return

    staged = set(filter(None, run("git", "diff", "--cached", "--name-only", "-z", capture=True).split("\0")))
    unrelated = staged.difference(publish_files)
    if unrelated:
        raise RuntimeError("还有网页发布范围外的已暂存文件，请先处理：" + ", ".join(sorted(unrelated)))

    run("git", "fetch", "--quiet", "origin", "main")
    ancestor = subprocess.run(
        ["git", "merge-base", "--is-ancestor", "origin/main", "HEAD"],
        cwd=ROOT, env=ENV,
    )
    if ancestor.returncode:
        raise RuntimeError("GitHub 上有尚未同步的提交。请先同步；本地网页未被覆盖。")

    run("git", "add", "--", *source_files)
    if assets:
        run("git", "add", "--force", "--", *assets)
    changed = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT, env=ENV)
    if changed.returncode == 1:
        run("git", "commit", "-m", " ".join(args.message) or "Update academic website")
    elif changed.returncode:
        raise RuntimeError("无法检查暂存区，已停止推送。")
    else:
        print("网页内容没有新的变化。", flush=True)

    run("git", "push", "origin", "main")
    print(f"已推送，GitHub Pages 将自动更新：{SITE_URL}", flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"push 未完成：{error}", file=sys.stderr)
        sys.exit(1)
