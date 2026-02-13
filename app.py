import streamlit as st
import json
from llm import LLMModule
from nlp import NLPModule
from speech import SpeechModule
from rag import RAGModule
from logic import QuestionPaperLogic, ValidationModule
from pdf_generator import (
    create_pdf_bytes,
    create_docx_bytes,
    create_latex_bytes
)
st.set_page_config(page_title="AI Question Paper Generator", page_icon="💬", layout="wide")
st.title("💬 AI Question Paper Generator")
if "messages" not in st.session_state:
    st.session_state.messages = []
if "history" not in st.session_state:
    st.session_state.history = []
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0
if "last_audio_processed" not in st.session_state:
    st.session_state.last_audio_processed = None
nlp = NLPModule()
speech = SpeechModule()
logic = QuestionPaperLogic()
validator = ValidationModule()
if "rag" not in st.session_state:
    st.session_state.rag = RAGModule()
rag = st.session_state.rag
llm = LLMModule("mistral:7b")
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        if isinstance(message["content"], dict) and message["role"] == "assistant":
            data = message["content"]
            st.success(f"✅ Generated Paper: {data.get('title', 'Untitled')}")
            valid_marks, total, current = validator.validate_marks(data)
            if not valid_marks:
                st.warning(f"⚠️ Marks Mismatch: Total is {total}, but questions sum to {current}.")
            tab1, tab2 = st.tabs(["📄 Student View", "🔑 Answer Key & XAI"])
            def render_questions_ui(questions):
                for i, q in enumerate(questions, 1):
                    q_id = q.get('id')
                    if not q_id:
                        q_id = i
                    st.markdown(f"**{q_id}. {q.get('question', '')}**")
                    if q.get('options'):
                        for opt in q['options']:
                            st.text(f"○ {opt}")
                    st.divider()
            with tab1:
                if 'sections' in data:
                    for sec in data['sections']:
                        st.subheader(sec.get('sectionName', 'Section'))
                        qs = sec.get('questions', []) + sec.get('caseStudies', [])
                        render_questions_ui(qs)
                else:
                    render_questions_ui(data.get('questions', []))
            with tab2:
                all_sections = data.get('sections', [{'questions': data.get('questions', [])}])
                for sec in all_sections:
                    qs = sec.get('questions', []) + sec.get('caseStudies', [])
                    for q_idx, q in enumerate(qs, 1):
                        q_id = q.get('id')
                        if not q_id:
                            q_id = q_idx
                        with st.expander(f"Q{q_id} Details"):
                            st.markdown(f"**Answer:** {q.get('answer', '')}")
                            st.markdown(f"**Bloom's Level:** {q.get('blooms_level', 'N/A')}")
                            st.markdown(f"**Explanation:** {q.get('explanation', 'N/A')}")
            col1, col2, col3 = st.columns(3)
            with col1:
                try:
                    pdf_bytes = create_pdf_bytes(data)
                    st.download_button(
                        label="📥 Download PDF",
                        data=pdf_bytes,
                        file_name=f"generated_paper_{i}.pdf",
                        mime="application/pdf",
                        key=f"dl_pdf_{i}"
                    )
                except Exception as e:
                    st.warning(f"PDF Generation Error: {e}")
            with col2:
                try:
                    docx_bytes = create_docx_bytes(data)
                    st.download_button(
                        label="📥 Download Word Doc",
                        data=docx_bytes,
                        file_name=f"generated_paper_{i}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        key=f"dl_doc_{i}"
                    )
                except Exception as e:
                    st.warning(f"DOCX Generation Error: {e}")
            with col3:
                try:
                    latex_bytes = create_latex_bytes(data)
                    st.download_button(
                        label="📥 Download LaTeX",
                        data=latex_bytes,
                        file_name=f"generated_paper_{i}.tex",
                        mime="application/x-latex",
                        key=f"dl_tex_{i}"
                    )
                except Exception as e:
                    st.warning(f"LaTeX Generation Error: {e}")
        else:
            st.markdown(message["content"])
col1, col2, col3 = st.columns([8, 1, 1])
with col2:
    with st.popover("📎", help="Attach Knowledge Base"):
        uploaded_file = st.file_uploader("Upload context", type=["txt", "pdf", "docx", "png", "jpg", "jpeg"], label_visibility="collapsed", key=f"uploader_{st.session_state.uploader_key}")
        if uploaded_file:
            text = ""
            try:
                if uploaded_file.type == "text/plain":
                    text = uploaded_file.getvalue().decode("utf-8")
                elif uploaded_file.type == "application/pdf":
                    try:
                        import pypdf
                        reader = pypdf.PdfReader(uploaded_file)
                        for page in reader.pages:
                            text += page.extract_text() or ""
                    except ImportError:
                        st.warning("⚠️ `pypdf` library missing. Run: `py -m pip install pypdf`")
                elif "wordprocessingml" in uploaded_file.type:
                    try:
                        import docx
                        doc = docx.Document(uploaded_file)
                        text = "\n".join([p.text for p in doc.paragraphs])
                    except ImportError:
                        st.warning("⚠️ `python-docx` library missing. Run: `py -m pip install python-docx`")
                elif uploaded_file.type.startswith("image"):
                    try:
                        from PIL import Image
                        import pytesseract
                        image = Image.open(uploaded_file)
                        text = pytesseract.image_to_string(image)
                    except ImportError:
                        st.warning("⚠️ `Pillow` or `pytesseract` missing. Run: `py -m pip install Pillow pytesseract`")
                    except Exception:
                        st.warning("⚠️ Tesseract OCR not found on system.")
                if text:
                    rag.uploaded_context = text
                    rag.current_file_name = uploaded_file.name
                    st.toast(f"✅ **{uploaded_file.name}** attached!")
            except Exception as e:
                st.warning(f"Error reading file: {e}")
        else:
            rag.uploaded_context = ""
            rag.current_file_name = None
with col3:
    with st.popover("🎤", help="Voice Input"):
        audio_val = speech.capture_audio()
with col1:
    if getattr(rag, 'current_file_name', None):
        st.caption(f"📎 {rag.current_file_name}")
prompt = st.chat_input("")
if audio_val:
    current_audio_bytes = audio_val.getvalue()
    if current_audio_bytes != st.session_state.last_audio_processed:
        st.session_state.last_audio_processed = current_audio_bytes
        with st.spinner("Transcribing audio..."):
            transcribed_text = speech.transcribe(audio_val)
            if transcribed_text:
                prompt = transcribed_text
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                intent = nlp.identify_intent(prompt)
                context_info = ""
                if intent == "generate_paper":
                    context_info = rag.retrieve_context(prompt)
                elif rag.uploaded_context:
                    context_info = rag.uploaded_context[:4000]
                raw_content = ""
                if intent == "generate_paper":
                    examiner_prompt = logic.get_examiner_prompt(prompt, context_info)
                    agent1_messages = [{'role': 'system', 'content': examiner_prompt}, {'role': 'user', 'content': prompt}]
                    raw_blueprint = llm.chat(agent1_messages)
                    blueprint = nlp.extract_json(raw_blueprint)
                    if not blueprint:
                        raise Exception("Agent 1 could not create a valid blueprint.")
                    if "clarification_needed" in blueprint:
                        st.warning(f"🤖 {blueprint['clarification_needed']}")
                        st.stop()
                    setter_prompt = logic.get_setter_prompt(blueprint)
                    agent2_messages = [{'role': 'system', 'content': setter_prompt}, {'role': 'user', 'content': "Generate the paper now."}]
                    raw_content = llm.chat(agent2_messages)
                else:
                    system_prompt = logic.build_system_prompt(intent, context_info)
                    messages_payload = [{'role': 'system', 'content': system_prompt}]
                    for m in st.session_state.messages:
                        content_for_llm = m["content"]
                        if m["role"] == "assistant" and isinstance(m["content"], dict):
                            content_for_llm = f"I have generated the paper titled '{m['content'].get('title', 'Untitled Paper')}' as you requested."
                        messages_payload.append({'role': m["role"], 'content': content_for_llm})
                    raw_content = llm.chat(messages_payload)
                json_data = nlp.extract_json(raw_content)
                if json_data and validator.validate_structure(json_data):
                    st.session_state.messages.append({"role": "assistant", "content": json_data})
                    st.session_state.history.append(json_data)
                    if rag.uploaded_context:
                        st.session_state.uploader_key += 1
                    st.rerun()
                else:
                    st.markdown(raw_content)
                    st.session_state.messages.append({"role": "assistant", "content": raw_content})
                    if rag.uploaded_context:
                        st.session_state.uploader_key += 1
                        st.rerun()
                    if "{" in raw_content and "}" in raw_content:
                        if "for(" in raw_content or "let " in raw_content or "const " in raw_content:
                            st.warning("⚠️ The AI generated code instead of data. Please try again.")
                        else:
                            st.warning("⚠️ The AI attempted to generate a paper but the format was incorrect. Try asking for fewer questions or a simpler structure.")
                    elif "{" in raw_content and "}" not in raw_content:
                        st.warning("⚠️ The output appears to be cut off. The model ran out of memory or token limit. Try reducing the number of questions.")
            except Exception as e:
                st.warning(f"An error occurred: {e}")