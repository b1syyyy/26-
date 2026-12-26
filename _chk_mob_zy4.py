import io, re
m = io.open(r"E:\期末救急\mobile.html", encoding="utf-8").read()
# zy-f 在哪个位置
idxs = [x.start() for x in re.finditer(r'class="zy-f"', m)]
print("zy-f 位置范围:", idxs[0], idxs[-1])
print("全文 data:image 数:", len(re.findall(r'data:image', m)))
# 每个 zy-f 后跟的 img 是否 base64
i = idxs[0]
print(m[i:i+300].replace("\n"," ")[:300])
