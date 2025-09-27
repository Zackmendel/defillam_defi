import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime
import numpy as np
import requests

# Configure Streamlit page
st.set_page_config(
    page_title="DeFi Analytics Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for modern UI/UX
def load_custom_css():
    st.markdown("""
    <style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Global styles */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif !important;
    }
    
    .main {
        background: linear-gradient(135deg, #0e1117 0%, #262730 100%) !important;
        min-height: 100vh;
    }
    
    /* Main content container - keep dark theme */
    .block-container {
        padding: 2rem !important;
        background: rgba(14, 17, 23, 0.95) !important;
        border-radius: 20px !important;
        margin: 1rem !important;
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.2) !important;
        border: 1px solid rgba(102, 126, 234, 0.3) !important;
        color: #fafafa !important;
    }
    
    /* Dark theme text styling */
    .stMarkdown, .stText, p, span, div, .stMarkdown p, .stMarkdown div {
        color: #fafafa !important;
    }
    
    /* Specific text elements */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
        color: inherit !important;
    }
    
    /* Sidebar text fix */
    .css-1d391kg, .css-1d391kg .stMarkdown, .css-1d391kg p {
        color: #fafafa !important;
    }
    
    /* Header styling - dark theme */
    h1 {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        font-size: 3rem !important;
        font-weight: 700 !important;
        text-align: center !important;
        margin-bottom: 1rem !important;
        letter-spacing: -1px;
    }
    
    /* Fallback for h1 if gradient text doesn't work */
    @supports not (-webkit-background-clip: text) {
        h1 {
            color: #667eea !important;
            background: none !important;
        }
    }
    
    h2 {
        color: #fafafa !important;
        font-weight: 600 !important;
        font-size: 1.8rem !important;
        margin-bottom: 1rem !important;
    }
    
    h3 {
        color: #e0e0e0 !important;
        font-weight: 500 !important;
        font-size: 1.4rem !important;
    }
    
    /* Metric cards */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid rgba(255,255,255,0.3);
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        color: white;
        margin-bottom: 1rem;
    }
    
    [data-testid="metric-container"] > div {
        color: white !important;
    }
    
    [data-testid="metric-container"] label {
        color: rgba(255,255,255,0.9) !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
    }
    
    [data-testid="metric-container"] [data-testid="metric-value"] {
        color: white !important;
        font-size: 2rem !important;
        font-weight: 700 !important;
    }
    
    /* Button styling - secondary (default) */
    .stButton > button {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
        color: #fafafa;
        border: 2px solid rgba(102, 126, 234, 0.5);
        border-radius: 12px;
        padding: 1rem 1.5rem;
        font-weight: 600;
        font-size: 0.9rem;
        transition: all 0.3s ease;
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2);
        min-height: 80px;
    }
    
    /* Button styling - primary (active/selected) */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: 2px solid #667eea !important;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.6) !important;
        transform: translateY(-2px);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        background: linear-gradient(135deg, rgba(118, 75, 162, 0.5) 0%, rgba(102, 126, 234, 0.5) 100%);
    }
    
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.7) !important;
        transform: translateY(-3px);
    }
    
    .stButton > button:active {
        transform: translateY(0px);
    }
    
    /* Primary button styling (active state) */
    .stButton > button[data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 12px 30px rgba(102, 126, 234, 0.6) !important;
        border: 2px solid #667eea !important;
        color: white !important;
        position: relative;
    }
    
    .stButton > button[data-testid="baseButton-primary"]:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%) !important;
        box-shadow: 0 15px 35px rgba(102, 126, 234, 0.7) !important;
        transform: translateY(-3px) !important;
    }
    
    /* Active button indicator checkmark */
    .stButton > button[data-testid="baseButton-primary"]::after {
        content: '✓';
        position: absolute;
        top: 5px;
        right: 8px;
        font-size: 0.8rem;
        color: rgba(255, 255, 255, 0.9);
        font-weight: bold;
    }
    
    /* Secondary button styling (inactive state) */
    .stButton > button[data-testid="baseButton-secondary"] {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%) !important;
        color: #fafafa !important;
        border: 2px solid rgba(102, 126, 234, 0.5) !important;
        transform: translateY(0px) !important;
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.2) !important;
    }
    
    .stButton > button[data-testid="baseButton-secondary"]:hover {
        background: linear-gradient(135deg, rgba(118, 75, 162, 0.5) 0%, rgba(102, 126, 234, 0.5) 100%) !important;
        transform: translateY(-1px) !important;
        box-shadow: 0 8px 20px rgba(102, 126, 234, 0.3) !important;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: none;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        border-radius: 10px;
        padding: 0.75rem 1.5rem;
        border: none;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Sidebar styling - dark theme enhanced */
    .css-1d391kg {
        background: linear-gradient(180deg, #1e1e2e 0%, #2d2d3a 100%) !important;
        border-right: 2px solid rgba(102, 126, 234, 0.3) !important;
        color: #fafafa !important;
    }
    
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #1e1e2e 0%, #2d2d3a 100%) !important;
        color: #fafafa !important;
    }
    
    /* Success/warning messages */
    .stSuccess {
        background: linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%);
        border: none;
        border-radius: 10px;
        color: white;
    }
    
    .stWarning {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        border: none;
        border-radius: 10px;
        color: white;
    }
    
    .stInfo {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        border-radius: 10px;
        color: white;
    }
    
    /* Chart containers */
    .plotly-graph-div {
        border-radius: 15px;
        box-shadow: 0 10px 25px rgba(0,0,0,0.1);
        margin: 1rem 0;
    }
    
    /* DataFrame styling */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 5px 15px rgba(0,0,0,0.1);
    }
    
    /* Selectbox and input styling - dark theme */
    .stSelectbox > div > div {
        border-radius: 10px !important;
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        background-color: rgba(30, 30, 46, 0.9) !important;
        color: #fafafa !important;
    }
    
    .stNumberInput > div > div {
        border-radius: 10px !important;
        border: 2px solid rgba(102, 126, 234, 0.3) !important;
        background-color: rgba(30, 30, 46, 0.9) !important;
        color: #fafafa !important;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Spinner styling */
    .stSpinner > div {
        border-top: 3px solid #667eea;
    }
    
    /* Custom animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .block-container {
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Dark theme text visibility fix */
    * {
        color: inherit;
    }
    
    .main .block-container * {
        color: #fafafa;
    }
    
    .main .block-container h1, .main .block-container h2, .main .block-container h3 {
        color: #fafafa !important;
    }
    
    /* DataFrame dark theme */
    .dataframe {
        background-color: rgba(30, 30, 46, 0.9) !important;
        color: #fafafa !important;
        border: 1px solid rgba(102, 126, 234, 0.3) !important;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .block-container {
            margin: 0.5rem;
            padding: 1rem;
        }
        
        h1 {
            font-size: 2rem !important;
        }
        
        [data-testid="metric-container"] {
            padding: 1rem;
        }
    }
    </style>
    """, unsafe_allow_html=True)

class DeFiDashboard:
    """
    Streamlit dashboard for DeFi analytics using pre-processed CSV data
    """
    
    def __init__(self, data_directory="data/processed"):
        # Ensure we use absolute path relative to the project root
        import os
        if not os.path.isabs(data_directory):
            # Get the directory where this script is located
            script_dir = os.path.dirname(os.path.abspath(__file__))
            # Go up two levels to reach project root (script -> dashboard -> src -> project_root)
            project_root = os.path.dirname(os.path.dirname(script_dir))
            data_directory = os.path.join(project_root, data_directory)
        
        self.data_directory = data_directory
        self.data_loaded = False
        
        # Data containers
        self.monthly_adoption = None
        self.chains_tvl = None
        self.protocols_tvl = None
        self.tvl_share = None
        self.tvl_summary = None
        
    def load_data(self):
        """Load all CSV data files"""
        try:
            # Debug information
            st.sidebar.info(f"🔍 Looking for data in: {self.data_directory}")
            st.sidebar.info(f"📂 Current working directory: {os.getcwd()}")
            st.sidebar.info(f"🔗 Data directory exists: {os.path.exists(self.data_directory)}")
            
            if not os.path.exists(self.data_directory):
                st.error(f"📁 Data directory not found. Run data_processor.py first.")
                st.error(f"Expected path: {self.data_directory}")
                return False
            
            # Load data files with minimal status updates
            files = {
                "monthly_adoption.csv": "monthly_adoption",
                "current_chains_tvl.csv": "chains_tvl", 
                "current_protocols_tvl.csv": "protocols_tvl",
                "current_tvl_share.csv": "tvl_share",
                "total_tvl_summary.csv": "tvl_summary"
            }
            
            loaded_count = 0
            for filename, attr_name in files.items():
                filepath = os.path.join(self.data_directory, filename)
                if os.path.exists(filepath):
                    df = pd.read_csv(filepath)
                    if attr_name == "monthly_adoption":
                        df['date'] = pd.to_datetime(df['date'])
                    setattr(self, attr_name, df)
                    loaded_count += 1
            
            if loaded_count > 0:
                st.sidebar.success(f"✅ {loaded_count}/5 datasets loaded")
                self.data_loaded = True
                return True
            else:
                st.sidebar.error("❌ No data files found")
                return False
            
        except Exception as e:
            st.error(f"❌ Loading failed: {str(e)}")
            return False
    
    def display_overview_metrics(self):
        """Display key metrics"""
        if self.tvl_summary is not None and not self.tvl_summary.empty:
            summary = self.tvl_summary.iloc[0]
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                with st.container(border=True):
                    st.metric("💰 Total TVL", f"${summary['total_tvl']/1e9:.1f}B")
            
            with col2:
                with st.container(border=True):
                    st.metric("⛓️ Chains", f"{summary['chains_count']:,}")
            
            with col3:
                with st.container(border=True):
                    st.metric("🔥 Protocols", f"{summary['defi_protocols_count']:,}")
            
            with col4:
                if self.monthly_adoption is not None and not self.monthly_adoption.empty:
                    latest_month = self.monthly_adoption.iloc[-1]
                    growth_rate = ((latest_month['cumulative_total'] - self.monthly_adoption.iloc[-2]['cumulative_total']) / 
                                 self.monthly_adoption.iloc[-2]['cumulative_total'] * 100) if len(self.monthly_adoption) > 1 else 0
                    with st.container(border=True):
                        st.metric("📈 Growth", f"{growth_rate:.1f}%")
    
    def plot_monthly_adoption(self):
        """Plot monthly DeFi adoption trends"""
        if self.monthly_adoption is None or self.monthly_adoption.empty:
            st.warning("📊 No adoption data available")
            return
        
        st.header("📈 DeFi Adoption")
        
        # Create tabs for different views
        tab1, tab2, tab3 = st.tabs(["📊 Cumulative", "📅 Monthly", "📈 Trends"])
        
        with tab1:
            # Cumulative growth chart
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=self.monthly_adoption['date'],
                y=self.monthly_adoption['cumulative_chains'],
                mode='lines+markers',
                name='Cumulative Chains',
                line=dict(color='#1f77b4', width=3),
                marker=dict(size=6)
            ))
            
            fig.add_trace(go.Scatter(
                x=self.monthly_adoption['date'],
                y=self.monthly_adoption['cumulative_protocols'],
                mode='lines+markers',
                name='Cumulative Protocols',
                line=dict(color='#ff7f0e', width=3),
                marker=dict(size=6)
            ))
            
            fig.add_trace(go.Scatter(
                x=self.monthly_adoption['date'],
                y=self.monthly_adoption['cumulative_total'],
                mode='lines+markers',
                name='Total (Chains + Protocols)',
                line=dict(color='#2ca02c', width=3),
                marker=dict(size=6)
            ))
            
            fig.update_layout(
                title="📊 Cumulative Growth",
                xaxis_title="",
                yaxis_title="Count",
                hovermode='x unified',
                template='plotly_white',
                height=450,
                font=dict(family="Inter", size=12)
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            # Monthly new additions
            fig = make_subplots(specs=[[{"secondary_y": True}]])
            
            fig.add_trace(
                go.Bar(
                    x=self.monthly_adoption['date'],
                    y=self.monthly_adoption['chain_count'],
                    name='New Chains',
                    marker_color='#1f77b4',
                    opacity=0.7
                ),
                secondary_y=False,
            )
            
            fig.add_trace(
                go.Bar(
                    x=self.monthly_adoption['date'],
                    y=self.monthly_adoption['protocol_count'],
                    name='New Protocols',
                    marker_color='#ff7f0e',
                    opacity=0.7
                ),
                secondary_y=False,
            )
            
            fig.add_trace(
                go.Scatter(
                    x=self.monthly_adoption['date'],
                    y=self.monthly_adoption['total_count'],
                    mode='lines+markers',
                    name='Total New',
                    line=dict(color='#2ca02c', width=3)
                ),
                secondary_y=True,
            )
            
            fig.update_layout(
                title="Monthly New Additions to DeFi Ecosystem",
                template='plotly_white',
                height=500,
                barmode='group'
            )
            
            fig.update_xaxes(title_text="Date")
            fig.update_yaxes(title_text="New Entities (Bars)", secondary_y=False)
            fig.update_yaxes(title_text="Total New (Line)", secondary_y=True)
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            # Growth trends analysis
            if len(self.monthly_adoption) > 12:
                # Calculate moving averages
                self.monthly_adoption['ma_3'] = self.monthly_adoption['total_count'].rolling(window=3).mean()
                self.monthly_adoption['ma_6'] = self.monthly_adoption['total_count'].rolling(window=6).mean()
                
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=self.monthly_adoption['date'],
                    y=self.monthly_adoption['total_count'],
                    mode='lines+markers',
                    name='Monthly New',
                    line=dict(color='lightblue', width=1),
                    opacity=0.6
                ))
                
                fig.add_trace(go.Scatter(
                    x=self.monthly_adoption['date'],
                    y=self.monthly_adoption['ma_3'],
                    mode='lines',
                    name='3-Month Average',
                    line=dict(color='blue', width=2)
                ))
                
                fig.add_trace(go.Scatter(
                    x=self.monthly_adoption['date'],
                    y=self.monthly_adoption['ma_6'],
                    mode='lines',
                    name='6-Month Average',
                    line=dict(color='darkblue', width=3)
                ))
                
                fig.update_layout(
                    title="DeFi Adoption Trends with Moving Averages",
                    xaxis_title="Date",
                    yaxis_title="Monthly New Entities",
                    template='plotly_white',
                    height=500
                )
                
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("📊 Need 12+ months for trend analysis")
    
    def plot_current_tvl_share(self):
        """Plot TVL distribution"""
        if self.tvl_share is None or self.tvl_share.empty:
            st.warning("📊 No TVL data available")
            return
        
        st.header("🏆 TVL Distribution")
        
        # Create tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs(["🥇 Top", "⚖️ Types", "📂 Categories", "📊 Concentration"])
        
        with tab1:
            # Controls for filtering
            col1, col2 = st.columns([1, 3])
            
            with col1:
                top_n = st.selectbox("Show top N entities:", [10, 20, 50, 100], index=1)
                min_tvl = st.number_input("Minimum TVL (USD):", value=1000000, step=1000000)
            
            # Separate charts for chains and protocols
            with col2:
                st.subheader("🔗 Top Chains by TVL")
                
                # Filter chains data
                chains_data = self.tvl_share[
                    (self.tvl_share['type'] == 'Chain') & 
                    (self.tvl_share['tvl'] >= min_tvl)
                ].head(top_n)
                
                if not chains_data.empty:
                    fig_chains = px.bar(
                        chains_data,
                        x='tvl',
                        y='name',
                        title=f"Top {len(chains_data)} Chains by TVL",
                        labels={'tvl': 'TVL (USD)', 'name': 'Chain'},
                        orientation='h',
                        height=max(400, len(chains_data) * 25),
                        color_discrete_sequence=['#1f77b4']  # Blue for chains
                    )
                    fig_chains.update_layout(yaxis={'categoryorder': 'total ascending'})
                    st.plotly_chart(fig_chains, use_container_width=True)
                else:
                    st.info("No chains found matching the criteria")
                
                st.markdown("---")
                st.subheader("🔥 Top Protocols by TVL")
                
                # Filter protocols data
                protocols_data = self.tvl_share[
                    (self.tvl_share['type'] == 'Protocol') & 
                    (self.tvl_share['tvl'] >= min_tvl)
                ].head(top_n)
                
                if not protocols_data.empty:
                    fig_protocols = px.bar(
                        protocols_data,
                        x='tvl',
                        y='name',
                        title=f"Top {len(protocols_data)} Protocols by TVL",
                        labels={'tvl': 'TVL (USD)', 'name': 'Protocol'},
                        orientation='h',
                        height=max(400, len(protocols_data) * 25),
                        color_discrete_sequence=['#ff7f0e']  # Orange for protocols
                    )
                    fig_protocols.update_layout(yaxis={'categoryorder': 'total ascending'})
                    st.plotly_chart(fig_protocols, use_container_width=True)
                else:
                    st.info("No protocols found matching the criteria")
            
            # Show data tables (compact)
            with st.expander("📊 View Chain Details"):
                if not chains_data.empty:
                    st.dataframe(
                        chains_data[['name', 'category', 'tvl', 'tvl_percentage']],
                        use_container_width=True
                    )
                else:
                    st.info("No chain data to display")
            
            with st.expander("📊 View Protocol Details"):
                if not protocols_data.empty:
                    st.dataframe(
                        protocols_data[['name', 'category', 'tvl', 'tvl_percentage']],
                        use_container_width=True
                    )
                else:
                    st.info("No protocol data to display")
        
        with tab2:
            # Chains vs Protocols comparison
            type_summary = self.tvl_share.groupby('type').agg({
                'tvl': ['sum', 'count'],
                'tvl_percentage': 'sum'
            }).round(2)
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Pie chart of TVL by type
                type_tvl = self.tvl_share.groupby('type')['tvl'].sum()
                fig = px.pie(
                    values=type_tvl.values,
                    names=type_tvl.index,
                    title="TVL Distribution: Chains vs Protocols"
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                # Bar chart of count by type
                type_count = self.tvl_share.groupby('type').size()
                fig = px.bar(
                    x=type_count.index,
                    y=type_count.values,
                    title="Count: Chains vs Protocols",
                    labels={'x': 'Type', 'y': 'Count'}
                )
                st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            # TVL by category
            if 'category' in self.tvl_share.columns:
                category_summary = self.tvl_share.groupby('category').agg({
                    'tvl': 'sum',
                    'name': 'count'
                }).sort_values('tvl', ascending=False)
                
                fig = px.treemap(
                    self.tvl_share,
                    path=['type', 'category', 'name'],
                    values='tvl',
                    title="TVL Distribution by Category (Treemap)",
                    height=600
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Category summary table (compact)
                with st.expander("📊 Category Summary"):
                    category_summary.columns = ['Total TVL', 'Count']
                    category_summary['Avg TVL'] = category_summary['Total TVL'] / category_summary['Count']
                    st.dataframe(category_summary, use_container_width=True)
        
        with tab4:
            # Market concentration analysis
            sorted_data = self.tvl_share.sort_values('tvl', ascending=False)
            sorted_data['cumulative_percentage'] = sorted_data['tvl_percentage'].cumsum()
            sorted_data['rank'] = range(1, len(sorted_data) + 1)
            
            # Find concentration ratios
            top_10_share = sorted_data.head(10)['tvl_percentage'].sum()
            top_20_share = sorted_data.head(20)['tvl_percentage'].sum()
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Cumulative concentration curve
                fig = go.Figure()
                
                fig.add_trace(go.Scatter(
                    x=sorted_data['rank'],
                    y=sorted_data['cumulative_percentage'],
                    mode='lines+markers',
                    name='Cumulative TVL %',
                    line=dict(color='blue', width=3)
                ))
                
                # Add reference lines
                fig.add_hline(y=50, line_dash="dash", line_color="red", 
                             annotation_text="50% of total TVL")
                fig.add_hline(y=80, line_dash="dash", line_color="orange", 
                             annotation_text="80% of total TVL")
                
                fig.update_layout(
                    title="TVL Concentration Curve",
                    xaxis_title="Entity Rank",
                    yaxis_title="Cumulative TVL Percentage",
                    template='plotly_white',
                    height=400
                )
                
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                with st.container(border=True):
                    st.metric("Top 10 Share", f"{top_10_share:.1f}%")
                with st.container(border=True):
                    st.metric("Top 20 Share", f"{top_20_share:.1f}%")
                
                # Find how many entities hold 50% and 80%
                entities_50 = len(sorted_data[sorted_data['cumulative_percentage'] <= 50])
                entities_80 = len(sorted_data[sorted_data['cumulative_percentage'] <= 80])
                
                with st.container(border=True):
                    st.metric("Entities for 50% TVL", entities_50)
                with st.container(border=True):
                    st.metric("Entities for 80% TVL", entities_80)
    
    def plot_total_tvl(self):
        """Display TVL metrics"""
        if self.tvl_summary is None or self.tvl_summary.empty:
            st.warning("📊 No TVL data available")
            return
        
        st.header("💰 TVL Overview")
        
        summary = self.tvl_summary.iloc[0]
        
        # Main metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            with st.container(border=True):
                st.metric("🔗 All Chains", f"${summary['total_tvl']/1e9:.1f}B")
        
        with col2:
            with st.container(border=True):
                st.metric("🔥 DeFi Only", f"${summary['total_defi_protocols_tvl']/1e9:.1f}B")
        
        with col3:
            if summary['total_tvl'] > 0:
                defi_ratio = (summary['total_defi_protocols_tvl'] / summary['total_tvl']) * 100
                with st.container(border=True):
                    st.metric("📊 DeFi Share", f"{defi_ratio:.1f}%")
        
        # TVL breakdown visualization
        if summary['total_chains_tvl'] > 0 and summary['total_defi_protocols_tvl'] > 0:
            fig = go.Figure(data=[
                go.Bar(
                    name='Chains TVL',
                    x=['Total TVL'],
                    y=[summary['total_chains_tvl']],
                    marker_color='lightblue'
                ),
                go.Bar(
                    name='DeFi Protocols TVL',
                    x=['Total TVL'],
                    y=[summary['total_defi_protocols_tvl']],
                    marker_color='orange'
                )
            ])
            
            fig.update_layout(
                title='TVL Breakdown: Chains vs DeFi Protocols',
                barmode='group',
                yaxis_title='TVL (USD)',
                template='plotly_white',
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        # Additional info (compact)
        with st.expander("📋 Data Details"):
            col1, col2 = st.columns(2)
            with col1:
                with st.container(border=True):
                    st.metric("📅 Updated", summary['timestamp'][:10])
                with st.container(border=True):
                    st.metric("⛓️ Chains", f"{summary['chains_count']:,}")
            with col2:
                with st.container(border=True):
                    st.metric("🔥 Protocols", f"{summary['defi_protocols_count']:,}")
                with st.container(border=True):
                    st.metric("📊 Avg/Chain", f"${summary['total_chains_tvl']/summary['chains_count']/1e6:.0f}M")
    
    def plot_historical_tvl_eras(self):
        """Plot historical DeFi TVL evolution with beautiful visual design"""
        st.header("🏛️ DeFi Evolution")
        
        try:
            with st.spinner("✨ Fetching historical TVL data from DefiLlama..."):
                # Fetch TVL data from DefiLlama
                url = "https://api.llama.fi/v2/historicalChainTvl"
                resp = requests.get(url, timeout=30)
                resp.raise_for_status()
                data = resp.json()
                
                df = pd.DataFrame(data)
                df["date"] = pd.to_datetime(df["date"], unit="s")
                
                # Define eras function with emojis
                def get_era(d):
                    if d < pd.Timestamp("2013-01-01"):
                        return "🌱 Origins"
                    elif d < pd.Timestamp("2016-01-01"):
                        return "🏗️ Foundation"
                    elif d < pd.Timestamp("2018-01-01"):
                        return "🧱 Building Blocks"
                    elif d < pd.Timestamp("2020-01-01"):
                        return "📈 Expansion"
                    elif d < pd.Timestamp("2022-01-01"):
                        return "🌞 DeFi Summer"
                    elif d < pd.Timestamp("2023-01-01"):
                        return "⚡ Shock Wave"
                    elif d < pd.Timestamp("2026-01-01"):
                        return "🚀 Maturation"
                    else:
                        return "🔮 Future"
                
                df["era"] = df["date"].apply(get_era)
                
                # Scale TVL to billions for readability
                df["tvl_billion"] = df["tvl"] / 1e9
                ymax = df["tvl_billion"].max()
                
                # Create figure with dark theme
                fig = go.Figure()
                
                # Enhanced gradient colors for eras
                colors = {
                    "🌱 Origins": "rgba(156, 163, 175, 0.2)",  # Gray - early days
                    "🏗️ Foundation": "rgba(59, 130, 246, 0.2)",  # Blue - building
                    "🧱 Building Blocks": "rgba(34, 197, 94, 0.2)",  # Green - growth
                    "📈 Expansion": "rgba(249, 115, 22, 0.2)",  # Orange - expansion
                    "🌞 DeFi Summer": "rgba(239, 68, 68, 0.2)",  # Red - heat
                    "⚡ Shock Wave": "rgba(147, 51, 234, 0.2)",  # Purple - shock
                    "🚀 Maturation": "rgba(6, 182, 212, 0.2)",  # Cyan - modern
                    "🔮 Future": "rgba(163, 163, 163, 0.2)",  # Gray - unknown
                }
                
                # Border colors for era regions
                border_colors = {
                    "🌱 Origins": "rgba(156, 163, 175, 0.6)",
                    "🏗️ Foundation": "rgba(59, 130, 246, 0.6)", 
                    "🧱 Building Blocks": "rgba(34, 197, 94, 0.6)",
                    "📈 Expansion": "rgba(249, 115, 22, 0.6)",
                    "🌞 DeFi Summer": "rgba(239, 68, 68, 0.6)",
                    "⚡ Shock Wave": "rgba(147, 51, 234, 0.6)",
                    "🚀 Maturation": "rgba(6, 182, 212, 0.6)",
                    "🔮 Future": "rgba(163, 163, 163, 0.6)",
                }
                
                eras = df.groupby("era")["date"].agg(["min", "max"]).reset_index()
                
                # Add enhanced shaded bands with borders
                for _, row in eras.iterrows():
                    era = row["era"]
                    fig.add_shape(
                        type="rect",
                        x0=row["min"], x1=row["max"],
                        y0=0, y1=ymax * 1.1,
                        fillcolor=colors.get(era, "rgba(200,200,200,0.2)"),
                        line=dict(
                            color=border_colors.get(era, "rgba(200,200,200,0.6)"),
                            width=2,
                            dash="dot"
                        ),
                        layer="below"
                    )
                    
                    # Enhanced era labels with dark theme styling
                    midpoint = row["min"] + (row["max"] - row["min"]) / 2
                    fig.add_annotation(
                        x=midpoint,
                        y=ymax * 1.02,
                        text=f"<b>{era}</b>",
                        showarrow=False,
                        font=dict(
                            size=14,
                            color="#fafafa",
                            family="Inter"
                        ),
                        align="center",
                        bgcolor="rgba(30, 30, 46, 0.9)",
                        bordercolor=border_colors.get(era, "rgba(102, 126, 234, 0.6)"),
                        borderwidth=2,
                        borderpad=8,
                        ax=0,
                        ay=0
                    )
                
                # Add multiple TVL visualizations
                # Main TVL line with gradient
                fig.add_trace(go.Scatter(
                    x=df["date"],
                    y=df["tvl_billion"],
                    mode="lines",
                    name="Total Value Locked",
                    line=dict(
                        color="#667eea",
                        width=4,
                        shape="spline",
                        smoothing=0.3
                    ),
                    fill="tonexty",
                    fillcolor="rgba(102, 126, 234, 0.1)",
                    hovertemplate="<b>%{x}</b><br>" +
                                  "TVL: $%{y:.1f}B<br>" +
                                  "<extra></extra>"
                ))
                
                # Add shadow line for depth effect
                fig.add_trace(go.Scatter(
                    x=df["date"],
                    y=df["tvl_billion"] * 0.95,
                    mode="lines",
                    line=dict(
                        color="rgba(102, 126, 234, 0.3)",
                        width=6
                    ),
                    showlegend=False,
                    hoverinfo="skip"
                ))
                
                # Add key milestone markers
                milestones = [
                    ("2017-06-01", "🏦 First DeFi", "MakerDAO launches"),
                    ("2020-06-01", "🌊 Yield Farming", "COMP token launch"),
                    ("2021-05-01", "📈 Peak Bull", "ATH TVL reached"),
                    ("2022-05-01", "💥 UST Collapse", "Terra ecosystem fails"),
                    ("2024-01-01", "🔄 Recovery", "Market stabilization")
                ]
                
                for date_str, title, desc in milestones:
                    milestone_date = pd.Timestamp(date_str)
                    if milestone_date >= df["date"].min() and milestone_date <= df["date"].max():
                        # Find nearest TVL value
                        idx = df.loc[(df["date"] - milestone_date).abs().idxmin()]
                        tvl_val = idx["tvl_billion"]
                        
                        fig.add_trace(go.Scatter(
                            x=[milestone_date],
                            y=[tvl_val],
                            mode="markers",
                            marker=dict(
                                size=15,
                                color="#f59e0b",
                                symbol="circle",
                                line=dict(color="#ffffff", width=2)
                            ),
                            name=title,
                            showlegend=False,
                            hovertemplate=f"<b>{title}</b><br>" +
                                          f"{desc}<br>" +
                                          f"TVL: ${tvl_val:.1f}B<br>" +
                                          "<extra></extra>"
                        ))
                
                # Enhanced layout with dark styling
                fig.update_layout(
                    title={
                        'text': "🏛️ <b>The Evolution of DeFi (TVL)</b>",
                        'x': 0.5,
                        'xanchor': 'center',
                        'font': {'size': 24, 'family': 'Inter', 'color': '#fafafa'}
                    },
                    xaxis=dict(
                        title=dict(
                            text="<b>Timeline</b>",
                            font=dict(size=16, family="Inter", color="#e0e0e0")
                        ),
                        tickfont=dict(size=12, family="Inter", color="#b0b0b0"),
                        gridcolor="rgba(255, 255, 255, 0.1)",
                        showgrid=True,
                        zeroline=False
                    ),
                    yaxis=dict(
                        title=dict(
                            text="<b>Total Value Locked (Billions USD)</b>",
                            font=dict(size=16, family="Inter", color="#e0e0e0")
                        ),
                        tickfont=dict(size=12, family="Inter", color="#b0b0b0"),
                        gridcolor="rgba(255, 255, 255, 0.1)",
                        showgrid=True,
                        zeroline=False,
                        range=[0, ymax * 1.15]
                    ),
                    hovermode="x unified",
                    template="plotly_dark",
                    height=700,
                    plot_bgcolor="rgba(14, 17, 23, 0.95)",
                    paper_bgcolor="rgba(14, 17, 23, 0.95)",
                    legend=dict(
                        orientation="h",
                        yanchor="bottom",
                        y=1.08,
                        xanchor="right",
                        x=1,
                        font=dict(size=12, family="Inter", color="#e0e0e0"),
                        bgcolor="rgba(30, 30, 46, 0.9)",
                        bordercolor="rgba(102, 126, 234, 0.5)",
                        borderwidth=1
                    ),
                    margin=dict(l=80, r=80, t=120, b=80),
                    font=dict(family="Inter", size=12, color="#fafafa")
                )
                
                # Add custom range slider with dark theme
                fig.update_layout(
                    xaxis=dict(
                        rangeslider=dict(
                            visible=True,
                            bgcolor="rgba(30, 30, 46, 0.8)",
                            bordercolor="rgba(102, 126, 234, 0.5)",
                            borderwidth=1,
                            thickness=0.05
                        ),
                        type="date"
                    )
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Enhanced era descriptions with beautiful styling
                with st.expander("📚 Era Descriptions & Milestones", expanded=False):
                    era_descriptions = {
                        "🌱 Origins": {
                            "period": "Pre-2013",
                            "description": "Early cryptocurrency experiments and blockchain foundations",
                            "key_events": ["Bitcoin whitepaper", "First exchanges", "Mining begins"]
                        },
                        "🏗️ Foundation": {
                            "period": "2013-2016", 
                            "description": "Bitcoin mainstream adoption and smart contract development",
                            "key_events": ["Ethereum launch", "First ICOs", "Smart contracts"]
                        },
                        "🧱 Building Blocks": {
                            "period": "2016-2018",
                            "description": "Ethereum ecosystem growth and first DeFi protocols",
                            "key_events": ["MakerDAO", "First DEXs", "ERC-20 tokens"]
                        },
                        "📈 Expansion": {
                            "period": "2018-2019",
                            "description": "Infrastructure development and protocol standardization",
                            "key_events": ["Compound", "Uniswap V1", "DeFi composability"]
                        },
                        "🌞 DeFi Summer": {
                            "period": "2020-2021",
                            "description": "Explosive growth, yield farming, and mainstream adoption",
                            "key_events": ["Yield farming", "TVL explosion", "NFT boom"]
                        },
                        "⚡ Shock Wave": {
                            "period": "2022",
                            "description": "Market correction, protocol failures, and consolidation",
                            "key_events": ["Terra collapse", "FTX bankruptcy", "Bear market"]
                        },
                        "🚀 Maturation": {
                            "period": "2023-2025",
                            "description": "Regulatory clarity, institutional adoption, and stability",
                            "key_events": ["ETH staking", "L2 scaling", "Real-world assets"]
                        }
                    }
                    
                    # Create a beautiful grid layout for era descriptions
                    for era, details in era_descriptions.items():
                        st.markdown(f"""
                        <div style="
                            background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
                            border-left: 4px solid #667eea;
                            border-radius: 8px;
                            padding: 16px;
                            margin: 12px 0;
                            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                        ">
                            <h4 style="margin: 0 0 8px 0; color: #1f2937;">
                                {era} <span style="color: #6b7280; font-weight: normal;">({details['period']})</span>
                            </h4>
                            <p style="margin: 8px 0; color: #374151; line-height: 1.5;">
                                {details['description']}
                            </p>
                            <div style="color: #6b7280; font-size: 0.9em; margin-top: 8px;">
                                <strong>Key Events:</strong> {' • '.join(details['key_events'])}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                
                # Enhanced current TVL metrics with trend analysis
                if not df.empty:
                    latest_data = df.iloc[-1]
                    previous_data = df.iloc[-30] if len(df) >= 30 else df.iloc[0]  # 30 days ago or start
                    
                    # Calculate trend
                    tvl_change = latest_data['tvl_billion'] - previous_data['tvl_billion']
                    tvl_change_pct = (tvl_change / previous_data['tvl_billion']) * 100 if previous_data['tvl_billion'] > 0 else 0
                    
                    # Peak TVL
                    peak_tvl = df['tvl_billion'].max()
                    peak_date = df.loc[df['tvl_billion'].idxmax(), 'date']
                    
                    st.markdown("---")
                    st.subheader("📊 Current State of DeFi")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        with st.container(border=True):
                            st.metric(
                                "💰 Current TVL", 
                                f"${latest_data['tvl_billion']:.1f}B",
                                delta=f"{tvl_change:+.1f}B ({tvl_change_pct:+.1f}%)",
                                help="Total Value Locked across all DeFi protocols"
                            )
                    
                    with col2:
                        with st.container(border=True):
                            st.metric(
                                "📅 Last Updated", 
                                latest_data['date'].strftime("%b %d, %Y"),
                                help="Latest data point from DefiLlama"
                            )
                    
                    with col3:
                        with st.container(border=True):
                            st.metric(
                                "🏔️ All-Time High", 
                                f"${peak_tvl:.1f}B",
                                delta=f"{((latest_data['tvl_billion'] / peak_tvl) - 1) * 100:.1f}% from peak",
                                help=f"Peak reached on {peak_date.strftime('%b %d, %Y')}"
                            )
                    
                    with col4:
                        current_era = latest_data['era']
                        with st.container(border=True):
                            st.metric(
                                "🏛️ Current Era", 
                                current_era.split(' ', 1)[1] if ' ' in current_era else current_era,
                                help="Current phase of DeFi development"
                            )
                
        except requests.exceptions.RequestException as e:
            st.error(f"🌐 API Error: {str(e)}")
        except Exception as e:
            st.error(f"⚠️ Processing Error: {str(e)}")
    
    def run_dashboard(self):
        """Main dashboard interface"""
        # Load custom CSS
        load_custom_css()
        
        # Initialize session state for active button
        if 'active_section' not in st.session_state:
            st.session_state.active_section = 'historical'
        
        # Header
        st.title("🚀 DeFi Analytics")
        
        # Load data
        if not self.data_loaded:
            with st.spinner("⚡ Loading data..."):
                if not self.load_data():
                    st.stop()
        
        # Show overview metrics
        st.markdown("### 📊 Key Metrics")
        self.display_overview_metrics()
        
        # Navigation buttons
        st.markdown("### 🎯 Explore Analytics")
        
        # Create columns for button layout
        col1, col2, col3, col4, col5 = st.columns(5)
        
        # Button styling logic
        def get_button_key(section):
            return f"btn_{section}"
        
        with col1:
            show_historical = st.button("🏛️\nDeFi Eras", 
                                      use_container_width=True, 
                                      key=get_button_key('historical'),
                                      type="primary" if st.session_state.active_section == 'historical' else "secondary")
        
        with col2:
            show_adoption = st.button("📈\nAdoption", 
                                    use_container_width=True, 
                                    key=get_button_key('adoption'),
                                    type="primary" if st.session_state.active_section == 'adoption' else "secondary")
        
        with col3:
            show_distribution = st.button("🏆\nDistribution", 
                                        use_container_width=True, 
                                        key=get_button_key('distribution'),
                                        type="primary" if st.session_state.active_section == 'distribution' else "secondary")
        
        with col4:
            show_summary = st.button("💰\nTVL Summary", 
                                   use_container_width=True, 
                                   key=get_button_key('summary'),
                                   type="primary" if st.session_state.active_section == 'summary' else "secondary")
        
        with col5:
            show_all = st.button("📋\nShow All", 
                               use_container_width=True, 
                               key=get_button_key('all'),
                               type="primary" if st.session_state.active_section == 'all' else "secondary")
        
        # Update active section based on button clicks
        if show_historical:
            st.session_state.active_section = 'historical'
        elif show_adoption:
            st.session_state.active_section = 'adoption'
        elif show_distribution:
            st.session_state.active_section = 'distribution'
        elif show_summary:
            st.session_state.active_section = 'summary'
        elif show_all:
            st.session_state.active_section = 'all'
        
        # Display charts based on active section
        st.markdown("---")
        
        if st.session_state.active_section == 'all':
            self.plot_historical_tvl_eras()
            st.markdown("---")
            self.plot_monthly_adoption()
            st.markdown("---")
            self.plot_current_tvl_share()
            st.markdown("---")
            self.plot_total_tvl()
        elif st.session_state.active_section == 'adoption':
            self.plot_monthly_adoption()
        elif st.session_state.active_section == 'distribution':
            self.plot_current_tvl_share()
        elif st.session_state.active_section == 'summary':
            self.plot_total_tvl()
        else:  # default to historical
            self.plot_historical_tvl_eras()
        
        # Minimal footer
        st.markdown("---")
        st.markdown("*Powered by DefiLlama API • Built with ❤️*", unsafe_allow_html=True)

# Main execution
def main():
    """Main function to run the dashboard"""
    dashboard = DeFiDashboard()
    dashboard.run_dashboard()

if __name__ == "__main__":
    main()
