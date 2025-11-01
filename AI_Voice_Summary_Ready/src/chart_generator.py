# src/chart_generator.py
import os
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px

def save_matplotlib_bar(series, out_path, title='', xlabel='', ylabel=''):
    plt.figure(figsize=(8,4))
    series.plot(kind='bar')
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

def generate_charts(df, output_dir=None):
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'charts')
    os.makedirs(output_dir, exist_ok=True)
    files = {}
    if 'Category' in df.columns and 'Sales' in df.columns:
        cat = df.groupby('Category')['Sales'].sum().sort_values(ascending=False)
        out1 = os.path.join(output_dir, 'sales_by_category.png')
        save_matplotlib_bar(cat, out1, title='Sales by Category', xlabel='Category', ylabel='Total Sales')
        files['sales_by_category_png'] = out1
        fig = px.bar(cat.reset_index(), x='Category', y='Sales', title='Sales by Category (interactive)')
        out1_html = os.path.join(output_dir, 'sales_by_category.html')
        fig.write_html(out1_html)
        files['sales_by_category_html'] = out1_html
    if 'Region' in df.columns and 'Sales' in df.columns:
        reg = df.groupby('Region')['Sales'].sum().sort_values(ascending=False)
        out2 = os.path.join(output_dir, 'sales_by_region.png')
        save_matplotlib_bar(reg, out2, title='Sales by Region', xlabel='Region', ylabel='Total Sales')
        files['sales_by_region_png'] = out2
        fig = px.bar(reg.reset_index(), x='Region', y='Sales', title='Sales by Region (interactive)')
        out2_html = os.path.join(output_dir, 'sales_by_region.html')
        fig.write_html(out2_html)
        files['sales_by_region_html'] = out2_html
    # monthly
    date_col = None
    for c in ['Order Date','InvoiceDate','OrderDate','Invoice Date']:
        if c in df.columns:
            date_col = c
            break
    if date_col and 'Sales' in df.columns:
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
        df['Month'] = df[date_col].dt.to_period('M').dt.to_timestamp()
        monthly = df.groupby('Month')['Sales'].sum()
        out3 = os.path.join(output_dir, 'monthly_sales.png')
        save_matplotlib_bar(monthly, out3, title='Monthly Sales Trend', xlabel='Month', ylabel='Total Sales')
        files['monthly_sales_png'] = out3
        fig = px.line(monthly.reset_index(), x='Month', y='Sales', title='Monthly Sales Trend (interactive)')
        out3_html = os.path.join(output_dir, 'monthly_sales.html')
        fig.write_html(out3_html)
        files['monthly_sales_html'] = out3_html
    return files
