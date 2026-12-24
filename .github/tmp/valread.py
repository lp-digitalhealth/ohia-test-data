import json,sys,re,collections
d=json.load(open(sys.argv[1])); b=sys.argv[2:]
for e in d['entry']:
    o=e['resource']; f=[x.get('valueString') for x in o.get('extension',[])]
    c=collections.Counter(i['severity'] for i in o.get('issue',[])); print(f,dict(c))
g=collections.OrderedDict()
for e in d['entry']:
    o=e['resource']; f=str([x.get('valueString') for x in o.get('extension',[])])
    if 'broken' in f: continue
    for i in o.get('issue',[]):
        if i['severity'] not in('error','fatal'): continue
        t=(i.get('details')or{}).get('text') or i.get('diagnostics'); x=(i.get('expression')or['?'])[0]
        m=re.search(r'/\*([^*]*)\*/',x); k=(m.group(1) if m else '?')+x.split('*/')[-1]
        g.setdefault((k,t[:330]),set()).add(re.sub(r'.*/','',f)[:18])
print(len(g))
for (k,t),v in g.items(): print('-',k,'|',t,'|',len(v))
