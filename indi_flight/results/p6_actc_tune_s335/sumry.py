import json,sys,glob
for d in sorted(glob.glob("/home/ahugo/Documents/Drotek/Codes/PX4-Indi/build/p6_actc_tune_s335/f*/*_s1"), key=lambda s:int(s.split("/f")[-2].split("/")[0]) if False else s):
    k1=json.load(open(d+"/key1.json")); 
    try: k2=json.load(open(d+"/key2.json"))
    except Exception: k2=None
    r=lambda x:round(x,2)
    s2=""
    if k2:
        e=k2[0] if isinstance(k2,list) else k2
        s2=f"{r(e['gm'])}/{r(e['pm'])}/{r(e['dm_ms'])} valid={e.get('valid_wide_noise')}"
    print(d.split("tune_s335/")[1], f"k1 {r(k1['gm_db'])}/{r(k1['pm_deg'])}/{r(k1['dm_s']*1e3)} valid={k1['valid']} | k2 {s2}")
