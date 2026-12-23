# -*- coding: utf-8 -*-
"""看实际页面里 HelloServlet 的代码块长啥样"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()
i = c.find("HelloServlet")
print("HelloServlet 位置:", i)
print(c[i-200:i+1500])
