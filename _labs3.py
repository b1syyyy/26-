# -*- coding: utf-8 -*-
import io, re
c = io.open(r"E:\期末救急\labs.html", encoding="utf-8").read()
# 找 实验 1-1 那段
i = c.find("实验 1-1")
j = c.find("实验 1-2")
print(c[i:i+2500])
