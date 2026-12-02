import json,sys,os
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
st=[c['v'] for c in json.load(open(os.path.join(ROOT,'build','strings.json')))]
m=json.load(open(os.path.join(ROOT,'src','en','map.json')));al=set(json.load(open(os.path.join(ROOT,'src','en','allow.json'))))
new=sorted(set(v for v in st if v not in m and v not in al))
if new:
    print('NON TRADOTTI:',len(new))
    for v in new: print(' -',v[:100])
    sys.exit(1)
print('traduzione completa')
