# -*- coding: utf-8 -*-
"""把重点练习插入 javaweb.html（放在 §0.1 试卷后面、§1 前面）"""
import io, re

P = r"E:\期末救急\javaweb.html"
c = io.open(P, encoding="utf-8").read()
frag = io.open(r"E:\study\_frag_zhongdian.html", encoding="utf-8").read()

if "期末重点练习" in c:
    print("已存在，跳过")
else:
    # 找 §1 的位置
    m = re.search(r"<h2[^>]*>1\. 从零学会", c)
    if not m:
        print("找不到 §1"); raise SystemExit(1)
    # 先加 CSS（zd 相关的）
    css = """
/* ===== 重点练习 ===== */
.zd{max-width:760px;margin:0 auto;padding:8px 18px 40px}
.zd h2{font-size:21px;margin:0 0 8px}
.zd .jsec-h{font-size:16px;font-weight:800;color:#2563eb;padding:6px 0;
  border-bottom:2px solid #2563eb}
.zd details.qa{background:#fff;border:1px solid #e5e8ef;border-radius:10px;
  margin:0 0 9px;overflow:hidden}
.zd details.qa>summary{cursor:pointer;padding:11px 14px;font-size:14px;
  list-style:none;user-select:none}
.zd details.qa>summary::-webkit-details-marker{display:none}
.zd details.qa>summary::before{content:"▸ ";color:#2563eb;font-weight:700}
.zd details.qa[open]>summary::before{content:"▾ "}
.zd details.qa[open]>summary{border-bottom:1px solid #e5e8ef;background:#eff4ff}
.zd details.qa .a{padding:11px 14px;font-size:13.8px;line-height:1.85;
  color:#374151;white-space:pre-wrap;word-break:break-word;overflow-wrap:anywhere}
.zd details.qa .a b{color:#047857}
.zd .jq-i input.jin{width:100%;font:inherit;font-size:14px;padding:9px 12px;
  border:1px solid #e5e8ef;border-radius:8px;box-sizing:border-box}
@media (max-width:640px){
  .zd{padding:8px 14px 34px}
  .zd h2{font-size:18.5px}
  .zd details.qa>summary{font-size:13.5px;padding:10px 12px}
  .zd details.qa .a{font-size:13px;padding:10px 12px}
}
"""
    ins = c[:m.start()] + "<style>\n" + css + "\n</style>\n\n" + frag + "\n\n" + c[m.start():]
    io.open(P, "w", encoding="utf-8", newline="").write(ins)
    print("插入成功 %d 字符" % len(ins))

c2 = io.open(P, encoding="utf-8").read()
print("h2:", [x.group(1)[:40] for x in re.finditer(r"<h2[^>]*>([^<]*)", c2)])
print("题目 .jq:", c2.count('<div class="jq"'))
print("details:", c2.count('<details class="qa"'))
