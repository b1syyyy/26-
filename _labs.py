# -*- coding: utf-8 -*-
import io, re
c = io.open(r"E:\期末救急\labs.html", encoding="utf-8").read()
# 看结构：h1/h3/h4 等
for pat in ["<h1>", "<h2>", "<h3>", "<h4>"]:
    ms = re.findall(r"<" + pat[1:] + r"([^<]*)", c)
    print(pat, len(ms), ms[:8])
print()
print("前 600 字符:")
print(c[:600])
