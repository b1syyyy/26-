# -*- coding: utf-8 -*-
import io, re
c = io.open(r"E:\期末救急\labs.html", encoding="utf-8").read()
for m in re.finditer(r"<h3>([^<]*)", c):
    print("  " + m.group(1))
