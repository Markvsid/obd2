"""Run with Python 3 from any directory. Uses KiCad 10 CLI and its XML netlist."""
from pathlib import Path
import shutil,subprocess,tempfile,xml.etree.ElementTree as ET
from collections import Counter
here=Path(__file__).resolve().parent
cli=shutil.which('kicad-cli') or '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
with tempfile.TemporaryDirectory() as tmp:
    xml=Path(tmp)/'VCI.xml'
    subprocess.run([cli,'sch','export','netlist','--format','kicadxml','-o',xml,here/'VCI.kicad_sch'],check=True)
    root=ET.parse(xml)
    report=Path(tmp)/'erc.rpt'
    subprocess.run([cli,'sch','erc','-o',report,here/'VCI.kicad_sch'],check=True)
    erc=report.read_text()
parts=root.findall('components/comp')
nets={n.get('name'):{(v.get('ref'),int(v.get('pin')) if v.get('pin').isdigit() else v.get('pin')) for v in n} for n in root.findall('nets/net')}
pins={p:name for name,group in nets.items() for p in group}
issues=[]
def expect(ref,pin,net):
    if pins.get((ref,pin))!=net:
        issues.append(f'{ref}.{pin} expected {net}, found {pins.get((ref,pin))}')
print(len(parts),'parts,',len(nets),'nets')
for ref,count in Counter(c.get('ref') for c in parts).items():
    if count!=1:issues.append('Duplicate '+ref)
for i,sig in enumerate(['OBD'+str(p) for p in range(1,17) if p not in (4,5)]+['AUX_RAW','VPROG']):
    n=1000+3*i
    expect(f'R{n}',1,sig)
    link=pins.get((f'R{n}',2))
    if nets.get(link)!={(f'R{n}',2),(f'R{n+1}',1)}:issues.append('Divider midpoint '+sig)
    for ref,p in [(f'R{n+1}',2),(f'R{n+2}',1),(f'D{1000+i}',3),(f'C{1000+i}',1),(f'U{1000+i//4}',4+i%4)]:
        expect(ref,p,'MON_'+sig)
    for ref,p in [(f'R{n+2}',2),(f'C{1000+i}',2),(f'D{1000+i}',1)]:expect(ref,p,'GND')
    expect(f'D{1000+i}',2,'+3V3')
for i,addr in enumerate(['GND','+3V3','I2C_SDA','I2C_SCL']):
    for pin,net in [(1,addr),(3,'GND'),(8,'+3V3'),(9,'I2C_SDA'),(10,'I2C_SCL')]:expect(f'U{1000+i}',pin,net)
for i in range(1,17):expect('J600',i,'OBD'+str(i))
for pin in [4,5]:
    expect('R60'+str(pin),1,'OBD'+str(pin))
    expect('R60'+str(pin),2,'GND')
for i,net in enumerate(['INH','TXD','RXD','ERR','STB','EN','WAKE','RTH','RTL','VCC','CANH','CANL','GND','BAT'],1):
    node=root.find(f"nets/net/node[@ref='U535'][@pin='{i}']")
    if node is None or net not in node.get('pinfunction',''):issues.append('TJA1055 pin '+str(i))
for ref in ['U401','U402','U426','U436']:
    for i,n in enumerate('TXD GND VCC RXD VIO CANL CANH STB'.split(),1):
        node=root.find(f"nets/net/node[@ref='{ref}'][@pin='{i}']")
        if node is None or n not in node.get('pinfunction',''):issues.append(ref+' pin '+str(i))
    for i,n in [(2,'GND'),(3,'+5V'),(5,'+3V3')]:expect(ref,i,n)
for i,ref in enumerate(['U700','U701','U702','U703','U109']):
    for bit,pin in enumerate([21,2,3]):expect(ref,pin,'+3V3' if i&(1<<bit) else 'GND')
for ref,key in [('U1101','SW'),('U1102','FT'),('U425','CAN3'),('U435','CAN4')]:
    for pin,n in [(4,key+'_INT'),(13,key+'_CS'),(10,'SPI_SCK'),(11,'SPI_MOSI'),(12,'SPI_MISO'),(7,'GND'),(15,'GND'),(14,'+3V3')]:expect(ref,pin,n)
    for pin,k in [(1,'_TX'),(2,'_RX')]:
        net=pins.get((ref,pin),'')
        if not net.endswith(key+k+('D' if ref in ['U425','U435'] else '')) or len(nets.get(net,[]))<2:issues.append(ref+k)
for ref in [p.get('ref') for p in parts if p.findtext('value')=='IM03GR']:
    for i,n in enumerate(['COIL+','NC1','COM1','NO1','NO2','COM2','NC2','COIL-'],1):
        node=root.find(f"nets/net/node[@ref='{ref}'][@pin='{i}']")
        if node is None or n not in node.get('pinfunction',''):issues.append(ref+' pin '+str(i))
for ref,p in [('K666',15),('K669',12),('K670',13)]:expect(ref,2,('SCI' if p!=13 else 'PROG')+str(p))
for p in [2,4,7,10]:expect('U103',p,'USB_GND_ISO')
for p in [11,15,16,17,19]:expect('U103',p,'GND')
for pin,n in [(1,'HOST_3V3'),(3,'HOST_3V3'),(20,'+5V')]:expect('U103',pin,n)
for pin,n in [(56,'LINK_IRQ_N'),(57,'LINK_BOOT'),(87,'SW_CS'),(88,'SW_INT'),(89,'FT_CS'),(90,'FT_INT'),(92,'ARM_REQ'),(114,'CAN1_RX'),(115,'CAN1_TX')]:expect('U101',pin,n)
for ref,i in [('U810',5),('U901',6)]:
    for bit,pin in enumerate([21,2,3]):expect(ref,pin,'+3V3' if i&(1<<bit) else 'GND')
for ref,a1,a0 in [('U806','GND','GND'),('U807','GND','+3V3'),('U808','GND','I2C_SDA'),('U920','+3V3','GND'),('U921','+3V3','+3V3')]:
    expect(ref,1,a1)
    expect(ref,2,a0)
for ref,seq in {
    'F801':['OBD16','OBD_TVS'],'F802':['AUX_RAW','AUX_TVS'],
    'R803':['OBD_SNS','VBAT_PROT'],'R815':['AUX_SNS','VBAT_PROT'],
    'R837':['VBAT_PROT','VBAT_SW'],'L801':['SW_5V','+5V'],'L802':['SW_3V3','+3V3'],
    'R937':['GND15_SENSE','OBD5','SHUNT_P','SHUNT_N'],'R929':['VPROG_RAW','VPROG_SHUNT'],
    'R901':['PROG_ARM','GND']}.items():
    for pin,net in enumerate(seq,1):expect(ref,pin,net)
for i,key in enumerate(['OBD','AUX']):
    for j in range(2):
        for pin,n in enumerate(['MID','MID','MID',['HG_R','DGATE'][j],['FUSED','SNS'][j]],1):
            expect(f'Q{801+i*2+j}',pin,key+'_'+n)
for pin in (15,26):expect('U102',pin,'/Digital core/USB_VDD18')
expect('U102',29,'/Digital core/USB_VDDA18')
# The selector uses seven series NC paths. K905 is physically sink-only.
for ref,seq in [('K901',['VP_B','VP_A','P6_PASS']),('K902',['VP_C','VP_B','P12_PASS']),
                ('K903',['VP_D','VP_C','PROG13']),('K904',[None,'P9_PASS','VP_D']),
                ('K905',[None,'P15_PASS','GND15_SW']),('K2000',['VP_E','VP_MATRIX','PROG11']),
                ('K2001',['VP_F','VP_E','P14_PASS']),('K2002',['VP_A','VP_F','VP_AUX'])]:
    for pin,net in enumerate(seq,2):
        if net:expect(ref,pin,net)
expect('J2000',1,'VP_AUX')
for ref,pin,data in [('K652',2,'SCI6'),('K652',7,'SCI14'),('K658',7,'PROG11'),('K660',7,'SCI9')]:expect(ref,pin,data)
# K650 takes priority over K652 on both poles. Released contacts feed SCI.
for common,nc,no,obd,line in [(3,2,4,6,'H'),(6,7,5,14,'L')]:
    expect('K650',common,f'OBD{obd}')
    expect('K650',nc,f'/Vehicle networks/O{obd}_C1')
    expect('K652',common,pins['K650',nc])
    for relay,phy,channel in [('K650','U401',1),('K652','U402',2)]:
        sig=f'/Vehicle networks/CAN{channel}_{line}'
        expect(relay,no,sig)
        expect(phy,7 if line=='H' else 6,sig)
import json
routing=json.loads((here/'VCI.kicad_pro').read_text())['net_settings']['netclass_patterns']
assigned={n.get('name'):n.get('class') for n in root.findall('nets/net') if n.get('class')!='Default'}
if assigned!={r['pattern']:r['netclass'] for r in routing}:
    issues.append('Routing class patterns disagree with the KiCad export')
for cls,count in [('USB90',6),('Ethernet100',28),('CAN_FD',8)]:
    if list(assigned.values()).count(cls)!=count:issues.append('Check pair coverage for '+cls)
print('Checked',len(assigned),'routing class assignments')
for j,line in enumerate([9,14]):
    gate=f'G_TX{line}B'
    coil=f'RLY_TX{line}B_N'
    for ref,seq in [(f'Q{2205+j}',[gate,'GND',coil]),(f'D{2208+j}',['SCI_5V_COIL',coil]),(f'R{2232+j}',[f'EXP_TX{line}_SEL',gate])]:
        for i,n in enumerate(seq,1):expect(ref,i,n)
    expect(f'K{2207+j}',8,coil)
    expect(f'K{2201+2*j}',8,f'RLY_TX{line}_N')
from itertools import product
def contact_groups(coils):
    groups=[]
    for relay,on in coils:
        pair={pins[f'K{relay}',p] for p in (3,4 if on else 2)}
        for g in groups.copy():
            if g & pair:
                pair.update(g)
                groups.remove(g)
        groups.append(pair)
    return lambda n:next((g for g in groups if n in g),{n})
destinations=['PROG11','P14_PASS','VP_AUX','P6_PASS','P12_PASS','PROG13','P9_PASS']
for state in product([0,1],repeat=13):
    linked=contact_groups(zip([2000,2001,2002,901,902,903,904,905,662,666,2204,2205,2500],state))
    selected=None if state[12] else next((d for d,on in zip(destinations,state) if on),None)
    if ('VP_PRE' in linked('VPROG'))!=bool(state[12]):issues.append('SCI precharge isolation')
    if linked('VPROG') & set(destinations)!=({selected} if selected else set()):
        issues.append(f'Programming route {state}')
    if linked('VPROG') & {'GND15_SW','P15_PASS','OBD15'}:issues.append(f'Voltage on sink branch {state}')
    if linked('GND15_SW') & {'SCI_RX_BUS','SCI7'}:issues.append('Ground to SCI')
    expected=state[7] and not (state[8] or state[9] or state[10])
    if ('GND15_SW' in linked('OBD15'))!=bool(expected):issues.append(f'Pin 15 path {state}')
print('Checked 8192 programming and pin 15 contact states')
for r in (2200,2201,2202,2203,2204):
    key=str([6,9,12,14,15][r-2200])
    for p,n in enumerate(['P'+key+'_PASS','SCI'+key,'SCI'+key+'_TAP'],2):expect(f'K{r}',p,n)
for state in product([0,1],repeat=7):
    linked=contact_groups(zip([2200,2201,2202,2203,2206,2207,2208],state))
    ports=['SCI6','SCI9','SCI12','SCI14']
    k=2*state[4]+state[5+state[4]]
    if linked('SCI_TX_BUS') & set(ports)!=({ports[k]} if state[k] else set()):issues.append('SCI selection '+str(state))
    for port in ports:
        if linked(port)&(set(ports)-{port}):issues.append('SCI bridge '+str(state))
print('Checked 128 SCI transmit contact states')
for p,n in {135:'CAN2_RX',136:'/Digital core/FDCAN2_TX_OPT'}.items():expect('U101',p,n)
for r,p,n in [('R114',1,'/Digital core/FDCAN2_TX_OPT'),('R114',2,'CAN2_TX'),('U402',1,'CAN2_TX'),('U402',4,'CAN2_RX')]:expect(r,p,n)
for p,q,n in zip([73,74,75,76,2,3,56,57],[110,111,112,113,25,57,56,138],'NSS SCK MISO MOSI RST_N READY IRQ_N BOOT'.split()):
    expect('U101',p,'LINK_'+n)
    expect('U2300',q,'LINK_'+n)
for p,q,n in zip([37,46,47,69,70,73,74,135,26,28,29,41],[24,23,22,21,20,19,18,17,13,12,11,14],'D0 D1 D2 D3 D4 D5 D6 D7 STP DIR NXT CK'.split()):
    expect('U2300',p,'ULPI_'+n)
    expect('U102',q,'ULPI_'+n)
    if len(nets.get('ULPI_'+n,[]))!=2:issues.append('ULPI ownership '+n)
for group,nn in [([1,51,57,62,67,74,79,81,93,99,106,114],'+3V3'),([45,73,88,122],'/T1 switch/+1V1_SW'),([5,6,12,19,25,118],'/T1 switch/+1V1_A'),([2,8,9,15,16,24,115,121],'/T1 switch/+3V3_A'),([96,129],'GND')]:
    for p in group:expect('U1600',p,nn)
for p,n in {87:'T1_CS',89:'SPI_MOSI',90:'SPI_MISO',91:'SPI_SCK',94:'T1_INT',95:'T1_RST_N',104:'T1_MDIO',105:'T1_MDC',55:'T1_RMII_TX_EN',60:'T1_RMII_TXD1',61:'T1_RMII_TXD0',71:'RGM_RX_CTL',72:'RGM_RX_CLK'}.items():expect('U1600',p,n)
for k in range(4):expect('U1600',78-k,'RGM_RXD'+str(k))
for first,ps,prefix,keys in [(1650,[66,65,64,63,68,69],'RGM_','TXD0 TXD1 TXD2 TXD3 TX_CTL TX_CLK'),(1670,[50,49,52,53],'T1_RMII_','RXD0 RXD1 CRS_DV REF_CLK')]:
    for j,(p,k) in enumerate(zip(ps,keys.split())):
        expect(f'R{first+j}',1,pins['U1600',p])
        expect(f'R{first+j}',2,prefix+k)
expect('R1698',1,'GND')
for pin,net in {10:'T1_SEL',11:'MUX_OFF',12:'T1_CS',101:'T1_INT',58:'SCI_INT_N',59:'PWR_INT_N',42:'PROG_INT_N',14:'T1_MDC',15:'T1_MDIO',
                18:'T1_RST_N',19:'GB_MDC',20:'GB_MDIO',21:'GB_RST_N',22:'GB_INT_N',
                141:'MCU_OFF'}.items():expect('U101',pin,net)
if any('XL_' in n or 'CANXL' in n for n in nets):issues.append('Retired network still present')
for u in ['U710','U711']:
    expect(u,5,'GND')
    if not pins[u,14].startswith('unconnected-'):issues.append(u+' spare output')
for u,p,r,bias in [(109,13,108,'+3V3'),(703,7,451,'+3V3'),(700,8,453,'+3V3'),(700,9,762,'GND'),(701,8,724,'GND'),(701,17,732,'GND')]:
    sig=pins[f'U{u}',p]
    if nets[sig]!={(f'U{u}',p),(f'R{r}',2 if bias=='+3V3' else 1)}:issues.append(sig+' spare bias')
    expect(f'R{r}',1 if bias=='+3V3' else 2,bias)
for p,n in [(1,'GB_MDC'),(2,'GB_INT_N'),(3,'GB_RST_N'),(7,'GB_AVDD'),(8,'GB_AVDD'),(9,'GB_CORE'),(11,'GB_AVDD'),(12,'TRD_P'),(13,'TRD_N'),(15,'PHY_RGM_RX_CTL'),(21,'GB_CORE'),(22,'GB_IO'),(34,'GB_IO'),(36,'GB_MDIO'),(37,'GND'),(27,'PHY_RGM_RX_CLK'),(28,'RGM_TX_CLK'),(29,'RGM_TX_CTL')]:
    expect('U1800',p,n)
for i in range(4):
    expect('U1800',33-i,'RGM_TXD'+str(i))
    expect('U1800',26-i,'PHY_RGM_RXD'+str(i))
for i,n in enumerate(['RGM_RXD0','RGM_RXD1','RGM_RXD2','RGM_RXD3','RGM_RX_CLK','RGM_RX_CTL']):
    expect(f'R{1820+i}',1,'PHY_'+n)
    expect(f'R{1820+i}',2,n)
expect('R1805',1,'PHY_RGM_RXD2')
expect('R1806',1,'PHY_RGM_RXD1')
if root.find("components/comp[@ref='R1719']/property[@name='dnp']") is None:issues.append('REFCLKO load')
for i,(src,dst) in enumerate([('+3V3','GB_IO'),('+3V3','GB_AVDD'),('GB_1V','GB_CORE')]):
    expect(f'FB{1800+i}',1,src)
    expect(f'FB{1800+i}',2,dst)
for i,signals in enumerate([['REF_CLK','RXD0','RXD1','CRS_DV'],['TX_EN','TXD0','TXD1']]):
    for k,seq in zip(signals,[(4,2,3),(7,5,6),(9,11,10),(12,14,13)]):
        for p,prefix in zip(seq,['MAC_','TXPHY_','T1_RMII_']):
            n=prefix+k
            expect(f'U{1900+i}',p,n)
            if len(nets.get(n,[]))<2:issues.append('Missing RMII endpoint '+n)
for i,group in enumerate(['CAN2_3_11 CAN2_6_14','CAN3_12_13 CAN3_1_9','CAN4_3_11 CAN4_12_13','FT_3_11 FT_12_13 FT_1_9','K_OBD7 K_OBD8 K_OBD12 K_OBD13','LIN_OBD7 LIN_OBD15 LIN_OBD8','SW_OBD1 SW_OBD3']):
    ref=f'U{2100+i}'
    expect(ref,4,'ROUTE_OFF')
    expect(ref,6,'PWR_3V3_RST_N')
    for key,addr,out in zip(group.split(),[1,2,3,5],[14,13,12,11]):
        expect(ref,addr,'IN_'+key)
        expect(ref,out,'DRV_'+key)
        if len(nets.get('DRV_'+key,[]))!=2:issues.append('Driver path '+key)
for ref,values in {
    'U1400':['TRIP_REF0','GND','TRIP_IN0','LIMIT_OK','+3V3'],
    'U1401':['TRIP_REF1','GND','TRIP_IN1','LIMIT_OK','+3V3'],
    'U1402':['LIMIT_OK','HOST_OK','GND','CLR_N','+3V3'],
    'U1403':['ARM_REQ','+3V3',None,'GND','PERMIT','CLR_N','+3V3','+3V3'],
    'U1404':['PERMIT','ARM_REQ','GND','PROG_ARM','+3V3'],
    'J102':['SVC_TXP','SVC_TXN','SVC_RXP','SVC_RXN','SVC_ACT','GND']
}.items():
    for pin,net in enumerate(values,1):
        if net:expect(ref,pin,net)
for pin,net in [(4,'ETH_ACT_EN'),(14,'DOIP_REQ'),(15,'DOIP_OPT')]:expect('U109',pin,net)
for i,p in enumerate([3,1,12,8]):
    ref='K'+str(1200+i)
    expect(ref,3,'OBD'+str(p))
    expect(ref,2,'ROUTE'+str(p))
    if i<3:
        q=[11,9,13][i]
        expect(ref,6,'OBD'+str(q))
        expect(ref,7,'ROUTE'+str(q))
        for pin,pol in [(4,'P'),(5,'N')]:
            net='/DoIP routing/DOIP_V_'+('RX' if i<2 else 'TX')+pol
            expect(ref,pin,net)
            expect('K1204' if i<2 else 'K1205',pin,net)
for ref,key in [('K1204','TX'),('K1205','RX')]:
    for com,nc,suffix in [(3,2,'P'),(6,7,'N')]:
        expect(ref,com,'ETH_'+key+suffix)
        expect(ref,nc,'SVC_'+key+suffix)
for pin,jack,key in [(1,1,'TXP'),(2,2,'TXN'),(3,3,'RXP'),(4,6,'RXN'),(6,'SH','SHIELD')]:
    for ref,num in [('J1300',pin),('J1301',jack)]:
        expect(ref,num,'/Optional cable/CABLE_'+key)
# SCI pulse branch and switch-off defaults
for r,seq in {
    'K2500':['+5V','VP_MATRIX','VPROG','VP_PRE','VPROG_HW_EN','FLASH_FB',None,'FLASH_COIL'],
    'Q2501':['FLASH_G','VP_PRE','FLASH_S'],'Q2502':['FLASH_G','SCI_TX_BUS','FLASH_S'],
    'Q2503':['FLASH_GATE_EN','GND','FLASH_D'],
    'U2204':['SCI_BLOCK','ROUTE_OFF','GND','SCI_INHIBIT','+3V3'],
    'U2203':['SCI_TX_INV','SCI_DRIVE_OK','GND','SCI_DRV_EN','+3V3'],
    'U2003':['+5V','REF1250','SHUNT_N'],'R1406':['OV_REF','TRIP_REF1'],
    'D2400':['SVC_TXP','SVC_TXN','GND'],'D2401':['SVC_RXP','SVC_RXN','GND'],
}.items():
    for p,n in enumerate(seq,1):
        if n:expect(r,p,n)
for p,n in [(34,'FLASH_MODE'),(40,'FLASH_FB'),(100,'FLASH_REQ')]:expect('U101',p,n)
for p in [21,2,3]:expect('U2200',p,'+3V3')
for state in product([False,True],repeat=9):
    values=dict(zip('FLASH_MODE FLASH_FB PROG_ARM EXP_SCI_EN FLASH_REQ SCI_TX TX_DELAY ROUTE_OFF SCI_OK'.split(),state))
    for j in range(10):
        if j==3:values['SCI_ARMED']=state[8] and state[3] and not (values['SCI_BLOCK'] or state[7])
        ref='U'+str(2500+j)
        b=values[pins[ref,2]]
        if j in [1,6]:out=not b
        elif j==7:out=b
        else:out=values[pins[ref,1]] and b
        values[pins[ref,4]]=out
    if values['FLASH_GATE_EN']!=(all(state[k] for k in [0,1,3,4,5,8]) and not state[7]):issues.append('Pulse permission '+str(state))
    if values['FLASH_GATE_EN'] and values['SCI_DRIVE_OK']:issues.append('Driver collision '+str(state))
    if values['SCI_BLOCK']!=(state[2] and not(state[0] and state[1])):issues.append('SCI inhibit '+str(state))
print('Checked 512 pulse logic input combinations')
for r in [401,402,426,436,*range(650,657),*range(658,673),*range(1200,1206)]:expect('K'+str(r),1,'BUS_COILS')
for r in range(710,714):expect('U'+str(r),10,'BUS_COILS')
for r in range(1200,1206):expect('D'+str(r),1,'BUS_COILS')
for r,seq in {
    'J2600':['OBD_SHDN_N','GND','AUX_SHDN_N','GND'],
    'U2600':['PWR_3V3_RST_N','USB_ISO_PGOOD','GND','HOST_OK','+3V3'],
    'U2601':[None,'MCU_OFF','GND','RUN_REQ','+3V3'],
    'U2602':['RUN_REQ','ROUTE_Q','GND','RUN_OK','+3V3'],
    'U2603':[None,'RUN_OK','GND','ROUTE_OFF','+3V3'],
    'U2605':['DOIP_REQ','RUN_OK','GND','DOIP_EN','+3V3'],
    'U2606':['RUN_REQ','+3V3',None,'GND','ROUTE_Q','HOST_OK','+3V3','+3V3'],
    'Q2600':['RUN_OK','GND','COIL_GATE'],'Q2601':['COIL_GATE','+5V','BUS_COILS']
}.items():
    for p,n in enumerate(seq,1):
        if n:expect(r,p,n)
import csv
with (here/'audit/MCU.csv').open() as f:
    irq=set()
    records=list(csv.DictReader(f))
    if len(records)!=288:issues.append('Incomplete MCU map')
    for row in records:
        ref,p=row['Ref'],int(row['Pin'])
        if row['Net']=='NC':
            if not pins.get((ref,p),'').startswith('unconnected'):issues.append(f'{ref}.{p} no longer unused')
        else:expect(ref,p,row['Net'])
        if row['Interrupt']:
            if (ref,row['Interrupt']) in irq:issues.append('Duplicate EXTI '+row['Interrupt'])
            irq.add((ref,row['Interrupt']))
with (here/'audit/H600.csv').open() as f:
    rows=list(csv.DictReader(f))
    if len(rows)!=16:issues.append('Harness incomplete')
    for i,row in enumerate(rows,1):
        if any(int(row[key])!=i for key in ['J1962','43025 cavity','J600']):issues.append('Harness mismatch')
        expect('J600',i,row['Net'])
for ref,seq in {
 'D801':['OBD_TVS','GND'],'D802':['AUX_TVS','GND'],
 'D2800':['OBD_TVS','OBD_FUSED','OBD_TVS'],'D2801':['AUX_TVS','AUX_FUSED','AUX_TVS'],
 'D2802':['OBD_FUSED','GND'],'D2803':['AUX_FUSED','GND'],
 'U2800':['GND','VBAT_SW','VBAT_SW','LEG_RON','LEG_FB','LEG_PG','LEG_BST','LEG_SW','GND'],
 'L2800':['LEG_SW','LEG_12V'],'C2806':['LEG_BST','LEG_SW'],'R2801':['LEG_12V','LEG_FB'],
 'R2802':['LEG_FB','GND'],'R2803':['LEG_SW','LEG_AC'],'C2804':['LEG_AC','LEG_12V'],'C2805':['LEG_AC','LEG_FB'],
 'U2700':['USB_VBUS_ISO','USB_GND_ISO','USB_VBUS_ISO',None,'HOST_3V3'],
 'U2510':['SCI_ALLOW','+3V3',None,'GND','SCI_OK','SCI_CLR_N','+3V3','+3V3'],
 'U2511':['SCI_OK','SCI_ALLOW','GND','SCI_ARMED','+3V3'],
 'U2209':['SCI_RX_RAW','SCI_RX_REF','SCI_RX_DIV','GND','SCI_LIMIT','SCI_SENSE','SCI_OC_N','+3V3'],
 'R2508':['SCI_SENSE','GND'],'R2509':['+3V3','SCI_LIMIT'],'R2510':['SCI_LIMIT','GND'],
 'R2511':['+3V3','SCI_OC_N'],'Q2200':['SCI_DRV_G','SCI_SENSE','SCI_TX_DRAIN'],
 'FL1600':['/T1 switch/MID_T1P','/T1 switch/MID_T1N','/T1 switch/T1N_CONN','/T1 switch/T1P_CONN'],
 'D1601':['GND','/T1 switch/SW_LED1_A'],
 'U1601':['/T1 switch/SW_1V1_EN','GND',None,'+3V3','/T1 switch/SW_1V1_FB'],
 'U1801':['GND','+5V','+5V','GND','GB_FB','GB_1V','GB_SW'],
 'U911':['DAC_VOUT','GND','+3V3','I2C_SDA','I2C_SCL','GND'],
 'U2901':['HOST_OK','SCI_OC_N','GND','SCI_CLR_N','+3V3'],
 'U2902':[None,'PWM_SEL','GND','PWM_NOT','+3V3'],
 'U2903':[None,'VPW_SEL','GND','VPW_NOT','+3V3'],
 'U2904':['PWM_NOT','VPW_SEL','GND','VPW_ONLY','+3V3'],
 'U2905':['VPW_NOT','PWM_SEL','GND','PWM_ONLY','+3V3'],
 'U2906':['PWM_ONLY','PWM_OK','GND','PWM_SAFE','+3V3'],
 'U2907':['PWM_LIMIT','GND','PWM_SENSE','PWM_OC_N','+3V3'],
 'U2908':['HOST_OK','PWM_OC_N','GND','PWM_CLR_N','+3V3'],
 'U2909':['RUN_OK','+3V3',None,'GND','PWM_OK','PWM_CLR_N','+3V3','+3V3'],
 'L1800':['AC_P','AC_N','MDI_N','MDI_P'],
 'U922':['VPROG_SHUNT','VPROG_SHUNT','EFUSE_UVLO',None,'EFUSE_OVP','EFUSE_MODE','VPROG_HW_EN','EFUSE_RTN','GND','EFUSE_IMON','EFUSE_ILIM','EFUSE_DVDT',None,'STAT_EFUSE_FLT_N','VPROG','VPROG','EFUSE_RTN']
}.items():
    for p,n in enumerate(seq,1):
        if n:expect(ref,p,n)
for r,p in [(500,7),(501,7),(515,7),(525,5),(535,14),(555,8),(556,1)]:expect('U'+str(r),p,'LEG_12V')
for ref,num,n in [('U921',9,'SHUNT_N'),('U921',10,'SHUNT_P'),('R940',1,'SHUNT_P'),('R939',2,'SHUNT_N')]:expect(ref,num,n)
for r in [505,506,517]:expect('D'+str(r),1,'LEG_12V')
print('Checked 288 MCU pins,',len(irq),'interrupt assignments and 16 harness positions')
for ref,p,n in [('U920',8,'VPROG_RAW'),('U2900',2,'OV_REF'),('K663',5,'PIN10_PWM'),('K2900',3,'PIN10_PWM'),('K2900',4,'PWM_NEG'),('R1901',2,'+3V3'),('R1691',1,'GND')]:
    expect(ref,p,n)
if nets.get('EFUSE_RTN')!={('U922',8),('U922',17),('C925',2)}|{('R'+str(r),2) for r in range(932,936)}:
    issues.append('eFuse return isolation')
for pwm,vpw,ok in product([False,True],repeat=3):
    signals={'PWM_SEL':pwm,'VPW_SEL':vpw,'PWM_OK':ok}
    for i in range(2902,2907):
        u='U'+str(i)
        b=signals[pins[u,2]]
        signals[pins[u,4]]=not b if i<2904 else b and signals[pins[u,1]]
    if (signals['PWM_SAFE'],signals['VPW_ONLY'])!=(pwm and ok and not vpw,vpw and not pwm):
        issues.append('J1850 mutual exclusion')
import re,os
footprints=Path(os.environ.get('KICAD10_FOOTPRINT_DIR','/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'))
for c in parts:
    ref=c.get('ref')
    if c.find('sheetpath').get('names')=='/Optional cable/':continue
    fp=c.findtext('footprint','')
    if ':' not in fp:
        issues.append('No package '+ref)
        continue
    lib,name=fp.split(':')
    file=(here if lib=='VCI' else footprints)/(lib+'.pretty')/(name+'.kicad_mod')
    if not file.is_file():
        issues.append('Missing footprint '+fp)
        continue
    pads=set(re.findall(r'\(pad\s+"([^"]+)"',file.read_text()))
    used={str(p) for r,p in pins if r==ref}
    allowed={'T101':{'4','5','12','13'},'D2207':{'2'}}.get(ref,set())|{'MP'}
    if used-pads or pads-used-allowed:issues.append(f'{ref} {fp} missing pads {used-pads} unused pads {pads-used}')
print('ERC categories',Counter(l.split(']')[0][1:] for l in erc.splitlines() if l.startswith('[')))
print('Connectivity failures',len(issues))
for issue in issues:print(issue)
if issues or any(l.startswith('[') for l in erc.splitlines()):raise SystemExit(1)

# Optional design-review ledger. Retain the exact pin-to-net map for every part.
import sys,csv
if '--inventory' in sys.argv:
    sources={}
    for file in ('Active.csv','Passives.csv'):
        with (here/'audit'/file).open(newline='') as stream:
            for row in csv.DictReader(stream):
                sources[(row['Value'],row['Footprint'])]=row['Source']
    with (here/'audit/Components.csv').open('w',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['Reference','Sheet','Value','Footprint','Manufacturer','MPN','DNP','Pad number check','Review reference','Outstanding','Pin assignments'])
        for c in parts:
            ref=c.get('ref')
            value=c.findtext('value')
            sheet=c.find('sheetpath').get('names')
            fp=c.findtext('footprint','')
            source=sources.get((value,fp),'')
            mfr=c.findtext("fields/field[@name='Manufacturer']",'')
            mpn=c.findtext("fields/field[@name='MPN']",'')
            task={'U':'Pin function, limits, startup, timing and thermal','R':'Tolerance, continuous and pulse rating','C':'DC bias, ESR, temperature and voltage','K':'Coil pickup, release and contact ratings','D':'Polarity, leakage, surge and clamping','Q':'Gate drive, SOA and dissipation','L':'Winding, saturation, loss and footprint'}.get(ref[0],'Dimensions, ratings and mating')
            mapping=' | '.join(f'{p}={net}' for (r,p),net in pins.items() if r==ref)
            out.writerow([ref,sheet,value,fp,mfr,mpn,int(c.find("property[@name='dnp']") is not None),
                          'Off board' if sheet=='/Optional cable/' else 'Pass with documented exceptions' if ref in ('T101','D2207') else 'Pass',source,task,mapping])
