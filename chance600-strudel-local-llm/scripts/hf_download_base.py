import os,sys
from getpass import getpass
def main():
    try:
        from huggingface_hub import snapshot_download
    except Exception as e:
        print('missing_deps',str(e)); sys.exit(2)
    token=os.environ.get('HUGGINGFACE_HUB_TOKEN')
    if not token:
        token=getpass('HF token: ')
        os.environ['HUGGINGFACE_HUB_TOKEN']=token
    model=os.environ.get('HF_MODEL','mistralai/Mistral-7B-Instruct-v0.2')
    local_dir=sys.argv[1] if len(sys.argv)>1 else 'data/models/base'
    os.environ['HF_HOME']='./data/models'
    snapshot_download(model,local_dir=local_dir,local_dir_use_symlinks=False)
    print('download_ok')
if __name__=='__main__':
    main()
