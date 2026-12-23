# -*- coding: utf-8 -*-
"""找 class="k"> 在原文中的位置和上下文"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()
for m in re.finditer(r'class="k">', c):
    s = m.start()
    print("位置 %d:" % s)
    print("  " + repr(c[s-120:s+120]))
    print()
