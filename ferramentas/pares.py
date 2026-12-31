# Todos os pares (fonte JP/EN, PT, origem) de falas, .sx, listas e extras
import io,glob,os
def pares():
    un=lambda s:s.replace('\\n','\n')
    R=[]
    for f in glob.glob('texto/falas/*.tsv'):
        g=os.path.basename(f); F=[l.split('\t') for l in io.open(f,encoding='utf-8').read().split('\n') if l]
        for l in io.open('texto/pt/'+g,encoding='utf-8').read().split('\n'):
            if l: i,t=l.split('\t',1); R.append((F[int(i)][1],t,F[int(i)][2],'falas/'+g+':'+i))
    for f in glob.glob('texto/sx/*.tsv'):
        g=os.path.basename(f); F=[l.split('\t') for l in io.open(f,encoding='utf-8').read().split('\n') if l]
        p='texto/pt_sx/'+g
        if not os.path.exists(p): continue
        for l in io.open(p,encoding='utf-8').read().split('\n'):
            if l.strip(): i,t=l.split('\t',1); R.append((F[int(i)][1],t,F[int(i)][2],'sx/'+g+':'+i))
    for f in glob.glob('texto/pt_listas/*.tsv'):
        g=os.path.basename(f)
        if g.startswith('_'): continue
        E={}
        for l in io.open('texto/listas/'+g,encoding='utf-8').read().split('\n'):
            if l: k,j,e=l.split('\t'); E.setdefault(j,e)
        for l in io.open(f,encoding='utf-8').read().split('\n'):
            if l: s,t=l.split('\t',1); R.append((s,t,E.get(s,s[3:] if s.startswith('EN:') else ''),'listas/'+g))
    for f in glob.glob('texto/pt_extra/*.tsv'):
        for l in io.open(f,encoding='utf-8').read().split('\n'):
            if l: i,t=l.split('\t',1); R.append(('',t,'','extra/'+os.path.basename(f)+':'+i))
    return R
