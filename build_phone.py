# -*- coding: utf-8 -*-
"""
生成"每科一个独立文件"的手机版，放进 phone/ 目录。
每个文件都自包含（CSS/JS 内联），从手机文件管理器直接点开就能看，互相之间也还能跳。
用途：某些手机（微信内置浏览器、WPS 等预览器）不允许页面之间跳转，
      这时只要从文件管理器单独点开某一科的文件就行。

用法：python build_phone.py
"""
import os
import re

os.chdir(os.path.dirname(os.path.abspath(__file__)))

PAGES = [
    ("index",         "总览",      "index.html",         "m1-zonglan.html"),
    ("probability",   "概率论",    "probability.html",   "m2-gailvlun.html"),
    ("datastructure", "数据结构",  "datastructure.html", "m3-shujujiegou.html"),
    ("database",      "数据库",    "database.html",      "m4-shujuku.html"),
    ("javaweb",       "JavaWeb",   "javaweb.html",       "m5-javaweb.html"),
    ("vue",           "Vue3",      "vue.html",           "m6-vue.html"),
    ("labs",          "实验答案",  "labs.html",          "m7-shiyan.html"),
    ("cheatsheet",    "速查卡",    "cheatsheet.html",    "m8-suchaka.html"),
    ("quiz",          "模拟卷",    "quiz.html",          "m9-monijuan.html"),
]

MAP = {p[2]: p[3] for p in PAGES}          # a.html -> mN-xxx.html
os.makedirs("phone", exist_ok=True)

def inline_images(html):
    """把 src="assets/..." 的图片换成 base64 data URI，让单文件/单科版自带图片。"""
    import base64

    def rep(m):
        rel = m.group(1)
        # 优先用压过的小图（手机/单文件版，省体积）
        cand = [os.path.join(r"E:\study\_pdf\kira_small", os.path.basename(rel)), rel]
        for p in cand:
            if os.path.exists(p):
                data = open(p, "rb").read()
                mime = "image/png" if p.lower().endswith(".png") else "image/jpeg"
                return 'src="data:%s;base64,%s"' % (mime, base64.b64encode(data).decode())
        return m.group(0)

    return re.sub(r'src="(assets/[^"]+)"', rep, html)

CSS = open("assets/style.css", encoding="utf-8").read()
JS = open("assets/app.js", encoding="utf-8").read()

EXTRA = """
<style>
/* 单科独立文件：顶栏胶囊换科条 */
.partabs{
  position:sticky;top:0;z-index:60;display:flex;gap:7px;overflow-x:auto;
  -webkit-overflow-scrolling:touch;padding:8px 12px;
  background:color-mix(in srgb,var(--bg-soft) 96%,transparent);
  backdrop-filter:blur(10px);border-bottom:1px solid var(--line);
  scrollbar-width:none;
}
.partabs::-webkit-scrollbar{display:none}
.partabs a{
  flex:0 0 auto;padding:8px 14px;border:1px solid var(--line);border-radius:999px;
  text-decoration:none;color:var(--ink-2);font-size:13.5px;white-space:nowrap;background:var(--bg);
  -webkit-tap-highlight-color:transparent;
}
.partabs a.on{background:var(--brand);border-color:var(--brand);color:#fff;font-weight:700}
@media (max-width:780px){.partabs a{font-size:13px;padding:8px 12px}}
@media print{.partabs{display:none}}
</style>
"""

for key, title, src, out in PAGES:
    t = open(src, encoding="utf-8").read()

    # 1) 跨页链接改成本目录的 mN-xxx.html（保留锚点）
    def cross(m):
        page, anchor = m.group(1), m.group(2)
        target = MAP.get(page)
        if not target:
            return m.group(0)
        return 'href="%s%s"' % (target, ("#" + anchor) if anchor else "")

    t = re.sub(r'href="([a-z]+\.html)(?:#([^"]+))?"', cross, t)

    # 2) 顶部导航里的链接也换掉（同上已处理），并把当前页高亮
    # 3) 样式与脚本内联
    t = t.replace('<link rel="stylesheet" href="assets/style.css">',
                  '<style>\n' + CSS + '\n</style>' + EXTRA)
    t = t.replace('<script src="assets/app.js"></script>', '<script>\n' + JS + '\n</script>')

    # 4) 标题加上科目标记 + 顶部换科胶囊
    tabs = "\n".join(
        '  <a href="%s"%s>%s</a>' % (o, ' class="on"' if o == out else "", tt)
        for _, tt, _, o in PAGES
    )
    t = t.replace("<title>", "<title>%s · " % title, 1)
    bar = '<div class="partabs" id="partabs">\n%s\n</div>\n' % tabs
    # 插到 topbar 结束之后
    idx = t.find("</div>", t.find('<div class="topbar">'))
    # 找 topbar 的收尾：从 topbar 起点开始数 div 配对
    start = t.find('<div class="topbar">')
    depth = 0
    pos = start
    while pos < len(t):
        nxt_open = t.find("<div", pos + 1)
        nxt_close = t.find("</div>", pos + 1)
        if nxt_close == -1:
            break
        if nxt_open != -1 and nxt_open < nxt_close:
            depth += 1
            pos = nxt_open
        else:
            if depth == 0:
                pos = nxt_close + len("</div>")
                break
            depth -= 1
            pos = nxt_close
    t = t[:pos] + "\n" + bar + t[pos:]

    open(os.path.join("phone", out), "w", encoding="utf-8").write(inline_images(t))
    print("生成", out, "%.0f KB" % (len(t.encode("utf-8")) / 1024))

print("\n总共", len(PAGES), "个文件，在 phone/ 目录")