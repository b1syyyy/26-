# -*- coding: utf-8 -*-
import io, re
c = io.open(r"E:\期末救急\labs.html", encoding="utf-8").read()
# 找出所有 h3
h3s = [(m.start(), m.group(1)) for m in re.finditer(r"<h3>([^<]*)", c)]
print("h3 总数:", len(h3s))
for pos, t in h3s:
    print("  %6d  %s" % (pos, t[:60]))
# 找出 h2
h2s = [(m.start(), m.group(1)) for m in re.finditer(r"<h2[^>]*>([^<]*)", c)]
print()
print("h2:")
for pos, t in h2s:
    print("  %6d  %s" % (pos, t[:60]))
