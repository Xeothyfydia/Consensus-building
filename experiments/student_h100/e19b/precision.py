"""Use all stored probability digits, retaining original formatting when exact."""
from decimal import Decimal
import re

QUOTE=re.compile(r'(the crowd probability is |The crowd probability for Yes is )(\d\.\d+)')

def exact(row):
    system,user=row['messages']
    p=Decimal(str(row['crowd_probability']))
    assert 0<=p<=1
    def replace(m):
        shown=Decimal(m[2])
        assert abs(shown-p)<=Decimal('0.0005')
        return m[1]+(m[2] if p==shown else format(p,'f'))
    text,n=QUOTE.subn(replace,user['content'])
    assert n==2 and all(Decimal(x)==p for _,x in QUOTE.findall(text))
    return {**row,'messages':[system,{**user,'content':text}]}
