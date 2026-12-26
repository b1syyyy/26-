import io, re
m = io.open(r"E:\期末救急\mobile.html", encoding="utf-8").read()
for x in re.finditer(r"Vue|vue", m):
    s = max(0, x.start()-60)
    print("  ...%s..." % m[s:x.start()+60].replace("\n"," ")[:120])
