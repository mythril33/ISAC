import numpy as np, importlib.util
spec = importlib.util.spec_from_file_location("sim", "claude_leo_isac_pnt_edge_sim.py"); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
con = S.walker_delta(72,22,550e3,53.0); lat,lon=39.93,32.85; pu=S.lla2ecef(lat,lon,900.0); fc=11.325e9; href=np.linalg.norm(pu)
print("== P7 clock-model consistency: truth bias b(t)=b0+d*t (physically required when drift d!=0) vs sim's constant-bias model, Doppler+delay")
for W in (10,60,300):
    for d in (0.5,):
        rng=np.random.default_rng(5); E0=[];E1=[]
        for _ in range(100):
            tw=np.arange(0,W,1.0); mm=S.simulate(con,pu,lat,lon,tw,fc,rng=rng,clk_d=d)
            xt=np.r_[pu,d,300.0]
            E0.append(np.linalg.norm(S.solve_position(mm,xt.copy(),True,href)[:3]-pu))
            m2=dict(mm); m2["z_pr"]=mm["z_pr"]+d*mm["t"]        # consistent truth: bias grows with drift
            E1.append(np.linalg.norm(S.solve_position(m2,xt.copy(),True,href)[:3]-pu))
        print(f"  W={W:3d}s drift={d} m/s: RMSE sim-as-is={np.sqrt(np.mean(np.square(E0))):.2f} m | with consistent clock truth={np.sqrt(np.mean(np.square(E1))):.2f} m")
print("   (0.5 m/s = 1.7e-9 fractional frequency; a TCXO-class UE at 1e-7..1e-6 gives 30..300 m/s)")

print("== P9 observability probe: augmented state [p(3), drift, (bias), delta_k per visible sat (along-track, m)]")
def aug(W,use_pr,prior=None,ref=False):
    rng=np.random.default_rng(1); tw=np.arange(0,W,1.0)
    mm=S.simulate(con,pu,lat,lon,tw,fc,rng=rng)
    x=np.r_[pu,0.5,300.0] if use_pr else np.r_[pu,0.5]
    H,_,w=S.jacobian(mm,x,use_pr,None,10.0)
    sats=np.unique(mm["sat"]); K=sats.size; n=mm["sat"].size
    # d(range), d(range-rate) / d(along-track shift) by central differences on u0
    eps=1.0
    def meas(shift):
        c2=dict(con,u0=con["u0"]+shift/con["a"]); ps,vs=S.sat_ecef(c2,tw)
        idx_t=(mm["t"]).astype(int); ps=ps[idx_t,mm["sat"]]; vs=vs[idx_t,mm["sat"]]
        r,u,rr=S.geometry(ps,vs,pu); return r,rr
    rp,rrp=meas(eps); rm,rrm=meas(-eps); dr=(rp-rm)/(2*eps); drr=(rrp-rrm)/(2*eps)
    D=np.zeros((H.shape[0],K))
    for j,s in enumerate(sats):
        sel=mm["sat"]==s; D[:n][sel,j]=drr[sel]
        if use_pr: D[n:2*n][sel,j]=dr[sel]
    A=np.hstack([H,D]); J=A.T@(w[:,None]*A)
    nx=H.shape[1]
    sv=np.linalg.svd(J,compute_uv=False); rank=np.sum(sv>sv[0]*1e-12)
    out=dict(K=K,nmeas=H.shape[0],dim=A.shape[1],rank=int(rank),cond=sv[0]/sv[-1])
    if prior:
        Jp=J.copy(); Jp[nx:,nx:]+=np.eye(K)/prior**2; P=np.linalg.inv(Jp); out["pos_bound_with_prior"]=float(np.sqrt(np.trace(P[:3,:3])))
        # naive estimator covariance incl. ephemeris (consider analysis): P0 + G Sd G^T
        J0=H.T@(w[:,None]*H); P0=np.linalg.inv(J0); G=P0@H.T@(w[:,None]*D); Pn=P0+prior**2*G@G.T
        out["naive_pred_rmse"]=float(np.sqrt(np.trace(Pn[:3,:3]))); out["no_eph_crb"]=float(np.sqrt(np.trace(P0[:3,:3])))
    return out
for use_pr in (False,True):
    for W in (10,60,300):
        o=aug(W,use_pr,prior=100.0)
        print(f"  use_pr={use_pr!s:5} W={W:3d}s K={o['K']:2d} meas={o['nmeas']:5d} dim={o['dim']:2d} rank={o['rank']:2d} cond={o['cond']:.1e} | no-eph CRB={o['no_eph_crb']:.2f} m, naive predicted RMSE={o['naive_pred_rmse']:.1f} m, bound with 100 m prior (joint/MAP)={o['pos_bound_with_prior']:.2f} m")
