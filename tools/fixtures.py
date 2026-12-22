# Writes the made-up price and flow files that t17 imports (/tmp/px.csv, /tmp/fl.csv). Same content every time.
import random,datetime
r=random.Random(7);d=datetime.date(2026,1,5);c=20000.0;P=['date,open,high,low,close,volume'];F=['date,foreign,trust,dealer']
while len(P)<=160:
    if d.weekday()<5:
        o=c;c=round(c*(1+r.gauss(0.0003,0.011)),2)
        P.append(f'{d},{o},{round(max(o,c)*1.003,2)},{round(min(o,c)*0.997,2)},{c},{r.randint(200000,400000)}')
        F.append(f'{d},{r.randint(-200,200)/10},{r.randint(-50,50)/10},{r.randint(-60,60)/10}')
    d+=datetime.timedelta(1)
open('/tmp/px.csv','w').write('\n'.join(P)+'\n');open('/tmp/fl.csv','w').write('\n'.join(F)+'\n')
