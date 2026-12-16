/* ===========================================================
   期末救急学习站 — 交互脚本（无依赖）
   =========================================================== */
(function () {
  "use strict";

  /* ---------- 1. 主题 ---------- */
  var THEME_KEY = "mo-theme";
  function applyTheme(t) {
    document.documentElement.setAttribute("data-theme", t);
    var b = document.getElementById("btn-theme");
    if (b) b.textContent = t === "dark" ? "☀️ 日间" : "🌙 夜间";
  }
  var saved = localStorage.getItem(THEME_KEY);
  if (!saved) {
    saved = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }
  applyTheme(saved);
  window.toggleTheme = function () {
    var now = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    localStorage.setItem(THEME_KEY, now);
    applyTheme(now);
  };

  /* ---------- 2. 自动目录 ---------- */
  function buildToc() {
    /* 单文件版（mobile.html）自己按"科"管理目录，这里跳过 */
    if (document.documentElement.getAttribute("data-single") === "1") return;
    var toc = document.getElementById("toc");
    var main = document.querySelector("main");
    if (!toc || !main) return;
    var heads = main.querySelectorAll("h2, h3");
    if (!heads.length) return;
    var html = "<h4>本页目录</h4>";
    var items = [];
    heads.forEach(function (h, i) {
      if (!h.id) {
        h.id = "sec-" + (h.tagName === "H2" ? "h" : "s") + i;
      }
      items.push({ id: h.id, level: h.tagName, text: h.textContent.replace(/\s+/g, " ").trim() });
    });
    items.forEach(function (it) {
      html += '<a href="#' + it.id + '" class="' + (it.level === "H3" ? "lv3" : "") + '">' + it.text + "</a>";
    });
    toc.innerHTML = html;

    /* 滚动高亮 */
    var links = toc.querySelectorAll("a");
    var map = {};
    links.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          links.forEach(function (a) { a.classList.remove("active"); });
          var a = map[en.target.id];
          if (a) a.classList.add("active");
        }
      });
    }, { rootMargin: "-70px 0px -75% 0px", threshold: 0 });
    items.forEach(function (it) {
      var el = document.getElementById(it.id);
      if (el) obs.observe(el);
    });
  }

  /* ---------- 3. 进度勾选（localStorage） ---------- */
  function initChecks() {
    var pageKey = location.pathname.split("/").pop() || "index.html";
    document.querySelectorAll('input[type="checkbox"][data-id]').forEach(function (cb) {
      var key = "mo-done-" + pageKey + "-" + cb.getAttribute("data-id");
      cb.checked = localStorage.getItem(key) === "1";
      cb.closest(".check") && cb.closest(".check").classList.toggle("done", cb.checked);
      cb.addEventListener("change", function () {
        localStorage.setItem(key, cb.checked ? "1" : "0");
        var row = cb.closest(".check");
        if (row) row.classList.toggle("done", cb.checked);
        updateProgress();
      });
    });
    updateProgress();
  }
  function updateProgress() {
    /* 支持一页多个进度条：pbar-fill / pbar-fill2 / pbar-fill3 …
       每个进度条统计它所属 .card（没有则整页）内的复选框 */
    var bars = document.querySelectorAll('[id^="pbar-fill"]');
    if (!bars.length) return;
    bars.forEach(function (bar) {
      var scope = bar.closest(".card") || document;
      var boxes = scope.querySelectorAll('input[type="checkbox"][data-id]');
      var txtId = bar.id.replace("pbar-fill", "pbar-text");
      var txt = document.getElementById(txtId);
      if (!boxes.length) {
        var line = bar.closest(".progress-line");
        if (line) line.style.display = "none";
        return;
      }
      var done = 0;
      boxes.forEach(function (c) { if (c.checked) done++; });
      var pct = Math.round((done / boxes.length) * 100);
      bar.style.width = pct + "%";
      if (txt) txt.textContent = "进度 " + done + "/" + boxes.length + "（" + pct + "%）";
    });
  }

  /* ---------- 4. 答案一键展开 ---------- */
  window.toggleAllAnswers = function () {
    var ds = document.querySelectorAll("details.qa");
    var anyClosed = Array.prototype.some.call(ds, function (d) { return !d.open; });
    ds.forEach(function (d) { d.open = anyClosed; });
    var b = document.getElementById("btn-ans");
    if (b) b.textContent = anyClosed ? "🙈 收起答案" : "👀 展开答案";
  };

  /* ---------- 5. 页内搜索 ---------- */
  window.pageSearch = function () {
    var q = (document.getElementById("q") || {}).value || "";
    q = q.trim();
    document.querySelectorAll(".hit").forEach(function (e) { e.classList.remove("hit"); });
    if (!q) return;
    var main = document.querySelector("main");
    if (!main) return;
    var nodes = main.querySelectorAll("p,li,td,h2,h3,h4,pre,.box,.fml");
    var first = null, count = 0;
    var lower = q.toLowerCase();
    nodes.forEach(function (n) {
      if (n.textContent.toLowerCase().indexOf(lower) === -1) return;
      n.classList.add("hit");
      count++;
      if (!first) first = n;
    });
    if (first) first.scrollIntoView({ behavior: "smooth", block: "center" });
    var res = document.getElementById("q-res");
    if (res) res.textContent = q ? "找到 " + count + " 处「" + q + "」" : "";
  };

  /* ---------- 6. 回到顶部 ---------- */
  window.scrollTop_ = function () { window.scrollTo({ top: 0, behavior: "smooth" }); };

  /* ---------- 7. 给没包容器的表格补一层横滑外壳 ---------- */
  function wrapTables() {
    /* 包裹：只管正文容器里的表（首页用 .homewrap，其他页用 main/.wrap） */
    document.querySelectorAll("main table, .homewrap table, .wrap table").forEach(function (t) {
      if (t.closest(".tablewrap")) return;
      var d = document.createElement("div");
      d.className = "tablewrap";
      t.parentNode.insertBefore(d, t);
      d.appendChild(t);
    });
    /* 分类：全站所有表格都要分类，不管它在哪个容器里 */
    document.querySelectorAll("table").forEach(classifyTable);
  }

  /* ---------- 7b. 手机端表格分类：窄表均分列宽，宽表变卡片 ----------
     病根：表头写死 width:150px/200px，手机上把中间那列挤成一字宽，
           汉字只能一个字一行竖着排。
     对策：2~3 列 → tb-narrow（列宽均分）；4 列以上 → tb-stack（每行一张卡片，
           表头变成字段标签），配套样式在 style.css 的 780px 断点里。 */
  function classifyTable(t) {
    if (t.getAttribute("data-tbfix") === "1") return;
    t.setAttribute("data-tbfix", "1");

    var headRow = null;
    if (t.tHead && t.tHead.rows && t.tHead.rows.length) {
      headRow = t.tHead.rows[0];
    }

    var labels = [];
    if (headRow) {
      for (var c = 0; c < headRow.cells.length; c++) {
        labels.push((headRow.cells[c].textContent || "").replace(/[ \t\r\n]+/g, " ").trim());
      }
    }

    var rows = t.rows || [];
    var maxCols = 0;
    for (var r = 0; r < rows.length; r++) {
      if (rows[r].cells.length > maxCols) maxCols = rows[r].cells.length;
    }
    var n = labels.length || maxCols;
    var stacked = n >= 4;

    if (t.className.indexOf("tb-stack") < 0 && t.className.indexOf("tb-narrow") < 0) {
      t.className = (t.className ? t.className + " " : "") + (stacked ? "tb-stack" : "tb-narrow");
    }

    if (stacked) {
      for (var r2 = 0; r2 < rows.length; r2++) {
        var row = rows[r2];
        var par = row.parentNode;
        if (par && par.tagName === "THEAD") continue;
        for (var c2 = 0; c2 < row.cells.length; c2++) {
          var lb = labels[c2] || "";
          if (lb) row.cells[c2].setAttribute("data-label", lb);
        }
      }
    }
  }

  /* ---------- 8. 手机端抽屉导航（把 nav + 目录 + 工具全塞进去） ---------- */
  function buildMobileNav() {
    var bar = document.querySelector(".topbar");
    var nav = document.querySelector(".topbar nav");
    if (!bar) return;

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "btn mtoggle";
    btn.textContent = "☰ 目录";
    bar.appendChild(btn);

    var drawer = null;

    function closeDrawer() {
      if (drawer) drawer.classList.remove("open");
      document.documentElement.style.overflow = "";
    }

    function makeDrawer() {
      var d = document.createElement("div");
      d.className = "drawer";

      /* 头部 */
      var h = document.createElement("div");
      h.className = "drawer-h";
      var title = document.createElement("b");
      title.textContent = (document.title || "目录").split("·")[0].trim() || "目录";
      var close = document.createElement("button");
      close.type = "button";
      close.className = "btn";
      close.textContent = "关闭 ✕";
      close.addEventListener("click", closeDrawer);
      h.appendChild(title);
      h.appendChild(close);
      d.appendChild(h);

      /* 换页 */
      var s1 = document.createElement("div");
      s1.className = "dsec";
      s1.textContent = "换页";
      d.appendChild(s1);

      var pages = document.createElement("div");
      pages.className = "dpages";
      if (nav) {
        nav.querySelectorAll("a").forEach(function (a) {
          var na = document.createElement("a");
          na.href = a.getAttribute("href");
          na.textContent = a.textContent;
          if (a.classList.contains("on")) na.className = "cur";
          pages.appendChild(na);
        });
      }
      d.appendChild(pages);

      /* 本页目录 */
      var toc = document.getElementById("toc");
      if (toc && toc.querySelectorAll("a").length) {
        var s2 = document.createElement("div");
        s2.className = "dsec";
        s2.textContent = "本页目录";
        d.appendChild(s2);
        var osc = document.createElement("div");
        osc.style.position = "relative";
        toc.querySelectorAll("a").forEach(function (a) {
          var na = document.createElement("a");
          na.href = a.getAttribute("href");
          na.textContent = a.textContent;
          na.className = "dtoc" + (a.classList.contains("lv3") ? " lv3" : "");
          osc.appendChild(na);
        });
        d.appendChild(osc);
      }

      /* 工具 */
      var s3 = document.createElement("div");
      s3.className = "dsec";
      s3.textContent = "工具";
      d.appendChild(s3);
      var tools = document.createElement("div");
      tools.className = "dtools";
      var b1 = document.createElement("button");
      b1.type = "button"; b1.className = "btn"; b1.textContent = "👀 展开/收起答案";
      b1.addEventListener("click", function () { window.toggleAllAnswers(); });
      var b2 = document.createElement("button");
      b2.type = "button"; b2.className = "btn"; b2.textContent = "🌙 日夜切换";
      b2.addEventListener("click", function () { window.toggleTheme(); });
      var b3 = document.createElement("button");
      b3.type = "button"; b3.className = "btn"; b3.textContent = "🔝 回到顶部";
      b3.addEventListener("click", function () { window.scrollTo({ top: 0 }); closeDrawer(); });
      tools.appendChild(b1); tools.appendChild(b2); tools.appendChild(b3);

      var here = (location.pathname.split("/").pop() || "index.html");
      if (here !== "mobile.html") {
        var b4 = document.createElement("a");
        b4.className = "btn";
        b4.href = "mobile.html";
        b4.textContent = "📱 手机单文件版";
        b4.style.textAlign = "center";
        b4.style.textDecoration = "none";
        b4.style.display = "block";
        b4.style.gridColumn = "1/-1";
        tools.appendChild(b4);
      }
      d.appendChild(tools);

      /* 点链接后自动收起 */
      d.addEventListener("click", function (e) {
        var a = e.target.closest && e.target.closest("a");
        if (a) setTimeout(closeDrawer, 20);
      });
      return d;
    }

    btn.addEventListener("click", function () {
      if (!drawer) { drawer = makeDrawer(); document.body.appendChild(drawer); }
      drawer.classList.add("open");
      document.documentElement.style.overflow = "hidden";
      drawer.scrollTop = 0;
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeDrawer();
    });
  }

  /* ---------- 9. 上一页 / 下一页（手机不用再翻顶栏） ---------- */
  function buildPagePager() {
    var nav = document.querySelector(".topbar nav");
    if (!nav) return;
    var links = Array.prototype.slice.call(nav.querySelectorAll('a[href$=".html"]'));
    if (links.length < 2) return;
    var here = location.pathname.split("/").pop() || "index.html";
    var idx = -1;
    links.forEach(function (a, i) { if (a.getAttribute("href") === here) idx = i; });
    if (idx < 0) return;

    var box = document.createElement("div");
    box.className = "pager";

    function mk(a, cls, label) {
      var el = document.createElement("a");
      el.className = "pager-btn " + cls;
      el.href = a.getAttribute("href");
      var s = document.createElement("span");
      s.textContent = label;
      var b = document.createElement("b");
      b.textContent = a.textContent.replace(/^[^\u4e00-\u9fa5A-Za-z]+/, "");
      el.appendChild(s);
      el.appendChild(b);
      return el;
    }
    if (idx > 0) box.appendChild(mk(links[idx - 1], "prev", "← 上一页"));
    if (idx < links.length - 1) box.appendChild(mk(links[idx + 1], "next", "下一页 →"));

    var f = document.querySelector("footer");
    if (f && f.parentNode) f.parentNode.insertBefore(box, f);
    else document.body.insertBefore(box, document.body.lastElementChild);
  }


  document.addEventListener("DOMContentLoaded", function () {
    buildToc();
    initChecks();
    wrapTables();
    buildMobileNav();
    buildPagePager();
    var q = document.getElementById("q");
    if (q) {
      q.addEventListener("keydown", function (e) { if (e.key === "Enter") window.pageSearch(); });
    }
    document.querySelectorAll(".topbar nav a").forEach(function (a) {
      var here = location.pathname.split("/").pop() || "index.html";
      if (a.getAttribute("href") === here) a.classList.add("on");
    });
  });
})();