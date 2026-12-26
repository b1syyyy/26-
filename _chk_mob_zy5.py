import io, re
m = io.open(r"E:\期末救急\mobile.html", encoding="utf-8").read()
# 检查 7 章都有 zy-ch
for ch in ["ch1","ch2","ch3","ch4","ch5","ch6","ch7"]:
    n = m.count('id="p1-zy-%s"' % ch)
    title = re.search(r'<h3>([^<]*%s[^<]*)</h3>' % ("第%d章" % int(ch[2])), m)
    print("%s: %d %s" % (ch, n, ""))
# 每章图数
for i in range(1,8):
    sec = m[m.find('id="p1-zy-ch%d"'%i):]
    nxt = sec.find('class="zy-ch"', 30)
    if nxt < 0: nxt = sec.find('</main>')
    print("  ch%d imgs=%d" % (i, sec[:nxt].count("<img")))
