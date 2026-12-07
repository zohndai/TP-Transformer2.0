import threading
import time
import os
import gdown
import torch
import codecs
from onmt.utils.misc import split_corpus
from onmt.utils.parse import ArgumentParser
import onmt.inputters
from onmt.model_builder import build_base_model
import onmt.translate
import streamlit as st
from huggingface_hub import hf_hub_download
import shutil
from pathlib import Path

# 全局锁和队列
lock = threading.Lock()
queue = []
MAX_WAIT_SECONDS = 150

# def print_dir_structure(start_path, indent=""):
#     for item in os.listdir(start_path):
#         item_path = os.path.join(start_path, item)
#         print(indent + "|-- " + item)
#         if os.path.isdir(item_path):
#             print_dir_structure(item_path, indent + "    ")

# 模型集合
model_collec = {"256":"fine_tune_step_49320_aop_plus_photo_best.pt", "512": "fine_tune_step_44460_best-512.pt", "molecular_transformer":"molecular-transformer.pt"} 
model_ver_collec = {"256":"20250608-2.0.0", "512": "20250508-1.1.0", "molecular_transformer":"Molecular-Transformer_MIT"} 


@st.cache_data(show_spinner="Downloading model...")
def download_model_from_hgf(
    file_id: str,
    model_name: str,
    revision: str = "main",
) -> str:
    # file_id 是仓库中的文件路径，例如 "model.pt"，
    # 如果文件在子目录中，则应为 "checkpoints/model.pt"。
    # model_name 保留用于兼容原有调用和错误提示。
    try:
        final_path = hf_hub_download(
            repo_id="zohndai/tp_transformer-oxi-photo",
            filename=file_id,
            cache_dir="models",
            revision=revision,
        )

        if not Path(final_path).is_file():
            raise FileNotFoundError(f"模型文件不存在：{final_path}")

        return final_path

    except Exception as e:
        st.error(f"模型 {model_name} 下载或定位失败：{e}")
        raise
# def download_model_from_hgf(file_id: str, model_name: str,) -> str:
#     destination_dir = 'models'
#     os.makedirs(destination_dir, exist_ok=True)
#     final_path = os.path.join("models/models--zohndai--tp_transformer-oxi-photo/snapshots/e41b8da008c5aed9a1214fee104220e93a2346a6", f'{model_name}.pt')

#     if not os.path.exists(final_path):
#         # url = f'https://drive.google.com/uc?id={file_id}'
#         try:
#             repo_name = "zohndai/tp_transformer-oxi-photo"
#             model_dir = hf_hub_download(repo_id=repo_name, filename=file_id, cache_dir=destination_dir)
#             # gdown.download(url, model_path, quiet=True)
#             # st.warning(f"{model_dir}")
#             os.rename(model_dir, final_path)
#             return final_path
#         except (OSError, shutil.Error) as e:
#             st.warning(f"Loading or save model failed: {e}")
#         # 清理可能残留的文件
#             if os.path.exists(final_path):
#                 os.remove(final_path)
#             raise
#     return final_path

@st.cache_resource(show_spinner="Loading model...")
def load_tp_transformer_model(_opt, model_path: str):
    checkpoint = torch.load(model_path, map_location=lambda storage, loc: storage)
    model_opt = ArgumentParser.ckpt_model_opts(checkpoint['opt'])
    ArgumentParser.update_model_opts(model_opt)
    ArgumentParser.validate_model_opts(model_opt)
    vocab = checkpoint['vocab']

    if onmt.inputters.old_style_vocab(vocab):
        fields = onmt.inputters.load_old_vocab(vocab, _opt.data_type, dynamic_dict=model_opt.copy_attn)
    else:
        fields = vocab

    model = build_base_model(model_opt, fields, use_gpu(_opt), checkpoint, _opt.gpu)
    if _opt.fp32:
        model.float()
    model.eval()
    model.generator.eval()
    return fields, model, model_opt

def use_gpu(opt):
    return opt.gpu > -1 and torch.cuda.is_available()

def predict_with_lock(model_select, opt_tsl):
    my_turn = threading.Event()
    queue.append(my_turn)

    info_holder = st.empty()

    start_time = time.time()
    while queue[0] is not my_turn:
        elapsed = time.time() - start_time
        if elapsed > MAX_WAIT_SECONDS:
            queue.remove(my_turn)
            st.warning("Quene timeout. Please try later")
            return

        remaining = MAX_WAIT_SECONDS - int(elapsed)
        queue_pos = len(queue) - 1

        with info_holder.container():
            st.markdown(f"""
                <style>
                    .quene-text {{
                        padding: 0 !important;
                        margin: 0 !important;
                        font-size:15px !important;
                        color: #00ff00 !important;
                    }}
                    .quene-box {{
                        display: flex;
                        align-items: center;
                        font-family: sans-serif;
                        background-color: #000000;
                        padding: 0px;
                        border-radius: 6px;
                        margin: 0px;
                    }}
                </style>
                <div class="quene-box">
                    <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/predicting-4.gif" alt="loading" style="width:32px; height:32px; margin-right: 10px;" />
                    <span class="quene-text">
                        <b>High traffic, please wait...（Max wait time: {remaining}s）</b>
                    </span>
                <!-- </div> 
                 <div style="font-size:14px; color:#555; margin-left: 5px;"> 
                    🧑‍💻 In queue，<b>{queue_pos}</b> request(s) ahead of you... 
                 </div> 
                -->
            """, unsafe_allow_html=True)

        # 不再清空占位符，保持页面稳定
        time.sleep(1)

    # 当前线程排到时，清空提示信息
    info_holder.empty()
    try:
        with lock:
            model_path = download_model_from_hgf(
                model_collec[model_select],
                model_select
            )
            message_container = st.empty()
            message_container.text("🚀 Model is ready!  Model version:TP-Transformer-%s"%(model_ver_collec[model_select]))
           
            fields, model, model_opt = load_tp_transformer_model(opt_tsl, model_path)
            # st.warning("this is 5///")

            
            translator = onmt.translate.Translator.from_opt(
                model, fields, opt_tsl, model_opt,
                global_scorer=onmt.translate.GNMTGlobalScorer.from_opt(opt_tsl),
                out_file=codecs.open(opt_tsl.output, 'w+', 'utf-8'),
                report_score=True
            )

            src_shards_tsl = split_corpus(opt_tsl.src, opt_tsl.shard_size)
            tgt_shards_tsl = split_corpus(opt_tsl.tgt, opt_tsl.shard_size)
            shard_pairs_tsl = zip(src_shards_tsl, tgt_shards_tsl)
            
            placeholder = st.empty()
            with placeholder.container():
                st.markdown(f"""
                    <div style="display: flex; font-size: 17px; align-items: center;">
                        <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/predicting-4.gif" alt="loading" style="width:32px; height:32px; margin-right: 10px; margin-left: 0px;"/>
                        <span><b> Predicting . . . </b> </span>
                        </div>
                    """, unsafe_allow_html=True)
            
            for src_shard_tsl, tgt_shard_tsl in shard_pairs_tsl:
                translator.translate(
                    src=src_shard_tsl,
                    tgt=tgt_shard_tsl,
                    src_dir=opt_tsl.src_dir,
                    batch_size=opt_tsl.batch_size,
                    batch_type=opt_tsl.batch_type,
                    attn_debug=opt_tsl.attn_debug,
                    align_debug=opt_tsl.align_debug
                )

            placeholder.empty()
    finally:
        queue.remove(my_turn)
