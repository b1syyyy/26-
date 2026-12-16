# -*- coding: utf-8 -*-
"""
把 kaoshi 目录下 9 个页面合并成单文件 mobile.html（完全自包含：CSS/JS 全部内联）。
重点：点击顶部横条 = 立即切换科目（display 切换），不依赖页面跳转，也不依赖长页面滚动。
JS 不执行时也能用：所有内容按顺序铺开，锚点仍可跳。

用法：在 E:\\study\\kaoshi 目录下执行  python build_mobile.py
"""
import re
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

PAGES = [
    ("index",         "总览",      "index.html"),
    ("probability",   "概率论",    "probability.html"),
    ("datastructure", "数据结构",  "datastructure.html"),
    ("database",      "数据库",    "database.html"),
    ("javaweb",       "JavaWeb",   "javaweb.html"),
    ("vue",           "Vue3",      "vue.html"),
    ("labs",          "实验答案",  "labs.html"),
    ("cheatsheet",    "速查卡",    "cheatsheet.html"),
    ("quiz",          "模拟卷",    "quiz.html"),
]

IDX = {key: i for i, (key, _, _) in enumerate(PAGES)}


def inline_images(html):
    """把 src="assets/..." 的图片换成 base64 data URI，让单文件/单科版自带图片。"""
    import base64

    def rep(m):
        rel = m.group(1)
        # 优先用压过的小图（手机/单文件版，省体积）
        base = os.path.basename(rel)
        here = os.path.dirname(os.path.abspath(__file__))
        cand = [os.path.join(here, "_mob", "kira_small", base),
                os.path.join(here, "_mob", "lianxi_small", base),
                os.path.join(r"E:\study\_pdf\kira_small", base),
                os.path.join(r"E:\study\_pdf\lianxi_small", base),
                rel]
        for p in cand:
            if os.path.exists(p):
                data = open(p, "rb").read()
                mime = "image/png" if p.lower().endswith(".png") else "image/jpeg"
                return 'src="data:%s;base64,%s"' % (mime, base64.b64encode(data).decode())
        return m.group(0)

    return re.sub(r'src="(assets/[^"]+)"', rep, html)




def read(fn):
    with open(fn, encoding="utf-8") as f:
        return f.read()


def extract(fn):
    t = read(fn)
    if 'class="homewrap"' in t:
        start = t.index('<div class="homewrap"')
        start = t.index(">", start) + 1
        end = t.rindex("</div>", 0, t.index('<div class="fab">'))
        return t[start:end]
    m = re.search(r"<main>(.*)</main>", t, re.S)
    return m.group(1)


def fix_links(html, i):
    """把跨页链接转成单文件内的切页锚点。
    注意：正则的 group(1) 只捕获文件名主干（不含 .html），不要再做切片。"""

    def cross(m):
        page, anchor = m.group(1), m.group(2)
        if page not in IDX:
            return 'href="#part-0" data-goto="0"'
        j = IDX[page]
        target = ("p%d-%s" % (j, anchor)) if anchor else ("part-%d" % j)
        return 'href="@@%s@@" data-goto="%d"' % (target, j)

    html = re.sub(r'href="([a-z]+)\.html(?:#([^"]+))?"', cross, html)
    # 页内锚点：加本页前缀
    html = re.sub(r'href="#([^"]+)"', lambda m: 'href="#p%d-%s"' % (i, m.group(1)), html)
    # 跨页占位符回填（不会被上一步重复加前缀）
    html = re.sub(r'href="@@([^"]+)@@"', lambda m: 'href="#%s"' % m.group(1), html)
    return html


def prefix_ids(html, i):
    html = re.sub(r'\bid="([^"]+)"', lambda m: 'id="p%d-%s"' % (i, m.group(1)), html)
    html = re.sub(r'\bdata-id="([^"]+)"', lambda m: 'data-id="p%d-%s"' % (i, m.group(1)), html)
    return html


parts = []
for i, (key, title, fn) in enumerate(PAGES):
    body = extract(fn)
    if key == "index":
        # 单文件版里"手机单文件版"这张卡片指向自己，删掉
        body = re.sub(r'<a class="subj" href="mobile\.html">.*?</a>', '', body, flags=re.S)
    body = fix_links(body, i)
    body = prefix_ids(body, i)
    body = re.sub(r"<h1([^>]*)>", r'<h1\1 class="part">', body, count=1)
    if 'class="part"' not in body:
        body = '<h1 class="part">%s</h1>\n' % title + body
    parts.append('<section class="page-part" data-part="%d" id="part-%d">\n%s\n</section>' % (i, i, body))

tabs_html = "\n".join(
    '  <a href="#part-%d" data-part="%d">%s</a>' % (i, i, t) for i, (k, t, f) in enumerate(PAGES)
)

HTML = """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light" data-single="1">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="format-detection" content="telephone=no">
<title>期末救急 · 单文件全站（手机版）</title>
<style>
__CSS__
</style>
<style>
/* ===== 单文件版专用 ===== */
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
h1.part{scroll-margin-top:56px}
.page-part{padding-top:6px}
.page-part[hidden]{display:none}
@media (max-width:780px){
  .partabs a{font-size:13px;padding:8px 12px}
  h1.part{scroll-margin-top:52px}

  /* ============ 手机端表格修复 ============
     病根：表格里写死了 <th style="width:150px"> 这类列宽，
           150+200=350px 在 394px 的屏幕里把中间那列挤到 25~66px，
           一个汉字 13px → 整列变成「一个字一行」的竖排。
     对策：① 手机上作废所有写死列宽
           ② 2~3 列窄表 → 正常表格铺满屏宽
           ③ 4 列以上宽表 → 每一行变成一张卡片（表头变标签），不用横滑
  ========================================== */

  /* ① 作废写死的列宽（内联 style 必须 !important 才盖得住） */
  table th[style], table td[style]{width:auto !important;min-width:0 !important}

  /* ② 窄表：列宽均分（table-layout:fixed），谁也别想把别的列挤扁 */
  table.tb-narrow{width:100% !important;table-layout:fixed}
  table.tb-narrow th,table.tb-narrow td{
    white-space:normal;word-break:normal;overflow-wrap:break-word;
    padding:7px 6px;font-size:13px;line-height:1.5;
  }
  /* 2 列时给第一列稍窄一点，正文列更宽 */
  table.tb-narrow:not(.tb-stack) th:first-child,table.tb-narrow:not(.tb-stack) td:first-child{width:38%}

  /* ③ 宽表：整行变卡片 */
  table.tb-stack{display:block;width:100% !important;margin:10px 0;font-size:13.5px;border:0}
  table.tb-stack thead{display:none}
  table.tb-stack tbody{display:block}
  table.tb-stack tr{
    display:block;margin:0 0 10px;padding:9px 11px;
    border:1px solid var(--line);border-radius:11px;background:var(--bg-soft);
  }
  table.tb-stack td{
    display:block;width:auto !important;max-width:none;
    border:0;border-bottom:1px dashed var(--line);
    padding:5px 0;white-space:normal;word-break:normal;overflow-wrap:anywhere;line-height:1.55;
  }
  table.tb-stack tr td:last-child{border-bottom:0;padding-bottom:2px}
  table.tb-stack td::before{
    content:attr(data-label);display:block;
    font-size:11px;font-weight:700;color:var(--ink-3);
    letter-spacing:.3px;margin-bottom:2px;
  }
  /* 首列当卡片标题：加粗、不要重复标签 */
  table.tb-stack td:first-child{
    font-weight:700;color:var(--ink);font-size:14px;
    padding-bottom:6px;border-bottom:1px solid var(--line);
  }
  table.tb-stack td:first-child::before{display:none}
  table.tb-stack td:empty{display:none}
}
@media print{
  .partabs{display:none}
  .page-part{display:block !important}
}
</style>
</head>
<body>

<div class="topbar">
  <div class="logo">期末救急<span>·单文件</span></div>
  <nav class="pagenav" hidden>
__NAV_HIDDEN__
  </nav>
  <div class="tools">
    <input id="q" placeholder="页内搜索…" style="width:100px;padding:5px 9px;border:1px solid var(--line);border-radius:9px;background:var(--bg-soft);color:var(--ink);font-size:13px">
    <button class="btn" onclick="pageSearch()">搜索</button>
    <button class="btn" id="btn-ans" onclick="toggleAllAnswers()">👀 展开答案</button>
    <button class="btn" id="btn-theme" onclick="toggleTheme()">🌙 夜间</button>
  </div>
</div>

<div class="partabs" id="partabs">
__TABS__
</div>

<div class="wrap">
  <aside class="toc" id="toc"></aside>
  <main>
    <div class="box info" style="margin-top:14px">
      <span class="t">📱 手机单文件版（点上面的横条切科）</span>
      九科内容都在这个文件里，<b>点上面的横条立刻切换，不用等跳转</b>；下次打开会回到你上次看的那一科。
      顶栏右边「☰ 目录」能开本页目录和工具。电脑上建议用多页版 <code>index.html</code>。
    </div>
__PARTS__
    <div class="pager" id="partpager"></div>
  </main>
</div>

<div class="fab"><button onclick="scrollTop_()" title="回到顶部">↑</button></div>
<footer>期末救急 · 单文件全站 · 五科</footer>
<noscript>
  <div class="box warn" style="max-width:900px;margin:12px auto">
    <span class="t">⚠️ 你的浏览器没有执行脚本</span>
    现在九科内容按顺序全部展开，可以一路往下滑；点击目录里的条目仍能定位。想要"点一下切一科"，请用手机浏览器打开这个文件（不要用文件预览界面）。
  </div>
</noscript>
<script>
__JS__
</script>
<script>
/* ===== 单文件版：点击切科 ===== */
(function () {
  var tabs = [].slice.call(document.querySelectorAll("#partabs a"));
  var secs = [].slice.call(document.querySelectorAll(".page-part"));
  var tocBox = document.getElementById("toc");
  var pager = document.getElementById("partpager");
  if (!secs.length || !tabs.length) return;

  /* 每科自己的标题清单 */
  var tocMap = {};
  secs.forEach(function (s) {
    var n = s.getAttribute("data-part");
    tocMap[n] = [].slice.call(s.querySelectorAll("h2,h3")).map(function (h) {
      return { id: h.id, lv: h.tagName, text: (h.textContent || "").replace(/\\s+/g, " ").trim() };
    });
  });

  function tabName(i) {
    for (var k = 0; k < tabs.length; k++) {
      if (tabs[k].getAttribute("data-part") === String(i)) return tabs[k].textContent;
    }
    return "";
  }

  function renderToc(n) {
    if (!tocBox) return;
    var items = tocMap[n] || [];
    var html = "<h4>本页目录</h4>";
    items.forEach(function (it) {
      html += '<a href="#' + it.id + '" class="' + (it.lv === "H3" ? "lv3" : "") + '">' + it.text + "</a>";
    });
    tocBox.innerHTML = html;
  }

  function renderPager(n) {
    if (!pager) return;
    var i = parseInt(n, 10), h = "";
    if (i > 0) h += '<a class="pager-btn prev" href="#part-' + (i - 1) + '" data-goto="' + (i - 1) + '"><span>← 上一科</span><b>' + tabName(i - 1) + "</b></a>";
    if (i < secs.length - 1) h += '<a class="pager-btn next" href="#part-' + (i + 1) + '" data-goto="' + (i + 1) + '"><span>下一科 →</span><b>' + tabName(i + 1) + "</b></a>";
    pager.innerHTML = h;
  }

  function show(n, noScroll) {
    var key = String(n);
    secs.forEach(function (s) {
      if (s.getAttribute("data-part") === key) s.removeAttribute("hidden");
      else s.setAttribute("hidden", "");
    });
    tabs.forEach(function (a) {
      if (a.getAttribute("data-part") === key) a.classList.add("on");
      else a.classList.remove("on");
    });
    renderToc(key);
    renderPager(key);
    try { localStorage.setItem("mo-part", key); } catch (e) {}
    var cur = null;
    tabs.forEach(function (a) { if (a.classList.contains("on")) cur = a; });
    if (cur && cur.scrollIntoView) {
      try { cur.scrollIntoView({ block: "nearest", inline: "center" }); } catch (e) {}
    }
    if (!noScroll) window.scrollTo(0, 0);
  }

  function closestPart(el) {
    while (el && el !== document) {
      if (el.getAttribute && (el.getAttribute("data-goto") !== null || el.getAttribute("data-part") !== null)) return el;
      el = el.parentNode;
    }
    return null;
  }

  function bind(box) {
    if (!box) return;
    box.addEventListener("click", function (e) {
      var el = closestPart(e.target);
      if (!el) return;
      var n = el.getAttribute("data-goto");
      if (n === null) n = el.getAttribute("data-part");
      if (n === null) return;
      e.preventDefault();
      show(n);
      return false;
    });
  }
  bind(document.getElementById("partabs"));
  bind(pager);

  /* 正文里的跨科链接（比如 首页 → 实验答案）也能切 */
  document.addEventListener("click", function (e) {
    var el = closestPart(e.target);
    if (!el || el.getAttribute("data-goto") === null) return;
    if (el.closest && el.closest(".partabs")) return;
    if (el.closest && el.closest("#partpager")) return;
    e.preventDefault();
    show(el.getAttribute("data-goto"));
  });

  var last = null;
  try { last = localStorage.getItem("mo-part"); } catch (e) {}
  show(last === null ? 0 : last, true);

  window.addEventListener("hashchange", function () {
    var m = /^#part-(\\d+)$/.exec(location.hash || "");
    if (m) show(m[1], true);
  });
})();
</script>
<script>
/* ===== 手机端表格自适应 =====
   2~3 列 → tb-narrow（正常表格，铺满屏宽）
   4 列以上 → tb-stack（每行变卡片，表头变字段标签）
   目的：彻底消灭「一列被挤成一字宽、汉字竖着排」的问题 */
(function () {
  function words(s) {
    return (s || "").split(String.fromCharCode(10)).join(" ").replace(/ {2,}/g, " ").trim();
  }

  function fixTables() {
    var list = document.querySelectorAll("table");
    for (var i = 0; i < list.length; i++) {
      var t = list[i];
      if (t.getAttribute("data-tbfix") === "1") continue;
      t.setAttribute("data-tbfix", "1");

      var headRow = null;
      if (t.tHead && t.tHead.rows && t.tHead.rows.length) {
        headRow = t.tHead.rows[0];
      } else if (t.rows && t.rows.length && t.rows[0].parentNode.tagName === "THEAD") {
        headRow = t.rows[0];
      }

      var labels = [];
      if (headRow) {
        for (var c = 0; c < headRow.cells.length; c++) {
          labels.push(words(headRow.cells[c].textContent));
        }
      }

      var rows = t.rows || [];
      var maxCols = 0;
      for (var r = 0; r < rows.length; r++) {
        if (rows[r].cells.length > maxCols) maxCols = rows[r].cells.length;
      }
      var n = labels.length || maxCols;
      var stacked = n >= 4;

      var cls = t.className || "";
      if (cls.indexOf("tb-stack") < 0 && cls.indexOf("tb-narrow") < 0) {
        t.className = (cls ? cls + " " : "") + (stacked ? "tb-stack" : "tb-narrow");
      }

      if (stacked) {
        for (var r2 = 0; r2 < rows.length; r2++) {
          var row = rows[r2];
          var par = row.parentNode;
          if (par && par.tagName === "THEAD") continue;
          for (var c2 = 0; c2 < row.cells.length; c2++) {
            var lb = labels[c2] || "";
            if (lb) row.cells[c2].setAttribute("data-label", lb);
            else row.cells[c2].removeAttribute("data-label");
          }
        }
      }
    }
  }

  function boot() {
    fixTables();
    setTimeout(fixTables, 300);
    setTimeout(fixTables, 1200);
  }

  if (document.readyState === "complete") boot();
  else window.addEventListener("load", boot);
  document.addEventListener("DOMContentLoaded", fixTables);
})();
</script>
</body>
</html>
"""

nav_hidden = "\n".join(
    '    <a href="#part-%d" data-part="%d">%s</a>' % (i, i, t) for i, (k, t, f) in enumerate(PAGES)
)

HTML = (HTML.replace("__TABS__", tabs_html)
            .replace("__NAV_HIDDEN__", nav_hidden)
            .replace("__PARTS__", "\n\n".join(parts))
            .replace("__CSS__", read("assets/style.css"))
            .replace("__JS__", read("assets/app.js")))

HTML = inline_images(HTML)

with open("mobile.html", "w", encoding="utf-8") as f:
    f.write(HTML)

print("mobile.html 生成完毕")
print("字符数:", len(HTML))
print("大小(MB): %.2f" % (len(HTML.encode("utf-8")) / 1024 / 1024))