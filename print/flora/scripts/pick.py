import json, re, sys
R='/tmp/claude-0/s/247121058610/scratchpad/plants'
cat=[]
for k in ['folio','herbal','east','ornament']:
    try: cat+=json.load(open(f'{R}/cat/{k}.json'))
    except FileNotFoundError: pass
TIERS={'C':r'Hortus Floridus|de Passe','MR':r'Shakespeare','GR':r'Verneuil, Étude|Étude de la plante','UR':r'Hiroshige','SR':r'Fleurs anim'}
signs=['aries','taurus','gemini','cancer','leo','virgo','libra','scorpio','sagittarius','capricorn','aquarius','pisces']
for t,pat in TIERS.items():
    print('=====',t,pat)
    pool=[e for e in cat if re.search(pat,e['series'])]
    for s in signs:
        c=[e for e in pool if s in (e.get('signs') or [])]
        print(f"  {s:12}", ' | '.join(f"{e['id'].split('-',1)[1][:28]}:{e['plant'][:18]}" for e in c[:7]))
