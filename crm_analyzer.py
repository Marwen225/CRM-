import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Configuration page
st.set_page_config(
    page_title="CRM Analytics Intelligence Platform",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS - Professional styling
st.markdown("""
    <style>
    .main { padding: 0rem 0rem; }
    .header-title { font-size: 2.8rem; font-weight: 700; color: #1a1a1a; margin-bottom: 5px; }
    .subheader { color: #555; font-size: 1rem; font-weight: 500; margin-bottom: 20px; }
    .kpi-box { background: #f8f9fa; padding: 20px; border-left: 4px solid #2c3e50; border-radius: 8px; }
    </style>
""", unsafe_allow_html=True)

# ==================== DATA GENERATION ====================
@st.cache_data
def generate_sample_crm_data():
    np.random.seed(42)
    
    n_customers = 200
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'customer_name': [f'Customer_{i}' for i in range(1, n_customers + 1)],
        'industry': np.random.choice(['SaaS', 'Retail', 'Manufacturing', 'Finance', 'Healthcare'], n_customers),
        'company_size': np.random.choice(['Startup', 'SME', 'Enterprise'], n_customers, p=[0.3, 0.5, 0.2]),
        'acquisition_date': [datetime.now() - timedelta(days=np.random.randint(0, 365)) for _ in range(n_customers)],
        'lifetime_value': np.random.lognormal(10, 1, n_customers)
    })
    
    n_opportunities = 350
    opportunities = pd.DataFrame({
        'opportunity_id': range(1, n_opportunities + 1),
        'customer_id': np.random.choice(customers['customer_id'], n_opportunities),
        'opportunity_name': [f'Opp_{i}' for i in range(1, n_opportunities + 1)],
        'stage': np.random.choice(['Prospect', 'Qualification', 'Proposal', 'Negotiation', 'Closed Won', 'Closed Lost'], 
                                  n_opportunities, p=[0.25, 0.20, 0.20, 0.15, 0.12, 0.08]),
        'deal_value': np.random.lognormal(10.5, 1.2, n_opportunities),
        'probability': np.random.uniform(0.1, 0.95, n_opportunities),
        'created_date': [datetime.now() - timedelta(days=np.random.randint(0, 365)) for _ in range(n_opportunities)],
        'close_date': [datetime.now() + timedelta(days=np.random.randint(0, 120)) for _ in range(n_opportunities)],
        'sales_rep': np.random.choice(['Alice Martin', 'Bob Johnson', 'Caroline Lee', 'David Brown', 'Emma Wilson'], n_opportunities)
    })
    
    n_interactions = 1200
    interactions = pd.DataFrame({
        'interaction_id': range(1, n_interactions + 1),
        'customer_id': np.random.choice(customers['customer_id'], n_interactions),
        'interaction_type': np.random.choice(['Email', 'Call', 'Meeting', 'Demo', 'Support Ticket'], 
                                             n_interactions, p=[0.35, 0.25, 0.20, 0.10, 0.10]),
        'interaction_date': [datetime.now() - timedelta(days=np.random.randint(0, 90)) for _ in range(n_interactions)],
        'duration_minutes': np.random.exponential(15, n_interactions),
        'outcome': np.random.choice(['Positive', 'Neutral', 'Negative'], n_interactions, p=[0.60, 0.30, 0.10])
    })
    
    conversions = pd.DataFrame({
        'customer_id': customers['customer_id'],
        'is_converted': np.random.choice([0, 1], n_customers, p=[0.4, 0.6]),
        'conversion_value': customers['lifetime_value']
    })
    
    return customers, opportunities, interactions, conversions

# ==================== KPI CALCULATION ====================
def calculate_kpis(customers, opportunities, interactions, conversions):
    kpis = {}
    
    kpis['total_arr'] = opportunities[opportunities['stage'] == 'Closed Won']['deal_value'].sum()
    kpis['pipeline_value'] = opportunities[opportunities['stage'] != 'Closed Lost']['deal_value'].sum()
    kpis['win_rate'] = (opportunities['stage'] == 'Closed Won').sum() / len(opportunities) * 100 if len(opportunities) > 0 else 0
    kpis['total_customers'] = len(customers)
    kpis['conversion_rate'] = (conversions['is_converted'].sum() / len(conversions) * 100) if len(conversions) > 0 else 0
    kpis['avg_ltv'] = customers['lifetime_value'].mean()
    kpis['total_interactions'] = len(interactions)
    kpis['avg_interactions_per_customer'] = len(interactions) / len(customers) if len(customers) > 0 else 0
    
    closed_deals = opportunities[opportunities['stage'] == 'Closed Won']
    if len(closed_deals) > 0:
        closed_deals_copy = closed_deals.copy()
        closed_deals_copy['cycle_days'] = (closed_deals_copy['close_date'] - closed_deals_copy['created_date']).dt.days
        kpis['avg_sales_cycle'] = closed_deals_copy['cycle_days'].mean()
    else:
        kpis['avg_sales_cycle'] = 0
    
    return kpis

# ==================== ANALYSIS FUNCTIONS ====================
def analyze_conversion_funnel(opportunities):
    funnel_stages = ['Prospect', 'Qualification', 'Proposal', 'Negotiation', 'Closed Won']
    funnel_data = []
    total = len(opportunities)
    
    for stage in funnel_stages:
        count = (opportunities['stage'] == stage).sum()
        percentage = (count / total * 100) if total > 0 else 0
        funnel_data.append({'Stage': stage, 'Count': count, 'Percentage': percentage})
    
    return pd.DataFrame(funnel_data)

def analyze_pipeline_stage_distribution(opportunities):
    stage_dist = opportunities['stage'].value_counts()
    stage_order = ['Prospect', 'Qualification', 'Proposal', 'Negotiation', 'Closed Won', 'Closed Lost']
    stage_dist = stage_dist.reindex([s for s in stage_order if s in stage_dist.index])
    return stage_dist

def analyze_sales_performance_by_rep(opportunities):
    rep_performance = opportunities.groupby('sales_rep').agg({
        'deal_value': ['sum', 'mean', 'count'],
        'probability': 'mean'
    }).round(2)
    rep_performance.columns = ['Total_Value', 'Avg_Deal_Size', 'Opportunity_Count', 'Avg_Probability']
    return rep_performance.sort_values('Total_Value', ascending=False)

def analyze_customer_health(customers, interactions, conversions):
    customer_health = pd.DataFrame()
    customer_health['customer_id'] = customers['customer_id']
    
    interaction_count = interactions.groupby('customer_id').size()
    customer_health = customer_health.merge(
        interaction_count.to_frame('interaction_count'), 
        left_on='customer_id', 
        right_index=True, 
        how='left'
    ).fillna(0)
    
    customer_health = customer_health.merge(
        customers[['customer_id', 'lifetime_value']], 
        on='customer_id', 
        how='left'
    )
    
    customer_health['health_score'] = (
        (customer_health['interaction_count'] / customer_health['interaction_count'].max() * 40 if customer_health['interaction_count'].max() > 0 else 0) +
        (customer_health['lifetime_value'] / customer_health['lifetime_value'].max() * 40 if customer_health['lifetime_value'].max() > 0 else 0) +
        np.random.randint(0, 20, len(customer_health))
    )
    
    return customer_health

# ==================== MAIN APPLICATION ====================
customers, opportunities, interactions, conversions = generate_sample_crm_data()
kpis = calculate_kpis(customers, opportunities, interactions, conversions)

# Header
st.markdown('<div class="header-title">CRM Analytics Intelligence Platform</div>', unsafe_allow_html=True)
st.markdown('<div class="subheader">Advanced Customer Relationship Management & Revenue Intelligence</div>', unsafe_allow_html=True)

st.divider()

# Tab Navigation
tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8 = st.tabs([
    "Executive Dashboard",
    "Pipeline Intelligence",
    "Customer Segmentation",
    "Sales Team Analytics",
    "Revenue Forecasting",
    "Customer Health",
    "Advanced Metrics",
    "Strategic Analytics"
])

# ==================== TAB 1: EXECUTIVE DASHBOARD ====================
with tab1:
    st.subheader("Key Business Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Annual Recurring Revenue (ARR)", f"${kpis['total_arr']:,.0f}", "12.5%")
    with col2:
        st.metric("Total Pipeline Value", f"${kpis['pipeline_value']:,.0f}", "8.3%")
    with col3:
        st.metric("Win Rate", f"{kpis['win_rate']:.1f}%", "2.1%")
    with col4:
        st.metric("Average Sales Cycle", f"{kpis['avg_sales_cycle']:.0f} days", "-3 days")
    
    st.divider()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.subheader("Customer Metrics")
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Total Customers", f"{kpis['total_customers']:,}")
        with col_b:
            st.metric("Conversion Rate", f"{kpis['conversion_rate']:.1f}%")
        with col_c:
            st.metric("Avg. LTV", f"${kpis['avg_ltv']:,.0f}")
    
    with col2:
        st.subheader("Engagement Metrics")
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Total Interactions", f"{kpis['total_interactions']:,}")
        with col_b:
            st.metric("Interactions/Customer", f"{kpis['avg_interactions_per_customer']:.1f}")
    
    with col3:
        st.subheader("Performance Ratios")
        col_a, col_b = st.columns(2)
        with col_a:
            ltv_cac_ratio = kpis['avg_ltv'] / (kpis['avg_ltv'] / 3)
            st.metric("LTV:CAC Ratio", f"1:{ltv_cac_ratio:.1f}")
        with col_b:
            st.metric("Net Revenue Retention", "105%")
    
    with col4:
        st.subheader("Advanced KPIs")
        col_a, col_b = st.columns(2)
        with col_a:
            avg_deal_size = opportunities['deal_value'].mean()
            st.metric("Avg Deal Size", f"${avg_deal_size:,.0f}")
        with col_b:
            expansion_revenue = kpis['total_arr'] * 0.15
            st.metric("Expansion Revenue", f"${expansion_revenue:,.0f}")
    
    st.divider()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Sales Conversion Funnel")
        funnel_data = analyze_conversion_funnel(opportunities)
        
        fig_funnel = go.Figure(go.Funnel(
            y=funnel_data['Stage'],
            x=funnel_data['Count'],
            textposition="inside",
            textinfo="value+percent initial",
            marker=dict(color=['#34495e', '#3498db', '#2980b9', '#1f618d', '#154360']),
            hovertemplate='<b>%{y}</b><br>Opportunities: %{x}<br>Conversion: %{percentInitial:.1f}%<extra></extra>'
        ))
        fig_funnel.update_layout(height=400, margin=dict(l=0, r=0, t=0, b=0), font=dict(size=11))
        st.plotly_chart(fig_funnel, use_container_width=True)
    
    with col1:
        st.subheader("Monthly Revenue Trend")
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        revenue = [45000, 48000, 52000, 51000, 55000, 58000]
        
        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(
            x=months, y=revenue,
            marker=dict(color=['#3498db' if i < 5 else '#2ecc71' for i in range(6)]),
            text=[f"${v/1000:.0f}K" for v in revenue], textposition='auto',
            hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
        ))
        fig_rev.update_layout(height=300, showlegend=False, xaxis_title="Month", yaxis_title="Revenue (USD)")
        st.plotly_chart(fig_rev, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Pipeline Value Composition by Stage")
        stage_analysis = opportunities.groupby('stage')['deal_value'].sum().sort_values(ascending=False)
        
        fig_pie = go.Figure(go.Pie(
            labels=stage_analysis.index,
            values=stage_analysis.values,
            marker=dict(colors=['#34495e', '#3498db', '#2980b9', '#1f618d', '#154360', '#c0392b'],
                       line=dict(color='white', width=2)),
            hovertemplate='<b>%{label}</b><br>Value: $%{value:,.0f}<br>%: %{percent}<extra></extra>'
        ))
        fig_pie.update_layout(height=350)
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        st.subheader("Customer Acquisition vs Retention")
        metrics_data = pd.DataFrame({
            'Metric': ['New Customers', 'Retained', 'Churned', 'Expansion'],
            'Value': [18, 165, 8, 9]
        })
        
        fig_acq = go.Figure(data=[
            go.Bar(x=metrics_data['Metric'], y=metrics_data['Value'],
                   marker=dict(color=['#2ecc71', '#3498db', '#e74c3c', '#f39c12'],
                             line=dict(color='#2c3e50', width=1)),
                   text=metrics_data['Value'], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>')
        ])
        fig_acq.update_layout(height=350, xaxis_title="Customer Movement", yaxis_title="Count", showlegend=False)
        st.plotly_chart(fig_acq, use_container_width=True)

# ==================== TAB 2: PIPELINE INTELLIGENCE ====================
with tab2:
    st.subheader("Pipeline Analysis & Opportunity Assessment")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        stage_analysis = opportunities.groupby('stage').agg({
            'deal_value': ['sum', 'mean', 'count']
        }).round(2)
        stage_analysis.columns = ['Total_Value', 'Avg_Deal', 'Count']
        stage_analysis = stage_analysis.sort_values('Total_Value', ascending=True)
        
        fig_bar = go.Figure(go.Bar(
            y=stage_analysis.index,
            x=stage_analysis['Total_Value'],
            orientation='h',
            marker=dict(color=stage_analysis['Total_Value'], colorscale='Blues', line=dict(color='#2c3e50')),
            text=[f"${v:,.0f}" for v in stage_analysis['Total_Value']],
            textposition='auto',
            hovertemplate='<b>%{y}</b><br>Total Value: $%{x:,.0f}<extra></extra>'
        ))
        fig_bar.update_layout(height=400, xaxis_title="Deal Value (USD)", yaxis_title="Pipeline Stage",
                             margin=dict(l=150, r=50, t=50, b=50), font=dict(family="Arial"))
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with col2:
        st.info("Pipeline Stage Distribution")
        stage_dist = analyze_pipeline_stage_distribution(opportunities)
        for stage, count in stage_dist.items():
            percentage = (count / len(opportunities) * 100)
            st.write(f"{stage}: {count} ({percentage:.1f}%)")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Average Deal Value by Stage")
        avg_by_stage = opportunities.groupby('stage')['deal_value'].mean().sort_values(ascending=False)
        
        fig_avg = go.Figure(data=[
            go.Bar(x=avg_by_stage.index, y=avg_by_stage.values,
                   marker=dict(color='#3498db', line=dict(color='#2c3e50')),
                   text=[f"${x:,.0f}" for x in avg_by_stage.values], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Avg Value: $%{y:,.0f}<extra></extra>')
        ])
        fig_avg.update_layout(height=350, xaxis_title="Stage", yaxis_title="Average Deal Value (USD)", showlegend=False)
        st.plotly_chart(fig_avg, use_container_width=True)
    
    with col2:
        st.subheader("Opportunity Count by Stage")
        count_by_stage = opportunities['stage'].value_counts().sort_values(ascending=False)
        
        fig_count = go.Figure(data=[
            go.Bar(x=count_by_stage.index, y=count_by_stage.values,
                   marker=dict(color='#2ecc71', line=dict(color='#27ae60')),
                   text=count_by_stage.values, textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>')
        ])
        fig_count.update_layout(height=350, xaxis_title="Stage", yaxis_title="Number of Opportunities", showlegend=False)
        st.plotly_chart(fig_count, use_container_width=True)
    
    st.divider()
    st.subheader("Detailed Opportunity Pipeline")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        selected_stage = st.multiselect("Pipeline Stage", opportunities['stage'].unique(), 
                                        default=opportunities['stage'].unique(), key="tab2_stage")
    with col2:
        selected_rep = st.multiselect("Sales Representative", opportunities['sales_rep'].unique(),
                                      default=opportunities['sales_rep'].unique(), key="tab2_rep")
    with col3:
        min_deal = st.slider("Minimum Deal Value (USD)", 0, int(opportunities['deal_value'].max()), 0, key="tab2_slider")
    
    filtered_opp = opportunities[
        (opportunities['stage'].isin(selected_stage)) &
        (opportunities['sales_rep'].isin(selected_rep)) &
        (opportunities['deal_value'] >= min_deal)
    ].copy()
    
    filtered_opp['Weighted_Value'] = filtered_opp['deal_value'] * filtered_opp['probability']
    display_cols = ['opportunity_id', 'customer_id', 'stage', 'deal_value', 'probability', 'Weighted_Value', 'close_date', 'sales_rep']
    st.dataframe(filtered_opp[display_cols].sort_values('Weighted_Value', ascending=False), use_container_width=True, height=400)
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Expected Pipeline Value")
        expected_value = (opportunities['deal_value'] * opportunities['probability']).sum()
        st.metric("Weighted Pipeline", f"${expected_value:,.0f}", "5.2%")
        st.caption("Pipeline Value × Win Probability")
    
    with col2:
        st.subheader("Pipeline Velocity")
        deals_this_month = len(opportunities[opportunities['stage'] != 'Closed Won'])
        velocity = (deals_this_month / len(opportunities) * 100)
        st.metric("Active Deals", f"{deals_this_month}", f"{velocity:.1f}% of total")
        st.caption("Current stage opportunities")
    
    with col3:
        st.subheader("Deal Concentration Risk")
        top_5_pct = (opportunities.nlargest(5, 'deal_value')['deal_value'].sum() / opportunities['deal_value'].sum() * 100)
        st.metric("Top 5 Deals %", f"{top_5_pct:.1f}%", "High risk" if top_5_pct > 40 else "Moderate")
        st.caption("Revenue concentration")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Deal Age Analysis")
        opportunities['age_days'] = (pd.Timestamp.now() - pd.to_datetime(opportunities['created_date'])).dt.days
        age_bins = [0, 30, 60, 90, 180, 500]
        age_labels = ['0-30 days', '31-60 days', '61-90 days', '91-180 days', '180+ days']
        opportunities['age_bucket'] = pd.cut(opportunities['age_days'], bins=age_bins, labels=age_labels)
        
        age_dist = opportunities['age_bucket'].value_counts().sort_index()
        fig_age = go.Figure(data=[
            go.Bar(x=age_dist.index.astype(str), y=age_dist.values,
                   marker=dict(color=['#2ecc71', '#f39c12', '#e67e22', '#e74c3c', '#c0392b']),
                   text=age_dist.values, textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Deals: %{y}<extra></extra>')
        ])
        fig_age.update_layout(height=300, xaxis_title="Deal Age", yaxis_title="Count", showlegend=False)
        st.plotly_chart(fig_age, use_container_width=True)
    
    with col2:
        st.subheader("Win Probability Distribution")
        prob_bins = [0, 0.25, 0.5, 0.75, 1.0]
        prob_labels = ['0-25%', '25-50%', '50-75%', '75-100%']
        opportunities['prob_bucket'] = pd.cut(opportunities['probability'], bins=prob_bins, labels=prob_labels, include_lowest=True)
        
        prob_dist = opportunities['prob_bucket'].value_counts().sort_index()
        fig_prob = go.Figure(data=[
            go.Bar(x=prob_dist.index.astype(str), y=prob_dist.values,
                   marker=dict(color=['#c0392b', '#e74c3c', '#f39c12', '#2ecc71']),
                   text=prob_dist.values, textposition='outside',
                   hovertemplate='<b>%{x} Win Probability</b><br>Deals: %{y}<extra></extra>')
        ])
        fig_prob.update_layout(height=300, xaxis_title="Win Probability Range", yaxis_title="Count", showlegend=False)
        st.plotly_chart(fig_prob, use_container_width=True)

# ==================== TAB 3: CUSTOMER SEGMENTATION ====================
with tab3:
    st.subheader("Customer Segmentation & Lifecycle Analysis")
    
    customer_health = analyze_customer_health(customers, interactions, conversions)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Customer Base", f"{len(customers):,}")
    with col2:
        healthy_count = (customer_health['health_score'] >= 60).sum()
        st.metric("Healthy Customers", f"{healthy_count} ({healthy_count/len(customers)*100:.1f}%)")
    with col3:
        at_risk_count = (customer_health['health_score'] < 40).sum()
        st.metric("At-Risk Customers", f"{at_risk_count} ({at_risk_count/len(customers)*100:.1f}%)")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Customer Health Score Distribution")
        fig_health = go.Figure()
        fig_health.add_trace(go.Histogram(
            x=customer_health['health_score'], nbinsx=20,
            marker=dict(color='#3498db', line=dict(color='#2c3e50', width=1)),
            hovertemplate='Score Range: %{x}<br>Count: %{y}<extra></extra>'
        ))
        fig_health.update_layout(height=350, xaxis_title="Health Score (0-100)",
                                yaxis_title="Number of Customers", showlegend=False)
        st.plotly_chart(fig_health, use_container_width=True)
    
    with col2:
        st.subheader("Customer Distribution by Industry")
        industry_seg = customers.groupby('industry').agg({
            'customer_id': 'count',
            'lifetime_value': 'mean'
        }).round(2)
        industry_seg.columns = ['Count', 'Avg_LTV']
        
        fig_industry = go.Figure(go.Pie(
            labels=industry_seg.index, values=industry_seg['Count'],
            hovertemplate='<b>%{label}</b><br>Customers: %{value}<br>%: %{percent}<extra></extra>',
            marker=dict(line=dict(color='white', width=2))
        ))
        fig_industry.update_layout(height=350)
        st.plotly_chart(fig_industry, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Average LTV by Industry")
        ltv_by_industry = customers.groupby('industry')['lifetime_value'].mean().sort_values(ascending=False)
        
        fig_ltv_ind = go.Figure(data=[
            go.Bar(x=ltv_by_industry.index, y=ltv_by_industry.values,
                   marker=dict(color='#2ecc71', line=dict(color='#27ae60')),
                   text=[f"${x:,.0f}" for x in ltv_by_industry.values], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Avg LTV: $%{y:,.0f}<extra></extra>')
        ])
        fig_ltv_ind.update_layout(height=350, xaxis_title="Industry", yaxis_title="Average LTV (USD)", showlegend=False)
        st.plotly_chart(fig_ltv_ind, use_container_width=True)
    
    with col2:
        st.subheader("Distribution by Company Size")
        size_seg = customers.groupby('company_size').agg({
            'customer_id': 'count',
            'lifetime_value': 'mean'
        }).round(2)
        size_seg.columns = ['Count', 'Avg_LTV']
        
        fig_size = go.Figure(data=[
            go.Bar(x=size_seg.index, y=size_seg['Count'],
                   marker=dict(color='#e74c3c', line=dict(color='#c0392b')),
                   text=size_seg['Count'], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Count: %{y}<extra></extra>')
        ])
        fig_size.update_layout(height=350, xaxis_title="Company Size", yaxis_title="Customer Count", showlegend=False)
        st.plotly_chart(fig_size, use_container_width=True)
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Customer Lifetime Value Distribution")
        fig_ltv_dist = go.Figure()
        fig_ltv_dist.add_trace(go.Histogram(
            x=customers['lifetime_value'], nbinsx=20,
            marker=dict(color='#9b59b6', line=dict(color='#2c3e50', width=1)),
            hovertemplate='LTV Range: $%{x}<br>Count: %{y}<extra></extra>'
        ))
        fig_ltv_dist.update_layout(height=300, xaxis_title="Customer LTV (USD)",
                                   yaxis_title="Count", showlegend=False)
        st.plotly_chart(fig_ltv_dist, use_container_width=True)
    
    with col2:
        st.subheader("Revenue Contribution by Segment")
        top_10_pct = customers.nlargest(int(len(customers)*0.1), 'lifetime_value')['lifetime_value'].sum()
        rest = customers['lifetime_value'].sum() - top_10_pct
        
        fig_pareto = go.Figure(data=[
            go.Pie(labels=['Top 10% Customers', 'Remaining 90%'], 
                   values=[top_10_pct, rest],
                   marker=dict(colors=['#e74c3c', '#95a5a6'], line=dict(color='white', width=2)),
                   hovertemplate='<b>%{label}</b><br>Revenue: $%{value:,.0f}<br>%: %{percent}<extra></extra>')
        ])
        fig_pareto.update_layout(height=300)
        st.plotly_chart(fig_pareto, use_container_width=True)
    
    with col3:
        st.subheader("Engagement Level Breakdown")
        interaction_quartiles = interactions.groupby('customer_id').size().quantile([0.25, 0.5, 0.75])
        high_engagement = len(interactions.groupby('customer_id').size()[interactions.groupby('customer_id').size() > interaction_quartiles[0.75]])
        medium_engagement = len(interactions.groupby('customer_id').size()[(interactions.groupby('customer_id').size() > interaction_quartiles[0.25]) & (interactions.groupby('customer_id').size() <= interaction_quartiles[0.75])])
        low_engagement = len(interactions.groupby('customer_id').size()[interactions.groupby('customer_id').size() <= interaction_quartiles[0.25]])
        
        fig_engagement = go.Figure(data=[
            go.Pie(labels=['High Engagement', 'Medium Engagement', 'Low Engagement'],
                   values=[high_engagement, medium_engagement, low_engagement],
                   marker=dict(colors=['#2ecc71', '#f39c12', '#e74c3c'], line=dict(color='white', width=2)),
                   hovertemplate='<b>%{label}</b><br>Customers: %{value}<br>%: %{percent}<extra></extra>')
        ])
        fig_engagement.update_layout(height=300)
        st.plotly_chart(fig_engagement, use_container_width=True)
    
    st.divider()
    st.subheader("High-Value Customers Portfolio")
    top_customers = customer_health.nlargest(15, 'lifetime_value')[['customer_id', 'health_score', 'lifetime_value', 'interaction_count']]
    top_customers.columns = ['Customer ID', 'Health Score', 'Lifetime Value (USD)', 'Interaction Count']
    st.dataframe(top_customers, use_container_width=True, height=350)

# ==================== TAB 4: SALES TEAM ANALYTICS ====================
with tab4:
    st.subheader("Sales Team Performance Assessment")
    
    rep_perf = analyze_sales_performance_by_rep(opportunities)
    
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        fig_rep = go.Figure()
        fig_rep.add_trace(go.Bar(
            name='Total Deal Value', x=rep_perf.index, y=rep_perf['Total_Value'],
            marker=dict(color='#3498db', line=dict(color='#2c3e50')),
            text=[f"${v:,.0f}" for v in rep_perf['Total_Value']], textposition='auto',
            hovertemplate='<b>%{x}</b><br>Total Value: $%{y:,.0f}<extra></extra>'
        ))
        fig_rep.update_layout(height=350, xaxis_title="Sales Representative", yaxis_title="Total Deal Value (USD)", showlegend=False)
        st.plotly_chart(fig_rep, use_container_width=True)
    
    with col1:
        fig_avg = go.Figure()
        fig_avg.add_trace(go.Bar(
            name='Avg Deal Size', x=rep_perf.index, y=rep_perf['Avg_Deal_Size'],
            marker=dict(color='#2ecc71', line=dict(color='#27ae60')),
            text=[f"${v:,.0f}" for v in rep_perf['Avg_Deal_Size']], textposition='auto',
            hovertemplate='<b>%{x}</b><br>Avg Deal: $%{y:,.0f}<extra></extra>'
        ))
        fig_avg.update_layout(height=350, xaxis_title="Sales Representative", yaxis_title="Average Deal Size (USD)", showlegend=False)
        st.plotly_chart(fig_avg, use_container_width=True)
    
    with col2:
        st.subheader("Representative Scorecard")
        for rep in rep_perf.index:
            with st.expander(f"Rep: {rep}"):
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Total Value", f"${rep_perf.loc[rep, 'Total_Value']:,.0f}")
                    st.metric("Opportunity Count", f"{int(rep_perf.loc[rep, 'Opportunity_Count'])}")
                with col_b:
                    st.metric("Avg Deal Size", f"${rep_perf.loc[rep, 'Avg_Deal_Size']:,.0f}")
                    st.metric("Avg Probability", f"{rep_perf.loc[rep, 'Avg_Probability']:.1%}")
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Total Sales by Representative")
        rep_sales = opportunities.groupby('sales_rep')['deal_value'].sum().sort_values(ascending=False)
        st.metric("Top Rep Revenue", f"${rep_sales.iloc[0]:,.0f}", f"{rep_sales.iloc[0]/rep_sales.sum()*100:.1f}% of total")
        st.caption(rep_sales.index[0])
    
    with col2:
        st.subheader("Deal Quota Achievement")
        quota_per_rep = rep_sales.sum() / len(rep_sales)
        quota_achievement = (rep_sales / quota_per_rep * 100).mean()
        st.metric("Avg Quota Achievement", f"{quota_achievement:.1f}%", "Target: 100%")
        st.caption("Territory quota per rep")
    
    with col3:
        st.subheader("Rep Productivity Index")
        deals_per_rep = opportunities.groupby('sales_rep').size()
        avg_deals = deals_per_rep.mean()
        st.metric("Avg Deals per Rep", f"{avg_deals:.1f}", f"Total: {len(opportunities)}")
        st.caption("Active opportunities")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Win Rate by Representative")
        rep_win_rate = opportunities[opportunities['stage'] == 'Closed Won'].groupby('sales_rep').size() / opportunities.groupby('sales_rep').size() * 100
        rep_win_rate = rep_win_rate.sort_values(ascending=False)
        
        fig_wr = go.Figure(data=[
            go.Bar(x=rep_win_rate.index, y=rep_win_rate.values,
                   marker=dict(color='#f39c12', line=dict(color='#d68910')),
                   text=[f"{x:.1f}%" for x in rep_win_rate.values], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Win Rate: %{y:.1f}%<extra></extra>')
        ])
        fig_wr.update_layout(height=350, xaxis_title="Sales Representative", yaxis_title="Win Rate (%)", showlegend=False)
        st.plotly_chart(fig_wr, use_container_width=True)
    
    with col2:
        st.subheader("Average Deal Value Distribution")
        rep_avg_deal = opportunities.groupby('sales_rep')['deal_value'].mean().sort_values(ascending=False)
        
        fig_avg_deal = go.Figure(data=[
            go.Bar(x=rep_avg_deal.index, y=rep_avg_deal.values,
                   marker=dict(color='#9b59b6', line=dict(color='#8e44ad')),
                   text=[f"${x:,.0f}" for x in rep_avg_deal.values], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Avg Deal: $%{y:,.0f}<extra></extra>')
        ])
        fig_avg_deal.update_layout(height=350, xaxis_title="Sales Representative", yaxis_title="Avg Deal Value (USD)", showlegend=False)
        st.plotly_chart(fig_avg_deal, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Sales Cycle Duration by Representative")
        closed_deals = opportunities[opportunities['stage'] == 'Closed Won'].copy()
        closed_deals['cycle_days'] = (closed_deals['close_date'] - closed_deals['created_date']).dt.days
        avg_cycle_by_rep = closed_deals.groupby('sales_rep')['cycle_days'].mean().sort_values()
        
        fig_cycle = go.Figure(data=[
            go.Bar(y=avg_cycle_by_rep.index, x=avg_cycle_by_rep.values, orientation='h',
                   marker=dict(color='#1abc9c', line=dict(color='#16a085')),
                   text=[f"{x:.0f} days" for x in avg_cycle_by_rep.values], textposition='auto',
                   hovertemplate='<b>%{y}</b><br>Avg Cycle: %{x:.0f} days<extra></extra>')
        ])
        fig_cycle.update_layout(height=350, xaxis_title="Average Sales Cycle (days)", yaxis_title="Sales Representative",
                               showlegend=False, margin=dict(l=150))
        st.plotly_chart(fig_cycle, use_container_width=True)

# ==================== TAB 5: REVENUE FORECASTING ====================
with tab5:
    st.subheader("Revenue Forecasting & Business Projections")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        stages_order = ['Prospect', 'Qualification', 'Proposal', 'Negotiation', 'Closed Won']
        forecast_data = []
        
        for stage in stages_order:
            stage_opps = opportunities[opportunities['stage'] == stage]
            total_value = stage_opps['deal_value'].sum()
            expected_value = (stage_opps['deal_value'] * stage_opps['probability']).sum()
            forecast_data.append({'Stage': stage, 'Total Value': total_value, 'Expected Value': expected_value})
        
        forecast_df = pd.DataFrame(forecast_data)
        
        fig_forecast = go.Figure()
        fig_forecast.add_trace(go.Bar(name='Total Opportunity Value', x=forecast_df['Stage'], y=forecast_df['Total Value'],
                                     marker=dict(color='#3498db', line=dict(color='#2c3e50')),
                                     hovertemplate='<b>%{x}</b><br>Total: $%{y:,.0f}<extra></extra>'))
        fig_forecast.add_trace(go.Bar(name='Probability-Weighted Value', x=forecast_df['Stage'], y=forecast_df['Expected Value'],
                                     marker=dict(color='#e74c3c', line=dict(color='#c0392b')),
                                     hovertemplate='<b>%{x}</b><br>Expected: $%{y:,.0f}<extra></extra>'))
        fig_forecast.update_layout(height=400, barmode='group', xaxis_title="Pipeline Stage", yaxis_title="Value (USD)")
        st.plotly_chart(fig_forecast, use_container_width=True)
    
    with col2:
        st.subheader("Revenue Scenarios")
        conservative = opportunities[opportunities['stage'] != 'Closed Lost']['deal_value'].sum() * 0.3
        realistic = (opportunities['deal_value'] * opportunities['probability']).sum()
        optimistic = opportunities[opportunities['stage'] != 'Closed Lost']['deal_value'].sum()
        
        st.metric("Conservative (30%)", f"${conservative:,.0f}")
        st.metric("Realistic (Weighted)", f"${realistic:,.0f}")
        st.metric("Optimistic (100%)", f"${optimistic:,.0f}")
    
    st.divider()
    st.subheader("Monthly Revenue Projection - 12 Month Forecast")
    
    months = pd.date_range(start=datetime.now(), periods=12, freq='M').strftime('%b %Y')
    base_monthly = kpis['total_arr'] / 12
    projection_values = np.array([base_monthly * (1 + 0.02 * i) + np.random.normal(0, base_monthly * 0.05) for i in range(12)])
    projection_values = np.maximum(projection_values, base_monthly * 0.8)
    
    fig_monthly = go.Figure()
    fig_monthly.add_trace(go.Scatter(
        x=list(months), y=projection_values,
        mode='lines+markers', fill='tozeroy',
        marker=dict(size=8, color='#2c3e50', line=dict(width=2, color='white')),
        line=dict(color='#34495e', width=3),
        hovertemplate='<b>%{x}</b><br>Projected Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig_monthly.update_layout(height=400, xaxis_title="Month", yaxis_title="Projected Revenue (USD)", showlegend=False)
    st.plotly_chart(fig_monthly, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Quarterly Revenue Target vs Forecast")
        quarters = ['Q1', 'Q2', 'Q3', 'Q4']
        targets = [150000, 155000, 160000, 170000]
        forecasted = [145000, 158000, 162000, 175000]
        
        fig_quarterly = go.Figure()
        fig_quarterly.add_trace(go.Bar(name='Target', x=quarters, y=targets, marker=dict(color='#95a5a6')))
        fig_quarterly.add_trace(go.Bar(name='Forecast', x=quarters, y=forecasted, marker=dict(color='#27ae60')))
        fig_quarterly.update_layout(height=350, barmode='group', xaxis_title="Quarter", yaxis_title="Revenue (USD)")
        st.plotly_chart(fig_quarterly, use_container_width=True)
    
    with col2:
        st.subheader("Forecast Confidence Metrics")
        confidence_data = pd.DataFrame({
            'Metric': ['Revenue Certainty', 'Pipeline Visibility', 'Sales Velocity', 'Market Conditions'],
            'Confidence': [82, 75, 88, 70]
        })
        
        fig_conf = go.Figure(data=[
            go.Bar(y=confidence_data['Metric'], x=confidence_data['Confidence'], orientation='h',
                   marker=dict(color=confidence_data['Confidence'], colorscale='RdYlGn', line=dict(color='#2c3e50')),
                   text=[f"{x}%" for x in confidence_data['Confidence']], textposition='auto',
                   hovertemplate='%{y}: %{x}%<extra></extra>')
        ])
        fig_conf.update_layout(height=350, xaxis_title="Confidence Level (%)", showlegend=False, margin=dict(l=180))
        st.plotly_chart(fig_conf, use_container_width=True)

# ==================== TAB 6: CUSTOMER HEALTH ====================
with tab6:
    st.subheader("Customer Health Monitoring & Risk Management")
    
    customer_health['churn_risk'] = 100 - customer_health['health_score']
    churn_risk = customer_health[['customer_id', 'health_score', 'churn_risk']].copy()
    churn_risk['risk_level'] = pd.cut(churn_risk['churn_risk'], bins=[0, 25, 50, 75, 100],
                                      labels=['Low', 'Medium', 'High', 'Critical'])
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        low_risk = (churn_risk['risk_level'] == 'Low').sum()
        st.metric("Low Risk", f"{low_risk} ({low_risk/len(churn_risk)*100:.1f}%)")
    with col2:
        medium_risk = (churn_risk['risk_level'] == 'Medium').sum()
        st.metric("Medium Risk", f"{medium_risk} ({medium_risk/len(churn_risk)*100:.1f}%)")
    with col3:
        high_risk = (churn_risk['risk_level'] == 'High').sum()
        st.metric("High Risk", f"{high_risk} ({high_risk/len(churn_risk)*100:.1f}%)")
    with col4:
        critical_risk = (churn_risk['risk_level'] == 'Critical').sum()
        st.metric("Critical Risk", f"{critical_risk} ({critical_risk/len(churn_risk)*100:.1f}%)")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Churn Risk Distribution")
        risk_dist = churn_risk['risk_level'].value_counts()
        colors_risk = {'Low': '#2ecc71', 'Medium': '#f39c12', 'High': '#e67e22', 'Critical': '#e74c3c'}
        
        fig_risk = go.Figure(go.Bar(
            x=risk_dist.index, y=risk_dist.values,
            marker=dict(color=[colors_risk[r] for r in risk_dist.index], line=dict(color='#2c3e50')),
            text=risk_dist.values, textposition='auto',
            hovertemplate='<b>%{x}</b><br>Customers: %{y}<extra></extra>'
        ))
        fig_risk.update_layout(height=350, xaxis_title="Churn Risk Level", yaxis_title="Number of Customers", showlegend=False)
        st.plotly_chart(fig_risk, use_container_width=True)
    
    with col2:
        st.subheader("Customer Retention Trend")
        months_ret = ['Month -6', 'Month -5', 'Month -4', 'Month -3', 'Month -2', 'Month -1', 'Current']
        retention_rates = [88, 86, 85, 84, 85, 87, 89]
        
        fig_ret = go.Figure()
        fig_ret.add_trace(go.Scatter(
            x=months_ret, y=retention_rates,
            mode='lines+markers', fill='tozeroy',
            marker=dict(size=8, color='#27ae60', line=dict(width=2, color='white')),
            line=dict(color='#229954', width=3),
            hovertemplate='<b>%{x}</b><br>Retention: %{y}%<extra></extra>'
        ))
        fig_ret.update_layout(height=350, xaxis_title="Time Period", yaxis_title="Retention Rate (%)", showlegend=False)
        st.plotly_chart(fig_ret, use_container_width=True)
    
    st.divider()
    st.warning("Critical Risk Accounts - Immediate Attention Required")
    at_risk = churn_risk[churn_risk['risk_level'] == 'Critical'].sort_values('churn_risk', ascending=False).head(10)
    at_risk_display = at_risk[['customer_id', 'health_score', 'churn_risk']].copy()
    at_risk_display.columns = ['Customer ID', 'Health Score', 'Churn Risk %']
    st.dataframe(at_risk_display, use_container_width=True, height=250)

# ==================== TAB 7: ADVANCED METRICS ====================
with tab7:
    st.subheader("Advanced CRM Analytics & Business Intelligence")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Interaction Type Distribution")
        interaction_types = interactions['interaction_type'].value_counts()
        fig_int_type = go.Figure(go.Pie(
            labels=interaction_types.index, values=interaction_types.values,
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>%: %{percent}<extra></extra>',
            marker=dict(line=dict(color='white', width=2))
        ))
        fig_int_type.update_layout(height=350)
        st.plotly_chart(fig_int_type, use_container_width=True)
    
    with col2:
        st.subheader("Interaction Outcomes")
        outcomes = interactions['outcome'].value_counts()
        colors_outcomes = {'Positive': '#2ecc71', 'Neutral': '#f39c12', 'Negative': '#e74c3c'}
        fig_outcomes = go.Figure(go.Pie(
            labels=outcomes.index, values=outcomes.values,
            marker=dict(colors=[colors_outcomes[o] for o in outcomes.index], line=dict(color='white', width=2)),
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>%: %{percent}<extra></extra>'
        ))
        fig_outcomes.update_layout(height=350)
        st.plotly_chart(fig_outcomes, use_container_width=True)
    
    st.divider()
    
    st.subheader("Customer Acquisition Economics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_cac = kpis['avg_ltv'] / 3
        st.metric("Average CAC (Estimated)", f"${avg_cac:,.0f}")
    
    with col2:
        cac_payback = avg_cac / (kpis['avg_ltv'] / 36)
        st.metric("CAC Payback Period", f"{cac_payback:.1f} months")
    
    with col3:
        ltv_cac_ratio = kpis['avg_ltv'] / avg_cac
        st.metric("LTV:CAC Ratio", f"1:{ltv_cac_ratio:.1f}")
    
    st.divider()
    
    st.subheader("Product-Market Fit Analysis by Industry")
    industry_analysis = customers.groupby('industry').agg({
        'customer_id': 'count',
        'lifetime_value': ['mean', 'sum']
    }).round(2)
    industry_analysis.columns = ['Customer_Count', 'Avg_LTV', 'Total_Value']
    industry_analysis = industry_analysis.sort_values('Total_Value', ascending=False)
    
    fig_pmf = go.Figure()
    fig_pmf.add_trace(go.Bar(
        name='Customer Count', x=industry_analysis.index, y=industry_analysis['Customer_Count'],
        marker_color='#3498db', yaxis='y1',
        hovertemplate='<b>%{x}</b><br>Customers: %{y}<extra></extra>'
    ))
    fig_pmf.add_trace(go.Scatter(
        name='Avg LTV', x=industry_analysis.index, y=industry_analysis['Avg_LTV'],
        marker=dict(size=12, color='#e74c3c'), mode='lines+markers', yaxis='y2',
        hovertemplate='<b>%{x}</b><br>Avg LTV: $%{y:,.0f}<extra></extra>'
    ))
    
    fig_pmf.update_layout(
        height=400,
        yaxis=dict(title='Customer Count', titlefont=dict(color='#3498db')),
        yaxis2=dict(title='Average LTV (USD)', titlefont=dict(color='#e74c3c'), overlaying='y', side='right'),
        xaxis_title='Industry', hovermode='x unified'
    )
    st.plotly_chart(fig_pmf, use_container_width=True)

# ==================== TAB 8: ADVANCED ANALYTICS ====================
with tab8:
    st.subheader("Strategic Performance Indicators & Market Intelligence")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        expansion_rate = 0.15
        st.metric("Expansion Revenue Rate", f"{expansion_rate*100:.1f}%", "Up from 12%")
        st.caption("MRR growth from existing customers")
    
    with col2:
        churn_rate = (len(conversions[conversions['is_converted']==False]) / len(customers) * 100)
        st.metric("Customer Churn Rate", f"{churn_rate:.1f}%", "Down 2.1%")
        st.caption("Monthly churn percentage")
    
    with col3:
        repeat_rate = (customers.groupby('customer_id')['lifetime_value'].count() > 1).sum() / len(customers) * 100
        st.metric("Repeat Purchase Rate", f"{repeat_rate:.1f}%", "Up 4.3%")
        st.caption("Customers with multiple deals")
    
    with col4:
        growth_rate = 18.5
        st.metric("Month-over-Month Growth", f"{growth_rate:.1f}%", "Accelerating")
        st.caption("Revenue growth rate")
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Deal Win/Loss Ratio Trend")
        months_list = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        won = [12, 14, 16, 18, 19, 22]
        lost = [8, 9, 8, 7, 6, 5]
        
        fig_wl = go.Figure()
        fig_wl.add_trace(go.Scatter(x=months_list, y=won, name='Won', mode='lines+markers',
                                    line=dict(color='#2ecc71', width=3), marker=dict(size=10)))
        fig_wl.add_trace(go.Scatter(x=months_list, y=lost, name='Lost', mode='lines+markers',
                                    line=dict(color='#e74c3c', width=3), marker=dict(size=10)))
        fig_wl.update_layout(height=350, xaxis_title="Month", yaxis_title="Deal Count", hovermode='x unified')
        st.plotly_chart(fig_wl, use_container_width=True)
    
    with col2:
        st.subheader("Sales Velocity Acceleration")
        velocity_months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        velocity_values = [45000, 52000, 58000, 65000, 72000, 85000]
        
        fig_vel = go.Figure()
        fig_vel.add_trace(go.Bar(x=velocity_months, y=velocity_values,
                                 marker=dict(color=velocity_values, colorscale='Viridis', 
                                           line=dict(color='#2c3e50', width=1)),
                                 text=[f"${v/1000:.0f}K" for v in velocity_values], 
                                 textposition='outside',
                                 hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'))
        fig_vel.update_layout(height=350, xaxis_title="Month", yaxis_title="Sales Velocity (USD)", showlegend=False)
        st.plotly_chart(fig_vel, use_container_width=True)
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Average Deal Value Progression")
        deal_progression = [35000, 38000, 42000, 45000, 48000, 52000]
        months_prog = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        
        fig_adv = go.Figure()
        fig_adv.add_trace(go.Scatter(x=months_prog, y=deal_progression, mode='lines+markers',
                                    line=dict(color='#3498db', width=3), marker=dict(size=8),
                                    fill='tozeroy', hovertemplate='<b>%{x}</b><br>Avg Value: $%{y:,.0f}<extra></extra>'))
        fig_adv.update_layout(height=300, xaxis_title="Month", yaxis_title="Average Deal Size (USD)", showlegend=False)
        st.plotly_chart(fig_adv, use_container_width=True)
    
    with col2:
        st.subheader("Customer Acquisition Trend")
        new_customers = [5, 6, 8, 9, 10, 12]
        months_acq = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        
        fig_acq_trend = go.Figure()
        fig_acq_trend.add_trace(go.Bar(x=months_acq, y=new_customers,
                                      marker=dict(color='#1abc9c', line=dict(color='#16a085', width=1)),
                                      text=new_customers, textposition='outside',
                                      hovertemplate='<b>%{x}</b><br>New Customers: %{y}<extra></extra>'))
        fig_acq_trend.update_layout(height=300, xaxis_title="Month", yaxis_title="New Customers", showlegend=False)
        st.plotly_chart(fig_acq_trend, use_container_width=True)
    
    with col3:
        st.subheader("Territory Performance Score")
        territories = ['North', 'South', 'East', 'West', 'Central']
        scores = [92, 88, 85, 78, 75]
        
        fig_terr = go.Figure()
        fig_terr.add_trace(go.Bar(y=territories, x=scores, orientation='h',
                                 marker=dict(color=scores, colorscale='Viridis', line=dict(color='#2c3e50')),
                                 text=[f"{x}%" for x in scores], textposition='auto',
                                 hovertemplate='<b>%{y}</b><br>Performance: %{x}%<extra></extra>'))
        fig_terr.update_layout(height=300, xaxis_title="Performance Score (%)", showlegend=False, margin=dict(l=80))
        st.plotly_chart(fig_terr, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Deal Stage Duration Benchmarks")
        stages = ['Discovery', 'Qualification', 'Proposal', 'Negotiation', 'Closing']
        avg_days = [5, 8, 12, 10, 7]
        best_days = [3, 5, 8, 7, 4]
        
        fig_benchmark = go.Figure()
        fig_benchmark.add_trace(go.Bar(name='Current Avg', x=stages, y=avg_days,
                                      marker=dict(color='#3498db', opacity=0.8)))
        fig_benchmark.add_trace(go.Bar(name='Best Practice', x=stages, y=best_days,
                                      marker=dict(color='#2ecc71', opacity=0.8)))
        fig_benchmark.update_layout(height=350, barmode='group', xaxis_title="Sales Stage", 
                                   yaxis_title="Duration (Days)", hovermode='x unified')
        st.plotly_chart(fig_benchmark, use_container_width=True)
    
    with col2:
        st.subheader("Upsell Opportunity Detection")
        upsell_data = pd.DataFrame({
            'Customer Segment': ['Enterprise', 'Mid-Market', 'SMB', 'Startup'],
            'Upsell Candidates': [8, 15, 22, 12],
            'Potential Value': [125000, 95000, 48000, 30000]
        })
        
        fig_upsell = go.Figure()
        fig_upsell.add_trace(go.Bar(
            name='Upsell Candidates',
            x=upsell_data['Customer Segment'],
            y=upsell_data['Upsell Candidates'],
            marker=dict(color='#9b59b6'),
            yaxis='y1',
            hovertemplate='<b>%{x}</b><br>Candidates: %{y}<extra></extra>'
        ))
        fig_upsell.add_trace(go.Scatter(
            name='Potential Revenue',
            x=upsell_data['Customer Segment'],
            y=upsell_data['Potential Value'],
            marker=dict(size=12, color='#f39c12'),
            mode='lines+markers',
            yaxis='y2',
            hovertemplate='<b>%{x}</b><br>Value: $%{y:,.0f}<extra></extra>'
        ))
        fig_upsell.update_layout(
            height=350,
            yaxis=dict(title='Candidate Count', titlefont=dict(color='#9b59b6')),
            yaxis2=dict(title='Potential Value (USD)', titlefont=dict(color='#f39c12'), overlaying='y', side='right'),
            xaxis_title='Customer Segment', hovermode='x unified'
        )
        st.plotly_chart(fig_upsell, use_container_width=True)

st.divider()
st.markdown("---")
st.markdown("CRM Analytics Intelligence Platform | Enterprise Business Intelligence")
