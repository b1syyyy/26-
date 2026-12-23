# -*- coding: utf-8 -*-
"""看 HelloServlet 的代码块实际长啥样（提取那个块的原始 HTML）"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()

# 找到第一个包含 @WebServlet("/hello") 的 pre 块
m = re.search(r'<pre[^>]*>(?:(?!</pre>).)*?@WebServlet\(&quot;/hello&quot;\).*?</pre>', c, re.S)
if not m:
    m = re.search(r'<pre[^>]*>(?:(?!</pre>).)*?WebServlet\(&quot;/hello&quot;\).*?</pre>', c, re.S)
if m:
    print("找到 HelloServlet 代码块：")
    print(m.group(0)[:1200])
else:
    print("没找到，换个方式：搜 doGet")
    i = c.find("doGet(HttpServletRequest")
    print(c[i-600:i+800])
