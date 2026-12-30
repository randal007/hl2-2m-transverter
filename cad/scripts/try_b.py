import json
P='/home/claude/cad-11ae-b/project/'
SZ=73.5; PZ=67.5
def A(l): return [(x-80,y,SZ) for x,y in l]
def B(l): return [(x+36,y,PZ) for x,y in l]
def smooth(pts,step=6):
  out=[]; n=len(pts)
  for i in range(n-1):
    p0,p1,p2,p3=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,n-1)]
    d=sum((a-b)**2 for a,b in zip(p1,p2))**.5; k=max(2,int(d/step))
    for j in range(k):
      t=j/k
      out.append(tuple(.5*(2*b+(c-a)*t*1+(2*a-5*b+4*c-d_)*t*t+(3*b-a-3*c+d_)*t**3) for a,b,c,d_ in zip(p0,p1,p2,p3)))
  return out+[pts[-1]]
def mm(p): return [f'{v:.1f} mm' for v in p]
def coax(pts,d='4 mm'): return {"fixed":True,"material":"rubber","shapes":[{"tube":[mm(p) for p in smooth(pts,9)],"d":d,"color":"#4a4d55","ghost":True}]}
def glow(pts,col,d='3.4 mm',sm=True): return {"opacity":0,"shapes":[{"tube":[mm(p) for p in (smooth(pts,5) if sm else pts)],"d":d,"flow":"130 mm/s","finish":"glow","color":col,"ghost":True}]}
AM,CY,RD='#ffb52e','#39c6ff','#ff4d6d'
F=-56.5; Zs=68.3; Zp=62.3
# radio jacks at x -262,-228,-194 on its front (y -62, z 18)
def drop(x,z,jx,lo): # board SMA to a radio jack, along the bench
  return [(x,F,z),(x,F-12,z-3),(x-3,F-24,z-26),(x-14,F-27-lo,18),(x-40,F-30-lo,4),((x+jx)/2,F-33-lo,3),(jx+10,F-28-lo,5),(jx+2,F-22,13),(jx,-68,18),(jx,-65,18)]
ctx=drop(-118,Zs,-194,0); clo=drop(-100,Zs,-228,8); crx=drop(-80,Zs,-262,16)
def jump(x1,z1,x2,z2,o): return [(x1,F,z1),(x1,F-10,z1-1),(x1+(x2-x1)*.12,F-20-o,z1-7),((x1+x2)/2,F-24-o,(z1+z2)/2-13),(x2-(x2-x1)*.12,F-20-o,z2-7),(x2,F-10,z2-1),(x2,F,z2)]
jtx=jump(-42,Zs,22,Zp,0); jrx=jump(-62,Zs,50,Zp,13)
AN=(205,-70)
cant=[(73,-74,64),(73,-84,63),(78,-97,52),(92,-108,26),(115,-112,6),(150,-106,4),(180,-92,5),(196,-84,6),(202,-80,7)]
txb=A([(-38,-41),(-38,-32),(-44.6,-25),(-44.6,20),(-38,26),(-33,31),(-26,31),(4.5,29),(15,31),(35,31),(40.4,26),(41,12),(42.5,2),(38,-4),(38,-41)])
txp=B([(-14,-46),(-14,-38),(-24,-28),(-24,18)])
txm=[(12,18,68),(12,24,73),(18,33,74),(48,33,74),(55.5,24,73),(55.5,19,68)]+B([(25,16),(30,20.6),(38,20.6),(40,14),(40,-9),(38,-12.8)])+[(56,-13,68),(56,-20,69),(63,-24,83),(73,-30,84),(73,-42,82),(73,-58,72),(73,-72,64)]
rxp=[(73,-72,64),(73,-58,72),(73,-44,82),(68,-36,83),(60,-31,75),(52,-36,69),(50,-46,67)]
rxb=A([(18,-41),(18,-24),(24,-15),(25.5,-7),(19,3.2),(11,4),(-9,4),(-20,2),(-23,-3),(-23,-12),(-18,-18),(-6,-18),(0,-25),(0,-41)])
lt=A([(-20,-41),(-20,-30),(-33,-17),(-33,8),(-38,13),(-38,23)]); lr=A([(-20,-41),(-20,-30),(-33,-17),(-33,8),(-28,10),(-23,6),(-23,2)])
import math
ring=[(40*math.cos(a*math.pi/12),40*math.sin(a*math.pi/12),0) for a in range(25)]
wave={"at":[f"{AN[0]} mm",f"{AN[1]} mm","150 mm"],"opacity":0,"scale":0.3,"shapes":[{"tube":[mm(p) for p in ring],"d":"2.4 mm","finish":"glow","color":RD,"ghost":True}]}
jack=lambda x:{"cylinder":["9 mm","7 mm"],"turn":["90 deg",0,0],"at":[x,"-61.5 mm","0 mm"],"color":"#d9b45a","finish":"metal"}
props={
 "radio":{"at":["-228 mm","0 mm","18.1 mm"],"fixed":True,"material":"aluminum","shapes":[{"box":["116 mm","118 mm","36 mm"],"round":"3 mm","color":"#2f5f8a","finish":"matte"},{"box":["100 mm","1.2 mm","28 mm"],"at":[0,"-59.4 mm",0],"color":"#d9dee3","finish":"metal"},jack("-34 mm"),jack("0 mm"),jack("34 mm"),{"box":["84 mm","22 mm","0.6 mm"],"at":[0,"-34 mm","18.2 mm"],"color":"#2f5f8a","text":"SDR RADIO","ink":"#ffffff"}]},
 "supply":{"at":["170 mm","165 mm","45.1 mm"],"fixed":True,"material":"steel","shapes":[{"box":["120 mm","150 mm","90 mm"],"round":"3 mm","color":"#3a3f47","finish":"matte"},{"box":["70 mm","24 mm","0.8 mm"],"turn":["90 deg",0,0],"at":[0,"-75.2 mm","18 mm"],"color":"#10151a","text":"13.8 V","ink":"#7dffb0"},{"cylinder":["10 mm","10 mm"],"turn":["90 deg",0,0],"at":["-14 mm","-79 mm","-24 mm"],"color":"#c0392b"},{"cylinder":["10 mm","10 mm"],"turn":["90 deg",0,0],"at":["14 mm","-79 mm","-24 mm"],"color":"#20242a"}]},
 "antenna":{"at":[f"{AN[0]} mm",f"{AN[1]} mm",0],"fixed":True,"material":"steel","shapes":[{"lathe":[["0 mm","0 mm"],["34 mm","0 mm"],["34 mm","7 mm"],["26 mm","16 mm"],["8 mm","20 mm"],["8 mm","30 mm"],["0 mm","30 mm"]],"color":"#3b3f45","finish":"gloss"},{"lathe":[["0 mm","30 mm"],["6 mm","30 mm"],["4 mm","70 mm"],["1.6 mm","75 mm"],["1.2 mm","250 mm"],["0 mm","250 mm"]],"color":"#b9bec4","finish":"metal"}]},
 "key_box":{"at":["-30 mm","-150 mm","12.1 mm"],"fixed":True,"material":"abs","shapes":[{"box":["56 mm","56 mm","24 mm"],"round":"4 mm","color":"#2b2f36"},{"box":["44 mm","10 mm","0.6 mm"],"at":[0,"-21 mm","12.2 mm"],"color":"#2b2f36","text":"PTT","ink":"#ffffff"}]},
 "key":{"at":["-30 mm","-146 mm","27.2 mm"],"fixed":True,"material":"abs","shapes":[{"cylinder":["30 mm","6 mm"],"color":"#c62f2f","finish":"gloss"}]},
 "lead_red":coax([(-0.5,-52,66),(-1,-60,60),(-3,-66,30),(2,-72,4),(40,-92,2.6),(100,-90,2.6),(142,-50,2.6),(152,30,2.6),(155,70,8),(156,83,21)],'4 mm'),
 "lead_black":coax([(8.5,-52,66),(8.5,-60,60),(9,-66,30),(12,-70,8),(46,-86,2.6),(100,-83,2.6),(149,-50,2.6),(172,30,2.6),(183,70,8),(184,83,21)],'4 mm'),
 "coax_tx":coax(ctx,'3 mm'),"coax_lo":coax(clo,'3 mm'),"coax_rx":coax(crx,'3 mm'),"coax_drive":coax(jtx,'3 mm'),"coax_preamp":coax(jrx,'3 mm'),"coax_ant":coax(cant,'6 mm'),
 "tx_in":glow(ctx[::-1],AM,'4.6 mm'),"lo_in":glow(clo[::-1],CY,'4.6 mm'),"rx_out":glow(crx,AM,'4.6 mm'),
 "tx_board":glow(txb,RD),"tx_jump":glow(jtx,RD,'4.6 mm'),"tx_power":glow(txp,RD),"tx_module":glow(txm,RD,'4.6 mm'),"tx_out":glow(cant,RD,'8 mm'),
 "rx_in":glow(cant[::-1],RD,'7 mm'),"rx_power":glow(rxp,RD),"rx_jump":glow(jrx[::-1],RD,'4.6 mm'),"rx_board":glow(rxb,RD),
 "lo_tx":glow(lt,CY),"lo_rx":glow(lr,CY),
 "breeze":{"opacity":0,"shapes":[{"tube":[["133 mm",f"{y} mm",f"{z} mm"],["165 mm",f"{y*1.15:.1f} mm",f"{z+3} mm"],["205 mm",f"{y*1.4:.1f} mm",f"{z+9} mm"]],"d":["7 mm","12 mm","20 mm"],"flow":"420 mm/s","finish":"gas","color":"#cfe6f5","opacity":0.35,"ghost":True} for y,z in((-18,30),(0,48),(18,30),(0,14))]}}
props["wave0"]=wave; props["wave1"]=json.loads(json.dumps(wave)); props["wave2"]=json.loads(json.dumps(wave))
loop={
 "hot":"smooth(0,1 s)"}
loop={
 # one thermal lump: the heatsink's own mass, cooled by its own area. Shown 60 times faster than life.
 "keyed":"mod(keyed + rose(tap > 0.5 N), 2)",
 "cut":"if(rise > trip, 1, if(rise < reset, 0, cut))",
 "tx":"keyed * not(cut)",
 "rx":"not(keyed)",
 "fan":"fan_works * if(rise > full, 1, if(rise > slow, max(fan, 0.5), if(rise > slow - 3, min(fan, 0.5), 0)))",
 "film":"if(fan > 0.7, 10.5, if(fan > 0.2, 6.5, 3.3))",
 "rise":"rise + dt / 1 s * 60 * (70 * tx - film * cool_area * rise) / heat_store",
 "sink":"22 °C + rise * 1 K",
 "watts":"50 W * tx","blow":"fan * 100"}
def ch(n,when,**k): return {"change":n,"when":when,**k}
out=[{"motor":"fan_spin","speed":"fan * 700 rpm","most":"0.05 N·m"}]
for n in("tx_in","tx_board","tx_jump","tx_power"): out.append(ch(n,"keyed",opacity=0.95))
for n in("tx_module","tx_out"): out.append(ch(n,"tx",opacity=0.95))
for n in("lo_in",): out.append(ch(n,"1",opacity=0.95))
out.append(ch("lo_tx","keyed",opacity=0.95)); out.append(ch("lo_rx","rx",opacity=0.95))
for n in("rx_in","rx_power","rx_jump","rx_board","rx_out"): out.append(ch(n,"rx",opacity=0.9))
for i in range(3):
  ph=f"mod(time / 1.8 s + {i}/3, 1)"
  out.append(ch(f"wave{i}","tx",opacity=f"0.9 * (1 - {ph})",scale=f"0.3 + 3 * {ph}"))
  out.append(ch(f"wave{i}","rx",opacity=f"0.45 * {ph}",scale=f"2.6 - 2.3 * {ph}"))
out.append(ch("breeze","fan > 0.1",opacity="0.35 + 0.6 * fan"))
out.append({"change":"key","when":"keyed","glow":1,"color":"#ff3b30"})
ro=[{"name":"Heatsink","signal":"sink","shownAs":"temperature"},{"name":"Fan","signal":"blow","unit":"%"},{"name":"Power out","signal":"watts","shownAs":"power (W)"}]
# The cover is screwed on. It turns see-through so the signals inside can be followed.
def see(t,o,b=None):
  l=[{"t":t,"for":"0.8 s","change":n,"opacity":o} for n in("cover","cover_screws")]
  if b: l[0]["button"]=b
  return l
clear=see("0.3 s",0.12)
press=lambda t,b:{"t":t,"for":"0.4 s","push":["key",0,0,"3 mm"],"force":[0,0,"-6 N"],"button":b}
inp=["heatsink.long = 120 mm","50 mm <= heatsink.fin <= 54 mm","heatsink.plate_t = 8 mm","tray.t = 1.5 mm","cover.inside = 35 mm"]
base={"cool_area":"0.92 * heatsink.area / 1 m^2","heat_store":"heatsink.mass * 900 / 1 kg","slow":"18","full":"30","trip":"53","reset":"44"}
tab={"title":"Try it","about":"Key up and watch the fan react. Signals are drawn, and heating is a rough estimate, 60× faster than life","show":"world","format":"4.162","physics":8,"result":"illustrated","place":"workbench","scaleProp":False,
 "design":{"fixed":True},"joints":{"fan_spin":{"sound":"motor","friction":"0.0005 N·m"},"cover_lift":{"friction":"400 N","sound":"plain"}},"props":props,
 "camera":{"from":["-8 deg","30 deg"],"at":["-20 mm","-25 mm","45 mm"],"span":"530 mm"},
 "let":{**base,"fan_works":"1"},
 "electronics":{"sensors":{"tap":{"touch":"key"}},"loop":loop,"outputs":out},"readouts":ro,
 "scenes":[
  {"title":"Talk on 2 m","duration":"22 s","expect":["turns of fan_spin over 5"],"inputs":inp,"steps":clear+[press("1.3 s","Press to talk or listen"),press("14 s","Press to talk or listen")]+see("20 s",1,"Show the cover")+see("21 s",0.12,"See inside")},
  {"title":"Dead fan","duration":"26 s","expect":["turns of fan_spin under 0.1"],"inputs":inp,"let":{**base,"fan_works":"0"},"steps":clear+[press("1.3 s","Press to talk or listen")]}]}
json.dump(tab,open(P+'try_it.tab.txt','w'),ensure_ascii=False,separators=(',',':'))
