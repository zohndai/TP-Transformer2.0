import streamlit as st
from streamlit_ketcher import st_ketcher
import streamlit.components.v1 as components
from streamlit.components.v1 import html
import pandas as pd
import numpy as np
import rdkit
from rdkit import Chem
from rdkit.Chem import AllChem, Draw
#import cirpy
import torch
from rdkit.Chem import Draw
#import matplotlib.pyplot as plt
import os
# import gdown
from huggingface_hub import hf_hub_download
import datetime
import time
import codecs
import glob
import gc
import torch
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

this_year = datetime.datetime.today().year

model_collec = {"256":"fine_tune_step_49320_aop_plus_photo_best.pt", "512": "fine_tune_step_44460_best-512.pt", "molecular_transformer":"molecular-transformer.pt"} 
model_ver_collec = {"256":"20250608-1.0.0", "512": "20250508-1.1.0", "molecular_transformer":"Molecular-Transformer_MIT"}

def check_atomsymbol(src_symbols: list, pro_smi: str) -> bool:
    try:
        pro_mol = Chem.MolFromSmiles(pro_smi)
        fig = Draw.MolToImage(pro_mol)
        for symbol in (symbols := list(set([atom.GetSymbol() for atom in pro_mol.GetAtoms()]))):
            print(symbol)
            if symbol not in src_symbols:
                return False
        return True
    except:
        return True

def smi_tokenize(smi):
    pattern = "(\[[^\]]+]|Br?|Cl?|su|OM|D|N|O|S|P|F|I|b|c|n|o|s|p|\(|\)|\.|=|#|-|\+|\\\\|\/|:|~|@|\?|>|\*|\$|\%[0-9]{2}|[0-9]|MW|u|v|r|l|E|US|heat|<|_)"
    compiled_pt = re.compile(pattern)
    tokens = [token for token in compiled_pt.findall(smi)]
    #assert smi == ''.join(tokens)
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

# @st.cache_data
# def load_model(model_name, cache_dir="models"): 
#     repo_name = "zohndai/tp_transformer-oxi-photo"
#     model_path = hf_hub_download(repo_id=repo_name, filename=model_name, cache_dir=cache_dir)
#     return model_path
	
# @st.cache_data
# def download(dimension):
# 	# name = 'Chem_Oxi_photo'
# 	destination_dir = 'models'
# 	os.makedirs(destination_dir, exist_ok=True)
	
# 	message_container = st.empty()


	# message_container.text("⏳ Downloading the model... Please waite")


    # fd_dict = {
    #     'fine_tune_step_49320_aop_plus_photo_best.pt': f'{name}_2025_0508'
    # }

    # for remote_file, local_base_name in fd_dict.items():
        
	# 下载模型
	# remote_file = model_collec[dimension]
	# model_path = load_model(remote_file, cache_dir=destination_dir)
	# time.sleep(0.1)
	# message_container.text("🚀 Model is ready!  Model version:TP-Transformer-%s"%(model_ver_collec[model_select] + "-dm-" + model_select))
	# return model_path


        # # 重命名下载的模型为自定义名称
        # current_file_path = model_path
        # new_file_path = os.path.join(destination_dir, local_base_name + ".pt")

        # if not os.path.exists(new_file_path):
        #     os.rename(current_file_path, new_file_path)


# @st.cache_data	
# def load_test_model(opt, model_path=None):
#     if model_path is None:
#         model_path = opt.models[0]
#     checkpoint = torch.load(model_path, map_location=lambda storage, loc: storage)

#     model_opt = ArgumentParser.ckpt_model_opts(checkpoint['opt'])#加载模型参数
#     ArgumentParser.update_model_opts(model_opt)
#     ArgumentParser.validate_model_opts(model_opt)
#     vocab = checkpoint['vocab']
#     if inputters.old_style_vocab(vocab):#False
#         fields = inputters.load_old_vocab(vocab, opt.data_type, dynamic_dict=model_opt.copy_attn)
#     else:
#         fields = vocab
#     model = build_base_model(model_opt, fields, use_gpu(opt), checkpoint, opt.gpu)
#     if opt.fp32:#False
#         model.float()
#     model.eval()
#     model.generator.eval()
#     return fields, model, model_opt
# def build_translator(opt, report_score, logger=None, out_file=None):
#     log_probs_out_file = None
#     target_score_out_file = None
#     if out_file is None:#True
#         out_file = codecs.open(opt.output, 'w+', 'utf-8')
        
#     if opt.log_probs:#False
#         log_prob_oout_file = codecs.open(opt.ouput + '_log_probs', 'w+', 'utf-8')
#         target_score_out_file = codecs.open(opt.output + '_gold_score', 'w+', 'utf-8')
        
#     load_test_model = onmt.decoders.ensemble.load_test_model if len(opt.models) > 1 else onmt.model_builder.load_test_model
#     fields, model, model_opt = load_test_model(opt)
    
#     scorer = onmt.translate.GNMTGlobalScorer.from_opt(opt)
    
#     translator = onmt.translate.Translator.from_opt(
#         model, fields, opt, model_opt, global_scorer=scorer, out_file=out_file, report_align=opt.report_align, \
#         report_score=report_score, logger=logger, log_probs_out_file=log_probs_out_file, target_score_out_file=target_score_out_file,
#     )
#     return translator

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
    page_title="TP-Transformer ∙ Making predictions",    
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

@st.dialog("How Can I Use TP-Transformer?", width=1920)
def show_video(video_url):
    # Bilibili 链接转换为嵌入格式
    if "bilibili.com" in video_url:
        # 提取视频 ID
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
        # "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/Exifa.gif"

	st.markdown(
	f"""
	<div style='display: flex; align-items: center;'>
	    <img src='{image_url}' style='width: 45px; height: 45px; margin-right: 5px;'>
	    <h1 style='margin: 0;'>TP-Transformer</h1>
	</div>
	""",
	unsafe_allow_html=True,
	)
	with st.expander("☄ User Guide"):
		bts = st.columns([1,1])
		if bts[0].button("YouTube"):
			show_video("https://youtu.be/SnTAHz9C_Dw")
		if bts[1].button("Bilibili"):
		# 使用专用嵌入格式
			show_video("https://www.bilibili.com/video/BV1FDKEzXEBD/?vd_source=3d9cc17a55b86c61b508fd2d611b27b3")
	with st.expander("🛠 Prediction Parameters"):
		model_select=st.selectbox("🎲Select Model Dimension",("256", "512", "molecular_transformer"), 0)

		st.subheader('💥Select ROSs that Drive Pollutant Degradation')
		ros_selct=st.selectbox('What ROSs? If not Sure, Select "Unknown"', ('HO∙','¹O₂','O₃','SO₄∙⁻','O₂∙⁻','3DOM*','MnO₄⁻','HOCl','Fe(VI)',\
		'Cl∙','ClO⁻','CO₃∙⁻','HFe(VI)','Cl₂','NO₂∙','Cl₂∙⁻','C₂H₃O₃∙','Cu(III)','C₃H₅O₂∙', \
		'NO∙','Fe(V)','Mn(III)', 'Fe(IV)','HSO₄∙','Mn(V)','ClO∙','O₂','BrO⁻',\
		'Cr₂O₇²⁻','Br∙','IO⁻','³OM*', 'C₂H₃O₂∙','HOBr','HSO₅⁻',\
		'IO₄⁻','Mn₂O₂','HNCl','Br₂','ClO₂∙','NO₃∙','I∙','HO₂⁻','HCO₃∙',\
		'S₂O₈∙⁻','SO₃∙⁻','IO₃⁻','Fe(III)','NO₂⁺','HOI', 'O', "Unkown"))
		#st.write('You selected:', ros_selct)
		#select = st.radio("Please specify the property or activity you want to predict", ('OH radical', 'SO4- radical', 'Koc', 'Solubility','pKd','pIC50','CCSM_H','CCSM_Na', 'Lipo','FreeSolv' ))
		st.subheader('🧪Which Precursors Generate ROSs')
		prec = st.text_input("Please enter the SMILES notation for the precursor(s), including the parent oxidant and any activator (if applicable), e.g. 'OO.[Fe+2]' for the fenton reagent H2O2/Fe2+, if not sure, leave this field blank", "")
		#if prec !='':
			#st.warning('Invalid chemical name or CAS number of precursors, please check it again or imput SMILES')
			#st.stop()
		
		st.subheader("⚡What Energy Input")
		methd_selct=st.selectbox("Please select the input energy for the ROSs generation",("UV light", "Heat", "Visible light", \
			       "Microwave", "Electricity", "Ultrasound", "Sunlight", "Infrared", "No energy input"),8)
		
		st.subheader('🌡️Enter the Reaction pH')
		pH_value = st.text_input("Keep two decimal places","")
	
		
	
	# Display slider for general selection
	#	pH_value = st.select_slider(
	#	    'Select a value:',
	#	    options=[round(x * 0.01, 2) for x in range(000, 1401)],
	#	    value=st.session_state.value
	#)
		
		# "+" and "-" buttons for fine-tuning
	
		st.subheader('⚖️Specify Probability Thresholds')
		thed_cols1 = st.columns(2)
		thed_cols2 = st.columns(2)
		thed_cols3 = st.columns(2)
	
		default_values = get_thred(ros_selct, methd_selct)
		
		thresholds = {}
		
		for i in range(5):
			thred_cols = thed_cols1 if i < 2 else (thed_cols2 if i < 4 else thed_cols3)
			j = i if i < 2 else (i-2 if i < 4 else i-4)
			with thred_cols[j]:
				thresholds[i] = st.number_input(
				    label=f"top{i+1} threshold:",
				    min_value=0.0,
				    max_value=1.0,
				    value=default_values[i],
				    format="%.9f",
				    step=1e-9,
				    help=f"default: {default_values[i]:.9f}"
				)





	
	with st.expander("☎ Contact Developer"):
		
		st.markdown("📧 Email: [zhen.h.dai@outlook.com](mailto:zhen.h.dai@outlook.com)")
		# st.markdown("📱 Wechat: your_wechat_id")
		st.markdown("📝 [Feedback](https://docs.qq.com/form/page/DVFdraEFYeEdCZEJ6)")


def run():
	st.subheader('🔬What Pollutant?')
	default_mol = st.text_input("Please input the SMILES notation for the pollutant, e.g. 'c1ccccc1' for benzene", "c1ccccc1")
	with st.expander("📌Show How to Get SMILES of Chemicals"):
		st.write('You can get SMILES of any molecules from PubChem https://pubchem.ncbi.nlm.nih.gov/ by typing Chemical name or ACS number')
	# # text input for manually input molecular SMILES
	# molecule = st.text_input("molecular strcuture（SMILES）", default_smiles)
	# Ketcher  molecule editor
	st.markdown(f"✍Or manually draw the target pollutant below:")
	# ketcher_html = """
	# <iframe src="https://lifescience.opensource.epam.com/ketcher/" width="800" height="600" style="background-color: #1e1e1e;"></iframe>
	# """
	
	# poll = st.components.v1.html(ketcher_html, height=600)
	
	poll = st_ketcher(default_mol,height=390)
	# Showing molecule SMILES from editor
	st.markdown(f"**Current SMILES：** `{poll}`")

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
		# cano_prec = Chem.MolToSmiles(Chem.MolFromSmiles(prec))
	except:
		st.warning("⚠️invalid precursors's SMILES, please check it again")
		cano_prec = prec
		# st.stop()
	
	try:
		cano_pollu_mol = Chem.MolFromSmiles(poll)
		cano_pollu = Chem.MolToSmiles(cano_pollu_mol)
		pollu_atomsymbol = [atom.GetSymbol() for atom in cano_pollu_mol.GetAtoms()]
		# cano_pollu = Chem.MolToSmiles(Chem.MolFromSmiles(poll))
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
			st.stop()
		# if all([not(prec), not(ros_smi)]):
		# 	st.warning("⚠️At least one of 'ROSs' and 'precursors' should be given, please check your input again")
		# 	st.stop()
		# model_path = download(model_select)
		# message_container = st.empty()
		# message_container.text("⚙️ Model version:TP-Transformer-%s"%(model_ver_collec[model_select] + "-dm-" + model_select))
		# 创建一个空的容器
		# placeholder = st.empty()
		# with placeholder.container():
		#     st.markdown("""
		#         <div style="display: flex; justify-content: center; align-items: center; height: 150px;">
		#             <div class="loader"></div>
		#         </div>
		#         <style>
		#         .loader {
		#           border: 8px solid #f3f3f3; /* Light gray */
		#           border-top: 8px solid #00ff00; /* Green */
		#           border-radius: 50%;
		#           width: 70px;
		#           height: 70px;
		#           animation: spin 1s linear infinite;
		#         }
		
		#         @keyframes spin {
		#           0% { transform: rotate(0deg); }
		#           100% { transform: rotate(360deg); }
		#         }
		#         </style>
		#     """, unsafe_allow_html=True)

		    
		#     st.markdown("<p style='text-align:center;'>predicting...</p>", unsafe_allow_html=True)
		#     time.sleep(10)

		# 创建空容器用于加载提示
		# placeholder = st.empty()
		# # 显示小型圆圈加载提示（嵌入式样式）
		# with placeholder.container():
		# 	st.markdown("""
		# 	<div style="display: flex; align-items: center; font-size: 17px;">
		# 	<div class="mini-loader" style="margin-right: 10px;"></div>
		# 	<span><b>Predicting ...</b> <span style="color: #00dd00;"> </span> </span>
		# 	</div>
			
		# 	<style>
		# 	.mini-loader {
		# 	border: 3px solid #3F4246;
		# 	border-top: 3px solid #FF4E00;
		# 	border-radius: 50%;
		# 	width: 21px;
		# 	height: 21px;
		# 	animation: spin 0.8s linear infinite;
		# 	}
			
		# 	@keyframes spin {
		# 	0% { transform: rotate(0deg); }
		# 	100% { transform: rotate(360deg); }
		# 	}
		# 	</style>
		# 	""", unsafe_allow_html=True)


		
		# placeholder = st.empty()

		# with placeholder.container():
		# 	st.markdown(
		# 	"""
		# 	<div style="display: flex; align-items: center; font-size: 17px;">
		# 	    <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/predicting-4.gif" alt="loading" style="width: 32px; height: 32px; margin-right: 10px; margin-left: 0px;" />
		# 	    <span><b>Predicting . . .</b></span>
		# 	</div>
		# 	""",
		# 	unsafe_allow_html=True
		# 	)


		parser_tsl = ArgumentParser(description="translate.py")
		opts.config_opts(parser_tsl)
		opts.translate_opts(parser_tsl)
		args_tsl = ['-model', '', \
			    '-src', 'src.txt', \
			    '-output', 'predictions.txt', \
			    '-n_best', '5', \
			    '-beam_size', '10', \
			    '-max_length', '300', \
			    '-batch_size', '64']
		opt_tsl = parser_tsl.parse_args(args_tsl)
		ArgumentParser.validate_translate_opts(opt_tsl)
		#logg1er = init_logger(opt_tsl.log_file)
	#model_path = opt_tsl.models[0]
		
		# checkpoint = torch.load(model_path, map_location=lambda storage, loc: storage)
		# vocab = checkpoint['vocab']
		# translator = build_translator(opt_tsl, report_score=True)
		# src_shards_tsl = split_corpus(opt_tsl.src, opt_tsl.shard_size) # list(islice(f, shard_size))
		# tgt_shards_tsl = split_corpus(opt_tsl.tgt, opt_tsl.shard_size)
		# shard_pairs_tsl = zip(src_shards_tsl, tgt_shards_tsl)
		# for i, (src_shard_tsl, tgt_shard_tsl) in enumerate(shard_pairs_tsl): # 0, ([src], None)
		# 	#logger.info("Translating shard %d." % i) # 
		# 	translator.translate(
		# 	    src=src_shard_tsl,
		# 	    tgt=tgt_shard_tsl,
		# 	    src_dir=opt_tsl.src_dir, #''
		# 	    batch_size=opt_tsl.batch_size, # 64
		# 	    batch_type=opt_tsl.batch_type, # sents
		# 	    attn_debug=opt_tsl.attn_debug, # False
		# 	    align_debug=opt_tsl.align_debug # False
		# 	)

		
		# placeholder.empty()
		predict_with_lock(model_select, opt_tsl)
		st.success("Predicted Products:")
		
		dp_smis = pd.read_csv(opt_tsl.output,header=None)
		confid = pd.read_csv(
			opt_tsl.output.replace(".txt", "_confidence.csv"),
			header=None, names=["confidence"]
		)
		smis_li=[".".join(list(set(cano_smi("".join(dp_smi.split(" "))).split(".")))) for dp_smi in dp_smis[0]]
		if len(smis_li) != 5:
			smis_li += [""] * (5 - len(smis_li))
		# recurr_list = []
		for i in range(5):
			list_cache = list([cano_pollu])
			# smils_i = smis_li[i].split(".")
			# smis_li[i] = ".".join([smiles for smiles in smils_i if all([smiles not in list_cache, check_atomsymbol(src_symbol ,smiles)])])
			smis_li[i] = ".".join([smiles for smiles in smis_li[i].split(".") if all([smiles not in list_cache, check_atomsymbol(src_symbol, smiles)])])
			

		
		
		for i, smi in enumerate(smis_li[:5], start=1):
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
   
		Fig1_col,Fig2_col,Fig3_col,Fig4_col,Fig5_col, = st.columns([1]*5)
		#Fig6_col, Fig7_col,Fig8_col,Fig9_col,Fig10_col, = st.columns([1]*10)
		conf1_col,conf2_col,conf3_col,conf4_col,conf5_col, = st.columns([1]*5)
		for i in range(1,6):
			try:
				cano_pro = Chem.MolToSmiles(Chem.MolFromSmiles(smis_li[i-1]))
				exec(f"top{i}_fig = Draw.MolToImage(Chem.MolFromSmiles(smis_li[i-1]))")
				eval(f"Fig{i}_col").image(eval(f"top{i}_fig"), caption = f'TOP-{i}')
			except:
				eval(f"Fig{i}_col").image("invalsmi.jpg", caption = f'TOP-{i}', use_container_width=True)
			# eval(f"conf{i}_col").text(f"confidence:{confid["confidence"][i-1]:5f}")
			color = "#00ff00" if confid['confidence'][i-1] >= np.float64(thresholds[i-1]) else "#ff9900"
			eval(f"conf{i}_col").markdown(
				f"""
			    <div style='
       				text-align: center;color:{color};font-family: monospace;'> confidence: {confid['confidence'][i-1]:.5f}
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
	run()
	
