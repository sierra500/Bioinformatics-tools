from openpyxl import load_workbook as lb
from openpyxl import Workbook as w
from openpyxl.styles import Font
from tkinter import filedialog
from playwright.sync_api import sync_playwright
import re

input("This program is a batch prediction tool for protein solubility.\nIt automatically processes multiple protein sequences and outputs corresponding solubility efficiently.\nThe recommended running time is 3‑5 minutes for every 100 protein sequences.\nPress enter to continue.")
input("\nWarning: Please follow the guideline for sequence submission.\nThe target website may be unstable and crash occasionally during prediction.\nPress enter to continue.")
inp = input('Do you wish to proceed?(y/n):')

if inp.lower() == 'y':
    file_path = filedialog.askopenfilename(title="Choose excel file")
    exl = lb(file_path)
    ws = exl.active
    cell = int(input('Specify number of leading sequence rows:'))
    cell2=int(input('Specify number of min_col:'))
    cell3=int(input('Specify number of max_col:'))

    lt = []
    for row in ws.iter_rows(min_row=2, max_row=cell+1, min_col=cell2, max_col=cell3, values_only=True):
        if row[0] and row[1]: 
            lst = row[0] + '\n' + row[1]
            lt.append(lst)
    
    ls = []
    for num in range(0, len(lt), 10):
        batch = lt[num:10+num]
        ls.append(batch)
    
    new_list = []
    for bit in ls:
        new_bit_list = []
        for seq in bit:
            new_seq = ">" + seq
            new_bit_list.append(new_seq)
        new_bit = '\n'.join(new_bit_list)
        new_list.append(new_bit)

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page()
        page.goto("https://www.novopro.cn/tools/prot-sol.html")
        page.wait_for_selector("#input-sequence")
        
        all_results = []
        for items in new_list:
            page.fill("#input-sequence", items)
            page.click("#input-design-submit")
            page.wait_for_selector('#output-res', state='visible')
            result = page.text_content("#output-res")
            all_results.append(result)
            page.fill("#input-sequence", "")
        
        browser.close()

    pattern_enhanced = r'(?:Protein_|Sequence_)?(\w+)预测标签：([^（]+)（[^）]+）可溶概率：([\d.]+)'
    
    extracted_data = []
    
    for batch_idx, batch_result in enumerate(all_results):
        matches = re.findall(pattern_enhanced, batch_result)
        
        for name, label, probability in matches:
            extracted_data.append({
                '序列名称': name,
                '预测标签': label.strip(), 
                '可溶概率': float(probability)
            })
    
    wb = w()
    ws_new = wb.active
    ws_new.title = "Protein Solubility Results"
    
    headers = ['序列名称', '预测标签', '可溶概率']
    for col_idx, header in enumerate(headers, start=1):
        cell = ws_new.cell(row=1, column=col_idx, value=header)
    
    bold_font = Font(bold=True)
    for col in ['A', 'B', 'C']:
        ws_new[f'{col}1'].font = bold_font
    
    for idx, data in enumerate(extracted_data, start=2):
        ws_new[f'A{idx}'] = data['序列名称']
        ws_new[f'B{idx}'] = data['预测标签']
        ws_new[f'C{idx}'] = data['可溶概率']
    
    for column in ['A', 'B', 'C']:
        max_length = 0
        for row in ws_new[column]:
            try:
                if row.value and len(str(row.value)) > max_length:
                    max_length = len(str(row.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 40) 
        ws_new.column_dimensions[column].width = adjusted_width

    soluble_count = sum(1 for d in extracted_data if d['预测标签'] == 'SOLUBLE')
    insoluble_count = sum(1 for d in extracted_data if d['预测标签'] == 'INSOLUBLE')

    avg_probability = sum(d['可溶概率'] for d in extracted_data) / len(extracted_data) if extracted_data else 0

    stats_row = len(extracted_data) + 3 
    ws_new[f'A{stats_row}'] = '统计信息：'
    ws_new[f'A{stats_row+1}'] = f'可溶蛋白 (SOLUBLE): {soluble_count} 条'
    ws_new[f'A{stats_row+2}'] = f'不溶蛋白 (INSOLUBLE): {insoluble_count} 条'
    ws_new[f'A{stats_row+3}'] = f'总计: {len(extracted_data)} 条'
    ws_new[f'A{stats_row+4}'] = f'平均可溶概率: {avg_probability:.4f}'
    
    stats_font = Font(bold=True)
    ws_new[f'A{stats_row}'].font = stats_font
    
    print("\n" + "="*50)
    print("统计结果：")
    print(f"可溶蛋白 (SOLUBLE): {soluble_count} 条")
    print(f"不溶蛋白 (INSOLUBLE): {insoluble_count} 条")
    print(f"总计: {len(extracted_data)} 条")
    print(f"平均可溶概率: {avg_probability:.4f}")
    print("="*50)
    
    output_path = filedialog.asksaveasfilename(
        defaultextension=".xlsx",
        filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
        title="保存结果文件"
    )
    
    if output_path:
        wb.save(output_path)
        print(f"\n数据已成功保存到: {output_path}")
        print(f"共提取了 {len(extracted_data)} 条序列数据")
    else:
        print("\n用户取消了保存")

else:
    print("程序已退出。")