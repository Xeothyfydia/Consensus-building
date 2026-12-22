import subprocess,re,html,concurrent.futures
urls={}
for s,dates in [('cpi','0311 0410 0512 0610 0714 0812 0911 1014'),('empsit','0306 0403 0508 0605 0702 0807')]:
 for d in dates.split():urls[s+d]=f'https://www.bls.gov/news.release/archives/{s}_{d}2026.htm'
for m in 'february march april june july september'.split():urls['eng'+m]=f'https://www.bankofengland.co.uk/monetary-policy-summary-and-minutes/2026/{m}-2026'
for d in '01-28 03-18 04-29 06-10 07-15 09-02'.split():urls['can'+d]=f'https://www.bankofcanada.ca/2026/{d[:2]}/fad-press-release-2026-{d}/'
for d in '02-03 03-17 05-05 06-16 08-11 09-29'.split():urls['aus'+d]=f'https://www.rba.gov.au/monetary-policy/rba-board-minutes/2026/2026-{d}.html'
for y in [25,26]:
 for q in [1,2]:
  for e in ['adv','2nd','3rd']:
   key=f'gdp{q}q{y}-{e}'
   urls[key]=f'https://www.bea.gov/sites/default/files/20{y}-0{q*3+1+["adv","2nd","3rd"].index(e)}/{key}.pdf'
for m in ["03","04","05","07","08","09","10","11"]:urls["mts"+m]=f"https://fiscaldata.treasury.gov/static-data/published-reports/mts/MonthlyTreasuryStatement_2025{m}.pdf"
def get(k):
 u=urls[k];b=subprocess.run(['curl','-fsL','--max-time','14',u],capture_output=True).stdout
 if b.startswith(b'%PDF'):b=subprocess.run(['pdftotext','-layout','-','-'],input=b,capture_output=True).stdout
 t=html.unescape(re.sub('<[^>]+>',' ',b.decode(errors='ignore')))
 open(k+'.txt','w').write(re.sub(r'\s+',' ',t))
for k,n in zip([k for k in urls if k.startswith('aus')],'03 08 12 15 19 27'.split()):urls[k]=f'https://www.rba.gov.au/media-releases/2026/mr-26-{n}.html'
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(8) as p:list(p.map(get,urls))
