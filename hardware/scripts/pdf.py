import re
from playwright.sync_api import sync_playwright
s=open('transverter.svg').read();w,h=map(float,re.search(r'viewBox="0 0 (\d+) (\d+)"',s).groups())
cut=1660
def pg(y0,y1,W): return s.replace(re.search(r'viewBox="[^"]+"',s)[0],f'viewBox="0 {y0} {W} {y1-y0}" preserveAspectRatio="xMidYMid meet"')
P=[pg(cut-10,h,1660),pg(0,cut,1820),s.replace(re.search(r'viewBox="[^"]+"',s)[0],'viewBox="2010 0 1500 1060" preserveAspectRatio="xMidYMid meet"'),
   s.replace(re.search(r'viewBox="[^"]+"',s)[0],f'viewBox="1660 1700 1096 {h-1700}" preserveAspectRatio="xMidYMid meet"')]    # receive input filter, bypasses, test pads, 28 MHz amplifier
css='<style>@page{size:594mm 420mm;margin:0}body{margin:0}svg{width:594mm;height:419mm;display:block;page-break-after:always}</style>'
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page();g.set_content(css+''.join(P));g.pdf(path='transverter_schematics.pdf',width='594mm',height='420mm',print_background=True)
    g=b.new_page(viewport=dict(width=2245,height=1588),device_scale_factor=1)
    for i,q in enumerate(P): g.set_content('<style>body{margin:0}svg{width:2245px;height:1588px}</style>'+q);g.screenshot(path=f'p{i+1}.png')
    g=b.new_page(viewport=dict(width=1600,height=1000))
    for n,(x,y,W,H) in dict(a=(0,0,1600,400),b=(0,950,1150,720)).items(): g.set_content(f'<style>body{{margin:0}}svg{{width:1600px;height:1000px}}</style>'+re.sub(r'viewBox="[^"]+"',f'viewBox="{x} {y} {W} {H}"',s,count=1));g.screenshot(path=f'z{n}.png')
