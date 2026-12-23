import requests, re
B="https://noaa-gefs-retrospective.s3.amazonaws.com/"
def ls(b,pre,n=1000,delim=None):
    p={"list-type":2,"prefix":pre,"max-keys":n}
    if delim: p["delimiter"]=delim
    t=requests.get(b,params=p).text
    return re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>",t), re.findall(r"<CommonPrefixes><Prefix>([^<]+)</Prefix>",t)
for pre in ("GEFSv12/reforecast/2010/2010011500/","GEFSv12/reforecast/2010/2010011500/c00/","GEFSv12/reforecast/2003/2003011500/"):
    k,d=ls(B,pre,delim="/"); print(pre,d[:12],len(k))
for pre in ("GEFSv12/reforecast/2010/2010011500/c00/Days:1-10/tmp_2m","GEFSv12/reforecast/2010/2010011500/c00/Days:10-16/tmp_2m","GEFSv12/reforecast/2003/2003011500/p01/Days:1-10/tmp_2m"):
    k,_=ls(B,pre); print(pre,[(x.split('/')[-1],int(s)//1024) for x,s in k])
G="https://noaa-gefs-pds.s3.amazonaws.com/"
for day in ("20170110","20171210","20180110","20180801","20190110","20200110","20200901"):
    k,d=ls(G,f"gefs.{day}/",delim="/"); print(day,d[:6],len(k))
    k,d=ls(G,f"gefs.{day}/00/",delim="/"); print("  00:",d[:8],len(k),[x.split('/')[-1] for x,_ in k[:3]])
    for p in (f"gefs.{day}/00/pgrb2a/ge",f"gefs.{day}/00/pgrb2/ge",f"gefs.{day}/00/ge"):
        k,_=ls(G,p); a=[(x,int(s)//1024) for x,s in k]; av=[x for x in a if 'avg' in x[0]]
        if a: print("  ",p,len(a),a[:2],av[:3])
