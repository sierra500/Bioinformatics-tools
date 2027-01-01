import urllib.request
import os
import shutil
import gzip
import subprocess
from rich.console import Console
from rich.table import Table
import pandas as pd
import tempfile

def progress(block_num,block_size,total_size):
    download=block_size*block_num
    if download>0:
        percent=min(100,download/total_size*100)
        bar_width=50
        filled=int(bar_width*percent/100)
        bar="█"*filled+"░"*(bar_width-filled)
        print(f"\rdownload progress: [{bar}] {percent:.1f}%", end="")
        if percent >= 100:
            print()

def unzip_and_cleanup(inpute,output):
    with gzip.open(inpute,'rb') as f_in:
        with open(output,'wb') as f_out:
            shutil.copyfileobj(f_in,f_out)
    if os.path.exists(inpute):
        os.remove(inpute)

def read_fasta_sequence(file_path):
    with open(file_path, 'r') as f:
        lines=f.readlines()
    seq_lines=[line.strip() for line in lines if not line.startswith('>')]
    return ''.join(seq_lines)

data=input('The database you want(general or specific):')
while data not in ['general', 'specific']:
    print('The input format is incorrect. Please try again')
    data=input('The database you want(general or specific):')

else:
    if data=='general':
        lib=input('The database you want to download(uniprot_sprot/uniprot_trembl):')
        if os.path.exists(f'C:/Users/huawei/Desktop/uniprot/{lib}'):
            print(f'{lib} has already been downloaded')
        else:
            urllib.request.urlretrieve(f'https://ftp.uniprot.org/pub/databases/uniprot/knowledgebase/complete/{lib}.gz',filename=f'C:/Users/huawei/Desktop/uniprot/{lib}.gz',reporthook=progress,data=None)
            unzip_and_cleanup(f'C:/Users/huawei/Desktop/uniprot/{lib}.gz',f"C:/Users/huawei/Desktop/uniprot/{lib}")
        print('You are provided with three functions:')
        print('1:establish a database')
        print('2:return original alignment')
        print('3:provide analyzed data')
        print('0:exit')
        com=input('Which is you choice:')

        while com!='0':
            if com=='1':
                base=input('The name of your database:')
                result=subprocess.run(
                    ['makeblastdb','-in',f'{lib}','-parse_seqids','-dbtype','prot','-out',f'{base}'],
                    capture_output=True,
                    text=True,
                    cwd=f'C:/Users/huawei/Desktop/uniprot',
                    shell=True
                )
                print('===stdout===')
                print(result.stdout)
                print('===stderr===')
                print(result.stderr)
                print('===returncode===')
                print(result.returncode)

            elif com=='2':
                base=input('The name of your database:')
                query=input('The sequences you want to query:')
                result=subprocess.run(
                    ['blastp','-query',f'{query}','-db',f'{base}','-out','compare.txt'],
                    capture_output=True,
                    text=True,
                    cwd=f'C:/Users/huawei/Desktop/uniprot',
                    shell=True
                )
                print('===stdout===')
                print(result.stdout)
                print('===stderr===')
                print(result.stderr)
                print('===returncode===')
                print(result.returncode)

            elif com=='3':
                base=input('The name of your database:')
                query=input('The sequences you want to query:')
                result=subprocess.run(
                    ['blastp','-query',f'{query}','-db',f'{base}','-outfmt','7 qseqid sseqid pident evalue bitscore qseq sseq'],
                    capture_output=True,
                    text=True,
                    cwd=f'C:/Users/huawei/Desktop/uniprot',
                    shell=True
                )
                lines = result.stdout.strip().split('\n')

                rows = []
                for line in lines:
                    if line.startswith('#') or not line.strip():
                        continue
                    parts = line.split('\t')
                    if len(parts) >= 7:
                        rows.append(parts[:7])

                sseqids = [row[1] for row in rows]
                with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
                    f.write('\n'.join(sseqids))
                    id_file = f.name
                extract = subprocess.run(
                    ['blastdbcmd', '-db', f'{base}', '-entry_batch', id_file],
                    capture_output=True,
                    text=True,
                    cwd='C:/Users/huawei/Desktop/uniprot'
                )
                os.unlink(id_file)
                seq_dict={}
                if extract.returncode==0:
                    full_output=extract.stdout.strip()
                    for block in full_output.split('>')[1:]:
                        lines_block=block.strip().split('\n')
                        if not lines_block:
                            continue
                        header=lines_block[0]
                        seq_id=header.split()[0].replace('>', '')
                        seq=''.join(lines_block[1:])
                        seq_dict[seq_id]=seq
                else:
                    print("Failed to extract:", extract.stderr)

                full_query_seq=read_fasta_sequence(query)

                rows_with_full=[]
                for row in rows:
                    sseqid=row[1].split('|')
                    sseqid2=sseqid[1]
                    full_seq=seq_dict.get(sseqid2,"Not found")
                    rows_with_full.append(row+[full_query_seq]+[full_seq])
                 
                console=Console()
                table=Table(title="The result run by BLAST:",show_header=True,header_style='bold magenta')
                table.add_column("Query", style="cyan", max_width=20)
                table.add_column("Subject", style="green", max_width=20)
                table.add_column("Identity%", justify="right", style="yellow")
                table.add_column("E-value", justify="right")
                table.add_column("Bitscore", justify="right")
                table.add_column("Query Seq", style="dim", max_width=25)
                table.add_column("Subject Seq", style="dim", max_width=25)
                table.add_column("Full Query Seq", style="dim", max_width=50)
                table.add_column("Full Subject Seq", style="dim", max_width=50)

                df = pd.DataFrame(rows_with_full, columns=["Query", "Subject", "Identity%", "E-value", "Bitscore", "Query Seq", "Subject Seq","Full Query Seq","Full Subject Seq"])
                save_path = 'C:/Users/huawei/Desktop/uniprot/save.xlsx'
                df.to_excel(save_path, index=False)
                print("Excel has been downloaded as save.xlsx")
                i=int(input(f'Total of {len(rows_with_full)} results. How many records would you like to retrieve:'))
                for row in rows_with_full[:i]:
                    table.add_row(*row)
                console.print(table)
                console.print(f"\n[bold]Totally speaking, there are {len(rows_with_full)} results[/bold], {i} have been shown to you")
            com=input('Do you have any other requirements:')
        else:
            exit()

    elif data=='specific':
        lib2=input('The database you want to download:')
        if os.path.exists(f'C:/Users/huawei/Desktop/other_database/{lib2}'):
            print(f'{lib2} has already been downloaded')
        else:
            urllib.request.urlretrieve(f'https://rest.uniprot.org/uniprotkb/{lib2}',filename=f'C:/Users/huawei/Desktop/other_database/{lib2}',reporthook=progress,data=None)
        print('You are provided with three functions:')
        print('1:establish a database')
        print('2:return original alignment')
        print('3:provide analyzed data')
        print('0:exit')
        com2=input('Which is you choice:')

        while com2!='0':
            if com2=='1':
                base2=input('The name of your database:')
                result=subprocess.run(
                    ['makeblastdb','-in',f'{lib2}','-parse_seqids','-dbtype','prot','-out',f'{base2}'],
                    capture_output=True,
                    text=True,
                    cwd=f'C:/Users/huawei/Desktop/other_database',
                    shell=True
                )
                print('===stdout===')
                print(result.stdout)
                print('===stderr===')
                print(result.stderr)
                print('===returncode===')
                print(result.returncode)

            elif com2=='2':
                base2=input('The name of your database:')
                query2=input('The sequences you want to query:')
                result=subprocess.run(
                    ['blastp','-query',f'{query2}','-db',f'{base2}'],
                    capture_output=True,
                    text=True,
                    cwd=f'C:/Users/huawei/Desktop/other_database',
                    shell=True
                )
                print('===stdout===')
                print(result.stdout)
                print('===stderr===')
                print(result.stderr)
                print('===returncode===')
                print(result.returncode)

            elif com2=='3':
                base2=input('The name of your database:')
                query2=input('The sequences you want to query:')
                result=subprocess.run(
                    ['blastp','-query',f'{query2}','-db',f'{base2}','-outfmt','7 qseqid sseqid pident evalue bitscore qseq sseq'],
                    capture_output=True,
                    text=True,
                    cwd=f'C:/Users/huawei/Desktop/uniprot',
                    shell=True
                )
                lines = result.stdout.strip().split('\n')

                rows = []
                for line in lines:
                    if line.startswith('#') or not line.strip():
                        continue
                    parts = line.split('\t')
                    if len(parts) >= 7:
                        rows.append(parts[:7])

                sseqids = [row[1] for row in rows]
                with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as f:
                    f.write('\n'.join(sseqids))
                    id_file = f.name
                extract = subprocess.run(
                    ['blastdbcmd', '-db', f'{base2}', '-entry_batch', id_file],
                    capture_output=True,
                    text=True,
                    cwd='C:/Users/huawei/Desktop/uniprot'
                )
                os.unlink(id_file)
                seq_dict={}
                if extract.returncode==0:
                    full_output=extract.stdout.strip()
                    for block in full_output.split('>')[1:]:
                        lines_block=block.strip().split('\n')
                        if not lines_block:
                            continue
                        header=lines_block[0]
                        seq_id=header.split()[0].replace('>', '')
                        seq=''.join(lines_block[1:])
                        seq_dict[seq_id]=seq
                else:
                    print("Failed to extract:", extract.stderr)

                full_query_seq=read_fasta_sequence(query2)

                rows_with_full=[]
                for row in rows:
                    sseqid=row[1].split('|')
                    sseqid2=sseqid[1]
                    full_seq=seq_dict.get(sseqid2,"Not found")
                    rows_with_full.append(row+[full_query_seq]+[full_seq])
                 
                console=Console()
                table=Table(title="The result run by BLAST:",show_header=True,header_style='bold magenta')
                table.add_column("Query", style="cyan", max_width=20)
                table.add_column("Subject", style="green", max_width=20)
                table.add_column("Identity%", justify="right", style="yellow")
                table.add_column("E-value", justify="right")
                table.add_column("Bitscore", justify="right")
                table.add_column("Query Seq", style="dim", max_width=25)
                table.add_column("Subject Seq", style="dim", max_width=25)
                table.add_column("Full Query Seq", style="dim", max_width=50)
                table.add_column("Full Subject Seq", style="dim", max_width=50)

                df = pd.DataFrame(rows_with_full, columns=["Query", "Subject", "Identity%", "E-value", "Bitscore", "Query Seq", "Subject Seq","Full Query Seq","Full Subject Seq"])
                save_path = 'C:/Users/huawei/Desktop/uniprot/save.xlsx'
                df.to_excel(save_path, index=False)
                print("Excel has been downloaded as save.xlsx")
                i=int(input(f'Total of {len(rows_with_full)} results. How many records would you like to retrieve:'))
                for row in rows_with_full[:i]:
                    table.add_row(*row)
                console.print(table)
                console.print(f"\n[bold]Totally speaking, there are {len(rows_with_full)} results[/bold], {i} have been shown to you")
            com=input('Do you have any other requirements:')
        else:
            exit()