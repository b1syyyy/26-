# -*- coding: utf-8 -*-
"""看第26块原始HTML，确认 class="k"> 残留在哪里"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()
pres = re.findall(r"<pre[^>]*>(.*?)</pre>", c, re.S)
p = pres[26]
i = p.find('class="k">')
print(repr(p[i-300:i+400]))
