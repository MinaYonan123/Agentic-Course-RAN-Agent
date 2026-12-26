"""Synthetic NOC-style data. NOT real or calibrated operator data. Seeded."""
import csv, gzip, json, random, datetime as dt
R=random.Random(7); T0=dt.datetime(2026,11,1); N=14*96
cells=[(f"CELL{s:02d}{c}",f"SITE{s:02d}",f"AGG{s%4}") for s in range(20) for c in "ABC"]
F={ # fault: (alarm, kpi multipliers)
"bad_config_change":("HO_FAILURE_RATE_HIGH",{"ho_success_pct":.82,"drop_rate_pct":4}),
"transport_degradation":("BACKHAUL_PACKET_LOSS",{"dl_tput_mbps":.4,"latency_ms":4}),
"sleeping_cell":(None,{"active_ue":.02,"dl_tput_mbps":.02,"prb_util_pct":.03}),
"power_failure":("MAINS_FAILURE",{"availability_pct":0,"active_ue":0,"dl_tput_mbps":0,"prb_util_pct":0}),
"interference":("UL_INTERFERENCE_HIGH",{"sinr_db":.35,"dl_tput_mbps":.65,"drop_rate_pct":2.5}),
"planned_maintenance":("CELL_UNAVAILABLE",{"availability_pct":0,"active_ue":0,"dl_tput_mbps":0,"prb_util_pct":0})}
inc=[]
for i in range(72):
    f=list(F)[i%6]; c=R.choice(cells); start=R.randrange(96,N-16)
    hit=[x for x in cells if x[2]==c[2]] if f=="transport_degradation" else [c]
    inc.append(dict(id=f"INC{i:03d}",fault=f,cells=[x[0] for x in hit],start=start,end=start+R.randrange(4,13)))
ts=lambda k:(T0+dt.timedelta(minutes=15*k)).isoformat()
def w(name,head,rows):
    o=gzip.open if name.endswith("gz") else open
    with o("data/"+name,"wt",newline="") as h: x=csv.writer(h); x.writerow(head); x.writerows(rows)
K="availability_pct active_ue prb_util_pct dl_tput_mbps latency_ms sinr_db drop_rate_pct ho_success_pct".split()
def pm():
    for k in range(N):
        h=(k%96)/4; load=.25+.75*max(0,1-abs(h-15)/11)
        for c,_,_ in cells:
            v=dict(zip(K,[100,120*load,70*load,180-80*load,15+10*load,18-4*load,.5,98.5]))
            v={a:(b if a=="availability_pct" else b*R.gauss(1,.05)) for a,b in v.items()}
            for n in inc:
                if c in n["cells"] and n["start"]<=k<n["end"]:
                    for a,m in F[n["fault"]][1].items(): v[a]*=m
            if R.random()<.002: continue  # missing PM sample
            yield [ts(k),c]+[round(v[a],2) for a in K]
w("pm_15min.csv.gz",["ts","cell"]+K,pm())
al=[[ts(n["start"]),c,F[n["fault"]][0],"major"] for n in inc if F[n["fault"]][0] for c in n["cells"]]
al+=[[ts(R.randrange(N)),R.choice(cells)[0],R.choice([v[0] for v in F.values() if v[0]]),"warning"] for _ in range(600)]
w("alarms.csv",["ts","cell","alarm","severity"],sorted(al))
ch=[[ts(n["start"]-1),n["cells"][0],"a3Offset","2","-6","auto-son"] for n in inc if n["fault"]=="bad_config_change"]
ch+=[[ts(R.randrange(N)),R.choice(cells)[0],"pMax","43","42","engineer"] for _ in range(80)]
w("config_changes.csv",["ts","cell","parameter","old","new","actor"],sorted(ch))
w("topology.csv",["cell","site","agg_router"],cells)
w("maintenance.csv",["cell","start","end"],[[n["cells"][0],ts(n["start"]),ts(n["end"])] for n in inc if n["fault"]=="planned_maintenance"])
with open("data/ground_truth.jsonl","w") as h:
    for n in inc: h.write(json.dumps({**n,"start":ts(n["start"]),"end":ts(n["end"]),"split":"test" if int(n["id"][3:])>=48 else "dev"})+"\n")
