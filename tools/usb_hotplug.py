"""USB hot-plug estimate for the power sheet (R3, R4 = 3.3 ohm). Simple model, not a measurement.
Peaks: VBUS net, nRF5340 VBUS pin, regulator input with JP1 on 2-3."""
def run(L,Rc,Cm,Rm,Cmcu,Rb,Cb,chg,byp,dt=4e-9,T=200e-6,V=5.25):
    i=v=vm=vb=vc=0;pk=pm=pb=0
    for _ in range(int(T/dt)):
        b=(v-vm)/Rm; d=(v-vb)/Rb if byp else 0; c=max(0,(v-vc-.35)/.05) if chg else 0
        i+=(V-v-i*Rc)/L*dt; v+=(i-b-c-d)/Cm*dt; vm+=b/Cmcu*dt; vb+=d/Cb*dt; vc+=c/7e-6*dt
        pk=max(pk,v);pm=max(pm,vm);pb=max(pb,vb)
    return pk,pm,pb
for Cm in(.8e-6,.08e-6):
  for Rm in(2.2,3.3,4.7):
    r=[run(L,Rc,Cm,Rm,cm,Rm,cb,c,b) for L in(.3e-6,1e-6,2e-6) for Rc in(.12,.3) for cm in(2.8e-6,4.7e-6) for cb in(2.5e-6,4.7e-6) for c in(0,1) for b in(0,1)]
    print(f'Cmain {Cm*1e6:.2f}u Rseries {Rm}: net {max(x[0] for x in r):.2f}  nRF {max(x[1] for x in r):.2f}  VIN bypass {max(x[2] for x in r):.2f}')
