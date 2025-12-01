import os,sys,json,threading
from http.server import BaseHTTPRequestHandler,HTTPServer

MODEL=None; TOK=None

def cors(h):
    h.send_header('Access-Control-Allow-Origin','http://localhost:8000')
    h.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS')
    h.send_header('Access-Control-Allow-Headers','Content-Type')

class H(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(204); cors(self); self.end_headers()
    def do_GET(self):
        if self.path.startswith('/api/tags'):
            self.send_response(200); cors(self); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(json.dumps({'models':[{'name':'local-lora'}]}).encode('utf-8'))
        else:
            self.send_response(404); cors(self); self.end_headers()
    def do_POST(self):
        if self.path.startswith('/api/generate'):
            ln=int(self.headers.get('Content-Length','0')); body=self.rfile.read(ln) if ln>0 else b'{}'
            try:
                req=json.loads(body.decode('utf-8'))
                prompt=req.get('prompt','')
                max_new=req.get('options',{}).get('num_predict',128)
                text=generate(prompt,max_new)
                self.send_response(200); cors(self); self.send_header('Content-Type','application/json'); self.end_headers()
                self.wfile.write(json.dumps({'response':text}).encode('utf-8'))
            except Exception as e:
                self.send_response(500); cors(self); self.send_header('Content-Type','application/json'); self.end_headers()
                self.wfile.write(json.dumps({'error':str(e)}).encode('utf-8'))
        else:
            self.send_response(404); cors(self); self.end_headers()

def generate(prompt,max_new):
    global MODEL,TOK
    import torch
    ids= TOK(prompt,return_tensors='pt').input_ids
    with torch.no_grad():
        out=MODEL.generate(input_ids=ids,max_new_tokens=int(max_new),do_sample=True,top_k=50,top_p=0.95,temperature=0.8)
    txt= TOK.decode(out[0],skip_special_tokens=True)
    if '\nOutput:' in prompt:
        idx=txt.find('Output:')
        return txt[idx+7:].strip() if idx>=0 else txt
    return txt

def main():
    base=sys.argv[1] if len(sys.argv)>1 else 'data/models/base'
    adap=sys.argv[2] if len(sys.argv)>2 else 'data/models/strudel_lora'
    port=int(sys.argv[3]) if len(sys.argv)>3 else 11534
    try:
        from transformers import AutoTokenizer,AutoModelForCausalLM
        from peft import PeftModel
    except Exception as e:
        print('missing_deps',str(e)); sys.exit(2)
    global TOK,MODEL
    TOK=AutoTokenizer.from_pretrained(base,use_fast=True)
    if TOK.pad_token is None: TOK.pad_token= TOK.eos_token
    base_model=AutoModelForCausalLM.from_pretrained(base)
    MODEL=PeftModel.from_pretrained(base_model,adap)
    MODEL.eval()
    httpd=HTTPServer(('',port),H)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__=='__main__':
    main()

