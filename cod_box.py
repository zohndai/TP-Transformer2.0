# codebox.py

import streamlit as st
from streamlit.components.v1 import html
import uuid

def load_codebox_resources():
    st.markdown("""
    <link href="https://fonts.googleapis.com/css2?family=Inconsolata:wght@400;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@fortawesome/fontawesome-free@6.5.2/css/all.min.css">
    """, unsafe_allow_html=True)

# def codebox_html(code_dict: dict, default="pip"):

#     unique_id = str(uuid.uuid4()).replace("-", "_")
#     options_html = "\n".join([
#         f'<option value="{key}" {"selected" if key == default else ""}>{key}</option>'
#         for key in code_dict
#     ])
#     js_code_map = str(code_dict).replace("'", '"')  # 将字典转为 JS 兼容的字符串

#     return f"""
#     <style>
#     .block-container {{
#         padding: 0 !important;
#     }}
#     .code-container {{
#         max-width: 800px;
#         margin: 0 auto !important;
#         padding: 0 !important;
#         border-radius: 1rem;
#         overflow: hidden;
#         box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04);
#         font-family: 'Inconsolata', monospace;
#     }}
    
#     .terminal-header {{
#         background-color: #2D3748;
#         padding: 1rem 2rem;
#         display: flex;
#         justify-content: space-between;
#         align-items: center;
#     }}
#     .dots-container span {{
#         display: inline-block;
#         width: 0.8rem;
#         height: 0.8rem;
#         border-radius: 50%;
#         margin-right: 0.4rem;
#     }}
#     .dot-red {{ background: #f56565; }}
#     .dot-yellow {{ background: #ecc94b; }}
#     .dot-green {{ background: #48bb78; }}
#     .package-selector {{
#         background-color: #2D3748;
#         color: white;
#         border: none;
#         border-radius: 12px;
#         padding: 0.4rem 1rem;
#         font-size: 14px;
#     }}
#     .package-selector:hover {{
#         background-color: white;
#         color: #000000;
#     }}
#     .code-content {{
#         background-color: white;
#         display: flex;
#         align-items: center;
#         padding: 1rem 2rem;
#         font-size: 1.2rem;
#         position: relative;
#     }}
#     .dollar-sign {{
#         margin-right: 1rem;
#         font-weight: bold;
#         color: #2D3748;
#     }}
#     .code-text {{
#         margin-right: auto;
#         color: #2D3748;
#     }}
#     .copy-button {{
#         width: 30px;
#         height: 30px;
#         display: flex;
#         align-items: center;
#         justify-content: center;
#         background-color: transparent;
#         color: #A0AEC0;
#         cursor: pointer;
#         padding: 1px;
#         border-radius: 50%;
#         transition: all 0.3s ease;
#     }}
#     .copy-button:hover {{
#         color: white;
#         background-color: #ED8936;
#     }}
#     .success-message {{
#         position: fixed;
#         top: 20px;
#         right: 20px;
#         background: #42423f;
#         color: white;
#         padding: 10px 20px;
#         border-radius: 8px;
#         font-size: 14px;
#         opacity: 0;
#         transition: opacity 0.3s ease;
#         z-index: 1000;
#     }}
#     </style>

#     <script>
#     const CODE_MAP_{unique_id} = {js_code_map};

#     function updateCode_{unique_id}(select) {{
#         const newVal = select.value;
#         document.getElementById("code-text-{unique_id}").innerText = CODE_MAP_{unique_id}[newVal];
#     }}

#     function copyToClipboard_{unique_id}(text) {{
#         navigator.clipboard.writeText(text).then(() => {{
#             const message = document.getElementById('success-message-{unique_id}');
#             message.style.opacity = '1';
#             setTimeout(() => {{
#                 message.style.opacity = '0';
#             }}, 2000);
#         }}).catch(err => {{
#             console.error('Copy failed:', err);
#         }});
#     }}
#     </script>

#     <div class="code-container">
#         <div class="terminal-header">
#             <div class="dots-container">
#                 <span class="dot-red"></span>
#                 <span class="dot-yellow"></span>
#                 <span class="dot-green"></span>
#             </div>
#             <select class="package-selector" onchange="updateCode_{unique_id}(this)">
#                 {options_html}
#             </select>
#         </div>
#         <div class="code-content">
#             <div class="dollar-sign">$</div>
#             <div class="code-text" id="code-text-{unique_id}">{code_dict[default]}</div>
#             <div class="copy-button" onclick="copyToClipboard_{unique_id}(document.getElementById('code-text-{unique_id}').innerText)">
#                 <svg style="transform: translateX(2px) translateY(2px);" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 32 32" stroke="#888" stroke-width="2" fill="#ffffff">
#                     <rect x="9" y="3" width="14" height="14" rx="2" ry="2"/>
#                     <rect x="3" y="9" width="14" height="14" rx="2" ry="2"/>
#                 </svg>
#             </div>
#         </div>
#     </div>
#     <div class="success-message" id="success-message-{unique_id}">Copied!</div>
#     """
# html(html_code, height=200)



def codebox(code_dict: dict, default="pip"):
    unique_id = str(uuid.uuid4()).replace("-", "_")
    options_html = "\n".join([
        f'<option value="{k}" {"selected" if k == default else ""}>{k}</option>'
        for k in code_dict
    ])
    js_map = str(code_dict).replace("'", '"')

    html_code = f"""
    <style>
    /* Link 样式 */
    .readmore-link {{
        cursor: pointer;
        color: rgba(255,255,255,0.6);
        text-decoration: none;
        transition: all 0.2s ease;
        font-size: 15px;
    }}
    .readmore-link:hover {{
        text-decoration: underline;
        color: white;
    }}

    /* Codebox overlay */
    #codebox-overlay-{unique_id} {{
        display: none;
        position: fixed;
        top: 0; left: 0;
        width: 100vw; height: 100vh;
        background-color: rgba(0, 0, 0, 0.7);
        z-index: 9999;
        justify-content: center;
        align-items: center;
    }}
    .code-container {{
        max-width: 800px;
        margin: 0 auto;
        border-radius: 1rem;
        overflow: hidden;
        box-shadow: 0 20px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04);
        font-family: 'Inconsolata', monospace; 
    }}
    .terminal-header {{
        background-color: #2D3748;
        padding: 1rem 2rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }}
    .dots-container span {{
        display: inline-block;
        width: 0.8rem;
        height: 0.8rem;
        border-radius: 100%;
        margin-right: 0.4rem;
    }}
    .dot-red {{ background: #f56565; }}
    .dot-yellow {{ background: #ecc94b; }}
    .dot-green {{ background: #48bb78; }}
    .package-selector {{
        background-color: #2D3748;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.4rem 1rem;
        font-size: 14px;
    }}
    .package-selector:hover{{
        background-color: white;
        color:black;
    }}
    .code-content {{
        background-color: white;
        display: flex;
        align-items: center;
        padding: 1rem 2rem;
        font-size: 1.2rem;
        position: relative;
    }}
    .dollar-sign {{
        margin-right: 1rem;
        font-weight: bold;
        color: #2D3748;
    }}

    .close-btn {{
    position: absolute;
    top: 25px;
    right: 45px;
    font-size: 26px;
    font-weight: bold;
    color: white;
    cursor: pointer;
    }}
    
    .code-text {{
        margin-right: auto;
        color: #2D3748;
    }}
    .copy-button {{
        width: 40px !important;
        height: 40px !important;
        min-width: 40px;
        min-height: 40px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 50%;
        background-color: transparent;
        color: #A0AEC0;
        cursor: pointer;
        padding: 2px;
        margin-left: 1rem;
        flex-shrink: 0;
        transition: all 0.3s ease;
    }}
    .copy-button:hover {{
        color: white;
        background-color: #ED8936;
    }}
    .copy-button svg{{
        transform: translateX(2.6px) translateY(3.2px);
        transition: transform 0.1s ease;
    }}
    .copy-button:hover svg{{
        transform: translateX(2.6px) translateY(3.2px) scale(1.1);
        fill: #ED8936;
        stroke: #ffffff;
    }}
    .success-message {{
        position: fixed;
        top: 100px;
        right: 50px;
        background: #000000;
        color: white;
        padding: 10px 20px;
        border-radius: 8px;
        font-size: 16px;
        opacity: 0;
        transition: opacity 0.3s ease;
        z-index: 1000;
    }}
    </style>

    <script>
    function toggleCodebox_{unique_id}() {{
        const el = document.getElementById("codebox-overlay-{unique_id}");
        if (el.style.display === "flex") {{
            el.style.display = "none";
        }} else {{
            el.style.display = "flex";
        }}
    }}

    
    const CODE_MAP_{unique_id} = {js_map};

    function updateCode_{unique_id}(select) {{
        const val = select.value;
        document.getElementById("code-text-{unique_id}").innerText = CODE_MAP_{unique_id}[val];
    }}

    function copyToClipboard_{unique_id}(text) {{
        navigator.clipboard.writeText(text).then(() => {{
            const msg = document.getElementById("success-message-{unique_id}");
            msg.style.opacity = '1';
            setTimeout(() => {{
                msg.style.opacity = '0';
            }}, 2000);
        }}).catch(err => {{
            console.error('Copy failed:', err);
        }});
    }}
    </script>

    <div style="font-family: 'Arial, sans-serif' !important; padding-bottom: 0 !important; margin-bottom: 0 !important; text-align: center; color: white;">
        <p>✨TP-Transformer platform is powered by advanced machine learning models to assist users in predicting the transformation 
    products of aqueous organic pollutants in chemical oxidation processes. TP-Transformer is now capable of predicting both the 
    degradation products and pathways of organic pollutants. It utilizes SMILES notation to represent chemical structures.   
        </p>
        <p>🌟TP-Transformer is built on a Transformer architecture. It accepts pollutant SMILES, oxidative species, and reaction 
    conditions (e.g., pH) as inputs, and outputs the SMILES of the degradation products. This model can predict not only degradation
    intermediates but also complete degradation pathways. The prediction of degradation pathways is achieved through an iterative 
    process, where the degradation product predicted by TP-Transformer is used as input for subsequent predictions. This process 
    continues until the model predicts CO<sub>2</sub> or when the predicted chemicals remain unchanged (i.e., non-degradable), 
    indicating the formation of the final degradation products (Figure 1). 
        </p>
    </div>

    <!-- Text + Cite Us 紧贴图片 -->
    <div style="font-family: 'Arial, sans-serif' !important; text-align: center; display: flex; gap: 1rem; justify-content: left; margin-bottom: 0.5rem !important;">
        <a class="readmore-link" href="https://pubs.acs.org/doi/10.1021/acs.est.5c02701" target="_blank">Readmore</a>
        <span class="readmore-link" onclick="toggleCodebox_{unique_id}()">Cite us</span>
    </div>

    <!-- 模拟图片 -->
    <div style="text-align: center;">
        <img src='https://raw.githubusercontent.com/dzh-xh/caches/main/img/workflow.png' style='width:80%; max-width:890px;' alt='Figure 1'>
        <p style="font-family: 'Arial, sans-serif' !important; font-size:0.9rem; color: white; margin-top: 0px;"> Figure 1. The workflow that TP-Transformer makes predictions</p>
    </div>

    <div id="codebox-overlay-{unique_id}"  style="display: none;">
        <div class="close-btn" onclick="toggleCodebox_{unique_id}()">✕</div>
        <div class="code-container">
            <div class="terminal-header">
            <div class="dots-container">
                <span class="dot-red"></span>
                <span class="dot-yellow"></span>
                <span class="dot-green"></span>
            </div>
            <select class="package-selector" onchange="updateCode_{unique_id}(this)">
                {options_html}
            </select>
        </div>
        <div class="code-content">
            <div class="dollar-sign">$</div>
            <div class="code-text" id="code-text-{unique_id}">{code_dict[default]}</div>
            <div class="copy-button" onclick="copyToClipboard_{unique_id}(document.getElementById('code-text-{unique_id}').innerText)">
                <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32" stroke="#888" stroke-width="2" fill="#ffffff">
                    <rect x="9" y="3" width="14" height="14" rx="2" ry="2"/>
                    <rect x="3" y="9" width="14" height="14" rx="2" ry="2"/>
                </svg>
            </div>
        </div>
    </div>
    <div style="font-family: 'Arial, sans-serif' !important;" class="success-message" id="success-message-{unique_id}">✓ Copied!</div>
    """
    load_codebox_resources()
    html(html_code, height=420, scrolling=True)


def toggle_codebox(label="Cite us", code_dict=None, default="pip"):
    load_codebox_resources()
    if code_dict is None:
        code_dict = {
            "pip": "pip install tp-transformer",
            "conda": "conda install tp-transformer -c conda-forge"
        }

    unique_id = str(uuid.uuid4()).replace("-", "_")
    codebox = codebox_html(code_dict, default)
    

