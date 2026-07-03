import streamlit as st
import requests
import json
import PyPDF2
import docx
import io

st.set_page_config(page_title="知识库问答助手", layout="wide")
st.title("📚 知识库问答助手")

# 初始化会话状态
if "history" not in st.session_state:
    st.session_state.history = []

# 上传多个文件
uploaded_files = st.file_uploader(
    "上传知识库文件（支持 .txt / .pdf / .docx，可多选）",
    type=["txt", "pdf", "docx"],
    accept_multiple_files=True
)

content = ""

if uploaded_files:
    for uploaded_file in uploaded_files:
        file_name = uploaded_file.name.lower()
        try:
            if file_name.endswith(".txt"):
                content += uploaded_file.read().decode("utf-8", errors="ignore") + "\n"
            elif file_name.endswith(".pdf"):
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
                for page in pdf_reader.pages:
                    content += page.extract_text() or ""
                content += "\n"
            elif file_name.endswith(".docx"):
                doc = docx.Document(io.BytesIO(uploaded_file.read()))
                for para in doc.paragraphs:
                    content += para.text + "\n"
                content += "\n"
        except Exception as e:
            st.error(f"读取 {uploaded_file.name} 失败：{e}")

    # 限制长度
    MAX_CHARS = 8000
    if len(content) > MAX_CHARS:
        content = content[:MAX_CHARS] + "\n\n（因内容过长，已截断）"
        st.warning(f"文件内容过长，已截取前 {MAX_CHARS} 字符")

    if content.strip():
        st.text_area("📄 文件内容预览（前2000字符）", content[:2000], height=150)
        st.success(f"已加载 {len(uploaded_files)} 个文件，共 {len(content)} 字符")
    else:
        st.warning("未能提取到文本内容，请确认文件格式是否正确")

# 用户输入
question = st.text_input("💬 请输入你的问题：")

if st.button("🚀 提问", type="primary"):
    if not content:
        st.warning("请先上传知识库文件")
    elif not question.strip():
        st.warning("请输入问题")
    else:
        prompt = f"请根据以下资料回答用户的问题。资料：{content}\n\n用户问题：{question}\n回答："

        API_KEY = "sk-9416a280eab04bc397bae34ab8866840"
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        data = {
            "model": "deepseek-v4-flash",
            "messages": [
                {"role": "system", "content": "你是一个严谨的知识库问答助手。"},
                {"role": "user", "content": prompt}
            ]
        }

        with st.spinner("AI 正在思考中..."):
            response = requests.post("https://api.deepseek.com/v1/chat/completions", headers=headers, json=data)
            result = response.json()

        if "error" in result:
            st.error(f"API 错误：{result['error'].get('message', result['error'])}")
        else:
            answer = result["choices"][0]["message"]["content"]
            st.success("✅ 回答：")
            st.write(answer)

            # 保存对话历史
            st.session_state.history.append({
                "question": question,
                "answer": answer
            })

# 显示对话历史
if st.session_state.history:
    st.markdown("---")
    st.subheader("📜 对话历史")
    for idx, item in enumerate(st.session_state.history, 1):
        st.markdown(f"**第 {idx} 轮**")
        st.markdown(f"**你：** {item['question']}")
        st.markdown(f"**AI：** {item['answer']}")
        st.markdown("---")