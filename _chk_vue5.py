import io, re
m = io.open(r"E:\期末救急\mobile.html", encoding="utf-8").read()
# 排除 base64 数据段后查 Vue
tmp = re.sub(r"data:image/[^\"']+", "IMG", m)
hits = re.findall(r"Vue|vue", tmp)
print("去掉base64后 Vue 残留:", len(hits))
# 看 <h2> 列表
for x in re.finditer(r"<h2[^>]*>([^<]{0,30})", tmp):
    print("  ", x.group(1))
