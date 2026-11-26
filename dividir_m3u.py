from pathlib import Path
import sys, json, re

def main():
    if len(sys.argv)<2 or not sys.argv[1].strip():
        raw=input("Arraste o arquivo .m3u para esta janela ou digite o caminho completo e pressione Enter: ").strip().strip('"')
        if not raw:
            print("Nenhum arquivo foi informado."); raise SystemExit(2)
        sys.argv.append(raw)
    src=Path(sys.argv[1]).expanduser()
    if not src.exists() or not src.is_file():
        print(f"Arquivo não encontrado ou caminho não é arquivo: {src}"); raise SystemExit(2)
    limit=int(sys.argv[2]) if len(sys.argv)>2 and sys.argv[2].isdigit() else 20
    text=src.read_text(encoding="utf-8-sig", errors="replace")
    lines=text.splitlines(); items=[]; pending=[]
    for line in lines:
        if line.startswith("#EXTM3U") and not items and not pending: continue
        if line.startswith("#EXTINF") and pending: items.append(pending); pending=[]
        pending.append(line)
        if line and not line.startswith("#") and re.match(r"^[a-z][a-z0-9+.-]*://",line,re.I):
            items.append(pending); pending=[]
    if pending: items.append(pending)
    outdir=Path(__file__).resolve().parent; files=[]; chunk=["#EXTM3U"]; size=len(chunk[0].encode())+1; n=1; maxb=limit*1024*1024
    def flush():
        nonlocal chunk,size,n
        if len(chunk)<=1:return
        name=f"lista-{n:03d}.m3u"; (outdir/name).write_text("\n".join(chunk)+"\n",encoding="utf-8");files.append(name);n+=1;chunk=["#EXTM3U"];size=len(chunk[0])+1
    for item in items:
        block="\n".join(item)+"\n"; b=len(block.encode("utf-8"))
        if len(chunk)>1 and size+b>maxb: flush()
        chunk.extend(item);size+=b
    flush()
    manifest={"version":1,"source":src.name,"files":files}
    (outdir/"lista-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Criadas {len(files)} partes de até {limit} MB em {outdir} e lista-manifest.json")
    print("IMPORTANTE: não envie o arquivo original grande; envie somente lista-*.m3u, lista-manifest.json e os arquivos do site.")
if __name__=="__main__": main()
