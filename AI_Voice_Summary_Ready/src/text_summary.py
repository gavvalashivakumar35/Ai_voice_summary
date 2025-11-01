# src/text_summary.py
"""Data analysis and AI summary generation (uses OpenAI if key provided)."""
import os
import pandas as pd
from config import keys

def load_data(path=None):
    if path is None:
        path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'train.csv')
    df = pd.read_csv(path, low_memory=False)
    df.columns = [c.strip() for c in df.columns]
    return df

def compute_kpis(df):
    for c in ['Sales','Profit','Quantity','UnitPrice']:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors='coerce')
    total_sales = float(df['Sales'].sum()) if 'Sales' in df.columns else 0.0
    total_profit = float(df['Profit'].sum()) if 'Profit' in df.columns else None
    unique_orders = int(df['Order ID'].nunique()) if 'Order ID' in df.columns else int(df.shape[0])
    unique_customers = int(df['Customer ID'].nunique()) if 'Customer ID' in df.columns else 0
    top_category = df.groupby('Category')['Sales'].sum().idxmax() if 'Category' in df.columns and 'Sales' in df.columns else 'N/A'
    top_region = df.groupby('Region')['Sales'].sum().idxmax() if 'Region' in df.columns and 'Sales' in df.columns else 'N/A'
    top_products = {}
    if 'Product Name' in df.columns and 'Sales' in df.columns:
        top_products = df.groupby('Product Name')['Sales'].sum().sort_values(ascending=False).head(5).to_dict()
    kpis = {
        'total_sales': total_sales,
        'total_profit': total_profit,
        'unique_orders': unique_orders,
        'unique_customers': unique_customers,
        'top_category': top_category,
        'top_region': top_region,
        'top_products': top_products
    }
    return kpis

def generate_summary_text(kpis):
    # If OPENAI key not set, return simulated summary
    if not keys.OPENAI_API_KEY or keys.OPENAI_API_KEY.startswith('your-'):
        total_sales = kpis.get('total_sales',0)
        top_category = kpis.get('top_category','N/A')
        top_region = kpis.get('top_region','N/A')
        summary = (f"Executive Summary: Total sales reached ${total_sales:,.2f}. The top sales category is {top_category}, "
                   f"and the highest revenue came from {top_region}. Review top products and regional strategies for growth.")
        return summary

    # Call OpenAI if key is present
    try:
        import openai
        openai.api_key = keys.OPENAI_API_KEY
        prompt = (
            f"You are a concise data analyst. Write a professional 60-80 word executive summary based on these KPIs:\n{str(kpis)}"
        )
        resp = openai.ChatCompletion.create(
            model='gpt-3.5-turbo',
            messages=[{'role':'user','content':prompt}],
            max_tokens=120,
            temperature=0.3
        )
        return resp.choices[0].message['content'].strip()
    except Exception as e:
        return f"(AI call failed: {e})"
