from fetch import *
import re
def pdf(i):
    src=(cache/str(i)).read_text()
    links=re.findall('href="([^"]+pdf)"',src)
    url=links[-1] if i==72 else links[0]
    dest=cache/f'{i}.pdf'
    subprocess.run(['curl','-fsSL','--max-time','25','-o',str(dest),url],check=True)
    subprocess.run(['pdftotext','-layout',str(dest),str(dest)+'.txt'],check=True)
    print(i,url)
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        list(pool.map(pdf,[72,85,87,97,108]))
    for i,page,anchors in [
        (72,2,['Decided voters only','Olivia Chow 49%','Brad Bradford 40%']),
        (85,8,['Decided and Leaning','Bradford 26 %','Chow 44%','Ford 16 %'])]:
        name=str(cache/f'ocr{i}')
        subprocess.run(['pdftoppm','-scale-to','2400','-f',str(page),'-l',str(page),'-singlefile','-png',str(cache/f'{i}.pdf'),name],check=True)
        t=subprocess.check_output(['tesseract',name+'.png','stdout','--psm','6'],text=True)
        for a in anchors:
            assert a.replace(' ','') in t.replace(' ',''),a
    for i,pq,plq,caq in [(87,30,28,22),(97,30,23,23)]:
        t=(cache/f'{i}.pdf.txt').read_text()
        for party,v in [('Parti Québécois',pq),('Parti libéral du Québec',plq),('Coalition Avenir Québec',caq)]:
            assert re.search(party+r', de [^%\n]+?\s+'+str(v)+'%',t)
        assert 'après la répartition des indécis' in t
    t=' '.join((cache/'108.pdf.txt').read_text().split())
    assert 'binding provincial referendum on whether Alberta should separate from Canada 24%' in t
