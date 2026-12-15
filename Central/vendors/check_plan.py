"""Portable source-interface preflight. This file does not import Blender."""
from pathlib import Path
from vendor_points import check_table,point_table
import ast,inspect

BASE=Path(__file__).resolve().parent
def signatures():
    trees={p.name:ast.parse(p.read_text(encoding='utf-8')) for p in BASE.glob('*.py')}
    methods={};func={}
    for name,tree in trees.items():
        for n in tree.body:
            if isinstance(n,ast.FunctionDef):func[n.name]=n
            elif isinstance(n,ast.ClassDef) and n.name=='Mesh':
                methods={m.name:m for m in n.body if isinstance(m,ast.FunctionDef)}
    def sig(f,method=False):
        params=f.args.args[int(method):]
        req=len(params)-len(f.args.defaults)
        P=inspect.Parameter
        q=[P(p.arg,P.POSITIONAL_OR_KEYWORD,default=None if i>=req else P.empty) for i,p in enumerate(params)]
        if f.args.vararg:q.append(P(f.args.vararg.arg,P.VAR_POSITIONAL))
        if f.args.kwarg:q.append(P(f.args.kwarg.arg,P.VAR_KEYWORD))
        return inspect.Signature(q)
    tested=0
    for name in ('cabinet.py','beverages.py','build_vending.py','vendor_points.py'):
        for c in ast.walk(trees[name]):
            if not isinstance(c,ast.Call):continue
            if isinstance(c.func,ast.Name) and c.func.id in func:fn=sig(func[c.func.id])
            elif isinstance(c.func,ast.Attribute) and isinstance(c.func.value,ast.Name) and c.func.value.id in ['m','s'] and c.func.attr in methods:
                fn=sig(methods[c.func.attr],True)
            else:continue
            try:fn.bind(*c.args,**{q.arg:q.value for q in c.keywords})
            except TypeError as e:
                raise TypeError((name,c.lineno,ast.unparse(c),str(fn),e)) from e
            tested+=1
    return tested

if __name__=='__main__':
    print('Source calls checked',signatures())
    print('Nominal clearances',check_table(point_table()))

