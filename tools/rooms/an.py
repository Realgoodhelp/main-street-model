import json,re
s=open('main-street-model/index.html').read()
def J(k):
    i=re.search(r'const '+k+r'\s*=\s*',s).end(); return json.JSONDecoder().raw_decode(s[i:])[0]
M=J('M'); I=J('INTERIOR')
