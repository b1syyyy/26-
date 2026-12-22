# -*- coding: utf-8 -*-
import io
c = io.open(r"E:\期末救急\labs.html", encoding="utf-8").read()
i = c.find("实验 1-1")
print("位置:", i, " 总长:", len(c))
print(c[i-600:i+200])
print("...")
j = c.find("实验 11")
print("实验11 位置:", j)
