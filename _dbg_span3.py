# -*- coding: utf-8 -*-
"""看一处完整的坏代码，确认修复方式"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()
i = c.find('<span <span class="k">class</span>="k">')
print(c[i-200:i+500])
