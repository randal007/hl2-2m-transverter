import json,math
P='/home/claude/cad-11ae-e/project/'
src=open('/home/claude/try_b.py').read()
exec(src[src.index('def smooth('):src.index("AM,CY,RD=")]); exec(src[src.index("AM,CY,RD="):src.index('\n',src.index("AM,CY,RD="))])
# The case lies on its right side with the open half to the viewer: (x, y, bench height) -> world.
F=72.5; BZ=46.5
def T(p): x,y,z=p; return (-y,z,F-x)
def B(l,z=BZ): return [T((p[0],-p[1],p[2] if len(p)>2 else z)) for p in l]
def A(l): return B([(x*.84-35.5,y) for x,y in l])
RX,RY=-300,40
def ext(bx,jy,s):
  z=F-bx; return [(-86,49.7,z),(-104,49.7,z),(-124-s,46,z-14),(-140-s,36,z*.45),(-155-s,(34+jy)/2,14),(-185,(24+jy)/2+s*.2,4),(-215,jy,8),(-233,jy,17),(-240,jy,18)]
etx=ext(-60,RY-22,14); elo=ext(-46,RY,6); erx=ext(-32,RY+22,-4)
AN=(-190,-120)
ant=[(-97,35,F-50),(-116,34,F-50),(-134,14,16),(-152,-25,7),(-170,-65,7),(-184,-88,20),(AN[0],-104,45)]
txb=A([(-25,-56),(-33,-46),(-33,22),(-33,34),(-28,40),(-20,45),(-13,43),(7,43),(14,45),(20,42),(30,38),(30,24),(20,22),(0,22),(-7,23),(-14,19),(-17,12),(-16,6),(26,6),(29.4,2),(29.4,-48)])
txi=B([(-60,-73),(-60,-66),(-56.5,-56)]); loi=B([(-46,-73),(-46,-66),(-48.1,-56)]); rxi=B([(-39.7,-56),(-32,-66),(-32,-73)])
txp=B([(-10.8,-48),(-4.5,-53),(-1,-50),(-1,-12),(9,-5),(9,8)])
txm=B([(9,9,40),(13,22,40),(47,22,40),(52.5,10,40),(52.5,5),(57,1),(62,-1,42),(62,-8,38),(62,-24,38),(62,-31,44),(62,-49),(57,-51.6),(51,-48),(48.4,-49,32),(48.4,-30,31)])
rel=B([(48.4,-30,31),(48.4,-50,31),(50,-56,43),(50,-62,37),(50,-72,35),(50,-97,35)])
rxp=rel[::-1]+B([(42,-34),(36,-32),(28,-34),(14,-59),(-20,-59),(-25.4,-55.5)])
rxb=A([(12,-55),(12,-44),(19,-36),(26,-34),(22,-20),(14,-20),(-6,-20),(-13,-19),(-18,-24),(-18,-34),(-10,-42),(-5,-46),(-5,-56)])
lt=A([(-15,-56),(-15,-51),(-26.5,-42),(-26.5,6),(-23.4,12),(-24,38)]); lr=A([(-15,-56),(-15,-51),(-26.5,-42),(-26.5,-8),(-20,-9),(-18,-22)])
jack=lambda y:{"cylinder":["9 mm","7 mm"],"turn":[0,"90 deg",0],"at":["61.5 mm",f"{y} mm","0 mm"],"color":"#d9b45a","finish":"metal"}
def lead(o,dx): z=F-10+o; return coax([(-86,44,z),(-104,44,z),(-120,58,z-14),(-134,84,34),(-148,106,14),(-168,118,8),(-201+dx,122,14),(-201+dx,131,21)],'4 mm')
def tint(p,c): p["shapes"][0]["color"]=c; return p
props={
 "radio":{"at":[f"{RX} mm",f"{RY} mm","18.1 mm"],"fixed":True,"material":"aluminum","shapes":[{"box":["118 mm","116 mm","36 mm"],"round":"3 mm","color":"#2f5f8a","finish":"matte"},{"box":["1.2 mm","100 mm","28 mm"],"at":["59.4 mm",0,0],"color":"#d9dee3","finish":"metal"},jack(-22),jack(0),jack(22),{"box":["84 mm","22 mm","0.6 mm"],"at":[0,"-34 mm","18.2 mm"],"color":"#2f5f8a","text":"SDR RADIO","ink":"#ffffff"}]},
 "supply":{"at":["-215 mm","195 mm","45.1 mm"],"fixed":True,"material":"steel","shapes":[{"box":["120 mm","120 mm","90 mm"],"round":"3 mm","color":"#3a3f47","finish":"matte"},{"box":["70 mm","24 mm","0.8 mm"],"turn":["90 deg",0,0],"at":[0,"-60.2 mm","18 mm"],"color":"#10151a","text":"13.8 V","ink":"#7dffb0"},{"cylinder":["10 mm","10 mm"],"turn":["90 deg",0,0],"at":["0 mm","-64 mm","-24 mm"],"color":"#c0392b"},{"cylinder":["10 mm","10 mm"],"turn":["90 deg",0,0],"at":["28 mm","-64 mm","-24 mm"],"color":"#20242a"}]},
 # The antenna is outdoors. Its cable leaves the bench through a feed-through box.
 "feed_through":{"at":[f"{AN[0]} mm",f"{AN[1]} mm","40.1 mm"],"fixed":True,"material":"steel","shapes":[{"box":["96 mm","30 mm","80 mm"],"round":"3 mm","color":"#6b7178","finish":"matte"},{"box":["88 mm","16 mm","0.8 mm"],"turn":["90 deg",0,0],"at":[0,"-15.2 mm","20 mm"],"color":"#f1f2ee","text":"TO ANTENNA","ink":"#1b1d20"},{"box":["88 mm","16 mm","0.8 mm"],"turn":["90 deg",0,0],"at":[0,"-15.2 mm","0 mm"],"color":"#f1f2ee","text":"ON THE ROOF","ink":"#1b1d20"},{"cylinder":["16 mm","12 mm"],"turn":["90 deg",0,0],"at":[0,"19 mm","5 mm"],"color":"#c3c7cb","finish":"metal"}]},
 "key_box":{"at":["20 mm","-95 mm","12.1 mm"],"fixed":True,"material":"abs","shapes":[{"box":["56 mm","56 mm","24 mm"],"round":"4 mm","color":"#2b2f36"},{"box":["44 mm","10 mm","0.6 mm"],"at":[0,"-21 mm","12.2 mm"],"color":"#2b2f36","text":"PTT","ink":"#ffffff"}]},
 "key":{"at":["20 mm","-91 mm","27.2 mm"],"fixed":True,"material":"abs","shapes":[{"cylinder":["30 mm","6 mm"],"color":"#c62f2f","finish":"gloss"}]},
 "lead_red":tint(lead(4,-14),"#b8322a"),"lead_black":tint(lead(-4,14),"#2a2c30"),
 "coax_tx":coax(etx,'3 mm'),"coax_osc":coax(elo,'3 mm'),"coax_rx":coax(erx,'3 mm'),"coax_ant":coax(ant,'7 mm'),
 "tx_in":glow(etx[::-1],AM,'4.6 mm'),"lo_in":glow(elo[::-1],CY,'4.6 mm'),"rx_out":glow(erx,AM,'4.6 mm'),
 "tx_edge":glow(txi,AM),"lo_edge":glow(loi,CY),"rx_edge":glow(rxi,AM),
 "tx_board":glow(txb,RD),"tx_power":glow(txp,RD),"tx_module":glow(txm,RD,'4.6 mm',False),"tx_relay":glow(rel,RD,'4.6 mm',False),"tx_out":glow(ant,RD,'9 mm'),
 "rx_in":glow(ant[::-1],RD,'8.4 mm'),"rx_power":glow(rxp,RD,'3.4 mm',False),"rx_board":glow(rxb,RD),
 "lo_tx":glow(lt,CY),"lo_rx":glow(lr,CY),
 "breeze":{"opacity":0,"shapes":[{"tube":[[f"{s*78} mm","78 mm",f"{F-b} mm"],[f"{s*118} mm","79 mm",f"{F-b*1.15:.1f} mm"],[f"{s*165} mm","83 mm",f"{F-b*1.4:.1f} mm"]],"d":["7 mm","12 mm","20 mm"],"flow":"420 mm/s","finish":"gas","color":"#cfe6f5","opacity":0.35,"ghost":True} for s in(-1,1) for b in(-40,-8,24,50)]}}
loop={
 "keyed":"mod(keyed + rose(tap > 0.5 N), 2)",
 "cut":"if(sensed > trip, 1, if(sensed < reset, 0, cut))",
 "tx":"keyed * not(cut)","rx":"not(keyed)",
 "fan":"fan_works * if(sensed > start, 1, if(sensed < off, 0, if(fan > 0.5, 1, 0)))",
 "film":"if(fan > 0.7, 17, if(fan > 0.2, 10, 3.5))",
 # The whole heatsink, as one lump. Shown 60 times faster than life.
 "rise":"rise + dt / 1 s * 60 * (70 * tx - film * cool_area * rise) / heat_store",
 # The sensor beside the module runs hotter than the average.
 "local":"local + dt / 1 s * 60 * (70 * tx * spread - local) / 40",
 "sensed":"rise + local","sink":"22 °C + sensed * 1 K","watts":"50 W * tx","blow":"fan * 100"}
def ch(n,when,**k): return {"change":n,"when":when,**k}
out=[{"motor":"fan_spin","speed":"fan * 500 rpm","most":"0.05 N·m"}]
for n in("tx_in","tx_edge","tx_board","tx_power"): out.append(ch(n,"keyed",opacity=0.95))
for n in("tx_module","tx_relay","tx_out"): out.append(ch(n,"tx",opacity=0.95))
for n in("lo_in","lo_edge"): out.append(ch(n,"1",opacity=0.95))
out+=[ch("lo_tx","keyed",opacity=0.95),ch("lo_rx","rx",opacity=0.95)]
for n in("rx_in","rx_power","rx_board","rx_edge","rx_out"): out.append(ch(n,"rx",opacity=0.9))
out+=[ch("breeze","fan > 0.1",opacity="0.35 + 0.6 * fan"),{"change":"key","when":"keyed","glow":1,"color":"#ff3b30"}]
ro=[{"name":"By the module","signal":"sink","shownAs":"temperature"},{"name":"Fan","signal":"blow","unit":"%"},{"name":"Power out","signal":"watts","shownAs":"power (W)"}]
def see(t,o,b=None):
  l=[{"t":t,"for":"0.8 s","change":n,"opacity":o} for n in("case_bottom","lower_screws","feet","shield_cover")]
  if b: l[0]["button"]=b
  return l
press=lambda t,b:{"t":t,"for":"0.4 s","push":["key",0,0,"3 mm"],"force":[0,0,"-6 N"],"button":b}
inp=["heatsink.fin = 22 mm","heatsink.base_t = 3 mm","case_top.wall = 1.5 mm","case_top.slot_gap = 6 mm","module_block.thick = 4.5 mm"]
base={"cool_area":"0.95 * (heatsink.area - 150 mm * 150 mm) / 1 m^2","heat_store":"heatsink.mass * 900 / 1 kg","spread":"0.27","off":"14","start":"23","trip":"53","reset":"45"}
tab={"title":"Try it","about":"Key up and follow the signal. The path is drawn, and heating is a rough estimate, 60× faster than life","show":"world","format":"4.162","physics":8,"result":"illustrated","place":"workbench","scaleProp":False,
 "design":{"fixed":True,"turn":["-90 deg","90 deg","0 deg"],"at":["0 mm","0 mm",f"{F} mm"]},"joints":{"fan_spin":{"sound":"motor","friction":"0.0005 N·m"},"bottom_drop":{"friction":"400 N","sound":"plain"}},"props":props,
 "camera":{"from":["-6 deg","20 deg"],"at":["-85 mm","10 mm","80 mm"],"span":"560 mm"},
 "let":{**base,"fan_works":"1"},"electronics":{"sensors":{"tap":{"touch":"key"}},"loop":loop,"outputs":out},"readouts":ro,
 "scenes":[
  {"title":"Talk on 2 m","duration":"26 s","expect":["turns of fan_spin over 5"],"inputs":inp,"steps":see("0.4 s",0.06)+[press("1.4 s","Press to talk or listen"),press("18 s","Press to talk or listen")]+see("23 s",1,"Show the case")+see("24.6 s",0.06,"See inside")},
  {"title":"Dead fan","duration":"30 s","expect":["turns of fan_spin under 0.1"],"inputs":inp,"let":{**base,"fan_works":"0"},"steps":see("0.4 s",0.06)+[press("1.4 s","Press to talk or listen")]}]}
json.dump(tab,open(P+'try_it.tab.txt','w'),ensure_ascii=False,separators=(',',':'))
