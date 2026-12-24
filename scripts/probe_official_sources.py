"""Check which official-release sources this machine can reach (for the multi-checkpoint macro timelines).

Usage: python3 scripts/probe_official_sources.py
Prints one line per source: HTTP status, bytes, and the URL. Nothing is written.
"""
import urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (consensus-building research)'}
URLS = [
    # US data, point-in-time (first-release) values
    'https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=CPIAUCSL&vintage_date=2026-05-01',
    'https://fred.stlouisfed.org/graph/fredgraph.csv?id=PAYEMS',
    'https://api.stlouisfed.org/fred/series?series_id=CPIAUCSL',
    'https://api.bls.gov/publicAPI/v1/timeseries/data/CUSR0000SA0',
    'https://www.bls.gov/news.release/archives/cpi_05122026.htm',
    'https://www.bls.gov/schedule/news_release/cpi.htm',
    'https://www.bea.gov/news/2026',
    'https://apps.bea.gov/api/data',
    'https://www.dol.gov/ui/data.pdf',
    'https://www.census.gov/construction/nrc/current/index.html',
    'https://www.newyorkfed.org/microeconomics/hhdc',
    # central banks
    'https://www.bis.org/cbspeeches/index.htm',
    'https://www.bis.org/doclist/cbspeeches.rss',
    'https://www.federalreserve.gov/newsevents/pressreleases/2026-press.htm',
    'https://www.bankofcanada.ca/press/press-releases/',
    'https://www.bankofengland.co.uk/news/news',
    'https://www.ecb.europa.eu/press/pr/html/index.en.html',
    'https://www.rba.gov.au/media-releases/2026/',
    'https://www.rbnz.govt.nz/news-and-events/news',
    'https://www.banxico.org.mx/publications-and-press/announcements-of-monetary-policy-decisions/monetary-policy-decisions-announ.html',
    'https://www.boi.org.il/en/communication-and-publications/press-releases/',
    'https://www.bok.or.kr/eng/bbs/E0000634/list.do?menuNo=400069',
    'https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx',
    'https://www.boj.or.jp/en/mopo/mpmdeci/index.htm',
    'https://www.bcb.gov.br/en/monetarypolicy/copomstatements',
    # company / other
    'https://ir.tesla.com/press',
    'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=0001691421&type=8-K',
    'https://efts.sec.gov/LATEST/search-index?q=%22Lemonade%22&forms=8-K',
    'https://www.eia.gov/international/analysis/country/CHN',
    'https://web.archive.org/web/2026/https://www.bls.gov/',
    'https://en.wikipedia.org/w/api.php?action=query&titles=Neutron_(rocket)&format=json',
]

for url in URLS:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=20) as r:
            body = r.read(200000)
            print(r.status, len(body), url, flush=True)
    except urllib.error.HTTPError as e:
        print(e.code, 0, url, flush=True)
    except Exception as e:
        print('ERR', type(e).__name__, url, flush=True)
