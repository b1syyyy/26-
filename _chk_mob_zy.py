import io, re
m = io.open(r"E:\期末救急\mobile.html", encoding="utf-8").read()
print("data:image 数量:", len(re.findall(r"data:image", m)))
print("zuoye 字样:", m.count("zuoye"))
# 找 课后作业 章节
i = m.find("课后作业（7 章")
print("章节位置:", i)
if i > 0:
    seg = m[i:i+1500]
    print(seg[:1200])
