# 期末救急 · 五科复习站

纯静态站点，零依赖、离线可用。四门课 + 实验 + 速查 + 模拟卷，另有一个把全部内容打包进去的手机单文件版。

## 目录

| 文件 | 内容 |
|---|---|
| `index.html` | 首页导航 |
| `probability.html` | 概率论与数理统计（含 §K 速通课、§L 练习卷 1~3） |
| `datastructure.html` | 数据结构（Java 描述） |
| `database.html` | 数据库原理与应用 |
| `javaweb.html` | JavaWeb（含 §0 官方复习指引） |
| `vue.html` | Vue.js 前端开发实战 |
| `labs.html` | 实验指导 |
| `cheatsheet.html` | 考前速查 |
| `quiz.html` | 五科模拟卷 |
| **`mobile.html`** | **手机单文件版（全部内容 + 图片内联，双击即用）** |
| `assets/style.css` `assets/app.js` | 样式与交互 |
| `assets/kira/` `assets/lianxi/` | 桌面版图片 |
| `_mob/` | 手机版压缩小图（构建用，不发布） |
| `build_mobile.py` | 把 9 个页面合并成 `mobile.html` |

## 怎么更新

改完任何 `*.html` 或 `assets/` 里的东西，双击 **`push.bat`** 就行。它会：

1. 重新跑 `build_mobile.py` 生成 `mobile.html`
2. `git add -A` + commit + push

推送后 GitHub Actions 自动重建 `mobile.html` 并发布到 Pages，约 1 分钟生效。

## 自动构建

`.github/workflows/deploy.yml` 在每次 push 到 `main` 时：

- 装 Python → 跑 `build_mobile.py` 重建手机版
- 校验 `mobile.html` 大于 1MB（防止构建异常发布空文件）
- 把 HTML + `assets/` 复制到 `_site`（排除 `_mob/`、脚本、bat）
- 上传并部署到 GitHub Pages

> `mobile.html` 本身也提交在仓库里，所以即使 Actions 构建失败，线上仍是上一版可用内容。

## 本地预览

```
python -m http.server 8000 --bind 0.0.0.0
```

手机连同一个 WiFi，访问 `http://<电脑IP>:8000/`。

或者直接把 `mobile.html` 传到微信「文件传输助手」，手机上用浏览器打开——单文件，不依赖网络。

## 手动构建

```
python build_mobile.py
```

只依赖标准库，不需要 `pip install` 任何东西。
## 位置

`
E:\期末救急\          ← 就是这一个文件夹，全部内容都在这
`

改文件只改这里的，别的地方的副本不算数。

## 第一次发布的完整流程

1. 注册 GitHub 账号：https://github.com/signup
2. 建空仓库：https://github.com/new （名字 kaoshi，选 Public，三个勾都不要打）
3. 双击 **首次发布.bat**，按提示输入用户名和仓库名
4. 打开仓库的 Settings → Pages → Source 选 **GitHub Actions**

网址：https://<用户名>.github.io/<仓库名>/mobile.html

## 之后每次更新

双击 **push.bat** 即可。