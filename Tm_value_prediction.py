from openpyxl import load_workbook as lb
from openpyxl import Workbook as w
from tkinter import filedialog
from playwright.sync_api import sync_playwright
import os
import pandas
import glob

input("This program is a batch prediction tool for protein Tm values.\nIt automatically processes multiple protein sequences and outputs corresponding Tm values efficiently.\nThe recommended running time is 3‑5 minutes for every 50 protein sequences.\nPress enter to continue.")
input("\nWarning: Please follow the guideline for sequence submission.\nThe target website may be unstable and crash occasionally during prediction.\nPress enter to continue.")

inp=input('\nDo you wish to proceed?(y/n):')
if inp=='y':
    file_path=filedialog.askopenfilename(title="Choose excel file")
    exl=lb(file_path)
    ws=exl.active
    cell=int(input('Specify number of leading sequence rows:'))
    cell2=int(input('Specify number of min_col:'))
    cell3=int(input('Specify number of max_col:'))
    length=int(input('Program runs in batches due to timeout. \nBatch step configurable (0-500, less than total volume):'))

    lt=[]
    for row in ws.iter_rows(min_row=2,max_row=cell+1,min_col=cell2, max_col=cell3,values_only=True):
        if row[0] and row[1]:
            lst=row[0]+'\n'+row[1]
            lt.append(lst)

    ls=[]
    for num in range(0, len(lt), length):
        batch=lt[num:length+num]
        ls.append(batch)        

    new_list=[]
    for bit in ls:
        new_bit_list=[]
        for seq in bit:
            new_seq=">" + seq
            new_bit_list.append(new_seq)
        new_bit='\n'.join(new_bit_list)
        new_list.append(new_bit)

    num=input('The growth weather you want:')
    num2=input('The condition you want(Lysate/Cell):')
    
    with sync_playwright() as p:
        browser=p.chromium.launch(channel="msedge", headless=False)
        page=browser.new_page()
        page.goto("https://csb-deepstabp.bio.rptu.de/",timeout=120000)
        page.locator('.input.is-black.is-small').fill('', timeout=60000)
        page.locator('.input.is-black.is-small').fill(num, timeout=60000)
        if num2=='Lysate':
            page.get_by_role('checkbox',name='Lysate').click()
        else:
            page.get_by_role('checkbox',name='Cell').click()

        n=1
        for new_bit in new_list:
            page.locator('.textarea.is-medium.is-info').fill('',timeout=60000)
            page.locator('.textarea.is-medium.is-info').fill(new_bit, timeout=60000)
            page.set_default_timeout(500000000)
            page.locator('.button.startBtn.is-fullwidth.is-success').click(force=True)
            page.wait_for_selector('table tbody tr', state='visible', timeout=60000000)
            with page.expect_download() as download_info:
                page.get_by_role('button',name='Download as .csv').click()
            download=download_info.value
            file_path_dir=os.path.dirname(file_path)
            real_file_path=os.path.join(file_path_dir,f'batch_{n}.csv')
            download.save_as(real_file_path)
            n=n+1
        browser.close()
        print('Download completed, summarizing in progress')

    all_data=[]
    for i in range(1,n):
        csv_file=os.path.join(file_path_dir, f'batch_{i}.csv')
        if os.path.exists(csv_file):
            df=pandas.read_csv(csv_file)
            all_data.append(df)
        else:
            print('Sorry, there might be some problems with the files.')

    if all_data:
        merged_df=pandas.concat(all_data, ignore_index=True)
        path=filedialog.asksaveasfilename(title="The path you want to save:")
        path=path+'.xlsx'
        merged_df.to_excel(path, index=False)
        print(f'Merge completed! File saved to:{path}')

        choose=input('Do you want to delete the csv file?(y/n):')
        if choose=='y':
            csv_files = glob.glob(os.path.join(file_path_dir, 'batch_*.csv'))
            for csv_file in csv_files:
                os.remove(csv_file)
                print('CSV file deleted!')
        else:
            exit()
    else:
        print("Save cancelled by user.")
else:
    exit()