import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set Page Config
st.set_page_config(
    page_title="AI & Job Market Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Aesthetic CSS
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stMetric {
        background-color: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        color: #1f77b4;
    }
    h1, h2, h3 {
        color: #2c3e50;
        font-family: 'Segoe UI', sans-serif;
    }
    </style>
    """, unsafe_allow_html=True)

# Load Data
@st.cache_data
def load_data():
    # Loading the Master Data (Cleaned)
    df = pd.read_csv('Job_Market_Salary_Dashboard.csv')
    # Convert dates
    df['posting_date'] = pd.to_datetime(df['posting_date'])
    return df

df = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.title("🔍 Analytics Filters")
st.sidebar.markdown("Use the filters below to customize the view.")

industry_list = sorted(df['industry'].unique())
selected_industry = st.sidebar.multiselect("Select Industry", industry_list, default=industry_list[:5])

exp_level_map = {"EN": "Entry", "MI": "Mid", "SE": "Senior", "EX": "Executive"}
df['exp_label'] = df['experience_level'].map(exp_level_map)
exp_list = sorted(df['exp_label'].unique())
selected_exp = st.sidebar.multiselect("Experience Level", exp_list, default=exp_list)

location_list = sorted(df['company_location'].unique())
selected_loc = st.sidebar.multiselect("Company Location", location_list, default=location_list[:10])

# Filtered Data
mask = (df['industry'].isin(selected_industry)) & \
       (df['exp_label'].isin(selected_exp)) & \
       (df['company_location'].isin(selected_loc))
filtered_df = df[mask]

# --- MAIN DASHBOARD ---
st.title("🚀 AI Job Market & Salary Dashboard")
st.markdown("An aesthetic overview of global AI job trends and compensation analytics.")

# KPI Row
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Listings", f"{len(filtered_df):,}")
with col2:
    st.metric("Avg Salary (USD)", f"${filtered_df['salary_usd'].mean():,.0f}")
with col3:
    st.metric("Median Salary", f"${filtered_df['salary_usd'].median():,.0f}")
with col4:
    st.metric("Avg Benefits Score", f"{filtered_df['benefits_score'].mean():.1f}/10")

st.markdown("---")

# Charts Row 1
row1_col1, row1_col2 = st.columns(2)

with row1_col1:
    st.subheader("💰 Top Paying Roles")
    avg_sal_role = filtered_df.groupby('job_title')['salary_usd'].mean().sort_values(ascending=False).head(10).reset_index()
    fig1 = px.bar(avg_sal_role, x='salary_usd', y='job_title', orientation='h',
                 color='salary_usd', color_continuous_scale='Blues',
                 labels={'salary_usd': 'Avg Salary ($)', 'job_title': 'Job Role'})
    fig1.update_layout(showlegend=False, height=400, margin=dict(l=20, r=20, t=20, b=20), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig1, use_container_width=True)

with row1_col2:
    st.subheader("📈 Job Demand by Industry")
    industry_count = filtered_df['industry'].value_counts().head(10).reset_index()
    fig2 = px.pie(industry_count, values='count', names='industry', hole=0.4,
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    fig2.update_layout(margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig2, use_container_width=True)

# Charts Row 2
row2_col1, row2_col2 = st.columns(2)

with row2_col1:
    st.subheader("📍 Salary vs. Experience (Years)")
    fig3 = px.scatter(filtered_df, x='years_experience', y='salary_usd', 
                     color='exp_label', size='benefits_score', hover_name='job_title',
                     opacity=0.6, color_discrete_sequence=px.colors.qualitative.Safe)
    fig3.update_layout(height=400)
    st.plotly_chart(fig3, use_container_width=True)

with row2_col2:
    st.subheader("🏠 Work Mode Distribution")
    # Mapping Remote Ratio to Labels
    df_remote = filtered_df.copy()
    df_remote['work_mode'] = df_remote['remote_ratio'].map({0: 'Onsite', 50: 'Hybrid', 100: 'Remote'})
    remote_counts = df_remote['work_mode'].value_counts().reset_index()
    fig4 = px.bar(remote_counts, x='work_mode', y='count', color='work_mode',
                 color_discrete_map={'Onsite': '#ff9999', 'Hybrid': '#66b3ff', 'Remote': '#99ff99'})
    fig4.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig4, use_container_width=True)

# Data Table
with st.expander("📄 View Raw Filtered Data"):
    st.dataframe(filtered_df.drop(columns=['exp_label']), use_container_width=True)

st.sidebar.markdown("---")
st.sidebar.info("Dashboard created with Streamlit & Plotly.")