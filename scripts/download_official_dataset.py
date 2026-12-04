"""Download and extract 3W 2.0.0 from its official Figshare record."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import time
from pathlib import Path, PurePosixPath
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import Request, urlopen
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
API="https://api.figshare.com/v2/articles/29205836"

def md5_file(path:Path)->str:
    digest=hashlib.md5()
    with path.open('rb') as inp:
        for chunk in iter(lambda:inp.read(16*1024*1024),b''):digest.update(chunk)
    return digest.hexdigest()

def extract_dataset(archive:Path,target:Path)->tuple[int,int]:
    target.mkdir(parents=True,exist_ok=True);parquet=0;extracted=0;labels={str(i) for i in range(10)}
    with ZipFile(archive) as z:
        members=[]
        for item in z.infolist():
            if item.is_dir():continue
            parts=PurePosixPath(item.filename).parts
            if 'dataset' in parts:
                rel=Path(*parts[parts.index('dataset')+1:])
            elif parts and parts[0] in labels:
                rel=Path(*parts)
            else:continue
            if rel.parts:members.append((item,rel))
        if not members:raise RuntimeError('El ZIP oficial no contiene los archivos esperados en dataset/ o carpetas 0–9.')
        for item,rel in members:
            dest=(target/rel).resolve()
            if target.resolve() not in dest.parents:raise RuntimeError('Ruta insegura detectada en ZIP; extracción detenida.')
            dest.parent.mkdir(parents=True,exist_ok=True)
            with z.open(item) as src,dest.open('wb') as dst:
                while chunk:=src.read(8*1024*1024):dst.write(chunk)
            extracted+=1;parquet+=int(dest.suffix.lower()=='.parquet')
    return extracted,parquet

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--keep-archive',action='store_true',help='Keep the original ZIP after extraction')
    parser.add_argument('--workers',type=int,default=8)
    parser.add_argument('--chunk-mib',type=int,default=64)
    args=parser.parse_args()
    with urlopen(API,timeout=30) as response: metadata=json.load(response)
    if metadata.get('title')!='3W Dataset 2.0.0' or metadata.get('license',{}).get('name')!='CC BY 4.0':
        raise RuntimeError('La metadata oficial de Figshare no coincide con el dataset y licencia esperados.')
    file=next((x for x in metadata['files'] if x['name']=='3w_dataset_2.0.0.zip'),None)
    if not file: raise RuntimeError('No se encontró el ZIP oficial esperado en el registro Figshare.')
    archive=ROOT/'.cache'/'3w_dataset_2.0.0.zip'; archive.parent.mkdir(parents=True,exist_ok=True)
    target=ROOT/'data'/'raw'/'dataset'
    if archive.exists() and archive.stat().st_size==int(file['size']) and md5_file(archive)==file['computed_md5']:
        extracted,parquet=extract_dataset(archive,target)
        print(json.dumps({'figshare_title':metadata['title'],'size_bytes':file['size'],'md5':file['computed_md5'],'files_extracted':extracted,'parquet_files':parquet,'dataset_path':str(target),'archive_reused':True},indent=2))
        if not args.keep_archive:archive.unlink()
        return
    total=int(file['size']); chunk_size=args.chunk_mib*1024*1024
    if args.workers<1 or args.workers>16: raise ValueError('--workers debe estar entre 1 y 16.')
    ranges=[(start,min(total-1,start+chunk_size-1),index) for index,start in enumerate(range(0,total,chunk_size))]
    parts_dir=ROOT/'.cache'/'3w_download_parts';parts_dir.mkdir(parents=True,exist_ok=True)
    def download_range(spec):
        start,end,index=spec;part=parts_dir/f'part-{index:04d}.bin';expected=end-start+1
        if part.exists() and part.stat().st_size==expected:return index,expected
        for attempt in range(1,7):
            part.unlink(missing_ok=True)
            try:
                req=Request(file['download_url'],headers={'User-Agent':'PetroPredict-AI/1.0','Range':f'bytes={start}-{end}'})
                with urlopen(req,timeout=60) as response:
                    if response.status!=206: raise RuntimeError(f'El servidor no aceptó rango {start}-{end} (HTTP {response.status}).')
                    content_range=response.headers.get('Content-Range','')
                    if not content_range.startswith(f'bytes {start}-{end}/'): raise RuntimeError(f'Content-Range inesperado: {content_range}')
                    count=0
                    with part.open('wb') as out:
                        while chunk:=response.read(256*1024):out.write(chunk);count+=len(chunk)
                if count!=expected: raise RuntimeError(f'Parte {index} incompleta: {count} de {expected} bytes.')
                return index,count
            except Exception as error:
                part.unlink(missing_ok=True)
                if attempt==6: raise RuntimeError(f'No se pudo descargar el rango {start}-{end} tras {attempt} intentos: {error}') from error
                print(f'Reintentando rango {start}-{end} ({attempt}/6): {error}',flush=True)
                time.sleep(min(2*attempt,10))
    completed=0;completed_parts=0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(download_range,spec) for spec in ranges]
        for future in as_completed(futures):
            index,n=future.result();completed+=n;completed_parts+=1
            print(f'Partes listas: {completed_parts}/{len(ranges)}; {completed:,}/{total:,} bytes descargados o reutilizados',flush=True)
    partial=archive.with_suffix('.zip.part');digest=hashlib.md5()
    with partial.open('wb') as out:
        for _,_,index in ranges:
            part=parts_dir/f'part-{index:04d}.bin'
            with part.open('rb') as inp:
                while chunk:=inp.read(16*1024*1024):out.write(chunk);digest.update(chunk)
    if partial.stat().st_size!=total: raise RuntimeError(f'Archivo ensamblado incompleto: {partial.stat().st_size} de {total} bytes.')
    if digest.hexdigest()!=file['computed_md5']:
        partial.unlink(missing_ok=True)
        raise RuntimeError(f'Checksum MD5 inválido: {digest.hexdigest()}')
    os.replace(partial,archive)
    for part in parts_dir.glob('part-*.bin'):part.unlink()
    parts_dir.rmdir()
    extracted,parquet=extract_dataset(archive,target)
    print(json.dumps({'figshare_title':metadata['title'],'size_bytes':file['size'],'md5':digest.hexdigest(),'files_extracted':extracted,'parquet_files':parquet,'dataset_path':str(target)},indent=2))
    if not args.keep_archive: archive.unlink()

if __name__=='__main__': main()
