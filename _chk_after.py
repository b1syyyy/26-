# -*- coding: utf-8 -*-
"""验证：还有没有其他被二次包裹的标签"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()

# 1) 找 <span <span 任何形式
for m in re.finditer(r'<span <span', c):
    print("残留:", repr(c[m.start():m.start()+80]))

# 2) 找 span 内嵌 span 的异常（正常高亮不会嵌套）
print("span 总数:", c.count("<span"))
print("嵌套检查: ", len(re.findall(r'<span[^>]*><span', c)))

# 3) 找 "class=\"k\">public" 这样正常的
print("正常 <span class=\"k\">public:", c.count('<span class="k">public'))
print("正常 <span class=\"k\">class:", c.count('<span class="k">class</span>'))
