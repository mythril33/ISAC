import numpy as np, importlib.util
spec = importlib.util.spec_from_file_location("sim", "claude_leo_isac_pnt_edge_sim.py"); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
fc=11.325e9; Rr=np.logspace(2,6,4000)
for B in (240e6,):
    for Rt in (550e3,700e3):
        pfd_lim=-116+10*np.log10(B/1e6); e=pfd_lim+10*np.log10(4*np.pi*Rt**2)
        print(f"Art.21 (10.7-11.7 GHz, el>25deg) -116 dBW/m2/MHz, B={B/1e6:.0f} MHz, Rt={Rt/1e3:.0f} km -> max EIRP {e:.1f} dBW")
print("PFD implied by E3 (55 dBW @700 km):", 55-10*np.log10(4*np.pi*700e3**2)-10*np.log10(240), "dBW/m2/MHz for 240 MHz carrier")
print("PFD implied by lessons 03/05 (40 dBW, 250 MHz, 550 km, 12 GHz):", 40-10*np.log10(4*np.pi*550e3**2)-10*np.log10(250), "dBW/m2/MHz (limit -114 in 11.7-12.7 GHz)")
for eirp in (55,40,35.7):
    row=[]
    for rcs in (10,100,1e4):
        s=S.bistatic_snr_db(eirp,fc,rcs,700e3,Rr,35,150,0.01); row.append(Rr[s>=13].max()/1e3 if (s>=13).any() else 0)
    print(f"EIRP {eirp:5.1f} dBW: 13 dB range km for RCS 10/100/1e4 m2 = {row[0]:.1f} / {row[1]:.1f} / {row[2]:.1f}")
# direct-path to echo ratio in E3 geometry for a 0 dBi sidelobe
lam=3e8/fc
for rcs,R in ((10,41e3),(100,129e3)):
    echo=rcs*10**3.5/(4*np.pi*R**2)   # relative to direct with 0 dBi: Pd = S*lam^2/(4pi); Pe = S*rcs/(4pi R^2)*G lam^2/(4pi)
    print(f"direct(0 dBi sidelobe)/echo(35 dBi main) at RCS {rcs} m2, {R/1e3:.0f} km: {-10*np.log10(echo):.1f} dB")
