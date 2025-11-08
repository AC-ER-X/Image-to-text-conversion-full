import os, requests
from colorama import Fore, Style, init
from datetime import datetime
init(autoreset=True)

HUGGINGFACE_API_TOKEN = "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"
IMAGE_CAPTION_MODEL = "nlpconnect/vit-gpt2-image-captioning"
TEXT_MODEL = "gpt2"
HEADERS = {"Authorization": f"Bearer {HUGGINGFACE_API_TOKEN}"}

def truncate_text(t,n): 
    w=t.split()
    return " ".join(w[:n])+"..." if len(w)>n else t

def save_output(t,f):
    try:
        with open(f,"a",encoding="utf-8") as x:
            x.write(f"\n--- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---\n{t}\n")
        print(Fore.GREEN+f"Saved to {f}")
    except Exception as e:
        print(Fore.RED+f"Error saving: {e}")

def generate_caption(p):
    try:
        with open(p,"rb") as f: d=f.read()
        print(Fore.CYAN+"Generating caption...")
        r=requests.post(f"https://api-inference.huggingface.co/models/{IMAGE_CAPTION_MODEL}",headers=HEADERS,data=d,timeout=60)
        r.raise_for_status()
        j=r.json()
        if isinstance(j,list) and len(j)>0 and "generated_text" in j[0]: return j[0]["generated_text"]
        if isinstance(j,dict) and "generated_text" in j: return j["generated_text"]
        return None
    except Exception as e:
        print(Fore.RED+f"Error: {e}")
        return None

def modify_caption_with_gpt(p,n=None):
    try:
        r=requests.post(f"https://api-inference.huggingface.co/models/{TEXT_MODEL}",headers=HEADERS,json={"inputs":p},timeout=60)
        r.raise_for_status()
        j=r.json()
        if isinstance(j,list) and len(j)>0 and "generated_text" in j[0]: t=j[0]["generated_text"]
        elif isinstance(j,dict) and "generated_text" in j: t=j["generated_text"]
        else: return None
        return truncate_text(t,n) if n else t
    except Exception as e:
        print(Fore.RED+f"Error: {e}")
        return None

def modify_caption(c,m,cw=None):
    if not c: return None
    if m=="caption": return truncate_text(c,cw or 5)
    elif m=="description":
        n=cw or 30
        p=f"Write a detailed {n}-word description of: {c}"
    elif m=="summary":
        n=cw or 50
        p=f"Write a concise {n}-word summary of: {c}"
    else:
        print(Fore.RED+"Invalid mode.")
        return None
    g=modify_caption_with_gpt(p,n)
    return g or truncate_text(c,n)

def interactive_menu():
    print(Fore.CYAN+Style.BRIGHT+"\n🖼️ Image-to-Text Conversion")
    p="example.jpg"
    if not os.path.isfile(p):
        print(Fore.RED+"example.jpg not found.")
        return
    c=generate_caption(p)
    if not c: print(Fore.RED+"Failed."); return
    print(Fore.GREEN+"\nOriginal Caption:\n"+Fore.WHITE+c)
    while True:
        print(Fore.CYAN+"\n1.Short caption\n2.Description\n3.Summary\n4.Custom\n5.Save\n6.Exit")
        ch=input(Fore.YELLOW+"Choice (1-6): ").strip()
        if ch=="1": m="caption"; cw=None
        elif ch=="2": m="description"; cw=None
        elif ch=="3": m="summary"; cw=None
        elif ch=="4":
            s=input("Mode (caption/description/summary): ").strip().lower()
            try: cw=int(input("Word count: ").strip())
            except: cw=None
            m=s if s in("caption","description","summary") else "description"
        elif ch=="5":
            f=input("Filename: ").strip() or "captions.txt"
            save_output(c,f); continue
        elif ch=="6": print("Bye!"); break
        else: print("Invalid."); continue
        print(Fore.CYAN+f"Generating {m}...")
        mc=modify_caption(c,m,cw)
        if mc:
            print(Fore.GREEN+"\nOutput:\n"+Fore.WHITE+mc)
            if input("Save? (y/N): ").strip().lower()=="y":
                f=input("Filename: ").strip() or "captions.txt"
                save_output(mc,f)
        else: print(Fore.RED+"Failed.")

def main():
    try: interactive_menu()
    except KeyboardInterrupt: print(Fore.RED+"\nInterrupted.")
    except Exception as e: print(Fore.RED+f"Error: {e}")

if __name__=="__main__": main()
