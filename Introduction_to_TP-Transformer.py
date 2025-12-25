import streamlit as st
import pandas as pd
from PIL import Image
import streamlit.components.v1 as components
import random
import datetime
import streamlit as st
from streamlit.components.v1 import html
from cod_box import codebox

def typing_animation(
    texts: list,
    height: int = 80,
    font_size: str = "2.1rem",
    color: str = "white",
    font_family: str = "Arial, sans-serif",
    gradient: bool = False
):
    # JS 数组拼接
    js_array = "[" + ", ".join([f'"{t}"' for t in texts]) + "]"

    # 可选的渐变文字样式
    gradient_css = (
        """
        background: linear-gradient(90deg, #ff8a00, #e52e71);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        """
        if gradient else f"color: {color};"
    )

    components.html(
        f"""
        <div class="header-content" style="padding: 0 !important; margin: 0 !important;">
            <h2 class="type-animation" id="typewriter"></h2>
        </div>
        <style>
        .header-content {{
            gap: 0.0rem;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: flex-start;
            min-height: 30vh;
            padding: 0rem !important;
            text-align: center;
        }}

        .type-animation {{
            margin-top: 0;
            margin-bottom: 0;
            font-size: {font_size};
            white-space: nowrap;
            border-right: 4px solid #FC6340;
            overflow: hidden;
            display: inline-block;
            animation: blink-caret 0.75s step-end infinite;
            font-family: {font_family};
            font-weight: 600;
            {gradient_css}
            text-shadow: 0 0 12px rgba(229, 46, 113, 0.5);
        }}

        @keyframes blink-caret {{
            50% {{ border-color: transparent; }}
        }}
        </style>

        <script>
        const texts = {js_array};
        const speed = 100;
        const eraseSpeed = 50;
        const pause = 1500;

        let textIndex = 0;
        let charIndex = 0;
        let typing = true;
        const element = document.getElementById("typewriter");

        function type() {{
            const currentText = texts[textIndex];

            if (typing) {{
                if (charIndex < currentText.length) {{
                    element.textContent += currentText.charAt(charIndex);
                    charIndex++;
                    setTimeout(type, speed);
                }} else {{
                    typing = false;
                    setTimeout(type, pause);
                }}
            }} else {{
                if (charIndex > 0) {{
                    element.textContent = currentText.substring(0, charIndex - 1);
                    charIndex--;
                    setTimeout(type, eraseSpeed);
                }} else {{
                    typing = true;
                    textIndex = (textIndex + 1) % texts.length;
                    setTimeout(type, speed);
                }}
            }}
        }}

        document.addEventListener("DOMContentLoaded", function() {{
            type();
        }});
        </script>
        """,
        height=height,
    )


today = datetime.datetime.today()
this_year = today.year

st.set_page_config(
    page_title="TP-Transformer2.0 ∙ Introduction ",    
    page_icon="logo2.png",        
    layout="wide",                
    initial_sidebar_state="collapsed" 
)



st.markdown("""
    <style>
    a[href="https://streamlit.io/cloud"],
    ._viewerBadge_nim44_23 {
        display: none !important;
    }
    </style>
""", unsafe_allow_html=True)






if "show_animation" not in st.session_state:
    st.session_state.show_animation = True
if "show_introduction" not in st.session_state:
    st.session_state.show_introduction = False
    
# 鼠标点击屏幕显示特效
# click_effect = """
# <!-- Click Explosion Starburst Effect -->
# <style>
# .click-star {
#   position: absolute;
#   width: 6px;
#   height: 6px;
#   background: radial-gradient(circle, #fff 0%, #ff69b4 70%, transparent 100%);
#   border-radius: 50%;
#   pointer-events: none;
#   animation: explode 0.6s ease-out forwards;
#   box-shadow: 0 0 8px #ff69b4, 0 0 12px #ff1493;
#   z-index: 99999;
# }

# @keyframes explode {
#   0% {
#     transform: scale(1);
#     opacity: 1;
#   }
#   100% {
#     transform: scale(3.2);
#     opacity: 0;
#   }
# }
# </style>
# <script>
# document.addEventListener("click", function(e) {
#   for (let i = 0; i < 12; i++) {
#     const star = document.createElement("div");
#     star.className = "click-star";
#     const angle = (Math.PI * 2 * i) / 12;
#     const distance = Math.random() * 40 + 20;
#     star.style.left = (e.clientX + Math.cos(angle) * distance) + "px";
#     star.style.top = (e.clientY + Math.sin(angle) * distance) + "px";
#     document.body.appendChild(star);
#     setTimeout(() => star.remove(), 600);
#   }
# });
# </script>
# """
# components.html(click_effect, height=80, width=80)

st.markdown(
    """
    <style>
    .visitor-box {
    padding-left: 1.5rem;
    padding-top: 2rem;
    padding-bottom: 0.5rem;
    }
@media (max-width: 768px) {
    .visitor-box {
        padding-left: 1rem;
        padding-top: 0.8rem;
        padding-bottom: 0.5rem;
        }
    }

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
            font-size: 1.8rem !important;
        }
        /* 大屏幕 - 内容更大 */
        .stSidebar .stExpander .st-emotion-cache-1pbsqtx {
            font-size: 1.5rem !important;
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
    div.stButton > button:first-child {
    background: linear-gradient(90deg, #ff8a00, #e52e71) !important;
    border: none !important;
    border-radius: 50px !important;
    padding: 1rem 3rem !important;
    font-size: 0.5rem !important;
    font-weight: 650 !important;
    color: white !important;
    cursor: pointer !important;
    transition: all 0.3s ease !important;
    box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2) !important;
    display: block !important;
    margin: 0.5rem auto 0.5rem auto !important;  /* 改这里，减少按钮上边距 */
    width: fit-content !important;
    }

    div.stButton > button:hover {
        transform: translateY(-5px) !important;
        background: white !important;
        color: black !important;
        box-shadow: 0 15px 30px rgba(0, 0, 0, 0.3) !important;
    }
    
    div.stButton > button:focus {
        outline: none !important;
        box-shadow: 0 0 0 0.2rem rgba(229, 46, 113, 0.5) !important;
    }
    div.stButton > button:active{
        background: #FC6340 !important;
        transform: translateY(0) scale(0.98) !important;
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2) !important; /* 减小的阴影 */
        transition: all 0.01s ease !important;
    }
    .main > div {
        padding-top: 0;
        padding-bottom: 0;
    }
    .header-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: flex-start;  /* 原本是center，这里让内容靠顶部 */
    min-height: 30vh;              /* 从100vh改为30vh，减少占用高度 */
    padding-top: 8rem;             /* 顶部内边距，可根据需要微调 */
    text-align: center;
    z-index: 1;
    position: relative;
    }
    
    .name {
        font-size: 3.5rem !important;
        font-weight: 800 !important;
        margin-bottom: 0rem !important;
        line-height: 1.1;
        background: linear-gradient(90deg, #ff8a00, #e52e71);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 0 20px rgba(229, 46, 113, 0.5);
    }
    
    .title {
        font-size: 2.5rem;
        margin-bottom: 3rem;
        color: rgba(255, 255, 255, 0.8);
    }
    body {
        display: flex;
        flex-direction: column;
        min-height: 100vh;
        margin: 0;
        padding: 0;
    }
    #tsparticles-container {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        z-index: -1;
    }
    /* .stApp {min-height: 100vh;background: transparent !important;} */
    .block-container {
        padding: 0 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# st.markdown("""
# <style>
#     /* 响应式侧边栏宽度 */
#     @media (min-width: 1200px) {
#         section[data-testid="stSidebar"] {
#             width: 20% !important;
#         }
#     }
    
#     @media (max-width: 1199px) and (min-width: 768px) {
#         section[data-testid="stSidebar"] {
#             width: 20% !important;
#         }
#     }
    
#     @media (max-width: 767px) {
#         section[data-testid="stSidebar"] {
#             width: 100% !important;
#         }
#     }
    
#     /* 侧边栏 Expander 标题样式 */
#     .stSidebar .st-emotion-cache-1b9x4hl {
#         font-size: 1.4rem !important;      /* 默认大小 */
#         font-weight: 600 !important;
#         color: #1e3a8a !important;
#         padding: 0.8rem 1rem !important;
#     }
    
#     /* 侧边栏 Expander 内容样式 */
#     .stSidebar .stExpander .st-emotion-cache-1pbsqtx {
#         font-size: 1.1rem !important;      /* 默认大小 */
#         line-height: 1.6 !important;
#         color: #374151 !important;
#     }
    
#     /* 响应式字体大小调整 */
#     @media (min-width: 1200px) {
#         /* 大屏幕 - 标题更大 */
#         .stSidebar .st-emotion-cache-1b9x4hl {
#             font-size: 1.6rem !important;
#         }
#         /* 大屏幕 - 内容更大 */
#         .stSidebar .stExpander .st-emotion-cache-1pbsqtx {
#             font-size: 1.2rem !important;
#         }
#     }
    
#     @media (max-width: 767px) {
#         /* 小屏幕 - 标题稍小 */
#         .stSidebar .st-emotion-cache-1b9x4hl {
#             font-size: 1.3rem !important;
#             padding: 0.6rem 0.8rem !important;
#         }
#         /* 小屏幕 - 内容稍小 */
#         .stSidebar .stExpander .st-emotion-cache-1pbsqtx {
#             font-size: 1.0rem !important;
#         }
#     }
    
#     /* Expander 图标大小调整 */
#     .stSidebar .stExpander .st-emotion-cache-1b9x4hl svg {
#         width: 1.5rem !important;
#         height: 1.5rem !important;
#     }
    
#     /* 侧边栏内容溢出处理 */
#     section[data-testid="stSidebar"] > div {
#         overflow-y: auto;
#         max-height: 100vh;
#     }
# </style>
# """, unsafe_allow_html=True)

with st.sidebar:
    image_url = (
    "https://raw.githubusercontent.com/dzh-xh/caches/main/img/atom.gif"
        # "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/Exifa.gif"
    )

    st.markdown(
    f"""
    <div style='display: flex; align-items: center;'>
        <img src='{image_url}' style='width: 45px; height: 45px; margin-right: 10px;'>
        <h1 style='margin: 0;'>TP-Transformer2.0</h1>
    </div>
    """,
    unsafe_allow_html=True,
    )
    # st.markdown("<br><br><br>", unsafe_allow_html=True)
    # st.header("contact")
    
    # 添加垂直空间以将联系方式推到底部
    # st.markdown("<br><br><br><br><br><br><br><br><br><br><br><br><br><br><br><br><br><br>", unsafe_allow_html=True)
    
    # # 底部联系方式展示
    # st.markdown("---")
    with st.expander("☎ Contact Developer"):
        # st.write('You can get SMILES of any molecules from PubChem https://pubchem.ncbi.nlm.nih.gov/ by typing Chemical name or ACS number')
        # st.markdown("---")
        # st.markdown("### Contact us")
        st.markdown("📧 Email: [zhen.h.dai@outlook.com](mailto:zhen.h.dai@outlook.com)")
        # st.markdown("📱 Wechat: your_wechat_id")
        st.markdown("📝 [Feedback](https://docs.qq.com/form/page/DVFVmdENqR3hwdExH)")
    
# visitor = pd.read_csv("visi_num.txt")
file_path = "visi_num.txt"
with open("t.txt", 'r', encoding="utf-8") as mf:
    mlines = mf.readlines()
print(mlines)
try:
    # 尝试读取文件内容
    with open(file_path, 'r', encoding="utf-8") as f:
        lines = f.readlines()
    
    # 确保文件不为空
    if not lines:
        # 如果文件为空，初始化计数器
        visi_num = 5658
        lines = [f"{visi_num}\n"]
    else:
        # 处理第一行内容
        first_line = lines[0].strip()
        
        # 检查第一行是否为数字
        if first_line.isdigit():
            visi_num = int(first_line)
        else:
            # 如果不是数字，重置计数器
            visi_num = 5658
            # 保留其他行内容（如果有）
            if len(lines) > 1:
                lines = [f"{visi_num}\n"] + lines[1:]
            else:
                lines = [f"{visi_num}\n"]
    
    # 增加访问计数
    visi_num += 1
    
    # 更新第一行内容
    lines[0] = f"{visi_num}\n"  # 直接使用数字，不需要 %s 格式化

    # 初始化会话状态
    if 'visitor_count' not in st.session_state:
        st.session_state.visitor_count = visi_num
    
    if 'session_initialized' not in st.session_state:
        st.session_state.session_initialized = True
    
    # 显示访问计数
    # st.metric(label='👀 Page Views: {}'.format(visi_num), value="")
    # 显示访问计数（美化后的容器）
    st.markdown(
        f"""
        <div class="visitor-box">
            <div style='padding: 0.8rem 1.5rem; background-color: transparent; border-radius: 10px; display: inline-block; font-weight: 400; font-size: 0.8rem; color: white;'>
                👀 Page Views: {visi_num}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    
    # 将更新后的内容写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)  # 使用 writelines 而不是 write

except Exception as e:
    st.error(f"Error: {str(e)}")
    # 错误处理：尝试创建文件（如果不存在）
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("0\n")
        st.experimental_rerun()  # 重新运行以加载新文件
    except:
        st.error("Can't creat visitor number file")

# ts_config = """
# <iframe srcdoc='
# <!DOCTYPE html>
# <html>
# <head>
# <meta charset="UTF-8">
# <style>
# body, html { margin: 0; padding: 0; height: 100%; overflow: hidden; background: transparent;}
# canvas { position: absolute; top: 0; left: 0; }
# </style>
# <script src="https://cdn.jsdelivr.net/npm/tsparticles@2/tsparticles.bundle.min.js"></script>
# </head>
# <body>
# <div id="tsparticles" style="position:absolute; width:100%; height:100%; z-index:-1;"></div>
# <script>
# tsParticles.load("tsparticles", {
#   fullScreen: { enable: true },
#   particles: {
#     number: { value: 280, density: { enable: true, area: 800 } },
#     color: { value: ["#00bfff", "#ff8c00", "#7fff00"] },
#     shape: { type: "circle" },
#     opacity: { value: 0.5 },
#     size: { value: 4, random: { enable: true, minimumValue: 1 } },
#     move: { enable: true, speed: 1.5, outModes: { default: "bounce" } }
#   },
#   interactivity: {
#     events: {
#       onhover: { enable: true, mode: "grab" },
#       onclick: { enable: true, mode: "push" }
#     },
#     modes: {
#       grab: { distance: 140, links: { opacity: 0.5 } },
#       push: { quantity: 4 }
#     }
#   },
#   detectRetina: true
# });
# </script>
# </body>
# </html>
# ' width="100%" height="100%" style="position:fixed; top:0; left:0; z-index:-1; border:none;"></iframe>
# """


# ts_config = """
# <iframe srcdoc='
# <!DOCTYPE html>
# <html>
# <head>
# <meta charset="UTF-8">
# <style>
#   html, body { margin: 0; padding: 0; height: 100%; overflow: hidden; background: transparent; }
#   canvas { position: absolute; top: 0; left: 0; }
#   .trail-dot {
#   background: radial-gradient(circle, #ff00cc, #3333ff);
#   box-shadow: 0 0 8px #ff00cc;
#   }
# </style>
# <script src="https://cdn.jsdelivr.net/npm/tsparticles@2/tsparticles.bundle.min.js"></script>
# </head>
# <body>
# <div id="tsparticles" style="position:absolute; width:100%; height:100%; z-index:-1;"></div>
# <script>
# tsParticles.load("tsparticles", {
#   fullScreen: { enable: true },
#   particles: {
#     number: { value: 280, density: { enable: true, area: 800 } },
#     color: { value: ["#00bfff", "#ff8c00", "#7fff00"] },
#     shape: { type: "circle" },
#     opacity: { value: 0.5 },
#     size: { value: 4, random: { enable: true, minimumValue: 1 } },
#     move: { enable: true, speed: 1.5, outModes: { default: "bounce" } }
#   },
#   interactivity: {
#     events: {
#       onhover: { enable: true, mode: "grab" },
#       onclick: { enable: true, mode: "push" }
#     },
#     modes: {
#       grab: { distance: 140, links: { opacity: 0.5 } },
#       push: { quantity: 4 }
#     }
#   },
#   detectRetina: true
# });
# </script>

# <!-- 鼠标拖尾效果 -->
# <script>
#   const trailLength = 15;
#   const trailDots = [];
#   for (let i = 0; i < trailLength; i++) {
#     const dot = document.createElement("div");
#     dot.className = "trail-dot";
#     document.body.appendChild(dot);
#     trailDots.push(dot);
#   }

#   let mouseX = window.innerWidth / 2;
#   let mouseY = window.innerHeight / 2;

#   document.addEventListener("mousemove", e => {
#     mouseX = e.clientX;
#     mouseY = e.clientY;
#   });

#   function animateTrail() {
#     for (let i = trailDots.length - 1; i > 0; i--) {
#       trailDots[i].style.left = trailDots[i - 1].style.left;
#       trailDots[i].style.top = trailDots[i - 1].style.top;
#     }
#     trailDots[0].style.left = mouseX + "px";
#     trailDots[0].style.top = mouseY + "px";
#     requestAnimationFrame(animateTrail);
#   }

#   animateTrail();
# </script>
# </body>
# </html>
# ' width="100%" height="100%" style="position:fixed; top:0; left:0; z-index:-1; border:none;"></iframe>
# """

ts_config = """
<iframe srcdoc='
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
  html, body { margin: 0; padding: 0; height: 100%; overflow: hidden; background: transparent; }
  canvas { position: absolute; top: 0; left: 0; bottom:0; right:0;}

  .trail-dot {
    position: fixed; /* 拖尾粒子的位置 */
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(245,80,80,0.8), rgba(245,80,80,0.2));
    box-shadow: 0 0 8px rgba(245,80,80,0.8), 0 0 16px rgba(245,80,80,0.5);
    pointer-events: none;
    opacity: 0.4;
    z-index: 9999;
    transition: transform 0.01s ease-out;
  }
</style>
<script src="https://cdn.jsdelivr.net/npm/tsparticles@2/tsparticles.bundle.min.js"></script>
</head>
<body>
<div id="tsparticles" style="position:absolute; width:100%; height:100%; z-index:-1;"></div>
<script>
tsParticles.load("tsparticles", {
  fullScreen: { enable: true },
  particles: {
    number: { value: 280, density: { enable: true, area: 800 } },
    color: { value: ["#00bfff", "#ff8c00", "#7fff00"] },
    shape: { type: "circle" },
    opacity: { value: 0.5 },
    size: { value: 4, random: { enable: true, minimumValue: 1 } },
    move: { enable: true, speed: 1.5, outModes: { default: "out" }}
  },
  interactivity: {
    events: {
      onhover: { enable: true, mode: "grab" },
      onclick: { enable: true, mode: "push" }
    },
    modes: {
      grab: { distance: 140, links: { opacity: 0.5 } },
      push: { quantity: 4 }
    }
  },
  detectRetina: true
});
</script>

<!-- 霓虹光环鼠标拖尾效果 -->
<script>
  const trailLength = 10;
  const trailDots = [];
  for (let i = 0; i < trailLength; i++) {
    const dot = document.createElement("div");
    dot.className = "trail-dot";
    document.body.appendChild(dot);
    trailDots.push(dot);
  }

  let mouseX = window.innerWidth / 2;
  let mouseY = window.innerHeight / 2;

  document.addEventListener("mousemove", e => {
    mouseX = e.clientX;
    mouseY = e.clientY;
  });

  function animateTrail() {
    for (let i = trailDots.length - 1; i > 0; i--) {
      trailDots[i].style.left = trailDots[i - 1].style.left;
      trailDots[i].style.top = trailDots[i - 1].style.top;
    }
    trailDots[0].style.left = mouseX - 6 + "px";
    trailDots[0].style.top = mouseY - 6 + "px";
    requestAnimationFrame(animateTrail);
  }

  animateTrail();
</script>
</body>
</html>
' width="100%" height="100%" style="position:fixed; top:0; left:0; bottom:0; z-index:-1; border:none;"></iframe>
"""


st.markdown(
    """
    <style>
    html, body, .main, .block-container {
    background-color: transparent !important;
    background: transparent !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)



# particles_js = """<!DOCTYPE html>
# <html lang="en">
# <head>
#   <meta charset="UTF-8">
#   <meta name="viewport" content="width=device-width, initial-scale=1.0">
#   <title>Particles.js</title>
#   <style>
#   #particles-js {
#     position: fixed;
#     width: 100vw;
#     height: 500vh;
#     top: 0;
#     left: 0;
#     z-index: -1; /* Send the animation to the back */
#   }
#   .content {
#     position: relative;
#     z-index: 1;
#     color: white;
#   }
  
# </style>
# </head>
# <body>
#   <div id="particles-js"></div>
#   <div class="content">
#     <!-- Placeholder for Streamlit content -->
#   </div>
#   <script src="https://cdn.jsdelivr.net/particles.js/2.0.0/particles.min.js"></script>
#   <script>
#     particlesJS("particles-js", {
#       "particles": {
#         "number": {
#           "value": 300,
#           "density": {
#             "enable": true,
#             "value_area": 800
#           }
#         },
#         "color": {
#           "value": "#ffffff"
#         },
#         "shape": {
#           "type": "circle",
#           "stroke": {
#             "width": 0,
#             "color": "#000000"
#           },
#           "polygon": {
#             "nb_sides": 5
#           },
#           "image": {
#             "src": "img/github.svg",
#             "width": 100,
#             "height": 500
#           }
#         },
#         "opacity": {
#           "value": 0.5,
#           "random": false,
#           "anim": {
#             "enable": false,
#             "speed": 1,
#             "opacity_min": 0.2,
#             "sync": false
#           }
#         },
#         "size": {
#           "value": 2,
#           "random": true,
#           "anim": {
#             "enable": false,
#             "speed": 40,
#             "size_min": 0.1,
#             "sync": false
#           }
#         },
#         "line_linked": {
#           "enable": true,
#           "distance": 100,
#           "color": "#ffffff",
#           "opacity": 0.22,
#           "width": 1
#         },
#         "move": {
#           "enable": true,
#           "speed": 0.2,
#           "direction": "none",
#           "random": false,
#           "straight": false,
#           "out_mode": "out",
#           "bounce": true,
#           "attract": {
#             "enable": false,
#             "rotateX": 600,
#             "rotateY": 1200
#           }
#         }
#       },
#       "interactivity": {
#         "detect_on": "canvas",
#         "events": {
#           "onhover": {
#             "enable": true,
#             "mode": "grab"
#           },
#           "onclick": {
#             "enable": true,
#             "mode": "repulse"
#           },
#           "resize": true
#         },
#         "modes": {
#           "grab": {
#             "distance": 100,
#             "line_linked": {
#               "opacity": 1
#             }
#           },
#           "bubble": {
#             "distance": 400,
#             "size": 2,
#             "duration": 2,
#             "opacity": 0.5,
#             "speed": 1
#           },
#           "repulse": {
#             "distance": 200,
#             "duration": 0.4
#           },
#           "push": {
#             "particles_nb": 2
#           },
#           "remove": {
#             "particles_nb": 3
#           }
#         }
#       },
#       "retina_detect": true
#     });
#   </script>
# </body>
# </html>
# """

TEXT1 = """
<style>
.readmore-link {{
    margin-left:0 !important;; 
    margin-right:0 !important;; 
    margin-bottom:0 !important;; 
    color: rgba(255,255,255,0.6) !important;  /* 确保默认是灰色 */
    text-decoration: none !important;  /* 确保默认无下划线 */
    transition: all 0.2s ease;
}}
.readmore-link:hover {{
    text-decoration: underline !important;
    color: white !important;
}}
</style>

<div style='padding-bottom:0; margin-bottom:0; text-align: center; color: white;'>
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
<div style="padding:0 !important; display: flex; align-items: left; gap: 0.8rem; justify-content: left;">
    <a href="https://pubs.acs.org/doi/10.1021/acs.est.5c02701" 
        class="readmore-link"
        style="color: rgba(255,255,255,0.6); text-decoration: none;">  <!-- 添加内联样式作为额外保障 -->
        Readmore
    </a>
    <p style="margin-left:0; margin-right:0; color: rgba(255,255,255,0.6);">Cite us: Dai, Zhenhua; Xu, Jihong; Guan, Jian; Feng, Mingyang; Liu, Yang; Xing, Cuili; et al. (2025). TP-Transformer:
        An Interpretable Model for Predicting
        the Transformation Pathways of Organic Pollutants in Chemical Oxidation
        Processes. ACS Publications. Collection. https://doi.org/10.1021/acs.est.5c02701
    </p>
</div>
"""

cite_text = """Dai, Zhenhua; Xu, Jihong; Guan, Jian; Feng, Mingyang; Liu, Yang; Xing, Cuili; et al. (2025). 
TP-Transformer: An Interpretable Model for Predicting the Transformation Pathways of Organic Pollutants in 
Chemical Oxidation Processes. ACS Publications. Collection. https://doi.org/10.1021/acs.est.5c02701"""


# st.markdown(
#     """
#     <style>
#     .social-links {
#         position: fixed;
#         bottom: 2rem;
#         left: 0;
#         right: 0;
#         display: flex;
#         justify-content: center;
#         gap: 2.5rem;
#         z-index: 10;
#     }
#     .social-icon {
#         position: relative;
#     }
#     .social-icon img {
#         width: 28px;
#         height: 28px;
#         opacity: 0.8;
#         transition: all 0.3s ease;
#         border-radius: 6px;
#         cursor: pointer;
#     }
#     .social-icon img:hover {
#         opacity: 1;
#         transform: translateY(-3px) scale(1.05);
#     }
#     .qr-popup {
#         display: none;
#         position: absolute;
#         bottom: 40px;
#         left: 10px;
#         background: white;
#         padding: 5px;
#         border: 1px solid #ccc;
#         border-radius: 8px;
#         box-shadow: 0 0 10px rgba(0,0,0,0.15);
#         z-index: 999;
#     }
#     .qr-popup img {
#     max-width: 80vw;   /* 不超过屏幕宽度 */
#     width: 140px;
#     height: auto;
#     }
#     .social-icon:hover .qr-popup {
#         display: block;
#     }
#     </style>
#     """,
#     unsafe_allow_html=True
# )

# 示例用法
with st.container():
    message_logos = ["https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/assistant.gif", "https://raw.githubusercontent.com/sahirmaharaj/exifa/main/img/user.gif"]
    avatar_log = random.choice(message_logos)
    st.markdown(
    """
    <div class="header-content" style="padding: 0 !important; margin: 0 !important;">
        <h1 class="name">TP-TRANSFORMER2.0</h1>
    </div>
    """,
    unsafe_allow_html=True)

    typing_animation([
        "AI-Powered Environmental Insights",
        "Deep Learning-Driven Environmental Reactions",
        "Your AI Guide in Environmental Chemistry",
        "Transforming Chemistry with Transformers",
        "Predicting Pollutant Transformation Pathways",
        "Learn, Predict, and Interpret Chemical Fate"
    ])

    if st.button("About TP-Transformer2.0"):
        st.session_state.show_animation = not st.session_state.show_animation
        st.session_state.show_introduction = not st.session_state.show_introduction
        if st.session_state.show_introduction:
            with st.chat_message("user", avatar=avatar_log):

                code_dict = {
                    "Citation": cite_text,
                    "pip": "pip install tp-transformer2.0(Upcoming)",
                    "conda": "conda install tp-transformer2.0 -c conda-forge(Upcoming)"
                }

                codebox(code_dict, "Citation")

                # st.markdown(f'{TEXT1}', unsafe_allow_html=True)
                
                # st.markdown("""
                # <div style='text-align: center;'>
                #     <img src='https://raw.githubusercontent.com/dzh-xh/caches/main/img/workflow.png' style='width:80%; max-width:890px;' alt='Figure 1'>
                #     <p style=''font-size:0.9rem; color: gray;'> Figure 1. The workflow that TP-Transformer makes predictions</p>
                # </div>
                #  """, unsafe_allow_html=True)
if st.session_state.show_animation:
    components.html(ts_config, height=400, width=3000, scrolling=False)

# 使用f-string格式化字符串
st.markdown(
    f"""
    <style>
    .footer {{
        width: 100%;
        margin-top: 0rem;
        padding: 0rem 0;
        background: transparent;
        display: flex;
        justify-content: center;
        align-items: center;
        flex-direction: column;
        position: relative;
        z-index: 5;
    }}

    .footer .social-links {{
        display: flex;
        gap: 2.5rem;
        justify-content: center;
        flex-wrap: wrap;
    }}

    .footer .social-icon {{
        position: relative;
    }}

    .footer .social-icon img {{
        width: 30px;
        height: 30px;
        opacity: 0.8;
        transition: all 0.3s ease;
        border-radius: 6px;
        cursor: pointer;
    }}

    .footer .social-icon img:hover {{
        opacity: 1;
        transform: translateY(-3px) scale(1.08);
    }}

    .footer .qr-popup {{
        display: none;
        position: absolute;
        bottom: 40px;
        left: 10px;
        background: white;
        padding: 5px;
        border: 1px solid #ccc;
        border-radius: 8px;
        box-shadow: 0 0 10px rgba(0,0,0,0.15);
        z-index: 999;
    }}

    .footer .qr-popup img {{
        max-width: 80vw;
        width: 140px;
        height: auto;
    }}

    .footer .social-icon:hover .qr-popup {{
        display: block;
    }}

    .block-container {{padding: 0rem !important; /* 防止footer遮住内容 */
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
        <div class="social-links">
            <a href="mailto:zhen.h.dai@outlook.com" class="social-icon" target="_blank">
                <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/email1.gif" alt="Email">
            </a>
            <div class="social-icon">
                <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/xhs-1.png" alt="rednote">
                <div class="qr-popup">
                    <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/rednote.jpg" alt="Rednote QR">
                </div>
            </div>
            <a href="https://docs.qq.com/form/page/DVFVmdENqR3hwdExH" class="social-icon" target="_blank">
                <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/feedback-1.png" alt="FeedBack" >
            </a>
            <a href="https://github.com/zhenhuadai-ECNU" class="social-icon" target="_blank">
                <img src="https://raw.githubusercontent.com/dzh-xh/caches/main/img/github-1.png" alt="Github">
            </a>
        </div>
        <div style="display: flex; align-items: center; gap: 0.5rem; justify-content: center;">
            <p style="margin-top:1rem; margin-right:0; font-size: 0.9rem; color: rgba(255,255,255,0.6);">© 2024-{this_year} 华东师范大学-水污染控制化学课题组. All rights reserved. | </p>
            <a href="#"
                class="privacy-link" 
                style="font-size: 0.9rem !important; color: rgba(255,255,255,0.6); text-decoration: none;">
                Privacy
            </a>
            <span style="margin-left:0; margin-right:0; font-size: 0.9rem; color: rgba(255,255,255,0.6);">|</span>
            <a href="#"
                class="privacy-link"
                style="font-size: 0.9rem !imortant; color: rgba(255,255,255,0.6); text-decoration: none;">
                Terms
            </a>
        </div>
    </footer>""",
    unsafe_allow_html=True
)
# st.markdown(
#     """  
#     <div class="social-links">
#         <a href="mailto:zhen.h.dai@outlook.com" class="social-icon" target="_blank">
#             <img src="https://raw.githubusercontent.com/zhenhuadai-ECNU/caches/main/img/email1.gif" alt="Email">
#         </a>
#         <div class="social-icon">
#             <img src="https://raw.githubusercontent.com/zhenhuadai-ECNU/caches/main/img/xhs-1.png" alt="rednote">
#             <div class="qr-popup">
#                 <img src="https://raw.githubusercontent.com/zhenhuadai-ECNU/caches/main/img/rednote.jpg" alt="Rednote QR">
#             </div>
#         </div>
#         <a href="https://docs.qq.com/form/page/DVFVmdENqR3hwdExH" class="social-icon" target="_blank">
#             <img src="https://raw.githubusercontent.com/zhenhuadai-ECNU/caches/main/img/feedback-1.png" alt="FeedBack" >
#         </a>
#         <a href="https://github.com/zhenhuadai-ECNU" class="social-icon" target="_blank">
#             <img src="https://raw.githubusercontent.com/zhenhuadai-ECNU/caches/main/img/github-1.png" alt="Github">
#         </a>
#     </div>
#     """,
#     unsafe_allow_html=True
# )

    #components.html(particles_js, height=400, scrolling=False)


