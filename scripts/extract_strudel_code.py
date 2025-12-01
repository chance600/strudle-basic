import os,sys,json,re
from bs4 import BeautifulSoup

def read_text(path):
    try:
        with open(path,'r',encoding='utf-8',errors='ignore') as f:
            return f.read()
    except:
        return ''

def extract_from_html(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    # The code is in .cm-content
    # Inside .cm-content, there are .cm-line divs
    content_div = soup.find('div', class_='cm-content')
    if not content_div:
        return []
    
    lines = []
    for line_div in content_div.find_all('div', class_='cm-line'):
        lines.append(line_div.get_text())
    
    code = '\n'.join(lines).strip()
    if code:
        return [code]
    return []

def load_registry(path='data/processed/indexes/strudel_functions.json'):
    try:
        with open(path,'r',encoding='utf-8') as f:
            j=json.load(f)
        # The registry keys are function names
        return set((j.get('functions') or {}).keys())
    except:
        return None

def main():
    root=sys.argv[1] if len(sys.argv)>1 else 'data/raw/strudel_docs'
    outp=sys.argv[2] if len(sys.argv)>2 else 'data/models/datasets/strudel_corpus.txt'
    
    # Install bs4 if missing (though we checked)
    try:
        import bs4
    except ImportError:
        print("bs4 not found, please install beautifulsoup4")
        sys.exit(1)

    reg=load_registry()
    os.makedirs(os.path.dirname(outp),exist_ok=True)
    
    acc=[]
    for dirpath,_,files in os.walk(root):
        for fn in files:
            if fn.endswith('.html'):
                p=os.path.join(dirpath,fn)
                raw=read_text(p)
                blocks=extract_from_html(raw)
                for b in blocks:
                    # Filter out minified JS or empty blocks
                    if len(b) > 2000 and 'function' in b and 'var' in b: # Heuristic for minified JS
                        continue
                    if len(b) < 10:
                        continue
                        
                    acc.append(b)
    
    uniq=[]; seen=set()
    for b in acc:
        k=b.strip()
        if k not in seen:
            seen.add(k); uniq.append(k)
            
    with open(outp,'w',encoding='utf-8') as f:
        for b in uniq:
            f.write(b.replace('\r','').strip()+"\n\n") # Add extra newline between blocks
            
    meta={'count':len(uniq),'source':root}
    with open(outp+'.json','w',encoding='utf-8') as f:
        json.dump(meta,f)
    print(f"Extracted {len(uniq)} blocks to {outp}")

if __name__=='__main__':
    main()
