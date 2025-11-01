# app.py - Streamlit UI
import streamlit as st
import os
from src.text_summary import load_data, compute_kpis, generate_summary_text
from src.chart_generator import generate_charts
from src.voice_generator import text_to_speech

st.set_page_config(page_title='AI Voice Summary', layout='wide')

st.title('🎙️ AI Voice Summary Generator (Light Theme)')
st.write('Upload CSV or use default train.csv to generate insights, charts, summary, and voice narration.')

DATA_DIR = os.path.join(os.getcwd(), 'data')
DEFAULT_CSV = os.path.join(DATA_DIR, 'train.csv')

uploaded = st.file_uploader('Upload CSV (optional)', type=['csv'])
if uploaded is not None:
    save_path = os.path.join(DATA_DIR, uploaded.name)
    with open(save_path, 'wb') as f:
        f.write(uploaded.getbuffer())
    data_path = save_path
    st.success(f'Uploaded and saved to {save_path}')
else:
    data_path = DEFAULT_CSV
    st.info(f'Using default dataset: {DEFAULT_CSV}')

if st.button('Analyze & Summarize'):
    with st.spinner('Loading data and computing KPIs...'):
        df = load_data(data_path)
        kpis = compute_kpis(df)
    st.subheader('Key KPIs')
    st.json(kpis)

    st.subheader('Charts')
    chart_files = generate_charts(df)
    cols = st.columns(3)
    if 'sales_by_category_png' in chart_files:
        cols[0].image(chart_files['sales_by_category_png'], caption='Sales by Category', use_column_width=True)
    if 'sales_by_region_png' in chart_files:
        cols[1].image(chart_files['sales_by_region_png'], caption='Sales by Region', use_column_width=True)
    if 'monthly_sales_png' in chart_files:
        cols[2].image(chart_files['monthly_sales_png'], caption='Monthly Sales Trend', use_column_width=True)

    st.markdown('---')
    st.subheader('Interactive Charts (open in new tab)')
    if 'sales_by_category_html' in chart_files:
        st.markdown(f"[Sales by Category Interactive]({chart_files['sales_by_category_html']})")
    if 'sales_by_region_html' in chart_files:
        st.markdown(f"[Sales by Region Interactive]({chart_files['sales_by_region_html']})")
    if 'monthly_sales_html' in chart_files:
        st.markdown(f"[Monthly Sales Interactive]({chart_files['monthly_sales_html']})")

    st.subheader('Executive Summary')
    summary = generate_summary_text(kpis)
    st.text_area('Summary', summary, height=180)

    st.subheader('Voice Narration')
    if st.button('Generate Voice'):
        ok, res = text_to_speech(summary)
        if ok:
            st.audio(res)
            with open(res, 'rb') as f:
                st.download_button('Download voice (mp3)', f, file_name=os.path.basename(res), mime='audio/mpeg')
        else:
            st.error(f'Voice generation failed: {res}')
