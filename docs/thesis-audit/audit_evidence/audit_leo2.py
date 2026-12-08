import numpy as np, importlib.util, time
spec = importlib.util.spec_from_file_location("sim", "claude_leo_isac_pnt_edge_sim.py"); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
C=S.C
con = S.walker_delta(72,22,550e3,53.0); lat,lon=39.93,32.85; pu=S.lla2ecef(lat,lon,900.0); fc=11.325e9
href=np.linalg.norm(pu)
def mc(W,MC,use_pr,eph,seed,sig_fd=1.0,fcx=fc):
    rng=np.random.default_rng(seed); tw=np.arange(0,W,1.0); E=[];N=[];B=[]
    for _ in range(MC):
        mm=S.simulate(con,pu,lat,lon,tw,fcx,eph_sigma=eph,rng=rng,sig_fd=sig_fd)
        xt=np.r_[pu,0.5,300.0] if use_pr else np.r_[pu,0.5]
        x0=xt.copy(); x0[:3]+=rng.normal(0,10e3,3); x0[3:]=0
        xh=S.solve_position(mm,x0,use_pr,href)
        H,_,w=S.jacobian(mm,xt,use_pr,href,10.0); P=np.linalg.inv(H.T@(w[:,None]*H))
        e=xh-xt; E.append(e[:3]); N.append(e@np.linalg.solve(P,e)); B.append(np.sqrt(np.trace(P[:3,:3])))
    E=np.array(E); return np.sqrt(np.mean(np.sum(E**2,1))), np.mean(B), np.mean(N), np.linalg.norm(E.mean(0)), E
print("== P5 baseline consistency (no ephemeris error), MC=400: RMSE, CRB, ratio, mean NEES (expect dim), |mean error|")
for use_pr in (False,True):
    for W in (10,60):
        r,b,n,mb,_=mc(W,400,use_pr,0.0,10)
        print(f"  use_pr={use_pr!s:5} W={W:3d}s RMSE={r:.3f} CRB={b:.3f} ratio={r/b:.3f} NEES={n:.2f} (dim {5 if use_pr else 4}) |bias|={mb:.3f}")
print("== P6 ephemeris error (along-track, iid per sat), MC=300")
for use_pr in (False,True):
    for eph in (10.,100.,1000.):
        row=[]
        for W in (10,60,300):
            if W==300 and eph!=100.: row.append("   -  "); continue
            r,b,n,mb,E=mc(W,300 if W<300 else 120,use_pr,eph,20)
            row.append(f"{r:7.1f}")
        print(f"  use_pr={use_pr!s:5} eph={eph:6.0f} m  RMSE@10/60/300 s = "+" ".join(row))
print("== P6b scaling with Doppler noise (Doppler-only, W=60, eph=100 m), MC=200")
for sf in (1.,10.,100.,1000.):
    r,b,_,_,_=mc(60,200,False,100.,30,sig_fd=sf); r0,b0,_,_,_=mc(60,200,False,0.,31,sig_fd=sf)
    print(f"  sig_fd={sf:6.0f} Hz: RMSE eph100={r:8.1f} m | RMSE eph0={r0:8.2f} m (CRB {b0:.2f})")
print("== P6c S-band 2 GHz (Doppler-only, W=60): same 1 Hz noise")
r,b,_,_,_=mc(60,200,False,0.,40,fcx=2e9); r1,_,_,_,_=mc(60,200,False,100.,41,fcx=2e9); print(f"  eph0 RMSE={r:.2f} CRB={b:.2f}; eph100 RMSE={r1:.1f}")
