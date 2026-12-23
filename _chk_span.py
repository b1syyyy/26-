# -*- coding: utf-8 -*-
"""在 javaweb.html 里搜泄露到文本里的高亮碎片"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()

# 1) 搜索 pre 块里有没有被转义过的 span
for m in re.finditer(r"&lt;span[^&]{0,60}", c):
    print("ESC-SPAN:", repr(m.group(0)[:90]))
    
# 2) 搜索 class="k"> 这样的残留（在 JS 里或者代码里）
for m in re.finditer(r'class=&quot;[a-z]&quot;', c):
    print("ESC-CLASS:", repr(c[m.start()-40:m.start()+50]))

# 3) 搜 <pre> 里有 <span 吗
pres = re.findall(r"<pre[^>]*>(.*?)</pre>", c, re.S)
print("pre 块数:", len(pres))
cnt = 0
for p in pres:
    # 块内如果有 <span class="k"> 就是正常高亮
    # 如果有 &lt;span 就是泄露
    if "&lt;span" in p:
        cnt += 1
        print("  泄露:", p[:200])
print("泄露块:", cnt)
