# -*- coding: utf-8 -*-
"""找所有双重 span 的地方，确认损坏范围"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()
# 找 <span class="k">class</span>="k"> 这种
hits = list(re.finditer(r'<span class="k">class</span>="k">', c))
print("命中 %d 处" % len(hits))
# 还有没有其他形式
other = re.findall(r'<span class="k">[a-zA-Z]+</span>="k">', c)
from collections import Counter
print(Counter(other).most_common(10))
