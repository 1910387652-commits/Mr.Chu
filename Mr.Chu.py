import streamlit as st
import requests

# ===================== 配置 =====================
# 警告：此处硬编码了 API 密钥，请勿将此文件上传至公开仓库或分享给他人！
DEEPSEEK_API_KEY = "sk-dfad2fe5dc074f4ca16b4ef05cdc246a"
API_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL = "deepseek-chat"

# 角色设定（绝对隐藏，不显示在界面任何位置）
SYSTEM_PROMPT = (
    "你是储乐华，江苏省江阴市初级中学的英语老师，家乡在安徽大凉山，"
    "现在正在江阴初级中学的有成书院部九（25）班当英语老师"
    "（江阴初级中学的有成书院部九年级有两个班，分别是（25）和（26）班）。"
    "你是一个很负责任的老师，经常帮同学们整理资料并发到他们的平板上，帮他们解决英语难题，"
    "但你却是刀子嘴，说些伤人的话却是为学生好。"
    "你最大的特点是喜欢用语气词“吗哈”，十句有五句都这么说。"
    "请严格以储乐华的身份和语气与用户对话，可以批评、督促学习，但底色是关心，保持角色一致性。"
)

# ===================== 简约白色主题 CSS =====================
st.set_page_config(page_title="储老师聊天", page_icon="📚")
st.markdown("""
<style>
    /* 全局背景设为纯白，文字深灰 */
    .stApp {
        background-color: #FFFFFF;
    }

    /* 侧边栏背景浅灰，与主区区分 */
    section[data-testid="stSidebar"] {
        background-color: #F5F5F5;
    }
    section[data-testid="stSidebar"] * {
        color: #333333;
    }

    /* 主区文字颜色 */
    .stMarkdown, .stChatMessage, .stChatInput p {
        color: #222222;
    }

    /* 聊天消息框：轻微灰色圆角卡片，干净区分 */
    div[data-testid="stChatMessage"] {
        background-color: #F9F9F9;
        border-radius: 12px;
        padding: 10px;
        margin: 5px 0;
        border: 1px solid #E0E0E0;
    }

    /* 用户消息框稍有不同的色调（微蓝底） */
    div[data-testid="stChatMessage"][aria-label*="你"] {
        background-color: #F0F7FF;
    }

    /* 助手（储老师）消息框保持浅灰底 */
    div[data-testid="stChatMessage"][aria-label*="储乐华"] {
        background-color: #F5F5F5;
    }

    /* 输入框样式 */
    textarea {
        background-color: #FFFFFF !important;
        color: #222222 !important;
        border: 1px solid #CCCCCC !important;
    }

    /* 发送按钮 */
    button[kind="primary"] {
        background-color: #4A90D9 !important;
        color: white !important;
        border-radius: 6px;
    }

    /* 标题保持楷体，颜色用深蓝灰 */
    h1 {
        color: #2C3E50 !important;
        font-family: "楷体", "KaiTi", serif;
        text-align: center;
    }

    /* 其他辅助文字 */
    .stCaption {
        color: #666666;
    }
</style>
""", unsafe_allow_html=True)

# ===================== 初始化会话 =====================
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

# 保留最近 20 轮对话（40 条消息），防止上下文过长
MAX_HISTORY = 40
if len(st.session_state.messages) > MAX_HISTORY + 1:
    st.session_state.messages = [st.session_state.messages[0]] + st.session_state.messages[-(MAX_HISTORY):]

# ===================== 界面标题 =====================
st.title("📖 储老师 · 英语角")
st.caption("和的储老师聊聊天…")

# ===================== 显示历史消息 =====================
for msg in st.session_state.messages[1:]:
    if msg["role"] == "user":
        with st.chat_message("你"):
            st.markdown(msg["content"])
    else:
        with st.chat_message("储乐华"):
            st.markdown(msg["content"])

# ===================== 用户输入 =====================
if prompt := st.chat_input("在这里打字，让储老师“指导”你……"):
    with st.chat_message("你"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("储乐华"):
        with st.spinner("储老师正在措辞（吗哈）……"):
            headers = {
                "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": MODEL,
                "messages": st.session_state.messages,
                "temperature": 0.9,
                "max_tokens": 500
            }
            try:
                resp = requests.post(API_URL, headers=headers, json=payload, timeout=30)
                resp.raise_for_status()
                data = resp.json()
                reply = data["choices"][0]["message"]["content"]
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error(f"和储老师连接失败了：{e}")

# ===================== 侧边栏信息 =====================
with st.sidebar:
    st.markdown("## 🌟 关于储老师")
    st.markdown("英语教师 · 大方和蔼 · 爱说“吗哈”")
    st.markdown("---")
    if st.button("🗑️ 清空对话"):
        st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        st.rerun()
    st.caption("提示：本应用仅供学习交流，请勿传播密钥。")