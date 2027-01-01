import shutil
import urllib.request
import subprocess
import platform
import tarfile
import os
from tkinter import filedialog

input('This is an interactive NCBI BLAST tool downloader that supports automatic installation of BLAST+, IgBLAST, Magic-BLAST, and SRPRISM across Windows, Linux, and macOS.\nSimply run the script, follow the prompts, and start analyzing your sequences immediately.\nPress enter to continue.')
input('\nPlease ensure all files (FASTA, databases, etc.) are in the same folder.\nUse absolute paths, avoid spaces in filenames,\nand always confirm file selections.\nSRPRISM is Linux/macOS only, so windows users must compile it manually. \nIf a command fails, check STDERR for error details.\nPress enter to continue.')

def progress(block_num,block_size,total_size):
            download=block_num*block_size
            if download>0:
                percent = min(100,download/total_size*100)
                bar_width=50
                filled=int(bar_width*percent/100)
                bar = "█" * filled + "░" * (bar_width - filled)
                print(f"\rDownload Progress: [{bar}] {percent:.1f}%", end="")
                if percent >= 100:
                    print()

def download_file(url, output_path):
    try:
        urllib.request.urlretrieve(url, filename=output_path, reporthook=progress, data=None)
        return True
    except Exception as e:
        print(f"Download failed: {e}")
        return False

def extract_tarfile(tar_path):
    try:
        extract_dir=os.path.dirname(tar_path)
        with tarfile.open(tar_path, 'r:gz') as tar:
            tar.extractall(path=extract_dir)
        print(f"Extraction complete. Files have been extracted to: {extract_dir}")
        return extract_dir
    except Exception as e:
        print(f"Extraction failed: {e}")
        return None

def run_command(cmd, cwd):
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        shell=True,
        cwd=cwd
    )
    print("=== STDOUT ===")
    print(result.stdout)
    print("=== STDERR ===")
    print(result.stderr)
    print("=== Returncode ===")
    print(result.returncode)
    return result

bla=shutil.which('blastn')
if bla==None:
    print('\nYou have not downloaded BLAST+')
    req=input('You have not downloaded BLAST+. Download required? (y/n)')

    if req=='y':
        exe=platform.system()
        print(f'Your system is {exe}. Start downloading now')

        if exe=='Windows':
            output_path=filedialog.asksaveasfilename(title="The path you want to save:")
            output_path+='.exe'
            url='https://ftp.ncbi.nlm.nih.gov/blast/executables/blast+/LATEST/ncbi-blast-2.17.0+-win64.exe'
            download_file(url, output_path)

        elif exe=='Linux':
            output_path=filedialog.asksaveasfilename(title="The path you want to save:")
            output_path+='.tar.gz'
            url='https://ftp.ncbi.nlm.nih.gov/blast/executables/blast+/LATEST/ncbi-blast-2.17.0+-x64-linux.tar.gz'
            download_file(url, output_path)
            extract_tarfile(output_path)

        elif exe=='Darwin':
            output_path=filedialog.asksaveasfilename(title="The path you want to save:")
            output_path+='.tar.gz'
            url='https://ftp.ncbi.nlm.nih.gov/blast/executables/blast+/LATEST/ncbi-blast-2.17.0+-x64-macosx.tar.gz'
            download_file(url, output_path)
            extract_tarfile(output_path)

        inp=input('Do you want to use BLAST+ (y/n):')
        if inp=='y':
            con=input('Please input your commend in cmd format:').split(' ')
            path=filedialog.askopenfilename(title='Please select the file to be processed')
            path_name=os.path.dirname(path)
            run_command(con,cwd=path_name)
        else:
            exit()
    else:
        exit()

else:
    print('\nYou have already downloaded BLAST+')
    req2=input('Do you want to download other tools (Press 1) or use BLAST+ (Press 2):')

    if req2=='1':
        req3=input('The tool you want to install (IgBLAST,Magic-BLAST,SRPRISM):')
        exe=platform.system()
        print(f'Your system is {exe}. Start downloading now')

        if req3=='IgBLAST':
            if exe=='Windows':
                output_path=filedialog.asksaveasfilename(title="The path you want to save:")
                output_path+='.exe'
                url='https://ftp.ncbi.nlm.nih.gov/blast/executables/igblast/release/LATEST/ncbi-igblast-1.22.0-win64.exe'
                download_file(url, output_path)

            elif exe=='Linux':
                output_path=filedialog.asksaveasfilename(title="The path you want to save:")
                output_path+='.tar.gz'
                url='https://ftp.ncbi.nlm.nih.gov/blast/executables/igblast/release/LATEST/ncbi-igblast-1.22.0-x64-linux.tar.gz'
                download_file(url, output_path)
                extract_tarfile(output_path)

            elif exe=='Darwin':
                output_path=filedialog.asksaveasfilename(title="The path you want to save:")
                output_path+='.tar.gz'
                url='https://ftp.ncbi.nlm.nih.gov/blast/executables/igblast/release/LATEST/ncbi-igblast-1.7.2-x64-macosx.tar.gz'
                download_file(url, output_path)
                extract_tarfile(output_path)

            inp=input(f'Do you want to use {req3} (y/n):')
            if inp=='y':
                con=input('Please input your commend in cmd format:').split(' ')
                path=filedialog.askopenfilename(title='Please select the file to be processed')
                path_name=os.path.dirname(path)
                run_command(con,cwd=path_name)
            else:
                exit()
                
        elif req3=='Magic-BLAST':
            if exe=='Windows':
                output_path=filedialog.asksaveasfilename(title="The path you want to save:")
                output_path+='.exe'
                url='https://ftp.ncbi.nlm.nih.gov/blast/executables/magicblast/LATEST/ncbi-magicblast-1.7.2-win64.exe'
                download_file(url, output_path)

            elif exe=='Linux':
                output_path=filedialog.asksaveasfilename(title="The path you want to save:")
                output_path+='.tar.gz'
                url='https://ftp.ncbi.nlm.nih.gov/blast/executables/magicblast/LATEST/ncbi-magicblast-1.7.2-x64-linux.tar.gz'
                download_file(url, output_path)
                extract_tarfile(output_path)

            elif exe=='Darwin':
                output_path=filedialog.asksaveasfilename(title="The path you want to save:")
                output_path+='.tar.gz'
                url='https://ftp.ncbi.nlm.nih.gov/blast/executables/magicblast/LATEST/ncbi-magicblast-1.7.2-x64-macosx.tar.gz'
                download_file(url, output_path)
                extract_tarfile(output_path)

            inp=input(f'Do you want to use {req3} (y/n):')
            if inp=='y':
                con=input('Please input your commend in cmd format:').split(' ')
                path=filedialog.askopenfilename(title='Please select the file to be processed')
                path_name=os.path.dirname(path)
                run_command(con,cwd=path_name)
            else:
                exit()

        elif req3=='SRPRISM':
            if exe=='Windows':
                print("Official SRPRISM binaries are only available for Linux.")
                print("Windows users need to download the source code from GitHub and build it manually:")
                print("https://github.com/ncbi/srprism")
                print("Building requires Visual Studio 2019 or later")
                exit()

            else:
                output_path=filedialog.asksaveasfilename(title="The path you want to save:")
                url='https://ftp.ncbi.nlm.nih.gov/pub/agarwala/srprism/srprism'
                download_file(url, output_path)
                os.chmod(output_path,0o755)
                install_dir = os.path.dirname(output_path)
            
                inp=input(f'Do you want to use {req3} (y/n):')
                if inp=='y':
                    con=input('Please input your commend in cmd format:').split(' ')
                    run_command(con, cwd=install_dir)
                else:
                    exit()
        else:
            print('Sorry, we do not have this tool')

    elif req2=='2':
        con=input('Please input your commend in cmd format:').split(' ')
        path=filedialog.askopenfilename(title='Please select the file to be processed')
        path_name=os.path.dirname(path)
        run_command(con,cwd=path_name)
    else:
        exit()