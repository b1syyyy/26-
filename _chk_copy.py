# -*- coding: utf-8 -*-
"""检查：复制出来的代码是否带 HTML 标签 / 文字里有没有 class="k" 这种"""
import io, re
c = io.open(r"E:\期末救急\javaweb.html", encoding="utf-8").read()

# 1) pre 块里用 <span class="k"> 高亮 —— 这是 HTML，浏览器里正常显示，复制时可能带出标签
# 2) 但用户说的是 "class="k"> 不是 Java 代码" —— 说明他**复制的文本里**出现了这个
# 3) 检查有没有 &lt;span 被转义的可见文本

print("=== 检查 pre 块内直接出现的文字 ===")
pres = re.findall(r"<pre[^>]*>(.*?)</pre>", c, re.S)
bad = []
for idx, p in enumerate(pres):
    # 去掉所有 span 标签后，看残渣里有没有 "class=" 或 "&lt;span"
    plain = re.sub(r"</?span[^>]*>", "", p)
    if "class=" in plain and "&lt;" not in plain:
        bad.append((idx, plain[:150]))
    if "&lt;span" in plain:
        bad.append((idx, "ESC " + plain[:150]))
print("可疑 pre 块 %d 个" % len(bad))
for i, s in bad[:10]:
    print("  [%d] %s" % (i, s[:100]))
