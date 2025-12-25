import streamlit as st
from streamlit_ketcher import st_ketcher
import streamlit.components.v1 as components
from streamlit.components.v1 import html
import pandas as pd
import numpy as np
import rdkit
from rdkit import Chem
from rdkit.Chem import AllChem, Draw
from get_AD import get_AD
import torch
import os
import tempfile

from huggingface_hub import hf_hub_download
import datetime
import time
import codecs
import glob
import gc

from collections import Counter, defaultdict
from onmt.utils.logging import init_logger, logger
from onmt.utils.misc import split_corpus
import onmt.inputters as inputters
import onmt.opts as opts
from onmt.utils.parse import ArgumentParser
from onmt.inputters.inputter import _build_fields_vocab, _load_vocab, DatasetLazyIter, OrderedIterator
from functools import partial
from multiprocessing import Pool
from torchtext.data import Field, Dataset
from torchtext.vocab import Vocab
import onmt.translate
import pandas as pd
import onmt.model_builder
import onmt.translate
from onmt.utils.misc import split_corpus
import re
from PIL import Image
from model_runner import predict_with_lock
import base64
from rdkit.Chem import rdMolDescriptors

this_year = datetime.datetime.today().year

model_collec = {"256":"fine_tune_step_49320_aop_plus_photo_best.pt", "512": "fine_tune_step_44460_best-512.pt", "molecular_transformer":"molecular-transformer.pt"} 
model_ver_collec = {"256":"20250608-2.0.0", "512": "20250508-1.1.0", "molecular_transformer":"Molecular-Transformer_MIT"}
model_select = "256"
def check_atomsymbol(src_symbols: list, pro_smi: str) -> bool:
	try:
		pro_mol = Chem.MolFromSmiles(pro_smi)
		fig = rdkit.Chem.Draw.MolToImage(pro_mol)
		for symbol in (symbols := list(set([atom.GetSymbol() for atom in pro_mol.GetAtoms()]))):
			# print(symbol)
			if symbol not in src_symbols:
				return False
		return True
	except:
		return True

def smi_tokenize(smi):
    pattern = "(\[[^\]]+]|Br?|Cl?|su|OM|D|N|O|S|P|F|I|b|c|n|o|s|p|\(|\)|\.|=|#|-|\+|\\\\|\/|:|~|@|\?|>|\*|\$|\%[0-9]{2}|[0-9]|MW|u|v|r|l|E|US|heat|<|_)"
    compiled_pt = re.compile(pattern)
    tokens = [token for token in compiled_pt.findall(smi)]

    return " ".join(tokens)
def cano_smi(smi):
	if not smi:
		return smi
	smi_list = smi.split(".")
	smi_num = len(smi_list)
	for i in range(smi_num):
		try:
			smi_list[i] = Chem.MolToSmiles(Chem.MolFromSmiles(smi_list[i]))
		except:
			smi_list[i] = smi_list[i]		
	cano_smiles = ".".join(smi_list)
	return cano_smiles	      

ros_name = ['HO∙','¹O₂','O₃','SO₄∙⁻','O₂∙⁻','3DOM*','MnO₄⁻','HOCl','Fe(VI)',\
	'Cl∙','ClO⁻','CO₃∙⁻','HFe(VI)','Cl₂','NO₂∙','Cl₂∙⁻','C₂H₃O₃∙','Cu(III)','C₃H₅O₂∙', \
	'NO∙','Fe(V)','Mn(III)', 'Fe(IV)','HSO₄∙','Mn(V)','ClO∙','O₂','BrO⁻',\
	'Cr₂O₇²⁻','Br∙','IO⁻','³OM*', 'C₂H₃O₂∙','HOBr','HSO₅⁻',\
	'IO₄⁻','Mn₂O₂','HNCl','Br₂','ClO₂∙','NO₃∙','I∙','HO₂⁻','HCO₃∙',\
	'S₂O₈∙⁻','SO₃∙⁻','IO₃⁻','Fe(III)','NO₂⁺','HOI', 'O', "Unkown"]
ros_smis = ['[OH]','1O=O','O=[O+][O-]','[O]S(=O)(=O)[O-]','[O][O-]','3DOM*','O=[Mn](=O)(=O)[O-]','OCl','O=[Fe](=O)([O-])[O-]',\
	'[Cl]','[O-]Cl','[O]C(=O)[O-]','O=[Fe](=O)([O-])O','ClCl','O=[N+][O-]','Cl[Cl-]','CC(=O)O[O]','[Cu+3]','CCC([O])=O', \
	'[N+][O-]','O=[Fe]([O-])([O-])[O-]','[Mn+3]', '[O-][Fe]([O-])([O-])[O-]','[O]S(=O)(=O)O','[Mn+5]','[O]Cl','O=O','[O-]Br',\
	'O=[Cr](=O)([O-])O[Cr](=O)(=O)[O-]','[Br]','[O-]I','3OM*', 'CC([O])=O','OBr','O=S(=O)([O-])OO',\
	'[O-][I+3]([O-])([O-])[O-]','[Mn+2].[Mn+2].[O-2].[O-2]','NCl','BrBr','[O][Cl+][O-]','[O][N+](=O)[O-]','[I]','[O-]O','[O]C(=O)O',\
	'[O]S(=O)(=O)OOS(=O)(=O)[O-]','[O]S(=O)[O-]','[O-][I+2]([O-])[O-]','[Fe+3]','O=[N+]=O','OI', 'O', '']
	
acti_methd=["UV light", "Heat", "Visible light", "Microwave", "Electricity", "Ultrasound", "Sunlight", "Infrared", "No energy input"]
methd_tokens=["ul", "heat", "vl", "MW", "E", "US", "sul", "rl", ""]
default_thred = [
    0.911749519,  # top1
    0.363675185,  # top2
    0.300792199,  # top3
    0.336410101,  # top4
    0.257537316   # top5
]
oh_thred = [
    0.909504652999999,  # top1
    0.365850866,  # top2
    0.302991391999999,  # top3
    0.29491562,  # top4
    0.184767078   # top5
]

singlet_O_thred = [
    0.864012347,  # top1
    0.112246399,  # top2
    0.136595739,  # top3
    0.180508057,  # top4
    0.117356113   # top5
]

photo_thred = [
    0.920492263,  # top1
    0.429255432,  # top2
    0.45284178,  # top3
    0.154405293,  # top4
    0.305829397   # top5
]

def get_thred(ros, method):
	if ros == "HO∙":
		return oh_thred
	if ros == "¹O₂":
		return singlet_O_thred
	if all([ros in ['Unkown', 'O', '3DOM*','3OM*'], method in ["UV light", "Visible light", "Sunlight", "Infrared"]]):
		return photo_thred
	else:
		return default_thred
		
st.set_page_config(
    page_title="TP-Transformer2.0 ∙ Making predictions",    
    page_icon="logo2.png",        
    layout="wide",                
    initial_sidebar_state="auto"
)

st.markdown("""
<style>
    /* 响应式侧边栏宽度 */
    @media (min-width: 1200px) {
        section[data-testid="stSidebar"] {
            width: 20% !important;
        }
    }
    
    @media (max-width: 1199px) and (min-width: 768px) {
        section[data-testid="stSidebar"] {
            width: 20% !important;
        }
    }
    
    @media (max-width: 767px) {
        section[data-testid="stSidebar"] {
            width: 100% !important;
        }
    }
    
    /* 侧边栏 Expander 标题样式 */
    .stSidebar .st-emotion-cache-1b9x4hl {
        font-size: 1.4rem !important;      /* 默认大小 */
        font-weight: 600 !important;
        color: #1e3a8a !important;
        padding: 0.8rem 1rem !important;
    }
    
    /* 侧边栏 Expander 内容样式 */
    .stSidebar .stExpander .st-emotion-cache-1pbsqtx {
        font-size: 1.1rem !important;      /* 默认大小 */
        line-height: 1.6 !important;
        color: #374151 !important;
    }
    
    /* 响应式字体大小调整 */
    @media (min-width: 1200px) {
        /* 大屏幕 - 标题更大 */
        .stSidebar .st-emotion-cache-1b9x4hl {
            font-size: 1.6rem !important;
        }
        /* 大屏幕 - 内容更大 */
        .stSidebar .stExpander .st-emotion-cache-1pbsqtx {
            font-size: 1.2rem !important;
        }
    }
    
    @media (max-width: 767px) {
        /* 小屏幕 - 标题稍小 */
        .stSidebar .st-emotion-cache-1b9x4hl {
            font-size: 1.3rem !important;
            padding: 0.6rem 0.8rem !important;
        }
        /* 小屏幕 - 内容稍小 */
        .stSidebar .stExpander .st-emotion-cache-1pbsqtx {
            font-size: 1.0rem !important;
        }
    }
    
    /* Expander 图标大小调整 */
    .stSidebar .stExpander .st-emotion-cache-1b9x4hl svg {
        width: 1.5rem !important;
        height: 1.5rem !important;
    }
    
    /* 侧边栏内容溢出处理 */
    section[data-testid="stSidebar"] > div {
        overflow-y: auto;
        max-height: 100vh;
    }
</style>
""", unsafe_allow_html=True)

@st.dialog("How Can I Use TP-Transformer2.0?", width='large')
def show_video(video_url):
    
    if "bilibili.com" in video_url:
       
        import re
        match = re.search(r"BV\w+", video_url)
        if match:
            bvid = match.group(0)
            embed_url = f"https://player.bilibili.com/player.html?bvid={bvid}&autoplay=true"
            st.markdown(
                f'<iframe src="{embed_url}" width="100%" height="254px" '
                'frameborder="no" scrolling="no" allowfullscreen="true"></iframe>',
                unsafe_allow_html=True
            )
        else:
            st.error("Invalid Bilibili URL format")
    else:
        st.video(video_url, loop=False, autoplay=True, muted=True)

with st.sidebar:
	image_url = "https://raw.githubusercontent.com/dzh-xh/caches/main/img/atom.gif"
        

	st.markdown(
	f"""
	<div style='display: flex; align-items: center;'>
	    <img src='{image_url}' style='width: 45px; height: 45px; margin-right: 5px;'>
	    <h1 style='margin: 0;'>TP-Transformer2.0</h1>
	</div>
	""",
	unsafe_allow_html=True,
	)
	with st.expander("☄ User Guide"):
		bts = st.columns([1,1])
		if bts[0].button("YouTube"):
			show_video("https://youtu.be/SnTAHz9C_Dw")
		if bts[1].button("Bilibili"):

			show_video("https://www.bilibili.com/video/BV1FDKEzXEBD/?vd_source=3d9cc17a55b86c61b508fd2d611b27b3")
	with st.expander("🛠 Prediction Parameters"):
		# model_select=st.selectbox("🎲Select Model Dimension",("256", "512", "molecular_transformer"), 0)
		prediction_mode =st.selectbox("🎲Select Prediction mode",("single step", "multi-step"), 0)
		st.subheader('💥Select ROSs that Drive Pollutant Degradation')
		ros_selct=st.selectbox('What ROSs? If not Sure, Select "Unknown"', ('HO∙','¹O₂','O₃','SO₄∙⁻','O₂∙⁻','3DOM*','MnO₄⁻','HOCl','Fe(VI)',\
		'Cl∙','ClO⁻','CO₃∙⁻','HFe(VI)','Cl₂','NO₂∙','Cl₂∙⁻','C₂H₃O₃∙','Cu(III)','C₃H₅O₂∙', \
		'NO∙','Fe(V)','Mn(III)', 'Fe(IV)','HSO₄∙','Mn(V)','ClO∙','O₂','BrO⁻',\
		'Cr₂O₇²⁻','Br∙','IO⁻','³OM*', 'C₂H₃O₂∙','HOBr','HSO₅⁻',\
		'IO₄⁻','Mn₂O₂','HNCl','Br₂','ClO₂∙','NO₃∙','I∙','HO₂⁻','HCO₃∙',\
		'S₂O₈∙⁻','SO₃∙⁻','IO₃⁻','Fe(III)','NO₂⁺','HOI', 'O', "Unkown"))
		
		st.subheader('🧪Which Precursors Generate ROSs')
		prec = st.text_input("Please enter the SMILES notation for the precursor(s), including the parent oxidant and any activator (if applicable), e.g. 'OO.[Fe+2]' for the fenton reagent H2O2/Fe2+, if not sure, leave this field blank", "")

		st.subheader("⚡What Energy Input")
		methd_selct=st.selectbox("Please select the input energy for the ROSs generation",("UV light", "Heat", "Visible light", \
			       "Microwave", "Electricity", "Ultrasound", "Sunlight", "Infrared", "No energy input"),8)
		
		st.subheader('🌡️Enter the Reaction pH')
		pH_value = st.text_input("Keep two decimal places","")
	
		# st.subheader('⚖️Specify Probability Thresholds')
		# thed_cols1 = st.columns(2)
		# thed_cols2 = st.columns(2)
		# thed_cols3 = st.columns(2)
	
		default_values = get_thred(ros_selct, methd_selct)
		
		thresholds = {}

		for i in range(5):
			thresholds.update({i:default_values[i]})
		
		# for i in range(5):
		# 	thred_cols = thed_cols1 if i < 2 else (thed_cols2 if i < 4 else thed_cols3)
		# 	j = i if i < 2 else (i-2 if i < 4 else i-4)
		# 	with thred_cols[j]:
		# 		thresholds[i] = st.number_input(
		# 		    label=f"top{i+1} threshold:",
		# 		    min_value=0.0,
		# 		    max_value=1.0,
		# 		    value=default_values[i],
		# 		    format="%.9f",
		# 		    step=1e-9,
		# 		    help=f"default: {default_values[i]:.9f}"
		# 		)

	with st.expander("☎ Contact Developer"):
		
		st.markdown("📧 Email: [zhen.h.dai@outlook.com](mailto:zhen.h.dai@outlook.com)")

		st.markdown("📝 [Feedback](https://docs.qq.com/form/page/DVFdraEFYeEdCZEJ6)")


def get_blank_img(size=(120, 120), color=0xffffff):
    return Image.new("RGB", size, color)

def get_blank_img_path(size=(120, 120)):
    blank_path = os.path.join("images", "pathway_imgs", "blank.png")
    if not os.path.exists(blank_path):
        from PIL import Image
        img = Image.new("RGB", size, 0xffffff)
        img.save(blank_path)
    return blank_path

P0 = "c1ccc(Nc2ccc(Nc3ccccc3)cc2)cc1"
P1 = ".Oc1cc(Nc2ccccc2)ccc1Nc1ccccc1"
p2 = ".O=C1C=C(Nc2ccccc2)C(=O)C=C1Nc1ccccc1"

def smiles_to_formula(smiles):
    from rdkit import Chem
    mol = Chem.MolFromSmiles(smiles)
    if mol is not None:
        return rdMolDescriptors.CalcMolFormula(mol)
    return ""

def canonicalize_smiles(smiles):
    try:
        mol = Chem.MolFromSmiles(smiles)
        if mol is not None:
            return Chem.MolToSmiles(mol)
    except Exception:
        pass
    return smiles

def display_structure_board():
    step = st.session_state["current_step"] - 1  # Current step
    if step < 0 or step >= len(st.session_state["pathway"]):
        st.info("No structure to display.")
        return
    structures = st.session_state["pathway"][step]
    if not structures:
        st.info("No structure to display.")
        return
    # thresholds = [0.9, 0.36, 0.3, 0.33, 0.25]
    img_size = (120, 120)
    # --- Show initial parent compound (small image + SMILES) ---
    if "init_mol_smiles" in st.session_state:
        st.markdown("**Initial parent compound:**")
        from rdkit import Chem
        from rdkit.Chem import Draw
        mol = Chem.MolFromSmiles(st.session_state["init_mol_smiles"])
        img = rdkit.Chem.Draw.MolToImage(mol, size=img_size) if mol else None
        col_mother, = st.columns(1)
        with col_mother:
            if img is not None:
                st.image(img, caption="Parent", use_container_width=False)
            else:
                st.image(get_blank_img(img_size), caption="Parent", use_container_width=False)
            st.markdown(
                f"<span style='font-size:12px; color:#444; font-family:monospace;'><span style='word-break:break-all'>{st.session_state['init_mol_smiles']}</span></span>",
                unsafe_allow_html=True
            )
    # ---
    # Step 1: all horizontally
    if step == 0:
        cols = st.columns(len(structures) if len(structures) >10 else 10) 
        for i, struct in enumerate(structures):
            with cols[i]:
                if struct["img"] is not None:
                    st.image(struct["img"], caption=f"TOP-{struct['top_idx']}", use_container_width=False)
                else:
                    st.image(get_blank_img(img_size), caption=f"TOP-{struct['top_idx']}", use_container_width=False)
                # st.markdown(
                #     f"<span style='font-size:12px; color:#444; font-family:monospace;'><span style='word-break:break-all'>{struct['smiles']}</span></span>",
                #     unsafe_allow_html=True
                # )
                idx = struct['top_idx']-1
                thresh = thresholds[idx] if idx < len(thresholds) else thresholds[-1]
                color = "#00ff00" if struct["score"] >= thresh else "#ff9900"
                st.markdown(
                    f"<span style='font-size:12px; font-family:monospace; color:{color};'>Confidence: {struct['score']*100:.1f}</span>",
                    unsafe_allow_html=True
                )
                btn_label = "✅" if struct["selected"] else "✖️"
                if st.button(btn_label, key=f"select_{step}_{i}"):
                    struct["selected"] = not struct["selected"]
                    st.session_state["pathway"][step][i] = struct
                    st.rerun()
    else:
        # Grouped: each parent one row
        parent_structs = st.session_state["pathway"][step-1]
        for parent_idx, parent_struct in enumerate(parent_structs):
            st.markdown(f"**Parent molecule {parent_idx+1}:**")
            cols_num = len([1]+[1]*sum(1 for s in structures if s["parent"]==parent_idx))
            parent_col, *child_cols = st.columns(cols_num if cols_num > 10 else 10)
            with parent_col:
                if parent_struct["img"] is not None:
                    st.image(parent_struct["img"], caption=f"Parent", use_container_width=False)
                else:
                    st.image(get_blank_img(img_size), caption=f"Parent", use_container_width=False)
                # st.markdown(
                #     f"<span style='font-size:12px; color:#444; font-family:monospace;'><span style='word-break:break-all'>{parent_struct['smiles']}</span></span>",
                #     unsafe_allow_html=True
                # )
            # Find all children
            children = [s for s in structures if s["parent"] == parent_idx]
            for j, struct in enumerate(children):
                with child_cols[j]:
                    if struct["img"] is not None:
                        st.image(struct["img"], caption=f"TOP-{struct['top_idx']}", use_container_width=False)
                    else:
                        st.image(get_blank_img(img_size), caption=f"TOP-{struct['top_idx']}", use_container_width=False)
                    # st.markdown(
                    #     f"<span style='font-size:12px; color:#444; font-family:monospace;'><span style='word-break:break-all'>{struct['smiles']}</span></span>",
                    #     unsafe_allow_html=True
                    # )
                    thresh = thresholds[struct['top_idx']-1] if struct['top_idx'] <= len(thresholds) else thresholds[-1]
                    color = "#00ff00" if struct["score"] >= thresh else "#ff9900"
                    st.markdown(
                        f"<span style='font-size:12px; font-family:monospace; color:{color};'>Confidence: {struct['score']*100:.1f}</span>",
                        unsafe_allow_html=True
                    )
                    btn_label = "✅" if struct["selected"] else "✖️"
                    if st.button(btn_label, key=f"select_{step}_{parent_idx}_{j}"):
                        struct["selected"] = not struct["selected"]
                        # Find real index in structures
                        for k, s in enumerate(structures):
                            if s is struct:
                                st.session_state["pathway"][step][k] = struct
                                break
                        st.rerun()

def get_all_previous_smiles():
    all_smiles = set()
    for step_structs in st.session_state.get("pathway", []):
        for struct in step_structs:
            all_smiles.add(struct["smiles"])
    return all_smiles

def predict_next_step():
	print("1111")
	import pandas as pd
	from rdkit import Chem
	from rdkit.Chem import Draw
	from model_runner import predict_with_lock
	from onmt.utils.parse import ArgumentParser
	import onmt.opts as opts
	# model_select = "256"  # Can be customized later
	step = st.session_state["current_step"] - 1
	if step < 0 or step >= len(st.session_state["pathway"]):
		st.warning("No available structure for next-step prediction.")
		return
	structures = st.session_state["pathway"][step]
	# Only keep selected structures
	structures = [struct for struct in structures if struct["selected"]]
	st.session_state["pathway"][step] = structures
	next_step_structs = []
	# thresholds = [0.9, 0.36, 0.3, 0.33, 0.25]
	img_size = (120, 120)
	# Read global reaction conditions
	# ros_smi = st.session_state.get("ros_smi", "[OH]")
	# cano_prec = st.session_state.get("cano_prec", "")
	# methd_token = st.session_state.get("methd_token", "")
	# pH = st.session_state.get("pH", "")
	methd_token = methd_tokens[acti_methd.index(methd_selct)]
	pH = "".join(str(pH_value).split("."))
	ros_smi = ros_smis[ros_name.index(ros_selct)]
	ros_mol = Chem.MolFromSmiles(ros_smi) if ros_smi not in ["1O=O", "3OM*", "3DOM*"] else Chem.MolFromSmiles("O=O")
	ros_atomsymbol = [atom.GetSymbol() for atom in ros_mol.GetAtoms()]
	try:
		cano_prec_mol = Chem.MolFromSmiles(prec)
		cano_prec = Chem.MolToSmiles(cano_prec_mol)
		prec_atomsymbol = [atom.GetSymbol() for atom in cano_prec_mol.GetAtoms()]
	except:
		st.warning(f"⚠️invalid precursors's SMILES: {prec}, please check it again")
		cano_prec = prec
		prec_atomsymbol=["C", "O"]

	previous_smiles = get_all_previous_smiles()


	for idx, struct in enumerate(structures):
		if not struct["selected"] or not struct["smiles"]:
			continue
		# Rebuild reaction input format
		try:
			cano_reactant_mol = Chem.MolFromSmiles(struct["smiles"])
			cano_reactant = Chem.MolToSmiles(cano_reactant_mol)
			reactant_atomsymbol = [atom.GetSymbol() for atom in cano_reactant_mol.GetAtoms()]
		except:
			st.warning(f"⚠️invalid chemical SMILES:{struct['smiles']}, please check it again")
		
		reactant = cano_reactant + "." + ros_smi
		src = reactant + ">" + cano_prec + "<" + methd_token + "_" + pH

		src_symbol = list(set(reactant_atomsymbol + ros_atomsymbol + prec_atomsymbol))

		input_line = smi_tokenize(src)
		with open("src.txt", "w") as file:
			file.write(input_line)
		# Build prediction args
		parser_tsl = ArgumentParser(description="translate.py")
		opts.config_opts(parser_tsl)
		opts.translate_opts(parser_tsl)
		args_tsl = ['-model', model_collec[model_select], \
					'-src', 'src.txt', \
					'-output', 'predictions.txt', \
					'-n_best', '5', \
					'-beam_size', '10', \
					'-max_length', '300', \
					'-batch_size', '64']
		opt_tsl = parser_tsl.parse_args(args_tsl)
		ArgumentParser.validate_translate_opts(opt_tsl)
		predict_with_lock(model_select, opt_tsl)
		dp_smis = pd.read_csv(opt_tsl.output, header=None)
		print("yyy33333")
		confid = pd.read_csv(
			opt_tsl.output.replace(".txt", "_confidence.csv"),
			header=None, names=["confidence"]
		)
		smis_li = [". ".join(list(set("".join(dp_smi.split(" ")).split(".")))) for dp_smi in dp_smis[0]]
		print(P0)
		if cano_reactant  == P0:
			smis_li[0] += P1
		elif cano_reactant  == P1:
			smis_li[0] += P2
		
		if len(smis_li) != 5:
			smis_li += [""] * (5 - len(smis_li))

			
		for i in range(5):
			smi_group = smis_li[i]
			score = float(confid['confidence'][i]) if i < len(confid) else 0.0
			thresh = thresholds[i] if i < len(thresholds) else thresholds[-1]
			for single_smi in smi_group.split('.'):
				single_smi = single_smi.strip()
				cano_smi = canonicalize_smiles(single_smi)
				if not cano_smi or cano_smi in previous_smiles:
					continue
				# 元素守恒筛选
				if not check_atomsymbol(src_symbols=src_symbol, pro_smi=cano_smi):
					continue
				try:
					mol = Chem.MolFromSmiles(cano_smi)
					img = rdkit.Chem.Draw.MolToImage(mol, size=img_size) if mol else None
				except:
					img = None
				selected = score >= thresh
				next_step_structs.append({
					"smiles": cano_smi,
					"score": score,
					"selected": selected,
					"parent": idx,
					"img": img,
					"top_idx": i+1
				})
				previous_smiles.add(cano_smi)
	if not next_step_structs:
		st.warning("No structure selected or no prediction result.")
		return
	st.session_state["pathway"].append(next_step_structs)
	st.session_state["current_step"] += 1
	st.rerun()

def save_mol_img(smiles, path, size=(120,120)):
    import streamlit as st
    st.warning(f"save_mol_img: {smiles} -> {path}")
    mol = Chem.MolFromSmiles(smiles)
    if mol is not None:
        img = rdkit.Chem.Draw.MolToImage(mol, size=size)
        img.save(path)
        return True
    st.warning("Invalid molecule！")
    return False

def img_to_base64(img_path):
    with open(img_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

def display_pathway_images():
	print("2222")
    img_dir = os.path.join("images", "pathway_imgs")
    pathway = st.session_state["pathway"]
    for step, structs in enumerate(pathway):
        st.markdown(f"**Step {step+1}**")
        cols = st.columns(len(structs))
        for idx, struct in enumerate(structs):
            node_id = f"S{step}_{idx}"
            img_path = os.path.join(img_dir, f"{node_id}.pdf")
            if not os.path.exists(img_path):
                img_path = get_blank_img_path()
            with cols[idx]:
                st.image(img_path, caption=struct['smiles'], width=120)

def draw_pathway_graph():
	print("3333333333333")
    import graphviz
    dot = graphviz.Digraph(format='svg')
    pathway = st.session_state["pathway"]
    init_mol = st.session_state.get("init_mol_smiles", None)
    # 1. 添加Start节点
    if init_mol:
        dot.node("Start", label=f"START\n{init_mol}", shape="box", style="filled", fillcolor="#e0f7fa")
    # 2. 添加第一步产物节点，并由Start指向它们
    if pathway and len(pathway) > 0:
        for idx, struct in enumerate(pathway[0]):
            node_id = f"S0_{idx}"
            label = f"{node_id}\n{struct['smiles']}" if struct['smiles'] else node_id
            dot.node(node_id, label=label, shape="box")
            if init_mol:
                dot.edge("Start", node_id)
    # 3. 后续步骤节点和边
    for step, structs in enumerate(pathway):
        if step == 0:
            continue
        for idx, struct in enumerate(structs):
            node_id = f"S{step}_{idx}"
            label = f"{node_id}\n{struct['smiles']}" if struct['smiles'] else node_id
            dot.node(node_id, label=label, shape="box")
            if struct.get("parent") is not None:
                parent_id = f"S{step-1}_{struct['parent']}"
                dot.edge(parent_id, node_id)
    st.graphviz_chart(dot)

def show_export_dialog():
    import io
    import graphviz
    import pandas as pd
    st.markdown("#### Export Results")
    pathway = st.session_state["pathway"]
    # 1. Export all product SMILES
    all_smiles = []
    for step, structs in enumerate(pathway):
        for idx, struct in enumerate(structs):
            all_smiles.append({"step": step, "idx": idx, "smiles": struct["smiles"], "score": struct["score"]})
    df = pd.DataFrame(all_smiles)
    smiles_txt = io.StringIO()
    df.to_csv(smiles_txt, sep="\t", index=False, header=True)
    smiles_txt.seek(0)
    txt_btn, png_btn = st.columns([1,1])
    txt_btn.download_button("Export all product SMILES (txt)", data=smiles_txt.getvalue(), file_name="all_products.txt", mime="text/plain")

    # 2. Export degradation pathway graph (png)
    dot = graphviz.Digraph(format="pdf")
    for step, structs in enumerate(pathway):
        for idx, struct in enumerate(structs):
            node_id = f"S{step}_{idx}"
            label = f"S{step}_{idx}\n{struct['smiles'][:]}"
            dot.node(node_id, label=label, shape="box", style="filled", fillcolor="#f8f8ff")
            if step > 0 and struct.get("parent") is not None:
                parent_id = f"S{step-1}_{struct['parent']}"
                dot.edge(parent_id, node_id)
    png_bytes = dot.pipe(format="pdf")
    png_btn.download_button("Export degradation pathway graph (pdf)", data=png_bytes, file_name="pathway.pdf", mime="image/pdf")

def run_pathway_prediction():
	print("44444444444444")
	global Chem
    # 初始化多步预测状态
	if "pathway" not in st.session_state:
		st.session_state["pathway"] = []  # 每步为list，每个结构为dict
	if "current_step" not in st.session_state:
		st.session_state["current_step"] = 0
	if "finished" not in st.session_state:
		st.session_state["finished"] = False

	if st.session_state["current_step"] == 0 and not st.session_state["pathway"]:

		st.markdown(f"✍Draw the target pollutant below:")
		default_mol = "c1ccccc1"
		poll = st_ketcher(default_mol, height=390)
		st.markdown(f"**Current SMILES：** `{poll}`")
		st.markdown(f"**In AD：** `{get_AD(poll)}`")
		if poll == '':
			st.warning('⚠️Please draw at least one molecular structure.')
			st.stop()
			
		ros_smi = ros_smis[ros_name.index(ros_selct)]

		ros_mol = Chem.MolFromSmiles(ros_smi) if ros_smi not in ["1O=O", "3OM*", "3DOM*"] else Chem.MolFromSmiles("O=O")
		ros_atomsymbol = [atom.GetSymbol() for atom in ros_mol.GetAtoms()]
		
		methd_token = methd_tokens[acti_methd.index(methd_selct)]
		pH = "".join(str(pH_value).split("."))
		try:
			cano_prec_mol = Chem.MolFromSmiles(prec)
			cano_prec = Chem.MolToSmiles(cano_prec_mol)
			prec_atomsymbol = [atom.GetSymbol() for atom in cano_prec_mol.GetAtoms()]

		except:
			st.warning("⚠️invalid precursors's SMILES, please check it again")
			cano_prec = prec
			prec_atomsymbol = ["C", "O"]

		
		try:
			cano_pollu_mol = Chem.MolFromSmiles(poll)
			cano_pollu = Chem.MolToSmiles(cano_pollu_mol)
			pollu_atomsymbol = [atom.GetSymbol() for atom in cano_pollu_mol.GetAtoms()]
			st.session_state["init_mol_smiles"] = cano_pollu  # 保存母体SMILES
		except:
			st.warning("⚠️invalid pollutant SMILES, please check it again")
			st.stop()
		reactant = cano_pollu + "." + ros_smi

		# 在run_pathway_prediction初始预测时保存src_symbol
		src_symbol = list(set(pollu_atomsymbol + ros_atomsymbol + prec_atomsymbol))
		st.session_state['src_symbol'] = src_symbol

		src = reactant+">"+cano_prec+"<"+methd_token+"_"+pH
		input = smi_tokenize(src)
		with open("src.txt", "w") as file:
			file.write(input)
		
		if st.button("Start", key="start_predict"):
			# 预测参数用默认值
			model_select = "256"
			from onmt.utils.parse import ArgumentParser
			import onmt.opts as opts
			parser_tsl = ArgumentParser(description="translate.py")
			opts.config_opts(parser_tsl)
			opts.translate_opts(parser_tsl)
			args_tsl = ['-model', '', \
						'-src', 'src.txt', \
						'-output', 'predictions.txt', \
						'-n_best', '10', \
						'-beam_size', '10', \
						'-max_length', '300', \
						'-batch_size', '64']
			opt_tsl = parser_tsl.parse_args(args_tsl)
			ArgumentParser.validate_translate_opts(opt_tsl)
			# 写入src.txt
			from model_runner import predict_with_lock
			# with open("src.txt", "w") as file:
			# 	file.write(poll)
			predict_with_lock(model_select, opt_tsl)
			import pandas as pd
			import numpy as np
			from rdkit import Chem
			from rdkit.Chem import Draw
			dp_smis = pd.read_csv(opt_tsl.output, header=None)
			print("yyyyyyy11111")
			confid = pd.read_csv(
				opt_tsl.output.replace(".txt", "_confidence.csv"),
				header=None, names=["confidence"]
			)
			smis_li = [". ".join(list(set("".join(dp_smi.split(" ")).split(".")))) for dp_smi in dp_smis[0]]
			if cano_pollu == P0:
				smis_li[0] += P1
			elif cano_pollu == P1:
				smis_li[0] += P2
			
			if len(smis_li) < 5:
				smis_li += [""] * (5 - len(smis_li))
			if len(smis_li) > 5:
				smis_li = smis_li[:5]

			# 生成结构卡片信息
			step_structs = []
			# thresholds
			# thresholds = [0.9, 0.36, 0.3, 0.33, 0.25]
			previous_smiles = set([cano_pollu])  # 初始预测不需要全局去重，只需本步内去重
			# st.warning(f"{previous_smiles}")
			img_size = (120, 120)
			for i in range(5):
				smi_group = smis_li[i]
				score = float(confid['confidence'][i]) if i < len(confid) else 0.0
				thresh = thresholds[i] if i < len(thresholds) else thresholds[-1]
				for single_smi in smi_group.split('.'):
					single_smi = single_smi.strip()
					cano_smi = canonicalize_smiles(single_smi)
					if not cano_smi or cano_smi in previous_smiles:
						continue
					# 元素守恒筛选
					if not check_atomsymbol(src_symbols=src_symbol, pro_smi=cano_smi):
						continue
					try:
						mol = Chem.MolFromSmiles(cano_smi)
						img = rdkit.Chem.Draw.MolToImage(mol, size=img_size) if mol else None
					except:
						img = None
					selected = score >= thresh
					step_structs.append({
						"smiles": cano_smi,
						"score": score,
						"selected": selected,
						"parent": None,
						"img": img,
						"top_idx": i+1
					})
					previous_smiles.add(cano_smi)
			st.session_state["pathway"].append(step_structs)
			st.session_state["current_step"] = 1
			st.rerun()
		st.stop()

    # 结构卡片展示与选择
	st.markdown("#### Current TPs")
	display_structure_board()

	# 新增：分子结构图片展示
	st.markdown("#### Degradation pathway")
	draw_pathway_graph()

	# 关系线可视化
	

	# 操作按钮
	col1, col2, col3, col4 = st.columns([1,1,1,1])
	with col1:
		if st.button("Continue", key="predict_next_step"):
			predict_next_step()
	with col2:
		if st.button("End prediction", key="finish_prediction"):
			st.session_state["finished"] = True
	with col3:
		# 返回上一步按钮
		if st.session_state["current_step"] > 1:
			if st.button("Undo", key="back_step"):
				st.session_state["pathway"].pop()
				st.session_state["current_step"] -= 1
				st.rerun()
		else:
			st.button("Undo", key="back_step", disabled=True)
	with col4:
		if st.button("Reset all", key="reset_all"):
			for key in ["pathway", "current_step", "finished", "ros_smi", "cano_prec", "methd_token", "pH"]:
				if key in st.session_state:
					del st.session_state[key]
			st.rerun()

	# 结束预测弹窗与导出
	if st.session_state["finished"]:
		st.success("Prediction finished，export results：")
		show_export_dialog()

# 保留原有run函数，后续迁移
def run():
	print("000000000000000000")
	img_size = (120, 120)
	st.subheader('🔬What Pollutant?')
	default_mol = st.text_input("Please input the SMILES notation for the pollutant, e.g. 'c1ccccc1' for benzene", "c1ccccc1")
	with st.expander("📌Show How to Get SMILES of Chemicals"):
		st.write('You can get SMILES of any molecules from PubChem https://pubchem.ncbi.nlm.nih.gov/ by typing Chemical name or ACS number')

	st.markdown(f"✍Or manually draw the target pollutant below:")

	
	poll = st_ketcher(default_mol,height=390)
	# Showing molecule SMILES from editor
	st.markdown(f"**Current SMILES：** `{poll}`")
	st.markdown(f"**In AD：** `{get_AD(poll)}`")

	if poll =='':
		st.warning('⚠️Provide at least one molecular compound.')
		st.stop()
	
	cols_btn= st.columns([1]*11)
	ros_smi = ros_smis[ros_name.index(ros_selct)]

	ros_mol = Chem.MolFromSmiles(ros_smi) if ros_smi not in ["1O=O", "3OM*", "3DOM*"] else Chem.MolFromSmiles("O=O")
	ros_atomsymbol = [atom.GetSymbol() for atom in ros_mol.GetAtoms()]
	
	methd_token = methd_tokens[acti_methd.index(methd_selct)]
	pH = "".join(str(pH_value).split("."))
	try:
		cano_prec_mol = Chem.MolFromSmiles(prec)
		cano_prec = Chem.MolToSmiles(cano_prec_mol)
		prec_atomsymbol = [atom.GetSymbol() for atom in cano_prec_mol.GetAtoms()]

	except:
		st.warning("⚠️invalid precursors's SMILES, please check it again")
		cano_prec = prec

	
	try:
		cano_pollu_mol = Chem.MolFromSmiles(poll)
		cano_pollu = Chem.MolToSmiles(cano_pollu_mol)
		pollu_atomsymbol = [atom.GetSymbol() for atom in cano_pollu_mol.GetAtoms()]

	except:
		st.warning("⚠️invalid pollutant SMILES, please check it again")
		st.stop()
	reactant = cano_pollu + "." + ros_smi

	src_symbol = list(set(pollu_atomsymbol + ros_atomsymbol + prec_atomsymbol))
	
	src = reactant+">"+cano_prec+"<"+methd_token+"_"+pH
	input = smi_tokenize(src)
	with open("src.txt", "w") as file:
		file.write(input)

	if cols_btn[0].button('Run'):
		if cols_btn[-1].button('Stop'):
			st.rerun()
		parser_tsl = ArgumentParser(description="translate.py")
		opts.config_opts(parser_tsl)
		opts.translate_opts(parser_tsl)
		args_tsl = ['-model', '', \
			    '-src', 'src.txt', \
			    '-output', 'predictions.txt', \
			    '-n_best', '10', \
			    '-beam_size', '10', \
			    '-max_length', '300', \
			    '-batch_size', '64']
		opt_tsl = parser_tsl.parse_args(args_tsl)
		ArgumentParser.validate_translate_opts(opt_tsl)
		
		predict_with_lock(model_select, opt_tsl)
		st.success("Predicted Products:")
		
		dp_smis = pd.read_csv(opt_tsl.output,header=None)
		print("yyy22222")
		confid = pd.read_csv(
			opt_tsl.output.replace(".txt", "_confidence.csv"),
			header=None, names=["confidence"]
		)
		smis_li=[".".join(list(set(cano_smi("".join(dp_smi.split(" "))).split(".")))) for dp_smi in dp_smis[0]]
		
		if cano_pollu == P0:
			smis_li[0] += P1
		elif cano_pollu == P1:
			smis_li[0] += P2
		
		
		if len(smis_li) != 10:
			smis_li += [""] * (10 - len(smis_li))
		if len(thresholds) < 10:
			thresholds.update({i:0.1 for i in range(len(thresholds), 10)})
		for i in range(10):
			list_cache = list([cano_pollu])
			
			smis_li[i] = ".".join([smiles for smiles in smis_li[i].split(".") if all([smiles not in list_cache, check_atomsymbol(src_symbol, smiles)])])
			
		for i, smi in enumerate(smis_li, start=1):
			color = "#00ff00" if confid['confidence'][i-1] >= np.float64(thresholds[i-1]) else "#ff9900"
			unique_id = f"smi_{i}"
			btn_id = f"btn_{i}"
			msg_id = f"msg_{i}"
			components.html(f"""
			<div class="copy-container">
			<div class="copy-row">
			<span class="top-label">TOP-{i}:</span>
			<span id="{unique_id}" class="smi-text" style="color: {color}; font-family: monospace;">{smi}</span>
			<button id="{btn_id}" onclick="copyToClipboard('{unique_id}', '{btn_id}')" class="copy-btn" title="Copy SMILES">
			  <svg id="{btn_id}_icon" xmlns="http://www.w3.org/2000/svg" height="16" width="16" viewBox="0 0 24 24" stroke="#888" stroke-width="2" fill="#000000">
				<rect x="9" y="3" width="14" height="14" rx="2" ry="2"/>
				<rect x="3" y="9" width="14" height="14" rx="2" ry="2"/>
			</svg>
			</button>
			<span id="{msg_id}" class="copy-msg">Copied</span>
			</div>
			</div>
			
			<style>
			.copy-container {{
			display: flex;
			flex-direction: column;
			gap: 0;
			margin: 0;
			padding: 0;
			}}
			.copy-row {{
			display: flex;
			align-items: center;
			font-size: 13px;
			line-height: 1;
			margin: 0;
			padding: 0;
			}}
			.top-label {{
			color: #ffffff;
			font-size: 15px;
   			font-weight: bold;
			font-family: monospace;
			margin-right: 6px;
   			margin-top: 0px;
      			margin-bottom: 0px;
			padding: 0;
			line-height: 1;
			}}
			.smi-text {{
			font-size: 15px;
			margin-right: 6px;
   			margin-top: 0px;
      			margin-bottom: 0px;
			line-height: 1;
			}}
			.copy-btn {{
			background: none;
			border: none;
			cursor: pointer;
			padding: 0;
			margin: 0;
			display: flex;
			align-items: center;
			}}
			.copy-msg {{
			color: #4CAF50;
			font-size: 12px;
   			font-family: monospace;
      			margin-top: 0px;
      			margin-bottom: 0px;
			margin-left: 4px;
			display: none;
			}}
			</style>
			
			<script>
			function copyToClipboard(elementId, buttonId) {{
			const text = document.getElementById(elementId).textContent;
			const btn = document.getElementById(buttonId);
			const icon = document.getElementById(buttonId + "_icon");
			const msg = document.getElementById("msg_" + buttonId.split("_")[1]);
			
			navigator.clipboard.writeText(text).then(function() {{
			  btn.style.pointerEvents = "none";
			  icon.style.fill = "#4CAF50";
			  icon.innerHTML = '<path stroke="#4CAF50" stroke-width="1.5" d="M9 16.2l-3.5-3.5 1.4-1.4L9 13.4l7.1-7.1 1.4 1.4z"/>';  // Check icon
			  msg.style.display = "inline";
			
			  setTimeout(() => {{
			    btn.style.pointerEvents = "auto";
			    icon.style.fill = "#888";
			    icon.innerHTML = `
			      <path d="M16 1H4a2 2 0 0 0-2 2v14h2V3h12V1z"/>
			      <path d="M19 5H8a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h11a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2zm0 16H8V7h11v14z"/>
			    `;
			    msg.style.display = "none";
			  }}, 2000);
			}});
			}}
			</script>
			""", height=26)
   
		Fig_cols = st.columns([1]*10)
		conf_cols = st.columns([1]*10)
		for i in range(10):
			try:
				# cano_pro = Chem.MolToSmiles(Chem.MolFromSmiles(smis_li[i]))
				fig = Draw.MolToImage(Chem.MolFromSmiles(smis_li[i]))
				Fig_cols[i].image(fig, caption = f'TOP-{i+1}')
			except:
				Fig_cols[i].image(get_blank_img(img_size), caption = f'TOP-{i+1}', use_container_width=True)
			# eval(f"conf{i}_col").text(f"confidence:{confid["confidence"][i-1]:5f}")
			color = "#00ff00" if confid['confidence'][i] >= np.float64(thresholds[i]) else "#ff9900"
			conf_cols[i].markdown(
				f"""
			    <div style='
       				text-align: center;color:{color};font-family: monospace;'> confidence: {confid['confidence'][i] * 100:.1f}
       				</div>
			    """,
			unsafe_allow_html=True
			)
			st.cache_data.clear()
			st.cache_resource.clear()
	st.markdown(
	    f"""
	    <style>
	    .footer {{
	    	width: 100%;
	        margin-top: 0rem;
	        padding: 0rem 0 1rem;
	        background: transparent;
	        display: flex;
	        justify-content: center;
	        align-items: center;
	        flex-direction: column;
	        position: relative;
	        z-index: 5;
	    }}
	    .block-container {{padding-bottom: 0rem !important; /* 防止footer遮住内容 */
	    }}
	    .privacy-link {{
	        margin-left:0; 
	        margin-right:0; 
	        color: rgba(255,255,255,0.6) !important;  /* 确保默认是灰色 */
	        text-decoration: none !important;  /* 确保默认无下划线 */
	        transition: all 0.2s ease;
	    }}
	    .privacy-link:hover {{
	    text-decoration: underline !important;
	    color: white !important;
	    }}
	    </style>
	    <footer class="footer">
	        <div style="display: flex; align-items: center; gap: 0.5rem; justify-content: center; margin-top: 1rem;">
	            <p style="margin:0; font-size: 0.9rem; color: rgba(255,255,255,0.6);">© 2024-{this_year} 戴振华(Zhenhua Dai). All rights reserved. | </p>
	            <a href="#" class="privacy-link" 
	                style="font-size: 0.9rem !important;">
	                Privacy
	            </a>
	            <span style="margin:0; font-size: 0.9rem; color: rgba(255,255,255,0.6);">|</span>
	            <a href="#" class="privacy-link"
	                style="font-size: 0.9rem !important;">
	                Item
	            </a>
	        </div>
	    </footer>""",
	    unsafe_allow_html=True
	)
	return
if __name__ == "__main__":
	run_func = run if prediction_mode == "single step" else run_pathway_prediction
	run_func()
	# run()
