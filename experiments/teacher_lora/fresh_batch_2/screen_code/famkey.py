import re
MON=r'(january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)'
STOP=set('will the a an of in on by to be for and or before after at is any who what which how many much next 2026 2027 2025 than more less above below between new end week month year yes no win wins winner'.split())
def stem(t):
    t=t.lower()
    t=re.sub(MON+r'\.?\s*\d{0,2}(st|nd|rd|th)?,?',' ',t)
    t=re.sub(r'[\d$%.,:;?!()\'"“”‘’/–—-]+',' ',t)
    return ' '.join(w for w in t.split() if w not in STOP)
def toks(t): return set(stem(t).split())
