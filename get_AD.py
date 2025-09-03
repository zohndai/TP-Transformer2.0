import pandas as pd
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from rdkit import DataStructs
import pandas as pd
from collections import Counter

def standardize_smiles(smiles):
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            return None
        Chem.SanitizeMol(mol)
        return mol
    except:
        return None

# -------------------------
# 3. 构建指纹（ECFP4, 2048位）
# -------------------------
def get_ecfp4(mol):
    return AllChem.GetMorganFingerprintAsBitVect(mol, radius=2, nBits=2048)

def get_max_similarity(fp, reference_fps):
    return max([DataStructs.TanimotoSimilarity(fp, ref_fp) for ref_fp in reference_fps])

# -------------------------
# 4. 获取训练集指纹库
# -------------------------
def get_AD(smi):
  train_df = pd.read_csv("re_5K.csv")
  train_mols = train_df['SMILES'].apply(standardize_smiles).dropna()
  train_fps = [get_ecfp4(mol) for mol in train_mols]

  # -------------------------
  # 5. 评估 REACH 化合物的 AD 状态
  # -------------------------
  reach_mol = standardize_smiles(smi)
  reach_fps = get_ecfp4(reach_mol)
  reach_similarities = get_max_similarity(reach_fps, train_fps)
  # -------------------------
  # 6. 设定 AD 阈值（如0.6）并标记是否在应用域内
  # -------------------------
  AD_THRESHOLD = 0.6
  if reach_similarities >= AD_THRESHOLD:
      In_AD = "Yes-{:.2f}".format(str(reach_similarities))
      if reach_similarities == 1:
          In_AD = "Yes-{:.2f} (In the training set!)".format(str(reach_similarities))
  else:
      In_AD = "NO-{:.2f}".format(str(reach_similarities))
  return In_AD
