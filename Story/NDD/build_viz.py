import csv, json
def rd(p): return list(csv.DictReader(open(p,encoding='utf-8-sig')))
data={"nodes":rd("chains.csv"),"flags":rd("flags.csv"),"zones":rd("zones.csv")}
tpl=open("viz_template.html",encoding="utf-8").read()
open("viz.html","w",encoding="utf-8").write(tpl.replace("__DATA__",json.dumps(data,ensure_ascii=False)))
print("ok",len(data["nodes"]))
