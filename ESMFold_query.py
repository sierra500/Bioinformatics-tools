import os
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"

import torch
from transformers import AutoTokenizer, EsmForProteinFolding

print("正在加载 ESMFold 模型（首次运行会自动下载约 8.4GB 的模型文件，请耐心等待）...")

tokenizer = AutoTokenizer.from_pretrained("facebook/esmfold_v1")
model = EsmForProteinFolding.from_pretrained("facebook/esmfold_v1", low_cpu_mem_usage=True)

if torch.cuda.is_available():
    model = model.cuda()
    model.esm = model.esm.half()
    print("✅ 检测到 GPU，使用 GPU 加速")
else:
    print("⚠️ 未检测到 GPU，使用 CPU 运行（速度会慢一些）")

test_protein = "LAVPASRNQSTCDTVDQGYQCFSETSHLWGQYAPFFSLANKSAISPDVPAGCQVTFAQVLSRHGARYPTDSKGKKYSALIEEIQQNATTFEEKYAFLKTYNYSLGADDLTPFGEQELVYSGVKFYQRYESLTRNIVPFIRSSGSSRVIASGNKFIEGFQSTKLKDPRAQPGQSSPKIDVVISEASTSNNTLDPGTCTVFEDSELADDIEANFTATFVPSIRQRLENDLSGVTLTDTEVTYLMDMCSFDTISTSTVDTKLSPFCDLFTHEEWINYDYLQSLNKYYGHGAGNPLGPTQGVGYANELIARLTHSPVHDDTSSNHTLDSNPATFPLNSTLYADFSHDNGIISILFALGLYNGTKPLSSTTAENITQTDGFSSAWTVPFASRMYVEMMQCQSEQEPLVRVLVNDRVVPLHGCPVDALGRCTRDSFVKGLSFARSGGDWAECFA"

tokenized_input = tokenizer([test_protein], return_tensors="pt", add_special_tokens=False)['input_ids']

if torch.cuda.is_available():
    tokenized_input = tokenized_input.cuda()

print("正在预测蛋白质结构（CPU版本可能需要10-30分钟，请耐心等待）...")
with torch.no_grad():
    output = model(tokenized_input)

print("预测完成！正在生成 PDB 文件...")

from transformers.models.esm.openfold_utils.protein import to_pdb, Protein as OFProtein
from transformers.models.esm.openfold_utils.feats import atom14_to_atom37

def convert_outputs_to_pdb(outputs):
    final_atom_positions = atom14_to_atom37(outputs["positions"][-1], outputs)
    outputs = {k: v.to("cpu").numpy() for k, v in outputs.items()}
    final_atom_positions = final_atom_positions.cpu().numpy()
    final_atom_mask = outputs["atom37_atom_exists"]
    pdbs = []
    for i in range(outputs["aatype"].shape[0]):
        aa = outputs["aatype"][i]
        pred_pos = final_atom_positions[i]
        mask = final_atom_mask[i]
        resid = outputs["residue_index"][i] + 1
        pred = OFProtein(
            aatype=aa,
            atom_positions=pred_pos,
            atom_mask=mask,
            residue_index=resid,
            b_factors=outputs["plddt"][i],
            chain_index=outputs["chain_index"][i] if "chain_index" in outputs else None,
        )
        pdbs.append(to_pdb(pred))
    return pdbs

pdb = convert_outputs_to_pdb(output)

with open("output_structure.pdb", "w") as f:
    f.write("".join(pdb))

print("✅ 蛋白质结构预测完成！结果已保存为 output_structure.pdb")