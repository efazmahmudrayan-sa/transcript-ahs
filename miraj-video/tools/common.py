import yaml,pathlib
def load():
    D=yaml.safe_load(open(pathlib.Path(__file__).parent.parent/'data/video.yaml'))
    for p in D['parts']:
        for s in p['scenes']:
            s['subs']=[[x.strip() for x in l.split(' | ')] for l in s['lines'].strip().split('\n')]; assert all(len(x)==2 for x in s['subs']),s
            s['say']=' '.join(x[0] for x in s['subs'])
    return D
