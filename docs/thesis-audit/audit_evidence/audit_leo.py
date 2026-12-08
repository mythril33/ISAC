"""Independent audit probes for claude_leo_isac_pnt_edge_sim.py (read-only; imports the original unmodified)."""
import numpy as np, importlib.util, sys
spec = importlib.util.spec_from_file_location("sim", "claude_leo_isac_pnt_edge_sim.py"); S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
C=S.C
con = S.walker_delta(72,22,550e3,53.0); lat,lon=39.93,32.85; pu=S.lla2ecef(lat,lon,900.0); fc=11.325e9
print("== P1 orbit physics")
t=np.array([0.,100.,200.])
ps,vs=S.sat_ecef(con,t)
# inertial speed: v_ecef + w x r
w=np.array([0,0,S.WE]); vin=vs+np.cross(w,ps)
print(" inertial speed km/s min/max:",np.linalg.norm(vin,axis=-1).min()/1e3,np.linalg.norm(vin,axis=-1).max()/1e3," expected",np.sqrt(S.MU/(S.RE+550e3))/1e3)
print(" radius err m:",np.abs(np.linalg.norm(ps,axis=-1)-(S.RE+550e3)).max())
h=1e-3; p1,_=S.sat_ecef(con,t+h); p0,_=S.sat_ecef(con,t-h); vfd=(p1-p0)/(2*h)
print(" ECEF velocity vs finite difference, max abs err m/s:",np.abs(vfd-vs).max())
# inclination check: max |z|/r
tt=np.arange(0,6000,5.); pp,_=S.sat_ecef(con,tt); print(" max lat deg:",np.degrees(np.arcsin(np.abs(pp[...,2]).max()/(S.RE+550e3))))
print("== P2 Doppler zero at closest approach")
tt=np.arange(0,600,0.1); pp,vv=S.sat_ecef(con,tt); r,u,rr=S.geometry(pp,vv,pu)
k=np.argmin(r.min(0)); i=np.argmin(r[:,k]); print(" sat",k,"t_ca",tt[i],"range km",r[i,k]/1e3,"range-rate at CA m/s",rr[i,k], " (step 0.1 s; |rdd|*dt bound ~", np.abs(np.gradient(rr[:,k],0.1)[i])*0.1,")")
print(" range-rate vs d(range)/dt max err m/s:",np.abs(np.gradient(r[:,k],0.1)[5:-5]-rr[5:-5,k]).max())
print("== P3 Jacobian vs finite differences")
rng=np.random.default_rng(0); tw=np.arange(0,30,1.)
m=S.simulate(con,pu,lat,lon,tw,fc,rng=rng)
for use_pr in (False,True):
    x=np.r_[pu,0.5,300.0] if use_pr else np.r_[pu,0.5]
    href=np.linalg.norm(pu)
    H,res,wt=S.jacobian(m,x,use_pr,href,10.0)
    Hn=np.zeros_like(H)
    for j in range(x.size):
        d=np.zeros(x.size); d[j]=1.0 if j<3 else 1e-3
        _,rp,_=S.jacobian(m,x+d,use_pr,href,10.0); _,rm,_=S.jacobian(m,x-d,use_pr,href,10.0)
        Hn[:,j]=-(rp-rm)/(2*d[j])
    print(f" use_pr={use_pr}: max |H-Hfd| = {np.abs(H-Hn).max():.3e}  (max|H|={np.abs(H).max():.3e})")
print("== P4 FIM conditioning (Doppler-only, 30 s) with/without altitude aid")
for hr in (None,href):
    x=np.r_[pu,0.5]; H,_,wt=S.jacobian(m,x,False,hr,10.0); J=H.T@(wt[:,None]*H)
    Ci=np.linalg.inv(J); # ENU decomposition
    up=S.up_vector(lat,lon); east=np.array([-np.sin(np.radians(lon)),np.cos(np.radians(lon)),0]); north=np.cross(up,east)
    print("  aid" if hr else "  no-aid","cond(J)=%.2e"%np.linalg.cond(J)," sigma E/N/U [m] =",[float(np.sqrt(e@Ci[:3,:3]@e)) for e in (east,north,up)]," sigma drift m/s=%.4f"%np.sqrt(Ci[3,3]))
