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

# CSS personnalisé pour un look professionnel
st.markdown("""
    <style>
    .main {
        padding: 0rem 0rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 20px;
        border-radius: 8px;
        border-left: 4px solid #2c3e50;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .header-title {
        font-size: 2.8rem;
        font-weight: 700;
        color: #1a1a1a;
        margin-bottom: 5px;
        letter-spacing: -1px;
    }
    .subheader {
        color: #555;
        font-size: 1rem;
        font-weight: 500;
        margin-bottom: 20px;
    }
    .kpi-container {
        background-color: #ffffff;
        border-radius: 8px;
        padding: 20px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border-top: 3px solid #2c3e50;
    }
    </style>
""", unsafe_allow_html=True)

# ==================== DATA GENERATION ====================
@st.cache_data
def generate_sample_crm_data():
    """Génère des données CRM réalistes pour démonstration"""
    np.random.seed(42)
    
    # Création des dates
    date_range = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
    
    # Données des clients
    n_customers = 200
    customers = pd.DataFrame({
        'customer_id': range(1, n_customers + 1),
        'customer_name': [f'Customer_{i}' for i in range(1, n_customers + 1)],
        'industry': np.random.choice(['SaaS', 'Retail', 'Manufacturing', 'Finance', 'Healthcare'], n_customers),
        'company_size': np.random.choice(['Startup', 'SME', 'Enterprise'], n_customers, p=[0.3, 0.5, 0.2]),
        'acquisition_date': [datetime.now() - timedelta(days=np.random.randint(0, 365)) for _ in range(n_customers)],
        'lifetime_value': np.random.lognormal(10, 1, n_customers)
    })
    
    # Données des opportunités (pipeline)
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
    
    # Données d'interactions
    n_interactions = 1200
    interactions = pd.DataFrame({
        'interaction_id': range(1, n_interactions + 1),
        'customer_id': np.random.choice(customers['customer_id'], n_interactions),
        'interaction_type': np.random.choice(['Email', 'Call', 'Meeting', 'Demo', 'Demo', 'Support Ticket'], 
                                             n_interactions, p=[0.35, 0.25, 0.20, 0.10, 0.05, 0.05]),
        'interaction_date': [datetime.now() - timedelta(days=np.random.randint(0, 90)) for _ in range(n_interactions)],
        'duration_minutes': np.random.exponential(15, n_interactions),
        'outcome': np.random.choice(['Positive', 'Neutral', 'Negative'], n_interactions, p=[0.60, 0.30, 0.10])
    })
    
    # Données de conversion
    conversions = pd.DataFrame({
        'customer_id': customers['customer_id'],
        'is_converted': np.random.choice([0, 1], n_customers, p=[0.4, 0.6]),
        'conversion_value': customers['lifetime_value']
    })
    
    return customers, opportunities, interactions, conversions

# ==================== CALCUL DES MÉTRIQUES KPI ====================
def calculate_kpis(customers, opportunities, interactions, conversions):
    """Calcule les KPIs principaux du CRM"""
    
    kpis = {}
    
    # Revenue Metrics
    kpis['total_arr'] = opportunities[opportunities['stage'] == 'Closed Won']['deal_value'].sum()
    kpis['pipeline_value'] = opportunities[opportunities['stage'] != 'Closed Lost']['deal_value'].sum()
    kpis['win_rate'] = (opportunities['stage'] == 'Closed Won').sum() / len(opportunities) * 100 if len(opportunities) > 0 else 0
    
    # Customer Metrics
    kpis['total_customers'] = len(customers)
    kpis['conversion_rate'] = (conversions['is_converted'].sum() / len(conversions) * 100) if len(conversions) > 0 else 0
    kpis['avg_ltv'] = customers['lifetime_value'].mean()
    
    # Sales Cycle
    closed_deals = opportunities[opportunities['stage'] == 'Closed Won']
    if len(closed_deals) > 0:
        closed_deals['cycle_days'] = (closed_deals['close_date'] - closed_deals['created_date']).dt.days
        kpis['avg_sales_cycle'] = closed_deals['cycle_days'].mean()
    else:
        kpis['avg_sales_cycle'] = 0
    
    # Engagement
    kpis['total_interactions'] = len(interactions)
    kpis['avg_interactions_per_customer'] = len(interactions) / len(customers) if len(customers) > 0 else 0
    
    return kpis

# ==================== ANALYSIS FUNCTIONS ====================
def analyze_pipeline_stage_distribution(opportunities):
    """Analyse la distribution des opportunités par stage"""
    stage_dist = opportunities['stage'].value_counts()
    stage_order = ['Prospect', 'Qualification', 'Proposal', 'Negotiation', 'Closed Won', 'Closed Lost']
    stage_dist = stage_dist.reindex([s for s in stage_order if s in stage_dist.index])
    return stage_dist

def analyze_sales_performance_by_rep(opportunities):
    """Analyse la performance par commercial"""
    rep_performance = opportunities.groupby('sales_rep').agg({
        'deal_value': ['sum', 'mean', 'count'],
        'probability': 'mean'
    }).round(2)
    rep_performance.columns = ['Total_Value', 'Avg_Deal_Size', 'Opportunity_Count', 'Avg_Probability']
    return rep_performance.sort_values('Total_Value', ascending=False)

def analyze_customer_segmentation(customers):
    """Segmente les clients par industrie et taille"""
    segmentation = customers.groupby(['industry', 'company_size']).agg({
        'customer_id': 'count',
        'lifetime_value': 'mean'
    }).round(2)
    segmentation.columns = ['Customer_Count', 'Avg_LTV']
    return segmentation

def analyze_conversion_funnel(opportunities):
    """Analyse du funnel de conversion"""
    funnel_stages = ['Prospect', 'Qualification', 'Proposal', 'Negotiation', 'Closed Won']
    funnel_data = []
    total = len(opportunities)
    
    for stage in funnel_stages:
        count = (opportunities['stage'] == stage).sum()
        percentage = (count / total * 100) if total > 0 else 0
        funnel_data.append({'Stage': stage, 'Count': count, 'Percentage': percentage})
    
    return pd.DataFrame(funnel_data)

def analyze_customer_health(customers, interactions, conversions):
    """Score de santé client basé sur les interactions et LTV"""
    customer_health = pd.DataFrame()
    customer_health['customer_id'] = customers['customer_id']
    
    # Compter les interactions par client
    interaction_count = interactions.groupby('customer_id').size()
    customer_health = customer_health.merge(
        interaction_count.to_frame('interaction_count'), 
        left_on='customer_id', 
        right_index=True, 
        how='left'
    ).fillna(0)
    
    # Ajouter le LTV
    customer_health = customer_health.merge(
        customers[['customer_id', 'lifetime_value']], 
        on='customer_id', 
        how='left'
    )
    
    # Calculer le health score (0-100)
    customer_health['health_score'] = (
        (customer_health['interaction_count'] / customer_health['interaction_count'].max() * 40 if customer_health['interaction_count'].max() > 0 else 0) +
        (customer_health['lifetime_value'] / customer_health['lifetime_value'].max() * 40 if customer_health['lifetime_value'].max() > 0 else 0) +
        np.random.randint(0, 20, len(customer_health))
    )
    
    return customer_health

# ==================== MAIN APP ====================

# Charger les données
customers, opportunities, interactions, conversions = generate_sample_crm_data()
kpis = calculate_kpis(customers, opportunities, interactions, conversions)

# Header
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown('<div class="header-title">CRM Analytics Intelligence Platform</div>', unsafe_allow_html=True)
    st.markdown('<div class="subheader">Advanced Customer Relationship Management & Revenue Intelligence</div>', unsafe_allow_html=True)
with col2:
    st.metric("System Updated", datetime.now().strftime("%d/%m/%Y %H:%M"))

st.divider()

# ==================== TAB NAVIGATION ====================
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "Executive Dashboard",
    "Pipeline Intelligence",
    "Customer Segmentation",
    "Sales Team Analytics",
    "Revenue Forecasting",
    "Customer Health",
    "Advanced Metrics"
])

# ==================== TAB 1: EXECUTIVE SUMMARY ====================
with tab1:
    st.subheader("Key Business Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="Annual Recurring Revenue (ARR)",
            value=f"${kpis['total_arr']:,.0f}",
            delta="12.5%",
            delta_color="off"
        )
    with col2:
        st.metric(
            label="Total Pipeline Value",
            value=f"${kpis['pipeline_value']:,.0f}",
            delta="8.3%",
            delta_color="off"
        )
    with col3:
        st.metric(
            label="Win Rate",
            value=f"{kpis['win_rate']:.1f}%",
            delta="2.1%",
            delta_color="off"
        )
    with col4:
        st.metric(
            label="Average Sales Cycle",
            value=f"{kpis['avg_sales_cycle']:.0f} days",
            delta="3 days",
            delta_color="inverse"
        )
    
    st.divider()
    
    col1, col2, col3 = st.columns(3)
    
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
        st.subheader("Performance Index")
        col_a, col_b = st.columns(2)
        with col_a:
            ltv_cac_ratio = kpis['avg_ltv'] / (kpis['avg_ltv'] / 3)
            st.metric("LTV:CAC Ratio", f"1:{ltv_cac_ratio:.1f}")
        with col_b:
            nrr = 105
            st.metric("Net Revenue Retention", f"{nrr}%")
    
    st.divider()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Sales Conversion Funnel Analysis")
        funnel_data = analyze_conversion_funnel(opportunities)
        
        fig_funnel = go.Figure(go.Funnel(
            y=funnel_data['Stage'],
            x=funnel_data['Count'],
            textposition="inside",
            textinfo="value+percent initial",
            marker=dict(color=['#34495e', '#3498db', '#2980b9', '#1f618d', '#154360']),
            hovertemplate='<b>%{y}</b><br>Opportunities: %{x}<br>Conversion: %{percentInitial:.1f}%<extra></extra>'
        ))
        fig_funnel.update_layout(
            height=400,
            margin=dict(l=0, r=0, t=0, b=0),
            font=dict(size=11, family="Arial, sans-serif")
        )
        st.plotly_chart(fig_funnel, use_container_width=True)
    
    with col1:
        st.subheader("Win Rate Trend Analysis")
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        win_rates = np.array([18, 20, 22, 21, 23, 25]) + np.random.normal(0, 1, 6)
        win_rates = np.maximum(np.minimum(win_rates, 35), 10)
        
        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=months,
            y=win_rates,
            mode='lines+markers',
            fill='tozeroy',
            marker=dict(size=8, color='#2c3e50'),
            line=dict(color='#34495e', width=3),
            name='Win Rate',
            hovertemplate='<b>%{x}</b><br>Win Rate: %{y:.1f}%<extra></extra>'
        ))
        fig_trend.update_layout(
            height=300,
            showlegend=False,
            xaxis_title="Month",
            yaxis_title="Win Rate (%)",
            margin=dict(l=50, r=20, t=20, b=50)
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Pipeline Health Index")
        health_data = pd.DataFrame({
            'Metric': ['Pipeline Coverage', 'Forecast Accuracy', 'Deal Velocity', 'Win Rate Consistency'],
            'Score': [85, 78, 82, 75]
        })
        
        fig_health = go.Figure(data=[
            go.Bar(y=health_data['Metric'], x=health_data['Score'], orientation='h',
                   marker=dict(color=health_data['Score'], colorscale='Blues'),
                   text=[f"{x}%" for x in health_data['Score']], textposition='auto',
                   hovertemplate='%{y}: %{x}%<extra></extra>')
        ])
        fig_health.update_layout(height=300, xaxis_title="Score (%)", showlegend=False)
        st.plotly_chart(fig_health, use_container_width=True)
    
    with col2:
        st.subheader("Monthly Revenue Tracking")
        months_rev = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        revenue = [45000, 48000, 52000, 51000, 55000, 58000]
        
        fig_rev = go.Figure()
        fig_rev.add_trace(go.Bar(
            x=months_rev, y=revenue,
            marker=dict(color=['#3498db' if i < len(months_rev)-1 else '#2ecc71' for i in range(len(months_rev))]),
            text=[f"${v/1000:.0f}K" for v in revenue], textposition='auto',
            hovertemplate='<b>%{x}</b><br>Revenue: $%{y:,.0f}<extra></extra>'
        ))
        fig_rev.update_layout(height=300, showlegend=False, xaxis_title="Month", yaxis_title="Revenue")
        st.plotly_chart(fig_rev, use_container_width=True)

# ==================== TAB 2: PIPELINE INTELLIGENCE ====================
with tab2:
    st.subheader("Pipeline Analysis & Opportunity Assessment")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Distribution par stage avec valeur
        stage_analysis = opportunities.groupby('stage').agg({
            'deal_value': ['sum', 'mean', 'count']
        }).round(2)
        stage_analysis.columns = ['Total_Value', 'Avg_Deal', 'Count']
        stage_analysis = stage_analysis.sort_values('Total_Value', ascending=True)
        
        fig_bar = go.Figure(go.Bar(
            y=stage_analysis.index,
            x=stage_analysis['Total_Value'],
            orientation='h',
            marker=dict(color=stage_analysis['Total_Value'], colorscale='Blues', 
                       line=dict(color='#2c3e50', width=1)),
            text=[f"${v:,.0f}" for v in stage_analysis['Total_Value']],
            textposition='auto',
            hovertemplate='<b>%{y}</b><br>Total Value: $%{x:,.0f}<extra></extra>'
        ))
        fig_bar.update_layout(
            height=400,
            xaxis_title="Deal Value (USD)",
            yaxis_title="Pipeline Stage",
            margin=dict(l=150, r=50, t=50, b=50),
            font=dict(family="Arial, sans-serif")
        )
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
        fig_avg.update_layout(height=350, xaxis_title="Stage", yaxis_title="Average Deal Value (USD)",
                             showlegend=False)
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
        fig_count.update_layout(height=350, xaxis_title="Stage", yaxis_title="Number of Opportunities",
                               showlegend=False)
        st.plotly_chart(fig_count, use_container_width=True)
    
    st.divider()
    st.subheader("Detailed Opportunity Pipeline")
    
    # Filtres
    col1, col2, col3 = st.columns(3)
    with col1:
        selected_stage = st.multiselect("Pipeline Stage", opportunities['stage'].unique(), 
                                        default=opportunities['stage'].unique(), key="tab2_stage")
    with col2:
        selected_rep = st.multiselect("Sales Representative", opportunities['sales_rep'].unique(),
                                      default=opportunities['sales_rep'].unique(), key="tab2_rep")
    with col3:
        min_deal = st.slider("Minimum Deal Value (USD)", 0, int(opportunities['deal_value'].max()), 0, key="tab2_slider")
    
    # Filtrer les données
    filtered_opp = opportunities[
        (opportunities['stage'].isin(selected_stage)) &
        (opportunities['sales_rep'].isin(selected_rep)) &
        (opportunities['deal_value'] >= min_deal)
    ].copy()
    
    filtered_opp['Weighted_Value'] = filtered_opp['deal_value'] * filtered_opp['probability']
    
    display_cols = ['opportunity_id', 'customer_id', 'stage', 'deal_value', 'probability', 'Weighted_Value', 'close_date', 'sales_rep']
    st.dataframe(
        filtered_opp[display_cols].sort_values('Weighted_Value', ascending=False),
        use_container_width=True,
        height=400
    )

# ==================== TAB 3: CUSTOMER SEGMENTATION ====================
with tab3:
    st.subheader("Customer Segmentation & Lifecycle Analysis")
    
    # Customer Health Score
    customer_health = analyze_customer_health(customers, interactions, conversions)
    
    col1, col2 = st.columns(2)
    
    # Distribution du health score
    with col1:
        fig_health = go.Figure()
        fig_health.add_trace(go.Histogram(
            x=customer_health['health_score'],
            nbinsx=20,
            marker=dict(color='#3498db', line=dict(color='#2c3e50', width=1)),
            hovertemplate='Score Range: %{x}<br>Count: %{y}<extra></extra>'
        ))
        fig_health.update_layout(
            title="Customer Health Score Distribution",
            xaxis_title="Health Score (0-100)",
            yaxis_title="Number of Customers",
            height=350,
            showlegend=False,
            font=dict(family="Arial, sans-serif")
        )
        st.plotly_chart(fig_health, use_container_width=True)
    
    with col2:
        st.subheader("Health Score Segmentation")
        critical = (customer_health['health_score'] < 30).sum()
        at_risk = ((customer_health['health_score'] >= 30) & (customer_health['health_score'] < 60)).sum()
        healthy = ((customer_health['health_score'] >= 60) & (customer_health['health_score'] < 85)).sum()
        excellent = (customer_health['health_score'] >= 85).sum()
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric("Critical", critical)
            st.metric("Healthy", healthy)
        with col_b:
            st.metric("At Risk", at_risk)
            st.metric("Excellent", excellent)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Customer Distribution by Industry")
        industry_seg = customers.groupby('industry').agg({
            'customer_id': 'count',
            'lifetime_value': 'mean'
        }).round(2)
        industry_seg.columns = ['Count', 'Avg_LTV']
        
        fig_industry = go.Figure(go.Pie(
            labels=industry_seg.index,
            values=industry_seg['Count'],
            hovertemplate='<b>%{label}</b><br>Customers: %{value}<br>Percentage: %{percent}<extra></extra>',
            marker=dict(line=dict(color='white', width=2))
        ))
        fig_industry.update_layout(height=350, font=dict(family="Arial, sans-serif"))
        st.plotly_chart(fig_industry, use_container_width=True)
    
    with col2:
        st.subheader("Distribution by Company Size")
        size_seg = customers.groupby('company_size').agg({
            'customer_id': 'count',
            'lifetime_value': 'mean'
        }).round(2)
        size_seg.columns = ['Count', 'Avg_LTV']
        
        fig_size = go.Figure(data=[
            go.Bar(name='Customer Count', x=size_seg.index, y=size_seg['Count'], 
                   marker=dict(color='#3498db', line=dict(color='#2c3e50')),
                   text=size_seg['Count'], textposition='auto'),
        ])
        fig_size.update_layout(
            height=350,
            showlegend=False,
            xaxis_title="Company Size",
            yaxis_title="Customer Count"
        )
        st.plotly_chart(fig_size, use_container_width=True)
    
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
        fig_ltv_ind.update_layout(height=350, xaxis_title="Industry", yaxis_title="Average LTV (USD)",
                                 showlegend=False)
        st.plotly_chart(fig_ltv_ind, use_container_width=True)
    
    with col2:
        st.subheader("Average LTV by Company Size")
        ltv_by_size = customers.groupby('company_size')['lifetime_value'].mean().sort_values(ascending=False)
        
        fig_ltv_size = go.Figure(data=[
            go.Bar(x=ltv_by_size.index, y=ltv_by_size.values,
                   marker=dict(color='#e74c3c', line=dict(color='#c0392b')),
                   text=[f"${x:,.0f}" for x in ltv_by_size.values], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Avg LTV: $%{y:,.0f}<extra></extra>')
        ])
        fig_ltv_size.update_layout(height=350, xaxis_title="Company Size", yaxis_title="Average LTV (USD)",
                                  showlegend=False)
        st.plotly_chart(fig_ltv_size, use_container_width=True)
    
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
            name='Total Deal Value',
            x=rep_perf.index,
            y=rep_perf['Total_Value'],
            marker=dict(color='#3498db', line=dict(color='#2c3e50')),
            text=[f"${v:,.0f}" for v in rep_perf['Total_Value']],
            textposition='auto',
            hovertemplate='<b>%{x}</b><br>Total Value: $%{y:,.0f}<extra></extra>'
        ))
        fig_rep.update_layout(
            height=350,
            xaxis_title="Sales Representative",
            yaxis_title="Total Deal Value (USD)",
            showlegend=False
        )
        st.plotly_chart(fig_rep, use_container_width=True)
    
    with col1:
        fig_avg = go.Figure()
        fig_avg.add_trace(go.Bar(
            name='Avg Deal Size',
            x=rep_perf.index,
            y=rep_perf['Avg_Deal_Size'],
            marker=dict(color='#2ecc71', line=dict(color='#27ae60')),
            text=[f"${v:,.0f}" for v in rep_perf['Avg_Deal_Size']],
            textposition='auto',
            hovertemplate='<b>%{x}</b><br>Avg Deal: $%{y:,.0f}<extra></extra>'
        ))
        fig_avg.update_layout(
            height=350,
            xaxis_title="Sales Representative",
            yaxis_title="Average Deal Size (USD)",
            showlegend=False
        )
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
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Opportunity Count by Representative")
        opp_count = opportunities['sales_rep'].value_counts().sort_values(ascending=False)
        
        fig_count = go.Figure(data=[
            go.Bar(x=opp_count.index, y=opp_count.values,
                   marker=dict(color='#9b59b6', line=dict(color='#8e44ad')),
                   text=opp_count.values, textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Opportunities: %{y}<extra></extra>')
        ])
        fig_count.update_layout(height=350, xaxis_title="Sales Representative", 
                               yaxis_title="Opportunity Count", showlegend=False)
        st.plotly_chart(fig_count, use_container_width=True)
    
    with col2:
        st.subheader("Win Rate by Representative")
        rep_win_rate = opportunities[opportunities['stage'] == 'Closed Won'].groupby('sales_rep').size() / opportunities.groupby('sales_rep').size() * 100
        rep_win_rate = rep_win_rate.sort_values(ascending=False)
        
        fig_wr = go.Figure(data=[
            go.Bar(x=rep_win_rate.index, y=rep_win_rate.values,
                   marker=dict(color='#f39c12', line=dict(color='#d68910')),
                   text=[f"{x:.1f}%" for x in rep_win_rate.values], textposition='outside',
                   hovertemplate='<b>%{x}</b><br>Win Rate: %{y:.1f}%<extra></extra>')
        ])
        fig_wr.update_layout(height=350, xaxis_title="Sales Representative", 
                            yaxis_title="Win Rate (%)", showlegend=False)
        st.plotly_chart(fig_wr, use_container_width=True)
    
    st.divider()
    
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
    fig_cycle.update_layout(height=300, xaxis_title="Average Sales Cycle (days)", 
                           yaxis_title="Sales Representative", showlegend=False, margin=dict(l=150))
    st.plotly_chart(fig_cycle, use_container_width=True)

# ==================== TAB 5: REVENUE FORECASTING ====================
with tab5:
    st.subheader("Revenue Forecasting & Business Projections")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Projection basée sur le pipeline
        stages_order = ['Prospect', 'Qualification', 'Proposal', 'Negotiation', 'Closed Won']
        forecast_data = []
        
        for stage in stages_order:
            stage_opps = opportunities[opportunities['stage'] == stage]
            total_value = stage_opps['deal_value'].sum()
            expected_value = (stage_opps['deal_value'] * stage_opps['probability']).sum()
            forecast_data.append({
                'Stage': stage,
                'Total Value': total_value,
                'Expected Value': expected_value
            })
        
        forecast_df = pd.DataFrame(forecast_data)
        
        fig_forecast = go.Figure()
        fig_forecast.add_trace(go.Bar(
            name='Total Opportunity Value',
            x=forecast_df['Stage'],
            y=forecast_df['Total Value'],
            marker=dict(color='#3498db', line=dict(color='#2c3e50')),
            hovertemplate='<b>%{x}</b><br>Total: $%{y:,.0f}<extra></extra>'
        ))
        fig_forecast.add_trace(go.Bar(
            name='Probability-Weighted Value',
            x=forecast_df['Stage'],
            y=forecast_df['Expected Value'],
            marker=dict(color='#e74c3c', line=dict(color='#c0392b')),
            hovertemplate='<b>%{x}</b><br>Expected: $%{y:,.0f}<extra></extra>'
        ))
        fig_forecast.update_layout(
            height=400,
            barmode='group',
            xaxis_title="Pipeline Stage",
            yaxis_title="Value (USD)"
        )
        st.plotly_chart(fig_forecast, use_container_width=True)
    
    with col2:
        st.subheader("Revenue Scenarios")
        conservative = opportunities[opportunities['stage'] != 'Closed Lost']['deal_value'].sum() * 0.3
        realistic = (opportunities['deal_value'] * opportunities['probability']).sum()
        optimistic = opportunities[opportunities['stage'] != 'Closed Lost']['deal_value'].sum()
        
        st.metric("Conservative (30%)", f"${conservative:,.0f}")
        st.metric("Realistic (Weighted)", f"${realistic:,.0f}")
        st.metric("Optimistic (100%)", f"${optimistic:,.0f}")
        
        st.info("These scenarios represent different market conditions and execution levels")
    
    st.divider()
    st.subheader("Monthly Revenue Projection - 12 Month Forecast")
    
    months = pd.date_range(start=datetime.now(), periods=12, freq='M').strftime('%b %Y')
    base_monthly = kpis['total_arr'] / 12
    projection_values = np.array([base_monthly * (1 + 0.02 * i) + np.random.normal(0, base_monthly * 0.05) for i in range(12)])
    projection_values = np.maximum(projection_values, base_monthly * 0.8)
    
    fig_monthly = go.Figure()
    fig_monthly.add_trace(go.Scatter(
        x=list(months),
        y=projection_values,
        mode='lines+markers',
        fill='tozeroy',
        marker=dict(size=8, color='#2c3e50', line=dict(width=2, color='white')),
        line=dict(color='#34495e', width=3),
        hovertemplate='<b>%{x}</b><br>Projected Revenue: $%{y:,.0f}<extra></extra>'
    ))
    fig_monthly.update_layout(
        height=400,
        xaxis_title="Month",
        yaxis_title="Projected Revenue (USD)",
        showlegend=False,
        hovermode='x unified'
    )
    st.plotly_chart(fig_monthly, use_container_width=True)
    
    st.divider()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Quarterly Revenue Target vs Forecast")
        quarters = ['Q1', 'Q2', 'Q3', 'Q4']
        targets = [150000, 155000, 160000, 170000]
        forecasted = [145000, 158000, 162000, 175000]
        
        fig_quarterly = go.Figure()
        fig_quarterly.add_trace(go.Bar(name='Target', x=quarters, y=targets, 
                                      marker=dict(color='#95a5a6', pattern_shape="/")))
        fig_quarterly.add_trace(go.Bar(name='Forecast', x=quarters, y=forecasted,
                                      marker=dict(color='#27ae60')))
        fig_quarterly.update_layout(height=350, barmode='group', 
                                   xaxis_title="Quarter", yaxis_title="Revenue (USD)")
        st.plotly_chart(fig_quarterly, use_container_width=True)
    
    with col2:
        st.subheader("Forecast Confidence & Risk")
        confidence_data = pd.DataFrame({
            'Metric': ['Revenue Certainty', 'Pipeline Visibility', 'Sales Velocity', 'Market Conditions'],
            'Confidence': [82, 75, 88, 70]
        })
        
        fig_conf = go.Figure(data=[
            go.Bar(y=confidence_data['Metric'], x=confidence_data['Confidence'], orientation='h',
                   marker=dict(color=confidence_data['Confidence'], colorscale='RdYlGn', 
                             line=dict(color='#2c3e50')),
                   text=[f"{x}%" for x in confidence_data['Confidence']], textposition='auto',
                   hovertemplate='%{y}: %{x}%<extra></extra>')
        ])
        fig_conf.update_layout(height=350, xaxis_title="Confidence Level (%)", showlegend=False,
                              margin=dict(l=180))
        st.plotly_chart(fig_conf, use_container_width=True)

# ==================== TAB 6: ADVANCED ANALYTICS ====================
with tab6:
    st.subheader("Advanced CRM Analytics")
    
    st.markdown("#### 1. Interaction Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        # Type d'interactions
        interaction_types = interactions['interaction_type'].value_counts()
        fig_int_type = go.Figure(go.Pie(
            labels=interaction_types.index,
            values=interaction_types.values,
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
        ))
        fig_int_type.update_layout(height=350, title="Interaction Types Distribution")
        st.plotly_chart(fig_int_type, use_container_width=True)
    
    with col2:
        # Outcomes
        outcomes = interactions['outcome'].value_counts()
        colors = {'Positive': '#2ca02c', 'Neutral': '#ff7f0e', 'Negative': '#d62728'}
        fig_outcomes = go.Figure(go.Pie(
            labels=outcomes.index,
            values=outcomes.values,
            marker=dict(colors=[colors[o] for o in outcomes.index]),
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
        ))
        fig_outcomes.update_layout(height=350, title="Interaction Outcomes")
        st.plotly_chart(fig_outcomes, use_container_width=True)
    
    st.markdown("#### 2. Customer Acquisition Cost (CAC) Analysis")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        avg_cac = kpis['avg_ltv'] / 3  # Estimation
        st.metric("Average CAC", f"${avg_cac:,.0f}")
    
    with col2:
        cac_payback = avg_cac / (kpis['avg_ltv'] / 36)  # Mois pour rembourser
        st.metric("CAC Payback Period", f"{cac_payback:.1f} months")
    
    with col3:
        ltv_cac_ratio = kpis['avg_ltv'] / avg_cac
        st.metric("LTV:CAC Ratio", f"1:{ltv_cac_ratio:.1f}")
    
    st.divider()
    
    st.markdown("#### 3. Churn Risk Assessment")
    
    # Créer un score de risque de churn
    customer_health['churn_risk'] = 100 - customer_health['health_score']
    churn_risk = customer_health[['customer_id', 'health_score', 'churn_risk']].copy()
    churn_risk['risk_level'] = pd.cut(churn_risk['churn_risk'], 
                                       bins=[0, 25, 50, 75, 100],
                                       labels=['Low', 'Medium', 'High', 'Critical'])
    
    risk_dist = churn_risk['risk_level'].value_counts()
    colors_risk = {'Low': '#2ca02c', 'Medium': '#ff7f0e', 'High': '#ff9896', 'Critical': '#d62728'}
    
    fig_risk = go.Figure(go.Bar(
        x=risk_dist.index,
        y=risk_dist.values,
        marker=dict(color=[colors_risk[r] for r in risk_dist.index]),
        text=risk_dist.values,
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Customers: %{y}<extra></extra>'
    ))
    fig_risk.update_layout(
        height=350,
        xaxis_title="Churn Risk Level",
        yaxis_title="Number of Customers",
        showlegend=False
    )
    st.plotly_chart(fig_risk, use_container_width=True)
    
    st.warning("🚨 **At-Risk Customers** (Churn Risk > 60%)")
    at_risk = churn_risk[churn_risk['churn_risk'] > 60].sort_values('churn_risk', ascending=False).head(10)
    st.dataframe(at_risk, use_container_width=True, height=300)
    
    st.divider()
    
    st.markdown("#### 4. Product-Market Fit Analysis")
    
    # Analyse par industrie
    industry_analysis = customers.groupby('industry').agg({
        'customer_id': 'count',
        'lifetime_value': ['mean', 'sum']
    }).round(2)
    industry_analysis.columns = ['Customer_Count', 'Avg_LTV', 'Total_Value']
    industry_analysis = industry_analysis.sort_values('Total_Value', ascending=False)
    
    fig_pmf = go.Figure()
    fig_pmf.add_trace(go.Bar(
        name='Customer Count',
        x=industry_analysis.index,
        y=industry_analysis['Customer_Count'],
        marker_color='#1f77b4',
        yaxis='y1',
        hovertemplate='<b>%{x}</b><br>Customers: %{y}<extra></extra>'
    ))
    fig_pmf.add_trace(go.Scatter(
        name='Avg LTV',
        x=industry_analysis.index,
        y=industry_analysis['Avg_LTV'],
        marker=dict(size=12, color='#d62728'),
        mode='lines+markers',
        yaxis='y2',
        hovertemplate='<b>%{x}</b><br>Avg LTV: $%{y:,.0f}<extra></extra>'
    ))
    
    fig_pmf.update_layout(
        height=400,
        yaxis=dict(title='Customer Count', titlefont=dict(color='#1f77b4')),
        yaxis2=dict(title='Average LTV ($)', titlefont=dict(color='#d62728'), overlaying='y', side='right'),
        xaxis_title='Industry',
        hovermode='x unified'
    )
    st.plotly_chart(fig_pmf, use_container_width=True)

st.divider()
st.markdown("""
---
**CRM Analytics Platform** | Enterprise Customer Intelligence Dashboard  
*Data as of: {}*
""".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
