import os,re,sys,json

def read_text(path):
    try:
        with open(path,'r',encoding='utf-8',errors='ignore') as f:
            return f.read()
    except:
        return ''

def strip_html(s):
    return re.sub(r'<[^>]+>','\n',s)

def extract_blocks(text):
    lines=[l.strip() for l in text.splitlines()]
    buf=[]; out=[]
    def flush():
        if buf:
            blk='\n'.join(buf).strip()
            if len(blk)>=8: out.append(blk)
            buf.clear()
    for l in lines:
        if re.search(r"\.s\(\'|\.s\(\"|\'\w+\d|\[[^\]]+\]|\.struct\(|\.fast\(|\.slow\(|\.gain\(",l):
            buf.append(l)
        else:
            flush()
    flush()
    return out

def load_registry(path='data/processed/indexes/strudel_functions.json'):
    try:
        with open(path,'r',encoding='utf-8') as f:
            j=json.load(f)
        return set((j.get('functions') or {}).keys())
    except:
        return None

def strip_strings(s):
    return re.sub(r"(['\"]).*?\1","",s)

def calls_in_line(line):
    s=strip_strings(line)
    names=set()
    for m in re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\s*\(",s): names.add(m)
    for m in re.findall(r"\.([A-Za-z_][A-Za-z0-9_]*)\s*\(",s): names.add(m)
    return names

def main():
    root=sys.argv[1] if len(sys.argv)>1 else 'data/raw/strudel_docs'
    outp=sys.argv[2] if len(sys.argv)>2 else 'data/models/datasets/strudel_corpus.txt'
    reg=load_registry()
    os.makedirs(os.path.dirname(outp),exist_ok=True)
    acc=[]
    for dirpath,_,files in os.walk(root):
        for fn in files:
            if not (fn.endswith('.txt') or fn.endswith('.html')): continue
            p=os.path.join(dirpath,fn)
            raw=read_text(p)
            txt=strip_html(raw) if fn.endswith('.html') else raw
            blks=extract_blocks(txt)
            for b in blks:
                if reg:
                    cs=set()
                    for ln in b.splitlines():
                        cs |= calls_in_line(ln)
                    if any((c in reg) for c in cs):
                        acc.append(b)
                else:
                    acc.append(b)
    uniq=[]; seen=set()
    for b in acc:
        k=b.strip()
        if k not in seen:
            seen.add(k); uniq.append(k)
    with open(outp,'w',encoding='utf-8') as f:
        for b in uniq:
            f.write(b.replace('\r','').strip()+"\n")
    meta={'count':len(uniq),'source':root}
    with open(outp+'.json','w',encoding='utf-8') as f:
        json.dump(meta,f)

if __name__=='__main__':
    main()
