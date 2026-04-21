import streamlit as st
import pdfplumber
import fitz  # PyMuPDF
from deep_translator import GoogleTranslator
import io

# ---- Page Configuration ----
st.set_page_config(
    page_title='PDF Text Converter & Translator',
    page_icon='📄',
    layout='wide'
)

st.title('📄 Online PDF Text Converter & Language Translator')
st.markdown('Upload a PDF, extract its text, and translate it instantly.')

# ---- Sidebar: Language Selection ----
st.sidebar.header('Translation Settings')
lang_options = {
    'Hindi': 'hi',
    'French': 'fr',
    'Spanish': 'es'
}
target_lang_name = st.sidebar.selectbox('Select Target Language', list(lang_options.keys()))
target_lang_code = lang_options[target_lang_name]

# ---- File Upload ----
uploaded_file = st.file_uploader('Upload a PDF file', type=['pdf'])

def extract_text_pdfplumber(file_bytes):
    '''Extract text from PDF using pdfplumber.'''
    text = ''
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + '\n'
    return text.strip()

def extract_text_pymupdf(file_bytes):
    '''Fallback extraction using PyMuPDF (fitz).'''
    text = ''
    doc = fitz.open(stream=file_bytes, filetype='pdf')
    for page in doc:
        text += page.get_text() + '\n'
    return text.strip()

def translate_text(text, dest_lang):
    return GoogleTranslator(source='auto', target=dest_lang).translate(text)

if uploaded_file is not None:
    file_bytes = uploaded_file.read()
    st.success(f'File uploaded: {uploaded_file.name}')

    # ---- Text Extraction ----
    st.subheader('Step 1: Extracted Text')
    with st.spinner('Extracting text from PDF...'):
        extracted = extract_text_pdfplumber(file_bytes)
        if not extracted:
            extracted = extract_text_pymupdf(file_bytes)

    if extracted:
        st.text_area('Extracted Text', extracted, height=250)
        st.download_button('Download Extracted Text', extracted,
                           file_name='extracted.txt', mime='text/plain')

        # ---- Translation ----
        st.subheader(f'Step 2: Translated Text ({target_lang_name})')
        if st.button('Translate'):
            with st.spinner('Translating...'):
                translated = translate_text(extracted[:3000], target_lang_code)
            st.text_area('Translated Text', translated, height=250)
            st.download_button('Download Translated Text', translated,
                               file_name='translated.txt', mime='text/plain')
    else:
        st.error('No text found. The PDF may be scanned or image-based.')
else:
    st.info('Please upload a PDF file to get started.')

