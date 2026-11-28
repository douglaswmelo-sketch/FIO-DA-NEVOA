import re,sys
sys.path.insert(0,'.')
def funcs(src):
    return re.findall(r'(?ms)^Function (\S+_SpeakBTN)\n(.*?)(?=^#HW new|\Z)',src)
for f in sys.argv[1:]:
    s=open(f'fields/{f}.txt',encoding='utf-8').read()
    for name,body in funcs(s):
        lines=[l for l in body.splitlines() if re.search(r'ScenarioCounter|Window(Sync|Async)|IsInParty|VARL?_Gen|AddItem|else|^\s*}',l)]
        # compress
        out=[]
        for l in lines:
            l=l.rstrip()
            if re.search(r'Window',l):
                m=re.search(r'Window\w*\(.*?(\d+) \) // "(.*)"',l)
                if m: l=re.sub(r'Window.*',f'TXT {m.group(1)}: {m.group(2)[:70]}',l)
            out.append(l)
        print(f'== {f} {name}'); print('\n'.join(out[:40]))
