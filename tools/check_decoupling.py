"""Print the gap from each decoupling capacitor to the supply and ground pins it serves.

Runs with KiCad's Python:  python3 tools/check_decoupling.py hardware/sismo_node/sismo_node.kicad_pcb
"""
import pcbnew,sys
# cap: (IC, supply pins, ground pins)
C={'C1':('U1','5','2'),'C2':('U3','B9','A9 B8'),'C3':('U2','1','2'),'C5':('U2','5','2'),'C6':('U3','A7 A8 B7','A9 B8'),'C7':('U3','A7 A8 B7','A9 B8'),
'C8':('U4','8','4 9'),'C9':('U4','8','4 9'),'C10':('U5','5','1 3 4 33'),'C11':('U5','5','1 3 4 33'),'C12':('U5','31','1 3 4 33'),'C13':('U6','8','4 5 6 7'),'C14':('U7','3','4')}
for path in sys.argv[1:]:
    b=pcbnew.LoadBoard(path); print(path); P={}
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.IsOnLayer(pcbnew.F_Cu) : P.setdefault((f.GetReference(),p.GetNumber()),[]).append(p)
    def gap(a,bs):
        r=[]
        for x in P[a]:
            for y in bs:
                for q in P[y]:
                    i,j=x.GetBoundingBox(),q.GetBoundingBox()
                    dx=max(i.GetLeft()-j.GetRight(),j.GetLeft()-i.GetRight(),0); dy=max(i.GetTop()-j.GetBottom(),j.GetTop()-i.GetBottom(),0)
                    r.append(((dx*dx+dy*dy)**.5/1e6,y[1]))
        return min(r)
    for c,(u,v,g) in C.items():
        a=gap((c,'1'),[(u,x) for x in v.split()]); d=gap((c,'2'),[(u,x) for x in g.split()])
        print('%-4s %s  supply %.1f mm (%s)   ground %.1f mm (%s)'%(c,u,*a,*d))
