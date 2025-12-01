import os,sys
def main():
    try:
        from transformers import AutoTokenizer,AutoModelForCausalLM,Trainer,TrainingArguments,DataCollatorForLanguageModeling
        from datasets import load_dataset
        from peft import LoraConfig, get_peft_model, TaskType
    except Exception as e:
        print('missing_deps',str(e));
        print('install needed: transformers datasets peft torch');
        sys.exit(2)
    base=sys.argv[1] if len(sys.argv)>1 else 'data/models/base'
    data=sys.argv[2] if len(sys.argv)>2 else 'data/models/datasets/strudel_corpus.txt'
    out=sys.argv[3] if len(sys.argv)>3 else 'data/models/strudel_lora'
    steps=int(sys.argv[4]) if len(sys.argv)>4 else 500
    maxlen=int(sys.argv[5]) if len(sys.argv)>5 else 512
    os.makedirs(out,exist_ok=True)
    tok=AutoTokenizer.from_pretrained(base,use_fast=True)
    if tok.pad_token is None: tok.pad_token=tok.eos_token
    ds=load_dataset('text',data_files={'train':data})
    def tokf(ex):
        return tok(ex['text'],truncation=True,max_length=maxlen)
    ds=ds.map(tokf,batched=True,remove_columns=['text'])
    model=AutoModelForCausalLM.from_pretrained(base)
    lora=LoraConfig(task_type=TaskType.CAUSAL_LM,r=8,lora_alpha=16,lora_dropout=0.05,target_modules=['q_proj','k_proj','v_proj','o_proj'])
    model=get_peft_model(model,lora)
    coll=DataCollatorForLanguageModeling(tok,mlm=False)
    args=TrainingArguments(output_dir=out,per_device_train_batch_size=1,gradient_accumulation_steps=8,learning_rate=2e-4,num_train_epochs=1.0,max_steps=steps,logging_steps=20,save_steps=200,save_total_limit=2,fp16=False,bf16=False)
    tr=Trainer(model=model,args=args,train_dataset=ds['train'],data_collator=coll)
    tr.train()
    model.save_pretrained(out)
    tok.save_pretrained(out)
    with open(os.path.join(out,'adapter.meta'),'w') as f:
        f.write('base='+base+'\n')
        f.write('dataset='+data+'\n')
        f.write('steps='+str(steps)+'\n')
        f.write('maxlen='+str(maxlen)+'\n')
    print('done',out)

if __name__=='__main__':
    main()

