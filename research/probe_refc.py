import requests, re
B="https://noaa-gefs-retrospective.s3.amazonaws.com/"
for pre in ("GEFSv12/reforecast/2010/2010011500/c00/","GEFSv12/reforecast/2010/2010011500/","GEFSv12/reforecast/2010/2010011500/c00/Days:1-10/tmp_2m","GEFSv12/reforecast/2010/2010011500/c00/Days:10-16/tmp_2m","GEFSv12/reforecast/2003/2003011500/c00/Days:1-10/tmp_2m"):
    r=requests.get(B,params={"list-type":2,"prefix":pre,"max-keys":400}); t=r.text
    ks=re.findall(r"<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>",t); print(pre,r.status_code,len(ks)); print([(k.split('/')[-2]+'/'+k.split('/')[-1],int(s)//1024) for k,s in ks if 'tmp_2m' in k or 'idx' in k][:20])
    r=requests.get(B,params={"list-type":2,"prefix":pre,"delimiter":"/"}); print(re.findall(r"<Prefix>([^<]+)</Prefix>",r.text)[:20])
for y in (2017,2018,2019,2020,2021):
    r=requests.get("https://noaa-gefs-pds.s3.amazonaws.com/",params={"list-type":2,"prefix":f"gefs.{y}0110/00/","max-keys":1000}); ks=re.findall(r"<Key>([^<]+)</Key>",r.text); print(y,len(ks),[k for k in ks if 'geavg' in k][:3])
    r=requests.get("https://noaa-gefs-pds.s3.amazonaws.com/",params={"list-type":2,"prefix":f"gefs.{y}0110/00/atmos/pgrb2ap5/geavg","max-keys":1000}); ks=re.findall(r"<Key>([^<]+)</Key>",r.text); print(y,len(ks),ks[-2:])
