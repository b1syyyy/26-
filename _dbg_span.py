# -*- coding: utf-8 -*-
"""分析 class="k"> 残渣的成因：关键词替换把 class 也换了"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()

# 找所有 '<span <span' 或 '<span class' 被二次包进去的地方
bad = re.findall(r'<span <span class="k">class</span>="k">', c)
print("双重包 span 次数:", len(bad))

# 统计所有 "class=\"k\">" 里前面紧跟 <span 的
n = 0
for m in re.finditer(r'<span <span class="k">class</span>="k">', c):
    n += 1
print("匹配:", n)

# 找被包进 span 的其他标签
for m in re.finditer(r'<span class="k">[^<]{0,30}</span>="k">', c):
    print("样:", repr(m.group(0)[:60]))
