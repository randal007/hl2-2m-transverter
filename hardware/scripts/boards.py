from gen import *
# (net, label on the board): meter pads first, then the scope's
TEST_PADS=[('+12V','+12V'),('+5V','+5V'),('5V_TX','5V TX'),('5V_RX','5V RX'),('3V3_X','3V3'),('VGG','VGG'),('SENSE','TEMP'),('VIN_F','I+'),('VMOD','I-'),
 ('PTT_N','PTT'),('TX_ON','TX ON'),('SEQ','SEQ'),('BIAS_EN','BIAS EN'),('COIL_N','COIL'),('GND','GND'),('GND','GND'),('GND','GND'),('GND','GND')]
COIL='39 nH air'
FP['L']='tv:AirCoil_39nH'
SMAFP='Connector_Coaxial:SMA_Amphenol_132289_EdgeMount'
def bpf(s,x,y):
    # 12/15/12 pF, not 15/20/15: the board's own copper adds a few pF to each resonator (rf/board_rf.py, 2026-12-31)
    res=lambda fx:[('p','C',fx),('w',5),('p','CT','3-10p'),('w',5),('p','L',COIL),('w',5)]
    return s.row(x,y,[('s','C','8.2p'),('w',2),*res('12p'),('s','C','2.4p'),('w',2),*res('15p'),('s','C','2.4p'),('w',2),*res('12p'),('s','C','8.2p')])
def amp(s,x,y,rail,cin='1n'):
    """DC block, PGA-103+, bias choke with decoupling, DC block"""
    x=s.row(x,y,[('s','C',cin),('w',1)]); s.add('PGA103',x+4,y,'PGA-103+','Package_TO_SOT_SMD:SOT-89-3'); s.gnd(x+4,y+3); x+=8
    s.w((x,y),(x+2,y)); n=x+2
    s.add('L_V',n,y-2,'470n','Inductor_SMD:L_0805_2012Metric'); top=y-8; s.w((n,y-4),(n,top)); s.w((n,top),(n+5,top)); s.lab(n,top,rail)
    for k,v in enumerate(('100p','10n','1u')):
        cx=n+5+5*k; s.add('C_V',cx,top+2,v); s.gnd(cx,top+4)
        if k<2: s.w((cx,top),(cx+5,top))
    s.w((n,y),(n+18,y)); return s.row(n+18,y,[('s','C','1n')])
def pad(s,x,y,sh,se):
    return s.row(x,y,[('w',1),('p','R',sh),('w',4),('s','R',se),('w',1),('p','R',sh),('w',5)])
def sma(s,x,y,name,left):
    s.add('SMA_L' if left else 'SMA_R',x+(-3 if left else 3),y,name,SMAFP); s.gnd(x+(-3 if left else 3),y+3)
def mixgnd(s,x,y):
    s.w((x-1,y),(x,y));s.w((x,y),(x+1,y));s.gnd(x,y)

T=s=Sch('transverter','2 m transverter, one board',['Paper design: not built, not reviewed. Run the module at 50 W','The heatsink, case, module fin and ground plane must be one solid ground','HQ = high-Q 500 V RF capacitors. C0G/NP0 for every other capacitor of 100 pF or less'],('"User" 700 780',700,780))
s.by=166
y=16
s.txt(4,5,'TRANSMIT: 28 MHz in, 144 MHz up to +17 dBm out',2.4)
sma(s,8,y,'TX IN (HL2 RF1)',True)
x=pad(s,8,y,'51','510'); s.add('MIX_IFL',x+4,y,'ADE-1+','RF_Mini-Circuits:Mini-Circuits_CD636_H4.11mm'); mixgnd(s,x+4,y+3); s.lab(x+4,y-4,'LO_TX'); x+=8
x=bpf(s,x,y); x=s.row(x,y,[('w',1)]); x=amp(s,x,y,'5V_TX'); s.w((x,y),(x+3,y)); s.lab(x+3,y,'TX_A')
y=39
s.w((4,y),(7,y)); s.lab(4,y,'TX_A'); x=bpf(s,7,y); x=pad(s,x,y,'100','100'); x=amp(s,x,y,'5V_TX'); x=pad(s,x,y,'470','10'); s.lab(x,y,'TX_DRV')
y=62
s.txt(4,51,'RECEIVE: 144 MHz in from the relays, 28 MHz out',2.4)
s.lab(8,y,'RX_IN',True); x=s.row(8,y,[('w',1)]); x=amp(s,x,y,'5V_RX','22p'); x=s.row(x,y,[('w',1)]); x=bpf(s,x,y)
s.add('MIX_RFL',x+4,y,'ADE-1+','RF_Mini-Circuits:Mini-Circuits_CD636_H4.11mm'); mixgnd(s,x+4,y+3); s.lab(x+4,y-4,'LO_RX'); x+=8
# Revision 1.1: R59, L22, C100, L13 and C101 give the mixer 50 ohms at every frequency (after Q5 Signal's L144-28M). The 28 MHz amplifier, pad and low-pass are drawn further down
x=s.row(x,y,[('w',2)]); s.add('R_V',x,y+2,'51',ref='R59'); s.w((x,y+4),(x+4,y+4)); s.add('L_V',x,y+6,'330n','Inductor_SMD:L_0805_2012Metric','L22'); s.gnd(x,y+8); s.add('C_V',x+4,y+6,'100p',ref='C100'); s.gnd(x+4,y+8)
x=s.row(x,y,[('w',7),('s','L','330n','Inductor_SMD:L_0805_2012Metric'),('s','C','100p',None,'C101'),('w',2),('l','RX_IF')])
s.cnt.update(C=2,R=3,J=1)     # C46, C47, R10 to R12 and J2 keep their numbers
y=86
s.txt(4,77,'116 MHz OSCILLATOR SPLITTER',2.4)
sma(s,8,y,'116 MHz (HL2 CL2)',True); x=s.row(8,y,[('w',1),('s','C','10n'),('w',2),('p','C','39p'),('w',5)])
a,b=y-3,y+8
s.w((x,a),(x,y)); s.w((x,y),(x,b))
for yy,n in((a,'LO_TX'),(b,'LO_RX')):
    x2=s.row(x,yy,[('s','L','100n','Inductor_SMD:L_0805_2012Metric'),('w',2),('p','C','20p'),('w',7),('l',n)])
s.w((x2,a),(x2,a+3.5)); s.add('R_V',x2,a+5.5,'100'); s.w((x2,a+7.5),(x2,b))
# power and T/R switching
s.txt(62,91,'5 V TRANSMIT / RECEIVE SWITCHING',2.4)
# RX switch: Q1 inverts PTT; slow on, fast off
y=104
s.lab(62,y,'PTT_N',True); s.w((62,y),(63,y)); s.row(63,y,[('s','R','100k')]); s.w((63,y),(63,y-4)); s.add('BAT54_HR',65,y-4,'BAT54','Package_TO_SOT_SMD:SOT-23'); s.w((67,y-4),(67,y)); s.w((67,y),(69,y)); s.add('C_V',69,y+2,'1u'); s.gnd(69,y+4)
s.w((69,y),(73,y)); s.add('NMOS',76,y,'2N7002','Package_TO_SOT_SMD:SOT-23'); s.gnd(76,y+3)
s.w((76,y-3),(76,y-5)); s.w((76,y-5),(80,y-5)); s.add('R_V',80,y-7,'10k'); s.lab(80,y-9,'+5V'); s.w((80,y-5),(83,y-5)); s.add('PMOS',86,y-5,'AO3401A','Package_TO_SOT_SMD:SOT-23'); s.lab(86,y-8,'+5V'); s.w((86,y-2),(86,y)); s.w((86,y),(89,y)); s.lab(89,y,'5V_RX'); s.add('PWR_FLAG',86,y)
# TX switch: slow on, fast off
s.lab(103,y,'PTT_N',True); s.w((103,y),(104,y)); s.add('R_V',104,y-6,'1k'); s.lab(104,y-8,'+5V'); s.w((104,y-4),(104,y)); s.w((104,y),(108,y)); s.row(108,y,[('s','R','47k')]); s.w((108,y),(108,y+5)); s.add('BAT54_H',110,y+5,'BAT54','Package_TO_SOT_SMD:SOT-23'); s.w((112,y+5),(112,y)); s.w((112,y),(116,y)); s.add('C_V',116,y-2,'1u'); s.lab(116,y-4,'+5V'); s.w((116,y),(120,y)); s.add('PMOS',123,y,'AO3401A','Package_TO_SOT_SMD:SOT-23'); s.lab(123,y-3,'+5V'); s.w((123,y+3),(123,y+5)); s.w((123,y+5),(126,y+5)); s.lab(126,y+5,'5V_TX'); s.add('PWR_FLAG',123,y+5)

s.by=0
SOT='Package_TO_SOT_SMD:SOT-23';HQ='tv:C_1111_HighQ'
# ---- supply
s.txt(4,6,'SUPPLY: 13.8 V, 15 A. SW1 switches only the low-power rail; the module stays connected with its gate at zero',2.4)
s.add('DCIN',7,13,'13.8V Powerpole PP15-45 red + black -','tv:Powerpole_PP15-45_1336G1_2pole_PROVISIONAL'); s.w((10,14),(12,14)); s.gnd(12,14)
s.w((10,12),(12,12)); s.add('F_H',14,12,'15A','Fuse:Fuseholder_Blade_ATO_Littelfuse_Pudenz_2_Pin'); s.w((16,12),(36,12)); s.w((36,12),(36,9)); s.lab(36,9,'VIN_F',True); s.add('R_H',38,12,'2m 1% 2W','Resistor_SMD:R_2512_6332Metric'); s.w((40,12),(40,9)); s.lab(40,9,'VMOD'); s.add('PWR_FLAG',40,9); s.add('F_H',42,12,'2A','Fuse:Fuse_1206_3216Metric'); s.add('SW_H',46,12,'POWER 3A','tv:SW_Toggle_NKK_M2012_RightAnglePC'); s.w((48,12),(60,12)); s.add('PWR_FLAG',50,12)
s.add('D_V',20,14,'SMCJ16A','Diode_SMD:D_SMC'); s.gnd(20,16)
s.add('C_V',28,14,'1000u 25V','Capacitor_THT:CP_Radial_D12.5mm_P5.00mm'); s.gnd(28,16)
s.add('C_V',34,14,'100n'); s.gnd(34,16); s.lab(53,12,'+12V')
s.add('L7805',64,12,'L7805CV','tv:TO-220-3_InWindow'); s.gnd(64,15); s.w((68,12),(78,12)); s.add('C_V',72,14,'10u'); s.gnd(72,16); s.lab(78,12,'+5V')
s.add('C_V',56,14,'10u 25V','Capacitor_SMD:C_1206_3216Metric'); s.gnd(56,16); s.add('PWR_FLAG',47,18); s.gnd(47,18)
# ---- PTT and the signal board
s.txt(92,6,'CONTROL CONNECTORS',2.4)
s.add('CONN2',95,13,'PTT RCA jack (HL2 EXTTR)','tv:RCA_SameSky_RCJ-01_Horizontal'); s.w((98,12),(100,12)); s.row(100,12,[('s','R','100')]); s.w((104,12),(110,12)); s.add('BAT54_HR',112,12,'BAT54','Package_TO_SOT_SMD:SOT-23',ref='D13'); s.lab(114,12,'PTT_N'); s.add('C_V',106,14,'10n'); s.gnd(106,16); s.w((98,14),(99,14)); s.gnd(99,14)
for yy,n,v,c in((12,'+12V','2.2k','ON green'),(18,'TX_ON','470','TX red')):
    s.lab(122,yy,n,True); s.row(122,yy,[('s','R',v)]); s.add('LED_H',128,yy,c,'LED_THT:LED_D3.0mm_Horizontal_O1.27mm_Z2.0mm'); s.w((130,yy),(131,yy)); s.gnd(131,yy)
s.add('CONN4',140,14,'TEST: FWD / REF / 5V / GND','Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical')
for k,n in enumerate(('VFWD','VREF','+5V',None)):
    yy=11+2*k; s.w((143,yy),(146,yy)); (s.lab(146,yy,n) if n else s.gnd(146,yy))
# ---- RF
y=42
s.txt(4,27,'RF POWER: +17 dBm in, 50 W out, antenna switching',2.4)
s.lab(8,y,'TX_DRV',True); x=s.row(8,y,[('w',3),('s','C','1n'),('w',3)])
m=x+8; s.add('RAMOD',m,y,'RA80H1415M1','tv:RA_H2M_module'); s.gnd(m,y+6)
s.w((m-3,y-6),(m-3,y-8)); s.w((m-3,y-8),(m-8,y-8)); s.lab(m-16,y-8,'VGG',True); s.w((m-16,y-8),(m-14,y-8),(m-8,y-8)); s.add('R_V',m-14,y-6,'4.7k',ref='R58'); s.gnd(m-14,y-4); s.add('C_V',m-8,y-6,'4.7n'); s.gnd(m-8,y-4); s.add('PWR_FLAG',m-3,y-8)
s.w((m+3,y-6),(m+3,y-8)); s.w((m+3,y-8),(m+24,y-8)); s.lab(m+24,y-8,'VMOD')
for k,(v,f) in enumerate((('4.7n',None),('100n',None),('22u 35V','Capacitor_THT:CP_Radial_D6.3mm_P2.50mm'))): s.add('C_V',m+7+6*k,y-6,v,f); s.gnd(m+7+6*k,y-4)
x=m+8
hq=lambda v:('p','C',v+' HQ',HQ)
Lx=('s','L','60 nH air','tv:AirCoil_60nH')   # 10 pF at the module's end: its output pad adds about 5 pF
x=s.row(x,y,[('w',3),hq('10p'),('w',7),hq('10p'),('w',7),Lx,('w',2),hq('15p'),('w',7),hq('15p'),('w',7),hq('18p'),('w',7),Lx,('w',2),hq('15p'),('w',7),hq('15p'),('w',7)])
s.add('COUPLER',x+6,y,'printed, -30 dB','tv:Coupler_30dB'); cx0=x+6
for px,n in((-2,'FWD'),(2,'REF')): pass
# detectors
def det(px,out,yy):
    s.w((cx0+px,y+3),(cx0+px,yy)); s.add('R_V',cx0+px,yy+2,'137 1%'); s.gnd(cx0+px,yy+4)
det(-2,'VFWD',y+9); det(2,'VREF',y+5)
s.w((cx0+2,y+5),(cx0+10,y+5)); s.add('D_H',cx0+12,y+5,'1N5711W','Diode_SMD:D_SOD-123'); s.w((cx0+14,y+5),(cx0+26,y+5)); s.add('C_V',cx0+16,y+7,'1u'); s.gnd(cx0+16,y+9); s.add('R_V',cx0+21,y+7,'10k'); s.gnd(cx0+21,y+9); s.lab(cx0+26,y+5,'VREF')
s.w((cx0-2,y+9),(cx0-4,y+9)); s.w((cx0-4,y+9),(cx0-4,y+16)); s.w((cx0-4,y+16),(cx0+2,y+16)); s.add('D_H',cx0+4,y+16,'1N5711W','Diode_SMD:D_SOD-123'); s.w((cx0+6,y+16),(cx0+18,y+16)); s.add('C_V',cx0+8,y+18,'1u'); s.gnd(cx0+8,y+20); s.add('R_V',cx0+13,y+18,'10k'); s.gnd(cx0+13,y+20); s.lab(cx0+18,y+16,'VFWD')
x=cx0+6
# K1 antenna relay
kx=x+34; ky=y+3
s.w((x,y),(kx-7,y)); s.add('C_V',kx-16,y+2,'2.2p tune',HQ,dnp=True); s.gnd(kx-16,y+4); s.add('RELAY',kx,ky,'G2RL-2 DC12','Relay_THT:Relay_DPDT_Omron_G2RL-2')
s.w((kx+7,ky-2),(kx+19,ky-2)); s.add('C_V',kx+15,ky,'2.2p tune',HQ,dnp=True); s.gnd(kx+15,ky+2); s.add('SMA_R',kx+22,ky-2,'ANTENNA SO-239','tv:SO239_WireBraid'); s.gnd(kx+22,ky+1)
s.w((kx-7,ky-1),(kx-10,ky-1)); s.lab(kx-10,ky-1,'RX_RF',True); s.w((kx-7,ky+1),(kx-10,ky+1)); s.lab(kx-10,ky+1,'RX_RF',True); s.noc(kx-7,ky+3)
s.add('R_V',kx+11,ky,'100k','Resistor_SMD:R_1206_3216Metric'); s.gnd(kx+11,ky+2); s.w((kx+7,ky+2),(kx+9,ky+2)); s.gnd(kx+9,ky+2)
s.w((kx-2,ky-7),(kx-2,ky-9)); s.lab(kx-2,ky-9,'+12V'); s.w((kx-2,ky+7),(kx-2,ky+9)); s.lab(kx-2,ky+9,'COIL_N')
# K2 receive isolation relay
qx,qy=kx,ky+27
s.add('RELAY',qx,qy,'G6K-2F-Y DC12','Relay_SMD:Relay_DPDT_Omron_G6K-2F-Y')
s.w((qx-7,qy-3),(qx-20,qy-3)); s.add('R_V',qx-20,qy-1,'49.9'); s.gnd(qx-20,qy+1)
s.w((qx-7,qy-1),(qx-9,qy-1)); s.lab(qx-9,qy-1,'RX_RF',True)
s.w((qx+7,qy-2),(qx+13,qy-2)); s.lab(qx+13,qy-2,'RX_K2')
for dy in(1,3): s.w((qx-7,qy+dy),(qx-8.5,qy+dy)); 
s.w((qx-8.5,qy+1),(qx-8.5,qy+3)); s.w((qx-8.5,qy+3),(qx-8.5,qy+4)); s.gnd(qx-8.5,qy+4)
s.w((qx+7,qy+2),(qx+9,qy+2)); s.gnd(qx+9,qy+2)
s.w((qx-2,qy-7),(qx-2,qy-9)); s.lab(qx-2,qy-9,'+12V'); s.w((qx-2,qy+7),(qx-2,qy+9)); s.lab(qx-2,qy+9,'COIL_N')
# ---- sequencer and bias
s.txt(4,64,'SEQUENCER AND MODULE BIAS: relays first, bias about 45 ms later, bias off first on release',2.4)
y=84
s.lab(8,y,'PTT_N',True); s.w((8,y),(11,y)); s.w((11,y),(14,y)); s.add('R_V',11,y-6,'10k'); s.lab(11,y-8,'+5V'); s.w((11,y-4),(11,y))
s.add('PMOS',17,y,'AO3401A',SOT); s.lab(17,y-3,'+5V'); s.w((17,y+3),(17,y+5)); s.w((17,y+5),(20,y+5)); s.lab(20,y+5,'TX_ON'); s.add('R_V',17,y+7,'1k'); s.gnd(17,y+9)
# relay driver
s.lab(29,y,'TX_ON',True); s.add('BAT54_H',31,y,'BAT54',SOT); s.w((33,y),(43,y)); s.add('C_V',35,y+2,'1u'); s.gnd(35,y+4); s.add('R_V',39,y+2,'10k'); s.gnd(39,y+4); s.add('NMOS',46,y,'AO3400A',SOT); s.gnd(46,y+3); s.w((46,y-3),(46,y-5)); s.w((46,y-5),(53,y-5)); s.lab(53,y-5,'COIL_N'); s.add('D_V',50,y-7,'SS14','Diode_SMD:D_SMA'); s.lab(50,y-9,'+12V')
s.ox=14
# delay
s.lab(54,y,'TX_ON',True); s.w((54,y),(56,y)); s.row(56,y,[('s','R','100k')]); s.w((56,y),(56,y-4)); s.add('BAT54_HR',58,y-4,'BAT54',SOT); s.w((60,y-4),(60,y)); s.w((60,y),(68,y)); s.add('C_V',63,y+2,'1u'); s.gnd(63,y+4); s.lab(68,y,'SEQ')
# series pair: sequence AND thermal ok
s.lab(80,y-2,'SEQ',True); s.w((80,y-2),(82,y-2)); s.add('NMOS',85,y-2,'2N7002',SOT); s.w((85,y+1),(85,y+3)); s.add('NMOS',85,y+6,'2N7002',SOT); s.gnd(85,y+9); s.w((82,y+6),(80,y+6)); s.lab(80,y+6,'BIAS_EN',True)
s.w((85,y-5),(85,y-7)); s.w((85,y-7),(90,y-7)); s.add('R_V',90,y-9,'10k'); s.lab(90,y-11,'+5V'); s.w((90,y-7),(94,y-7)); s.add('PMOS',97,y-7,'AO3401A',SOT); s.lab(97,y-10,'+5V')
s.add('SW_V',97,y-2,'85C NC switch','tv:TO-220-2_InWindow'); s.w((97,y),(97,y+2)); s.add('POT',97,y+4,'1k','Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical'); s.gnd(97,y+6); s.w((99,y+4),(110,y+4)); s.add('C_V',103,y+6,'10u 25V','Capacitor_SMD:C_1206_3216Metric'); s.gnd(103,y+8); s.lab(110,y+4,'VGG')
s.ox=0
# ---- reflected power trip
s.txt(134,92,'HIGH-SWR TRIP: pulls SEQ low, retries about 50 ms later',2.4)
ux,uy=164,106
s.add('LM393',ux,uy,'LM393','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'); s.lab(ux,uy-6,'+12V'); s.gnd(ux,uy+6)
s.w((ux,uy-6),(ux+12,uy-6)); s.add('C_V',ux+12,uy-4,'100n'); s.gnd(ux+12,uy-2)
s.lab(146,uy-11,'+5V'); s.add('R_V',146,uy-9,'27k'); s.add('POT',146,uy-5,'10k','Potentiometer_THT:Potentiometer_Bourns_3296W_Vertical'); s.gnd(146,uy-3); s.w((148,uy-5),(154,uy-5)); s.w((154,uy-5),(154,uy-3)); s.w((154,uy-3),(ux-6,uy-3))
s.w((ux-6,uy-1),(ux-8,uy-1)); s.lab(ux-8,uy-1,'VREF',True)
s.w((ux-6,uy+1),(ux-9,uy+1)); s.w((ux-9,uy+1),(ux-9,uy+6)); s.gnd(ux-9,uy+6); s.w((ux-6,uy+3),(ux-7,uy+3)); s.w((ux-7,uy+3),(ux-7,uy+5)); s.lab(ux-7,uy+5,'+5V'); s.noc(ux+6,uy+2)
s.w((ux+6,uy-2),(ux+9,uy-2)); s.lab(ux+9,uy-2,'SEQ')
# ---- fan and over-temperature, same circuit as before
s.ox,s.oy=4,95
s.txt(4,5,'FAN AND OVER-TEMPERATURE: fan on at 45 C, off at 36 C.  MODULE BIAS CUT: 75 C, or sensor lead open or shorted',2.2)
y=14
# sensor
s.add('LM35',12,y,'LM35DT/NOPB','tv:TO-220-3_InWindow'); s.w((5,y-3),(12,y-3)); s.lab(5,y-3,'+5V',True); s.add('C_V',7,y-1,'100n'); s.gnd(7,y+1); s.gnd(12,y+3)
s.w((16,y),(20,y)); s.add('R_V',20,y+2,'10k'); s.gnd(20,y+4); s.w((20,y),(22,y)); s.row(22,y,[('s','R','2k')]); s.w((26,y),(37,y)); s.add('C_V',30,y+2,'100n'); s.gnd(30,y+4); s.lab(37,y,'SENSE')
def div(x,name,ra,rb):
    s.lab(x,y-3,'+5V'); s.add('R_V',x,y-1,ra); s.w((x,y+1),(x,y+2)); s.w((x,y+2),(x+4,y+2)); s.lab(x+4,y+2,name); s.add('R_V',x,y+4,rb); s.gnd(x,y+6)
div(46,'REF_FAN','10k 1%','1k 1%'); div(70,'REF_HOT','10k 1%','1.58k 1%'); div(82,'REF_MIN','10k 1%','51R 1%')
# comparators
cx,cy=48,44
s.add('LM2901',cx,cy,'LM2901','Package_SO:SOIC-14_3.9x8.7mm_P1.27mm'); s.lab(cx,cy-9,'+12V'); s.gnd(cx,cy+9)
s.w((cx,cy-9),(cx+16,cy-9)); s.add('C_V',cx+16,cy-7,'100n'); s.gnd(cx+16,cy-5)
for dy,n in((-6,'S_FAN'),(-5,'REF_FAN'),(-1,'+5V'),(3,'SENSE'),(5,'SENSE'),(6,'REF_MIN')):
    s.w((cx-6,cy+dy),(cx-10,cy+dy)); s.lab(cx-10,cy+dy,n,True)
s.w((cx-6,cy+2),(cx-10,cy+2)); s.lab(cx-10,cy+2,'HOT_IN',True)
s.w((cx-6,cy-2),(cx-7,cy-2)); s.gnd(cx-7,cy-2); s.noc(cx+6,cy-2)
for dy,n in((-5,'GATE_FAN'),(2,'BIAS_EN'),(5,'BIAS_EN')): s.w((cx+6,cy+dy),(cx+9,cy+dy)); s.lab(cx+9,cy+dy,n)
# hysteresis and pull-ups
def hr(x,yy,a,b,v): s.lab(x,yy,a,True); s.add('R_H',x+2,yy,v); s.lab(x+4,yy,b)
s.txt(6,27,'Hysteresis',1.8)
for k,(a,b,v) in enumerate((('SENSE','S_FAN','10k 1%'),('S_FAN','GATE_FAN','620k'),('REF_HOT','HOT_IN','10k 1%'),('HOT_IN','BIAS_EN','620k'))): hr(12,30+4*k,a,b,v)
s.txt(6,54,'Pull-ups',1.8)
for k,n in enumerate(('GATE_FAN','BIAS_EN')): hr(12,57+4*k,'+5V',n,'10k')
# fan
s.txt(74,27,'Fan drive',1.8)
s.lab(78,31,'+12V'); s.w((78,31),(85,31)); s.add('C_V',80,33,'47u 25V','Capacitor_THT:CP_Radial_D6.3mm_P2.50mm'); s.gnd(80,35)
s.row(85,31,[('s','L','10u 1A','Inductor_SMD:L_1210_3225Metric')]); s.w((89,31),(100,31)); s.add('C_V',90,33,'100n'); s.gnd(90,35)
s.add('D_V',95,33,'SS14','Diode_SMD:D_SMA'); s.w((95,35),(95,37)); s.w((94,37),(95,37)); s.w((95,37),(100,37))
# 3-pin PC fan header (Molex KK 254 friction lock, 22-23-2031), so any 12 V PC fan plugs in. Tach not used.
s.add('FAN3',103.5,34,'3-pin PC fan header','Connector_Molex:Molex_KK-254_AE-6410-03A_1x03_P2.54mm_Vertical'); s.w((100,31),(100,33)); s.w((100,37),(100,35)); s.noc(107,34)
s.w((94,37),(94,40)); s.w((94,40),(94,41)); s.w((94,40),(98,40)); s.lab(98,40,'FAN_N'); s.add('NMOS',94,44,'AO3400A','Package_TO_SOT_SMD:SOT-23'); s.gnd(94,47); s.w((91,44),(88,44)); s.lab(88,44,'GATE_FAN',True)

s.ox=s.oy=0
# ---- monitor
s.ox=200
s.txt(2,6,'MONITOR: can stop transmit or force the fan on. The hardware cutoffs work without it',2.4)
s.add('INA226',12,20,'INA226','Package_SO:MSOP-10_3x3mm_P0.5mm')
for dy,n in((-3,'VIN_F'),(-1,'VMOD'),(1,'VMOD')): s.w((7,20+dy),(5,20+dy)); s.lab(5,20+dy,n,True)
for dx in(-2,0,2): s.gnd(12+dx,26)
s.w((12,14),(12,12)); s.lab(12,12,'3V3_X',True); s.w((12,12),(20,12)); s.add('C_V',20,14,'100n') ; s.gnd(20,16)
for k,(dy,n) in enumerate(((-3,'SDA'),(-1,'SCL'))): s.w((17,20+dy),(26,20+dy)); s.lab(26,20+dy,n)
s.noc(17,21)
for k,n in enumerate(('SDA','SCL')): s.lab(20,25+4*k,'3V3_X',True); s.row(20,25+4*k,[('s','R','4.7k')]); s.lab(24,25+4*k,n)
s.add('XIAO',50,22,'Seeed XIAO ESP32S3','tv:XIAO_ESP32S3_SMD'); 
for dy,n in((-6,'ADC_FWD'),(-4,'ADC_REF'),(-2,'FAN_FORCE'),(0,'ADC_TEMP'),(2,'SDA'),(4,'SCL')): s.w((44,22+dy),(42,22+dy)); s.lab(42,22+dy,n,True)
s.noc(44,28)
s.w((56,16),(58,16)); s.lab(58,16,'5V_X'); s.w((56,18),(66,18)); s.gnd(66,18)
for dy,n in((-2,'3V3_X'),(0,'MON_TX'),(2,'MON_SEQ'),(4,'INHIBIT'),(6,'MON_BIAS')): s.w((56,22+dy),(58,22+dy)); s.lab(58,22+dy,n)
# buffers
s.add('OPA4',14,46,'MCP6004','Package_SO:SOIC-14_3.9x8.7mm_P1.27mm'); s.lab(14,36,'+5V');
s.gnd(14,56)
for dy,n in((-6,'VFWD'),(-2,'VREF'),(2,'SENSE')): s.w((8,46+dy),(6,46+dy)); s.lab(6,46+dy,n,True)
s.w((8,52),(6,52)); s.gnd(6,52)
for dy,n in((-6,'ADC_FWD'),(-2,'ADC_REF'),(2,'ADC_TEMP'),(6,None)):
    y0=46+dy; s.w((20,y0),(22,y0)); s.w((20,y0+1),(22,y0+1)); s.w((22,y0),(22,y0+1))
    if n:
        x=s.row(22,y0,[('s','R','10k')]); s.w((x,y0),(x+8,y0)); s.lab(x+8,y0,n)
for k,n in enumerate(('ADC_FWD','ADC_REF','ADC_TEMP')): s.lab(42+7*k,38,n); s.add('C_V',42+7*k,40,'10n'); s.gnd(42+7*k,42)
s.lab(66,38,'+5V'); s.add('C_V',66,40,'100n'); s.gnd(66,42)
# status and control
for k,(gn,dn) in enumerate((('TX_ON','MON_TX'),('SEQ','MON_SEQ'),('BIAS_EN','MON_BIAS'))):
    x0=10+22*k; s.lab(x0-5,68,gn,True); s.w((x0-5,68),(x0-3,68)); s.add('NMOS',x0,68,'2N7002',SOT); s.gnd(x0,71); s.w((x0,65),(x0,63)); s.lab(x0+3,63,dn); s.w((x0,63),(x0+3,63)); s.add('R_V',x0,61,'10k'); s.lab(x0,59,'3V3_X')
for k,(gn,dn,q) in enumerate((('INHIBIT','BIAS_EN','2N7002'),('FAN_FORCE','FAN_N','AO3400A'))):
    x0=14+26*k; s.lab(x0-9,84,gn,True); s.w((x0-9,84),(x0-6,84)); s.w((x0-6,84),(x0-3,84)); s.add('R_V',x0-6,86,'10k'); s.gnd(x0-6,88); s.add('NMOS',x0,84,q,SOT); s.gnd(x0,87); s.w((x0,81),(x0,79)); s.lab(x0,79,dn)
# its own supply
s.lab(4,100,'+12V',True); s.row(4,100,[('s','SW','JP','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical'),('s','L','10u 1A','Inductor_SMD:L_1210_3225Metric'),('w',8)])
s.add('C_V',15,102,'10u 25V','Capacitor_SMD:C_1206_3216Metric'); s.gnd(15,104); s.add('PWR_FLAG',13,100)
s.add('L7805',24,100,'L7805CV','tv:TO-220-3_InWindow'); s.gnd(24,103); s.w((28,100),(34,100)); s.add('C_V',31,102,'22u 16V','Capacitor_SMD:C_1206_3216Metric'); s.gnd(31,104)
s.add('D_H',36,100,'SS14','Diode_SMD:D_SMA'); s.w((38,100),(44,100)); s.lab(44,100,'5V_X'); s.add('PWR_FLAG',40,100)
s.ox=0

# ---- added for the layout (kept at the end so earlier reference numbers don't move)
s.ox,s.oy=100,170
# RX input filter (rf/rx_options.py): the low-pass half keeps 2.4 GHz Wi-Fi out of the wideband RX amplifier U4. L21 and the small C31 (22 pF)
# keep HF transmitters out, and L21 drains static. U4 is connected to the antenna whenever the relays are released, even with the power off
s.txt(84,6,'RX INPUT FILTER: keeps HF and Wi-Fi out of U4',2.0)
s.lab(84,14,'RX_K2',True); x=s.row(84,14,[('w',2),('p','C','8.2p'),('w',3),('s','L','68n','Inductor_SMD:L_0805_2012Metric'),('w',1),('p','C','18p'),('w',5),('p','L','100n','Inductor_SMD:L_0805_2012Metric','L21'),('w',3)]); s.lab(x,14,'RX_IN')
# 28 MHz amplifier (revision 1.1): raises the receiver's gain so the radio's own noise matters less. Then a 16 dB pad and the low-pass
L08='Inductor_SMD:L_0805_2012Metric'
s.txt(84,92,'28 MHz RECEIVE AMPLIFIER, 16 dB PAD AND LOW-PASS',2.0)
y=106; s.lab(84,y,'RX_IF',True); s.w((84,y),(88,y)); s.add('PGA103',92,y,'GVA-84+','Package_TO_SOT_SMD:SOT-89-3','U15'); s.gnd(92,y+3); s.w((96,y),(98,y))
s.add('L_V',98,y-2,'10u 1A','Inductor_SMD:L_1210_3225Metric','L23'); s.w((98,y-4),(98,y-8)); s.w((98,y-8),(103,y-8)); s.lab(98,y-8,'5V_RX')
for k,(v,r) in enumerate((('100p','C102'),('10n','C103'),('1u','C104'))):
    cx=103+5*k; s.add('C_V',cx,y-6,v,ref=r); s.gnd(cx,y-4)
    if k<2: s.w((cx,y-8),(cx+5,y-8))
s.w((98,y),(116,y))
x=s.row(116,y,[('s','C','10n',None,'C105'),('w',1),('p','R','68',None,'R10'),('w',4),('s','R','150',None,'R11'),('w',1),('p','R','68',None,'R12'),('w',5),('p','C','68p',None,'C46'),('w',4),('s','L','330n',L08,'L24'),('w',1),('p','C','68p',None,'C47'),('w',4)])
s.add('SMA_R',x+3,y,'RX OUT (HL2 IO board J9)',SMAFP,'J2'); s.gnd(x+3,y+3)
# RF bypass at the monitor's pins that reach the protection circuits
s.txt(84,26,'RF BYPASS AT THE XIAO PINS',2.0)
for k,n in enumerate(('INHIBIT','FAN_FORCE','MON_TX','MON_SEQ','MON_BIAS')):
    x0=86+8*k; s.lab(x0,32,n); s.add('C_V',x0,34,'100p'); s.gnd(x0,36)
# ---- added after the board review (2026-12-30)
s.txt(134,26,'RF BYPASS AT THE SWR COMPARATOR, U8 PIN 2',2.0)
s.lab(136,32,'VREF'); s.add('C_V',136,34,'1n'); s.gnd(136,36)
# Drive test socket: C99 is fitted only for a test, before the module is in. With the module in, take C59 off first, so the
# drive goes to one place at a time.
s.txt(84,46,'DRIVE TEST SOCKET: fit C99 only for a test with no module. If the module is in, take C59 off first',2.0)
s.lab(84,52,'TX_DRV',True); s.w((84,52),(86,52)); s.add('C_H',88,52,'1n',dnp=True); s.w((90,52),(92,52)); s.add('SMA_R',95,52,'DRIVE TEST U.FL','Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical'); s.gnd(95,55)
# Bare test pads. Scope signals have a ground pad beside them for a short ground spring.
s.txt(84,64,'TEST PADS: 1.5 mm bare copper, nothing to fit',2.0)
TP='TestPoint:TestPoint_Pad_D1.5mm'
for k,(n,v) in enumerate(TEST_PADS):
    x0,y0=86+8*(k%8),70+7*(k//8); s.add('TP',x0,y0,v,TP); s.w((x0,y0),(x0,y0+1)); s.gnd(x0,y0+1) if n=='GND' else s.lab(x0,y0+1,n)
s.ox=s.oy=0


if __name__=='__main__':
    for s in(T,):
        n=s.nets(); d=s.name; os.makedirs(d,exist_ok=True)
        open(f'{d}/{d}.kicad_sch','w').write(s.kicad())
        # Keep the board settings (layers, design rules, net classes) that the layout added to the project file.
        pf=f'{d}/{d}.kicad_pro'; pro=json.load(open(pf)) if os.path.exists(pf) else {"schematic":{}}
        pro.update({"meta":{"filename":f"{d}.kicad_pro","version":pro.get("meta",{}).get("version",1)},"sheets":[[s.root,"Root"]]})
        open(pf,'w').write(json.dumps(pro,indent=1))
        open(f'{d}.svg','w').write(s.svg())
        t=open(f'{d}/{d}.kicad_sch').read(); q=re.sub(r'"(?:[^"\\\\]|\\\\.)*"','',t); assert q.count('(')==q.count(')')
        print('==',d,'parts',sum(i['ref'][0]!='#' for i in s.items),'nets',len(n))
        for k,v in n.items():
            print(('!! ' if len(v)<2 else '')+k,' '.join(f'{a}.{b}' for a,b,_ in v))
        bom=collections.defaultdict(list)
        for i in s.items:
            if i['ref'][0]!='#': bom[(i['val'],i['fp'])].append(i['ref'])
        with open(f'{d}/{d}_bom.csv','w',newline='') as f:
            w=csv.writer(f); w.writerow(['Qty','Value','References','Footprint'])
            for (v,fp),r in bom.items(): w.writerow([len(r),v,' '.join(r),fp or 'to be drawn'])
