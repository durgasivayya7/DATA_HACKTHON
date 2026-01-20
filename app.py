import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from dotenv import load_dotenv

from db_utils import ensure_schema, get_database_url, save_dataframe_jsonb
from utils import (
    load_data, get_summary_stats, create_trend_chart,
    create_state_comparison_vertical, create_state_comparison_horizontal,
    create_age_group_chart,
    create_district_comparison_vertical, create_district_comparison_horizontal,
    create_pin_comparison_vertical, create_pin_comparison_horizontal,
    generate_insights
)

# Load environment variables (optional). Prefer Streamlit secrets in production.
load_dotenv(override=False)

# Page configuration
st.set_page_config(
    page_title="UIDAI Aadhaar Enrolment Dashboard",
    page_icon="🆔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced Custom CSS for Professional UI/UX - Clean Dashboard Style
st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap');
    
    /* Global Styles */
    * {
        font-family: 'Roboto', Arial, Helvetica, sans-serif;
    }
    
    /* Main Background */
    .main .block-container {
        background: #F9FAFB;
        padding-top: 2rem;
    }
    
    /* Body Background */
    .stApp {
        background: #F9FAFB;
    }
    
    /* Main Header - Clean Style */
    .main-header {
        font-size: 2rem;
        font-weight: 700;
        color: #1F2937;
        text-align: left;
        padding: 1rem 0;
        margin-bottom: 0.5rem;
        letter-spacing: -0.01em;
    }
    
    .main-header-subtitle {
        font-size: 0.875rem;
        color: #6B7280;
        margin-bottom: 2rem;
        padding-bottom: 1.5rem;
        border-bottom: 1px solid #E5E7EB;
    }
    
    /* Sub Headers */
    .sub-header {
        font-size: 1.25rem;
        font-weight: 700;
        color: #1F2937;
        margin-top: 2rem;
        margin-bottom: 1.5rem;
        padding-bottom: 0.5rem;
    }
    
    /* Metric Cards - Clean White Cards */
    .metric-card {
        background: #FFFFFF;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 0.5rem 0;
        border: 1px solid #E5E7EB;
        box-shadow: none;
    }
    
    /* Feature Cards - Clean Style */
    .feature-card {
        background: #FFFFFF;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        border: 1px solid #E5E7EB;
        box-shadow: none;
        transition: all 0.2s ease;
    }
    
    .feature-card:hover {
        border-color: #667eea;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    
    /* Section Cards */
    .section-card {
        background: #FFFFFF;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #E5E7EB;
        margin-bottom: 1.5rem;
    }
    
    /* Welcome Section - Clean Style */
    .welcome-container {
        background: #FFFFFF;
        padding: 2rem;
        border-radius: 8px;
        border: 1px solid #E5E7EB;
        margin: 2rem 0;
        color: #1F2937;
    }
    
    .welcome-title {
        font-size: 1.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        color: #1F2937;
    }
    
    .welcome-subtitle {
        font-size: 0.875rem;
        color: #6B7280;
        margin-bottom: 1rem;
    }
    
    /* Info Boxes - Clean Style */
    .info-box {
        background: #FEF3C7;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #FCD34D;
        color: #92400E;
        margin: 1rem 0;
    }
    
    .success-box {
        background: #D1FAE5;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #10B981;
        color: #000000;
        margin: 1rem 0;
    }

    /* Force primary UI text to black for readability */
    .stApp, .main .block-container, .main-header, .main-header-subtitle,
    .section-card, .feature-card, .gov-table, .gov-table *,
    .stAlert, .stAlert *,
    .stMarkdown, .stText, .stInfo, .stCaption {
        color: #000000 !important;
    }
    
    /* Badge Styles */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 6px;
        font-size: 0.75rem;
        font-weight: 500;
        margin: 0.25rem;
    }
    
    .badge-primary {
        background: #667eea;
        color: white;
    }
    
    .badge-success {
        background: #10B981;
        color: white;
    }
    
    /* Button Styles */
    .stButton>button {
        width: 100%;
        background: #667eea;
        color: white;
        font-weight: 500;
        border-radius: 6px;
        border: none;
        padding: 0.75rem 1rem;
        transition: all 0.2s ease;
        box-shadow: none;
    }
    
    .stButton>button:hover {
        background: #5568d3;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
    }
    
    /* Sidebar Styling - Clean White */
    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }
    
    /* Sidebar Header */
    .sidebar-header {
        padding: 1.5rem;
        border-bottom: 1px solid #E5E7EB;
    }
    
    .sidebar-header h1 {
        font-size: 1.25rem;
        font-weight: 700;
        color: #1F2937;
        margin: 0;
    }
    
    .sidebar-header p {
        font-size: 0.875rem;
        color: #6B7280;
        margin: 0.25rem 0 0 0;
    }
    
    /* Sidebar Text Styling - Ensure visibility */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] h4,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] div,
    [data-testid="stSidebar"] span {
        color: #1a202c !important;
    }
    
    /* Sidebar Radio Button Labels - Make them dark and visible */
    [data-testid="stSidebar"] label[data-baseweb="radio"],
    [data-testid="stSidebar"] .stRadio label,
    [data-testid="stSidebar"] .stRadio > label {
        color: #1a202c !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    
    /* Radio button text specifically */
    [data-testid="stSidebar"] [data-baseweb="radio"] label,
    [data-testid="stSidebar"] div[data-baseweb="radio"] label {
        color: #1a202c !important;
        font-weight: 600 !important;
    }
    
    /* Sidebar Selectbox and other inputs */
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stSlider label {
        color: #1a202c !important;
        font-weight: 600 !important;
    }
    
    /* Sidebar Success/Info Messages */
    [data-testid="stSidebar"] .stSuccess,
    [data-testid="stSidebar"] .stInfo {
        color: #1a202c !important;
    }

    /* Make Streamlit success message text black */
    .stAlert.stAlert-success, .stAlert.stAlert-success * {
        color: # !important;
    }
    
    /* Sidebar Caption Text */
    [data-testid="stSidebar"] .stCaption,
    [data-testid="stSidebar"] small {
        color: #4a5568 !important;
        font-weight: 500 !important;
    }
    
    /* Radio button option text - make sure it's visible */
    [data-testid="stSidebar"] div[role="radiogroup"] label,
    [data-testid="stSidebar"] [data-baseweb="radio"] > div > label {
        color: #1a202c !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    
    /* Preserve metric colors */
    [data-testid="stSidebar"] [data-testid="stMetricValue"] {
        color: #667eea !important;
    }
    
    /* Preserve colored headers */
    [data-testid="stSidebar"] h2[style*="#667eea"] {
        color: #667eea !important;
    }
    
    /* Metric Styling */
    [data-testid="stMetricValue"] {
        font-size: 1.875rem;
        font-weight: 700;
        color: #1F2937;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.875rem;
        font-weight: 400;
        color: #6B7280;
    }
    
    /* Dataframe Styling */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Section Dividers */
    .section-divider {
        height: 1px;
        background: #E5E7EB;
        margin: 1.5rem 0;
    }
    
    /* Insight Cards - Clean Style */
    .insight-card {
        background: #FFFFFF;
        padding: 1rem;
        border-radius: 8px;
        margin: 0.75rem 0;
        border: 1px solid #E5E7EB;
        border-left: 3px solid #667eea;
    }
    
    /* Insight List Items */
    .insight-item {
        display: flex;
        align-items: start;
        padding: 0.75rem 0;
        border-bottom: 1px solid #F3F4F6;
    }
    
    .insight-item:last-child {
        border-bottom: none;
    }
    
    .insight-bullet {
        width: 8px;
        height: 8px;
        background: #667eea;
        border-radius: 50%;
        margin-top: 0.5rem;
        margin-right: 0.75rem;
        flex-shrink: 0;
    }
    
    /* Loading Animation */
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    .loading {
        animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
    }
    
    /* Scrollbar Styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 4px;
    }
    
    /* Hide Streamlit Branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Custom Footer */
    .custom-footer {
        text-align: center;
        padding: 1.5rem;
        background: #FFFFFF;
        border-top: 1px solid #E5E7EB;
        margin-top: 3rem;
        color: #6B7280;
        font-weight: 400;
        font-size: 0.875rem;
    }
    
    /* Professional Government-Style Table */
    .gov-table-container {
        background: #FFFFFF;
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        margin: 1.5rem 0;
    }
    
    .gov-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.875rem;
    }
    
    .gov-table thead {
        background: #E3F2FD;
    }
    
    .gov-table thead th {
        padding: 12px 16px;
        text-align: left;
        font-weight: 600;
        color: #000000;
        border-bottom: 2px solid #BBDEFB;
        font-size: 0.875rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .gov-table tbody tr {
        border-bottom: 1px solid #E5E7EB;
        transition: background-color 0.2s;
    }
    
    .gov-table tbody tr:hover {
        background-color: #F9FAFB;
    }
    
    .gov-table tbody tr:last-child {
        border-bottom: none;
    }
    
    .gov-table tbody td {
        padding: 12px 16px;
        color: #000000;
        font-size: 0.875rem;
    }
    
    .gov-table-header {
        padding: 16px 20px;
        background: #FFFFFF;
        border-bottom: 1px solid #E5E7EB;
    }
    
    .gov-table-header h3 {
        margin: 0;
        font-size: 1.125rem;
        font-weight: 700;
        color: #ffffff;
    }
    
    .gov-table-header p {
        margin: 4px 0 0 0;
        font-size: 0.875rem;
        color: #6B7280;
    }
    
    .gov-table-footer {
        padding: 12px 20px;
        background: #F9FAFB;
        border-top: 1px solid #E5E7EB;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.875rem;
        color: #6B7280;
    }
    
    .gov-pagination {
        display: flex;
        gap: 8px;
        align-items: center;
    }
    
    .gov-pagination button {
        padding: 6px 12px;
        border: 1px solid #D1D5DB;
        background: #FFFFFF;
        color: #374151;
        border-radius: 4px;
        cursor: pointer;
        font-size: 0.875rem;
        transition: all 0.2s;
    }
    
    .gov-pagination button:hover {
        background: #F3F4F6;
        border-color: #9CA3AF;
    }
    
    .gov-pagination button.active {
        background: #1E88E5;
        color: #FFFFFF;
        border-color: #1E88E5;
    }
    
    .gov-pagination button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
    }
    
    /* Status Badge Styling */
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    .status-active {
        background: #D1FAE5;
        color: #065F46;
    }
    
    .status-inactive {
        background: #FEF3C7;
        color: #92400E;
    }
    
    .status-pending {
        background: #DBEAFE;
        color: #1E40AF;
    }
    
    /* Table Styling */
    .dataframe {
        border: 1px solid #E5E7EB;
        border-radius: 8px;
        overflow: hidden;
    }
    
    .dataframe thead {
        background: #F9FAFB;
    }
    
    /* Subheader Styling */
    h3 {
        color: #1F2937;
        font-weight: 700;
        font-size: 1.25rem;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    
    h4 {
        color: #1F2937;
        font-weight: 700;
        font-size: 1rem;
        margin-top: 1.5rem;
        margin-bottom: 0.75rem;
    }
    </style>
""", unsafe_allow_html=True)

# Enhanced Main Header - Clean Style
st.markdown("""
    <div class="main-header">
        Aadhaar Enrolment Data Analysis
    </div>
    <div class="main-header-subtitle">
        Comprehensive analysis of enrolment patterns across time, geography, and demographics
    </div>
""", unsafe_allow_html=True)

# Enhanced Sidebar for navigation and file upload - Clean Style
with st.sidebar:
    st.markdown("""
        <div class="sidebar-header">
            <h1> Aadhaar Analytics</h1>
            <p>Enrolment Dashboard</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 📁 Data Upload")
    
    uploaded_file = st.file_uploader(
        "Upload Aadhaar Enrolment CSV File",
        type=['csv'],
        help="Upload your Aadhaar enrolment dataset in CSV format",
        label_visibility="collapsed"
    )
    
    if uploaded_file is not None:
        st.success("✅ File uploaded successfully!")
        file_size = len(uploaded_file.getvalue()) / 1024  # Size in KB
        st.caption(f"📦 File size: {file_size:.2f} KB")

    # Database settings (Neon Postgres) — placed AFTER uploader (as requested)
    st.markdown("---")
    st.markdown("### 🗄️ Database")
    save_to_db = st.toggle("Save uploaded CSV to Postgres (Neon)", value=True)
    db_url = get_database_url(getattr(st, "secrets", None))
    if save_to_db and not db_url:
        st.warning("DATABASE_URL not set. Add it to `.streamlit/secrets.toml` to enable saving.")
    if db_url:
        st.caption("DB configured ✅")
    
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    
    st.markdown("###  Navigation")
    
    if uploaded_file is not None:
        # Add custom styling for radio buttons
        st.markdown("""
            <style>
            div[data-testid="stSidebar"] div[role="radiogroup"] label {
                color: #1a202c !important;
                font-weight: 600 !important;
                font-size: 1rem !important;
            }
            div[data-testid="stSidebar"] [data-baseweb="radio"] label {
                color: #1a202c !important;
                font-weight: 600 !important;
            }
            </style>
        """, unsafe_allow_html=True)
        
        page = st.radio(
            "Select Analysis Section",
            ["📈 Overview", "📅 Trend Analysis", "🗺️ Regional Analysis", "👥 Demographic Analysis", "💡 Insights"],
            label_visibility="collapsed",
            key="nav_radio"
        )
    else:
        st.info("Please upload a CSV file to begin analysis")
        page = "📈 Overview"
    
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    
    # Quick Stats in Sidebar
    if uploaded_file is not None and 'stats' in st.session_state:
        st.markdown("---")
        st.markdown("### 📊 Quick Stats")
        stats = st.session_state.get('stats', {})
        st.metric("Total Records", f"{stats.get('total_records', 0):,}")
        if stats.get('num_states'):
            st.metric("States/UTs", stats.get('num_states', 0))

# Load data if file is uploaded
if uploaded_file is not None:
    # Show loading state
    with st.spinner('🔄 Loading and processing data...'):
        df, date_cols, age_cols, count_cols = load_data(uploaded_file)
    
    if df is not None and not df.empty:
        # Optional: persist to Postgres (Neon)
        if save_to_db and db_url:
            try:
                ensure_schema(db_url)
                total_rows = int(len(df))
                prog = st.progress(0)
                status = st.empty()

                def _progress(inserted: int):
                    pct = min(100, int((inserted / max(total_rows, 1)) * 100))
                    prog.progress(pct)
                    status.caption(f"Saving to DB... {inserted:,}/{total_rows:,} rows")

                with st.spinner("🗄️ Saving uploaded CSV to Neon Postgres..."):
                    res = save_dataframe_jsonb(
                        database_url=db_url,
                        filename=getattr(uploaded_file, "name", "uploaded.csv"),
                        columns=list(df.columns),
                        records=df.to_dict(orient="records"),
                        chunk_size=5000,
                        progress_cb=_progress,
                    )
                prog.progress(100)
                status.success(f"Saved to DB ✅ dataset_id={res.dataset_id} rows={res.row_count:,}")
                st.session_state["dataset_id"] = res.dataset_id
            except Exception as e:
                st.error(f"DB save failed: {e}")

        stats = get_summary_stats(df, date_cols, age_cols, count_cols)
        
        # Store in session state for access across pages
        st.session_state['df'] = df
        st.session_state['date_cols'] = date_cols
        st.session_state['age_cols'] = age_cols
        st.session_state['count_cols'] = count_cols
        st.session_state['stats'] = stats
        
        # Success message
        st.success(f"✅ Successfully loaded {len(df):,} records!")
    else:
        st.error("""
            <div style='padding: 1.5rem; background: #fee; border-radius: 12px; border-left: 4px solid #f56565;'>
                <strong>❌ Error loading data</strong><br>
                Please check your CSV file format. Ensure it contains the required columns.
            </div>
        """, unsafe_allow_html=True)
        st.stop()
else:
    # Enhanced Welcome Page - Clean Style
    st.markdown("""
        <div class="welcome-container">
            <div class="welcome-title">Welcome to Aadhaar Analytics Dashboard</div>
            <div class="welcome-subtitle">
                Upload your CSV file to begin comprehensive analysis of enrolment patterns across time, geography, and demographics
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Feature Cards - Clean Grid Layout
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
            <div class="feature-card">
                <h4 style='color: #1F2937; margin-top: 0; margin-bottom: 0.75rem;'>📈 Overview Dashboard</h4>
                <ul style='color: #6B7280; line-height: 1.75; font-size: 0.875rem; margin: 0; padding-left: 1.25rem;'>
                    <li>Summary statistics & metrics</li>
                    <li>Data quality assessment</li>
                    <li>Quick insights & preview</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="feature-card">
                <h4 style='color: #1F2937; margin-top: 0; margin-bottom: 0.75rem;'>🗺️ Regional Analysis</h4>
                <ul style='color: #6B7280; line-height: 1.75; font-size: 0.875rem; margin: 0; padding-left: 1.25rem;'>
                    <li>State-wise comparisons</li>
                    <li>District-level insights</li>
                    <li>Geographic patterns</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="feature-card">
                <h4 style='color: #1F2937; margin-top: 0; margin-bottom: 0.75rem;'>💡 Insights & Conclusions</h4>
                <ul style='color: #6B7280; line-height: 1.75; font-size: 0.875rem; margin: 0; padding-left: 1.25rem;'>
                    <li>Automated key findings</li>
                    <li>Data-driven conclusions</li>
                    <li>Actionable insights</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
            <div class="feature-card">
                <h4 style='color: #1F2937; margin-top: 0; margin-bottom: 0.75rem;'>📅 Trend Analysis</h4>
                <ul style='color: #6B7280; line-height: 1.75; font-size: 0.875rem; margin: 0; padding-left: 1.25rem;'>
                    <li>Time-series visualizations</li>
                    <li>Monthly/Yearly trends</li>
                    <li>Growth pattern analysis</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
        
        st.markdown("""
            <div class="feature-card">
                <h4 style='color: #1F2937; margin-top: 0; margin-bottom: 0.75rem;'>👥 Demographic Analysis</h4>
                <ul style='color: #6B7280; line-height: 1.75; font-size: 0.875rem; margin: 0; padding-left: 1.25rem;'>
                    <li>Age group distributions</li>
                    <li>Demographic comparisons</li>
                    <li>Category-wise breakdowns</li>
                </ul>
            </div>
        """, unsafe_allow_html=True)
    
    # Data Requirements Section - Clean Style
    st.markdown("""
        <div class="section-card">
            <h4 style='margin-top: 0;'>📋 Data Requirements</h4>
            <p style='color: #6B7280; font-size: 0.875rem; margin-bottom: 0.75rem;'><strong>Your CSV file should contain:</strong></p>
            <ul style='color: #6B7280; font-size: 0.875rem; line-height: 1.75; margin: 0; padding-left: 1.25rem;'>
                <li>Date/Enrolment Date</li>
                <li>State</li>
                <li>District</li>
                <li>PIN Code (optional)</li>
                <li>Age categories (0-5, 5-17, 18+ years)</li>
                <li> Enrolment counts</li>
            </ul>
        </div>
    """, unsafe_allow_html=True)
    
    st.stop()

# Main content based on selected page
if page == "📈 Overview":
    st.markdown('<div class="sub-header">📈 Data Overview & Summary</div>', unsafe_allow_html=True)
    
    # Key Metrics with enhanced styling
    st.markdown("### 🎯 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="📊 Total Records",
            value=f"{stats.get('total_records', 0):,}",
            delta=None
        )
    
    with col2:
        num_states = stats.get('num_states', 0)
        st.metric(
            label="🏛️ States/UTs",
            value=num_states,
            delta=None
        )
    
    with col3:
        num_districts = stats.get('num_districts', 0)
        st.metric(
            label="🏘️ Districts",
            value=num_districts,
            delta=None
        )
    
    with col4:
        if stats.get('date_range'):
            date_range = stats['date_range']
            days = (date_range[1] - date_range[0]).days if date_range[1] and date_range[0] else 0
            st.metric(
                label="📅 Data Period",
                value=f"{days:,} days",
                delta=None
            )
        else:
            st.metric(
                label="📅 Data Period",
                value="N/A",
                delta=None
            )
    
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    
    # Data Preview with Professional Government-Style Table
    st.markdown("### 📋 Data Preview")
    
    # Pagination state
    if 'page_num' not in st.session_state:
        st.session_state.page_num = 1
    
    rows_per_page = 10
    total_pages = max(1, (len(df) + rows_per_page - 1) // rows_per_page)
    
    # Calculate pagination
    start_idx = (st.session_state.page_num - 1) * rows_per_page
    end_idx = min(start_idx + rows_per_page, len(df))
    df_page = df.iloc[start_idx:end_idx].copy()
    
    # Create styled table HTML
    table_html = """
    <div class="gov-table-container">
        <div class="gov-table-header">
            <h3>Enrolment Records</h3>
            <p>Showing details of enrolment data</p>
        </div>
        <table class="gov-table">
            <thead>
                <tr>
    """
    
    # Add header row
    for col in df_page.columns:
        col_display = col.replace('_', ' ').title()
        table_html += f'<th>{col_display}</th>'
    table_html += """
                </tr>
            </thead>
            <tbody>
    """
    
    # Add data rows
    for idx, row in df_page.iterrows():
        table_html += '<tr>'
        for col in df_page.columns:
            val = row[col]
            # Format values: special-case PIN codes (remove commas/decimals)
            # and age columns (display as two-digit integers).
            if pd.isna(val):
                display_val = '-'
            else:
                col_lower = str(col).lower().strip()
                try:
                    age_cols_lc = [a.lower() for a in (age_cols or [])]
                except Exception:
                    age_cols_lc = []

                # PIN code columns: show as integer without commas or decimals
                if col_lower in ('pin code', 'pincode', 'pin_code', 'pin'):
                    try:
                        display_val = str(int(float(val)))
                    except Exception:
                        display_val = str(val)

                # Age columns: show as two-digit integer (zero-padded)
                elif col in (age_cols or []) or col_lower in age_cols_lc:
                    try:
                        display_val = f"{int(round(float(val))):02d}"
                    except Exception:
                        display_val = str(val)

                # Timestamps
                elif isinstance(val, pd.Timestamp):
                    display_val = val.strftime('%d-%b-%Y %I:%M %p')

                # Other numeric columns: keep thousands separator, no unnecessary decimals
                elif isinstance(val, (int, float)):
                    try:
                        num = float(val)
                        if num.is_integer():
                            display_val = f"{int(num):,}"
                        else:
                            display_val = f"{num:,.2f}"
                    except Exception:
                        display_val = str(val)

                else:
                    s = str(val)
                    display_val = s[:50] + ('...' if len(s) > 50 else '')

            table_html += f'<td>{display_val}</td>'
        table_html += '</tr>'
    
    table_html += """
            </tbody>
        </table>
        <div class="gov-table-footer">
            <div>Showing {start} to {end} of {total} entries</div>
        </div>
    </div>
    """.format(
        start=start_idx + 1,
        end=end_idx,
        total=len(df)
    )
    
    st.markdown(table_html, unsafe_allow_html=True)
    
    # Pagination controls using Streamlit buttons
    col_prev, col_info, col_next = st.columns([2, 5, 2])
    
    with col_prev:
        if st.button("◀ Previous", disabled=(st.session_state.page_num == 1), key="prev_btn", use_container_width=True):
            st.session_state.page_num = max(1, st.session_state.page_num - 1)
            st.rerun()
    
    with col_info:
        st.markdown(f"<div style='text-align: center; padding: 8px; color: #6B7280; font-size: 0.875rem;'>Page {st.session_state.page_num} of {total_pages}</div>", unsafe_allow_html=True)
    
    with col_next:
        if st.button("Next ▶", disabled=(st.session_state.page_num >= total_pages), key="next_btn", use_container_width=True):
            st.session_state.page_num = min(total_pages, st.session_state.page_num + 1)
            st.rerun()
    
    # Page number selector
    if total_pages > 1:
        page_options = list(range(1, min(total_pages + 1, 21)))  # Max 20 pages in dropdown
        selected_page = st.selectbox(
            "Go to page",
            options=page_options,
            index=min(st.session_state.page_num - 1, len(page_options) - 1),
            key="page_select"
        )
        if selected_page != st.session_state.page_num:
            st.session_state.page_num = selected_page
            st.rerun()
    
    # Column information removed as requested by user
    
    # Quick Statistics
    st.markdown("### 📈 Statistical Summary")
    numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
    if len(numeric_cols) > 0:
        desc = df[numeric_cols].describe().transpose()

        # Build gov-style HTML table for the statistical summary
        stat_table_html = """
        <div class="gov-table-container">
            <div class="gov-table-header">
                <h3>Statistical Summary</h3>
                <p>Descriptive statistics for numeric columns</p>
            </div>
            <table class="gov-table">
                <thead>
                    <tr>
                        <th>Column</th>
        """

        for col_name in desc.columns:
            stat_table_html += f"<th>{str(col_name).upper()}</th>"

        stat_table_html += """
                    </tr>
                </thead>
                <tbody>
        """

        for col, row in desc.iterrows():
            stat_table_html += '<tr>'
            stat_table_html += f'<td><strong>{col}</strong></td>'
            for col_name in desc.columns:
                val = row[col_name]
                try:
                    if pd.isna(val):
                        cell = '-'
                    else:
                        num = float(val)
                        # Count should be integer
                        if str(col_name).lower() == 'count':
                            cell = f"{int(num):,}"
                        else:
                            if num.is_integer():
                                cell = f"{int(num):,}"
                            else:
                                cell = f"{num:,.2f}"
                except Exception:
                    cell = str(val)
                stat_table_html += f'<td>{cell}</td>'
            stat_table_html += '</tr>'

        stat_table_html += f"""
                </tbody>
            </table>
            <div class="gov-table-footer">
                <div>Total numeric columns: {len(desc)}</div>
            </div>
        </div>
        """

        st.markdown(stat_table_html, unsafe_allow_html=True)
    else:
        st.info("No numeric columns found for statistical analysis.")

elif page == "📅 Trend Analysis":
    st.markdown('<div class="sub-header">📅 Trend Analysis Over Time</div>', unsafe_allow_html=True)
    
    st.markdown("""
        <div class="section-card" style='margin-bottom: 1.5rem;'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>
                <strong style='color: #1F2937;'>📊 Analyze enrolment trends</strong> over time to identify patterns, 
                growth rates, and seasonal variations in Aadhaar registrations.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    if date_cols:
        date_col = date_cols[0]
        
        # Value column selector
        value_col = st.selectbox(
            "Select Value Column for Trend Analysis",
            options=count_cols if count_cols else df.select_dtypes(include=['int64', 'float64']).columns.tolist(),
            help="Select the column containing enrolment counts"
        )
        
        if value_col:
            # Overall trend
            fig = create_trend_chart(df, date_col, value_col, "Overall Enrolment Trend")
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            # State-wise trends
            if 'state' in df.columns:
                st.subheader("📊 State-wise Trends")
                selected_states = st.multiselect(
                    "Select States to Compare",
                    options=sorted(df['state'].dropna().unique()),
                    default=sorted(df['state'].dropna().unique())[:5] if len(df['state'].dropna().unique()) > 0 else []
                )
                
                if selected_states:
                    df_filtered = df[df['state'].isin(selected_states)]
                    df_filtered[date_col] = pd.to_datetime(df_filtered[date_col], errors='coerce')
                    df_filtered = df_filtered.dropna(subset=[date_col])
                    
                    if not df_filtered.empty:
                        df_grouped = df_filtered.groupby([df_filtered[date_col].dt.to_period('M'), 'state'])[value_col].sum().reset_index()
                        # convert period to timestamp for proper time axis and month formatting
                        try:
                            df_grouped[date_col] = df_grouped[date_col].dt.to_timestamp()
                        except Exception:
                            df_grouped[date_col] = pd.to_datetime(df_grouped[date_col].astype(str))
                        
                        # Professional blue/grey color palette for multiple states
                        color_palette = px.colors.qualitative.Set3
                        
                        fig2 = px.line(
                            df_grouped,
                            x=date_col,
                            y=value_col,
                            color='state',
                            title="State-wise Enrolment Trends",
                            markers=True,
                            color_discrete_sequence=color_palette
                        )
                        fig2.update_traces(
                            line=dict(width=2.5),
                            marker=dict(size=6),
                            hovertemplate='<b>%{fullData.name}</b><br>Date: %{x}<br>Enrolments: %{y:,.0f}<extra></extra>'
                        )
                        fig2.update_layout(
                            xaxis_title="Date",
                            yaxis_title="Enrolment Count",
                            hovermode='x unified',
                            template='plotly_white',
                            height=550,
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font=dict(family="Inter, sans-serif", size=12),
                            title_font=dict(size=20, color='#1a202c'),
                            xaxis=dict(
                                gridcolor='rgba(0,0,0,0.1)',
                                tickformat='%b %Y',
                                tickfont=dict(color='#000000', size=12)
                            ),
                            yaxis=dict(
                                gridcolor='rgba(0,0,0,0.1)',
                                tickfont=dict(color='#000000', size=12)
                            ),
                            legend=dict(
                                orientation="v",
                                yanchor="top",
                                y=1,
                                xanchor="left",
                                x=1.02,
                                bgcolor='rgba(255,255,255,0.8)',
                                bordercolor='rgba(0,0,0,0.1)',
                                borderwidth=1
                            )
                        )
                        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.warning("⚠️ No date column found in the dataset. Please ensure your CSV contains a date column.")

elif page == "🗺️ Regional Analysis":
    st.markdown('<div class="sub-header">🗺️ Regional Analysis</div>', unsafe_allow_html=True)
    
    st.markdown("""
        <div class="section-card" style='margin-bottom: 1.5rem;'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>
                <strong style='color: #1F2937;'>🌍 Compare enrolments</strong> across different states and districts to 
                identify regional patterns and disparities in Aadhaar registration coverage.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    
    value_col = st.selectbox(
        "Select Value Column",
        options=count_cols if count_cols else df.select_dtypes(include=['int64', 'float64']).columns.tolist(),
        help="Select the column containing enrolment counts"
    )
    
    if value_col:
        # State Comparison - Side by Side Charts
        st.subheader("🏛️ Top 20 States by Enrolment")
        top_n_states = st.slider("Number of Top States to Display", 5, 30, 20, key="state_slider")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig1_vertical = create_state_comparison_vertical(df, value_col, top_n_states)
            if fig1_vertical:
                st.plotly_chart(fig1_vertical, use_container_width=True)
        
        with col2:
            fig1_horizontal = create_state_comparison_horizontal(df, value_col, top_n_states)
            if fig1_horizontal:
                st.plotly_chart(fig1_horizontal, use_container_width=True)
        
        st.markdown("---")
        
        # State selection for district analysis - Side by Side Charts
        if 'district' in df.columns:
            st.subheader("🏘️ District-wise Comparison")
            state_filter = st.selectbox(
                "Filter by State (Optional)",
                options=["All States"] + sorted(df['state'].dropna().unique().tolist()),
                key="district_state_filter"
            )
            
            top_n_districts = st.slider("Number of Top Districts to Display", 5, 30, 20, key="district_slider")
            
            selected_state = None if state_filter == "All States" else state_filter
            
            col3, col4 = st.columns(2)
            
            with col3:
                fig2_vertical = create_district_comparison_vertical(df, value_col, selected_state, top_n_districts)
                if fig2_vertical:
                    st.plotly_chart(fig2_vertical, use_container_width=True)
            
            with col4:
                fig2_horizontal = create_district_comparison_horizontal(df, value_col, selected_state, top_n_districts)
                if fig2_horizontal:
                    st.plotly_chart(fig2_horizontal, use_container_width=True)
        
        st.markdown("---")
        
        # Geographic distribution (if PIN code available) - Side by Side Charts
        if 'pin code' in df.columns or 'pincode' in df.columns:
            st.subheader("📍 Top 20 PIN Code Distribution")
            pin_col = 'pin code' if 'pin code' in df.columns else 'pincode'
            pin_data = df.groupby(pin_col)[value_col].sum().sort_values(ascending=False).head(20)
            
            col5, col6 = st.columns(2)
            
            with col5:
                fig3_vertical = create_pin_comparison_vertical(pin_data, 20)
                if fig3_vertical:
                    st.plotly_chart(fig3_vertical, use_container_width=True)
            
            with col6:
                fig3_horizontal = create_pin_comparison_horizontal(pin_data, 20)
                if fig3_horizontal:
                    st.plotly_chart(fig3_horizontal, use_container_width=True)

elif page == "👥 Demographic Analysis":
    st.markdown('<div class="sub-header">👥 Demographic Analysis</div>', unsafe_allow_html=True)
    
    st.markdown("""
        <div class="section-card" style='margin-bottom: 1.5rem;'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>
                <strong style='color: #1F2937;'>👤 Explore age group distributions</strong> to understand demographic patterns 
                and enrollment coverage across different age categories.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    if age_cols:
        # Age Group Distribution
        st.subheader("📊 Age Group Distribution")
        fig1 = create_age_group_chart(df, age_cols)
        if fig1:
            st.plotly_chart(fig1, use_container_width=True)
        
        # Age Group Comparison by State
        if 'state' in df.columns:
            st.subheader("🏛️ Age Group Comparison by State")
            selected_states = st.multiselect(
                "Select States",
                options=sorted(df['state'].dropna().unique()),
                default=sorted(df['state'].dropna().unique())[:5] if len(df['state'].dropna().unique()) > 0 else []
            )
            
            if selected_states:
                df_filtered = df[df['state'].isin(selected_states)]
                age_data = []
                for state in selected_states:
                    state_df = df_filtered[df_filtered['state'] == state]
                    for age_col in age_cols:
                        if age_col in state_df.columns and state_df[age_col].dtype in ['int64', 'float64']:
                            age_data.append({
                                'State': state,
                                'Age Group': age_col,
                                'Total': state_df[age_col].sum()
                            })
                
                if age_data:
                    age_df = pd.DataFrame(age_data)
                    # Professional color palette for age groups
                    age_colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe']
                    
                    fig2 = px.bar(
                        age_df,
                        x='State',
                        y='Total',
                        color='Age Group',
                        title="Age Group Distribution by State",
                        barmode='group',
                        color_discrete_sequence=age_colors
                    )
                    fig2.update_traces(
                        hovertemplate='<b>%{fullData.name}</b><br>State: %{x}<br>Total: %{y:,.0f}<extra></extra>',
                        marker_line_color='white',
                        marker_line_width=1.5
                    )
                    fig2.update_layout(
                        template='plotly_white',
                        height=550,
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font=dict(family="Inter, sans-serif", size=12),
                        title_font=dict(size=20, color='#212121'),
                        xaxis=dict(gridcolor='rgba(0,0,0,0.1)', title_font=dict(size=14)),
                        yaxis=dict(gridcolor='rgba(0,0,0,0.1)', title_font=dict(size=14)),
                        legend=dict(
                            orientation="v",
                            yanchor="top",
                            y=1,
                            xanchor="left",
                            x=1.02,
                            bgcolor='rgba(255,255,255,0.8)',
                            bordercolor='rgba(0,0,0,0.1)',
                            borderwidth=1
                        )
                    )
                    st.plotly_chart(fig2, use_container_width=True)
        
        # Age Group Statistics Table
        st.subheader("📋 Age Group Statistics")
        age_stats = []
        for age_col in age_cols:
            if age_col in df.columns and df[age_col].dtype in ['int64', 'float64']:
                age_stats.append({
                    'Age Group': age_col,
                    'Total': f"{df[age_col].sum():,.0f}",
                    'Average': f"{df[age_col].mean():,.2f}",
                    'Maximum': f"{df[age_col].max():,.0f}",
                    'Minimum': f"{df[age_col].min():,.0f}"
                })
        
        if age_stats:
            st.dataframe(pd.DataFrame(age_stats), use_container_width=True)
    else:
        st.warning("⚠️ No age group columns found in the dataset. Please ensure your CSV contains age category columns.")

elif page == "💡 Insights":
    st.markdown('<div class="sub-header">💡 Key Insights & Conclusions</div>', unsafe_allow_html=True)
    
    st.markdown("""
        <div class="section-card" style='margin-bottom: 1.5rem;'>
            <p style='color: #6B7280; font-size: 0.875rem; margin: 0;'>
                <strong style='color: #1F2937;'>🔍 Automated insights</strong> generated from your data to help you quickly 
                understand key patterns, trends, and important findings.
            </p>
        </div>
    """, unsafe_allow_html=True)
    
    # Activation toggle for insights (allow user to enable/disable)
    activate_insights = st.checkbox("Activate insights", value=True, key="activate_insights")

    st.markdown("### 🎯 Automated Insights")
    if activate_insights:
        insights = generate_insights(df, date_cols, age_cols, count_cols)
        st.markdown('<div class="section-card">', unsafe_allow_html=True)
        for insight in insights:
            st.markdown(f"""
                <div class="insight-item">
                    <div class="insight-bullet"></div>
                    <div style='flex: 1;'>
                        <p style='color: #1F2937; font-size: 0.875rem; margin: 0;'>{insight}</p>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.info("Insights are deactivated. Check 'Activate insights' to enable automated insights.")

    # Option to show underlying data details used for insights (shown by default)
    show_data_details = st.checkbox("Show data details (first 50 rows)", value=True, key="show_data_details")
    if show_data_details:
        if df is None or df.empty:
            st.warning("No data available to display.")
        else:
            sample_df = df.head(50).copy()

            # Reuse gov-table styling to render sample data
            sample_table_html = """
            <div class="gov-table-container">
                <div class="gov-table-header">
                    <h3>Data Details (Sample)</h3>
                    <p>First 50 rows from the dataset</p>
                </div>
                <table class="gov-table">
                    <thead>
                        <tr>
            """

            for col in sample_df.columns:
                col_display = str(col).replace('_', ' ').title()
                sample_table_html += f'<th>{col_display}</th>'

            sample_table_html += """
                        </tr>
                    </thead>
                    <tbody>
            """

            # Format each cell similar to Data Preview (PINs, ages, numbers, timestamps)
            try:
                age_cols_lc = [a.lower() for a in (age_cols or [])]
            except Exception:
                age_cols_lc = []

            for _, row in sample_df.iterrows():
                sample_table_html += '<tr>'
                for col in sample_df.columns:
                    val = row[col]
                    if pd.isna(val):
                        display_val = '-'
                    else:
                        col_lower = str(col).lower().strip()

                        # PIN code columns: show as integer without commas or decimals
                        if col_lower in ('pin code', 'pincode', 'pin_code', 'pin'):
                            try:
                                display_val = str(int(float(val)))
                            except Exception:
                                display_val = str(val)

                        # Age columns: two-digit integer
                        elif col in (age_cols or []) or col_lower in age_cols_lc:
                            try:
                                display_val = f"{int(round(float(val))):02d}"
                            except Exception:
                                display_val = str(val)

                        # Timestamp
                        elif isinstance(val, pd.Timestamp):
                            display_val = val.strftime('%d-%b-%Y %I:%M %p')

                        # Numeric
                        elif isinstance(val, (int, float)):
                            try:
                                num = float(val)
                                if num.is_integer():
                                    display_val = f"{int(num):,}"
                                else:
                                    display_val = f"{num:,.2f}"
                            except Exception:
                                display_val = str(val)

                        else:
                            s = str(val)
                            display_val = s[:50] + ('...' if len(s) > 50 else '')

                    sample_table_html += f'<td>{display_val}</td>'
                sample_table_html += '</tr>'

            sample_table_html += f"""
                    </tbody>
                </table>
                <div class="gov-table-footer">
                    <div>Showing 1 to {min(50, len(sample_df))} of {len(df):,} entries</div>
                </div>
            </div>
            """

            st.markdown(sample_table_html, unsafe_allow_html=True)
    
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
    
    # Additional Analysis
    st.markdown("### 🔍 Additional Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Top performing regions
        if 'state' in df.columns and count_cols:
            st.markdown("#### 🏆 Top Performing Regions")
            value_col = count_cols[0] if count_cols else df.select_dtypes(include=['int64', 'float64']).columns[0]
            top_states = df.groupby('state')[value_col].sum().sort_values(ascending=False).head(5)
            
            for idx, (state, value) in enumerate(top_states.items(), 1):
                medal = "🥇" if idx == 1 else "🥈" if idx == 2 else "🥉" if idx == 3 else "🏅"
                st.markdown(f"""
                    <div style='padding: 0.75rem; margin: 0.5rem 0; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 6px; border-left: 3px solid #667eea;'>
                        <strong style='color: #1F2937; font-size: 0.875rem;'>{medal} {idx}. {state}</strong><br>
                        <span style='color: #667eea; font-weight: 500; font-size: 0.875rem;'>{value:,.0f} enrolments</span>
                    </div>
                """, unsafe_allow_html=True)
    
    with col2:
        # Data quality metrics
        st.markdown("#### ✅ Data Quality Metrics")
        total_cells = df.size
        null_cells = df.isnull().sum().sum()
        completeness = ((total_cells - null_cells) / total_cells * 100) if total_cells > 0 else 0
        
        st.metric("Data Completeness", f"{completeness:.2f}%")
        st.metric("Missing Values", f"{null_cells:,}")
        
        # Quality indicator
        if completeness >= 95:
            quality_status = "🟢 Excellent"
            quality_color = "#48bb78"
        elif completeness >= 80:
            quality_status = "🟡 Good"
            quality_color = "#ed8936"
        else:
            quality_status = "🔴 Needs Improvement"
            quality_color = "#f56565"
        
        st.markdown(f"""
            <div style='padding: 1rem; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 6px; margin-top: 1rem;'>
                <strong style='color: #1F2937; font-size: 0.875rem;'>Quality Status:</strong> 
                <span style='color: {quality_color}; font-weight: 600; font-size: 0.875rem;'>{quality_status}</span>
            </div>
        """, unsafe_allow_html=True)

# Enhanced Footer
st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)
st.markdown(
    """
    
    """,
    unsafe_allow_html=True
)
