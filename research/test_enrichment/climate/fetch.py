from concurrent.futures import ThreadPoolExecutor
import urllib.request as u
from pathlib import Path
base='https://www.star.nesdis.noaa.gov/pub/sod/mecb/crw/data/5km/v3.1_op/nc/v1.0/daily/ssta/2026/'
days=['2026'+x for x in '0912 0916 0920 0924 0928 1003 1007 1012 1014 1016 1020 1024'.split()]
def fetch(d):
 p=Path(d+'.nc')
 if not p.exists():p.write_bytes(u.urlopen(base+'ct5km_ssta_v3.1_'+p.name,timeout=35).read())
if __name__=='__main__':
 with ThreadPoolExecutor(4) as ex:list(ex.map(fetch,days))
