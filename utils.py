import pandas as pd
import numpy as np
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots

def load_data(uploaded_file):
    """Load and preprocess the Aadhaar enrolment dataset"""
    try:
        df = pd.read_csv(uploaded_file)
        
        # Standardize column names (case-insensitive)
        df.columns = df.columns.str.strip().str.lower()
        
        # Try to identify date column
        date_cols = [col for col in df.columns if 'date' in col or 'time' in col]
        if date_cols:
            df[date_cols[0]] = pd.to_datetime(df[date_cols[0]], errors='coerce')
        
        # Try to identify age group columns
        age_cols = []
        for col in df.columns:
            if any(age_term in col for age_term in ['0-5', '5-17', '18', 'age']):
                age_cols.append(col)
        
        # Try to identify enrolment count columns
        count_cols = [col for col in df.columns if any(term in col for term in ['count', 'enrol', 'number', 'total'])]
        
        return df, date_cols, age_cols, count_cols
    except Exception as e:
        return None, [], [], []

def get_summary_stats(df, date_cols, age_cols, count_cols):
    """Calculate summary statistics"""
    stats = {}
    
    if df is None or df.empty:
        return stats
    
    stats['total_records'] = len(df)
    stats['date_range'] = None
    stats['states'] = []
    stats['districts'] = []
    
    if date_cols:
        date_col = date_cols[0]
        if date_col in df.columns:
            dates = pd.to_datetime(df[date_col], errors='coerce').dropna()
            if not dates.empty:
                stats['date_range'] = (dates.min(), dates.max())
    
    if 'state' in df.columns:
        stats['states'] = df['state'].dropna().unique().tolist()
        stats['num_states'] = len(stats['states'])
    
    if 'district' in df.columns:
        stats['districts'] = df['district'].dropna().unique().tolist()
        stats['num_districts'] = len(stats['districts'])
    
    # Calculate totals for age groups if available
    if age_cols and count_cols:
        for age_col in age_cols:
            if age_col in df.columns:
                stats[f'{age_col}_total'] = df[age_col].sum() if df[age_col].dtype in ['int64', 'float64'] else 0
    
    return stats

def create_trend_chart(df, date_col, value_col, title="Enrolment Trend Over Time"):
    """Create a time series trend chart"""
    if df is None or df.empty or not date_col or date_col not in df.columns:
        return None
    
    df_copy = df.copy()
    df_copy[date_col] = pd.to_datetime(df_copy[date_col], errors='coerce')
    df_copy = df_copy.dropna(subset=[date_col])
    
    if value_col not in df_copy.columns:
        # Try to find numeric columns
        numeric_cols = df_copy.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            value_col = numeric_cols[0]
        else:
            return None
    
    # Group by month (use period then convert to timestamp at month start)
    df_grouped = df_copy.groupby(df_copy[date_col].dt.to_period('M')).agg({
        value_col: 'sum'
    }).reset_index()
    # Convert Period to Timestamp at start of month for proper time axis
    try:
        df_grouped[date_col] = df_grouped[date_col].dt.to_timestamp()
    except Exception:
        # Fallback: convert string to datetime
        df_grouped[date_col] = pd.to_datetime(df_grouped[date_col].astype(str))
    
    fig = px.line(
        df_grouped,
        x=date_col,
        y=value_col,
        title=title,
        markers=True,
        color_discrete_sequence=['#667eea']
    )
    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=8),
        hovertemplate='<b>%{x}</b><br>Enrolments: %{y:,.0f}<extra></extra>'
    )
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Enrolment Count",
        hovermode='x unified',
        template='plotly_white',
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
        height=500
    )
    return fig

def create_state_comparison_vertical(df, value_col, top_n=20):
    """Create vertical bar chart for state comparison"""
    if df is None or df.empty or 'state' not in df.columns:
        return None
    
    if value_col not in df.columns:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            value_col = numeric_cols[0]
        else:
            return None
    
    state_data = df.groupby('state')[value_col].sum().sort_values(ascending=False).head(top_n)
    
    fig = px.bar(
        x=state_data.index,
        y=state_data.values,
        title=f"Top {top_n} States by Enrolment",
        labels={'x': 'State', 'y': 'Total Enrolments'},
        color=state_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>%{x}</b><br>Enrolments: %{y:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            tickangle=-45,
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=50, r=20, t=50, b=100)
    )
    return fig

def create_state_comparison_horizontal(df, value_col, top_n=20):
    """Create horizontal bar chart for state comparison"""
    if df is None or df.empty or 'state' not in df.columns:
        return None
    
    if value_col not in df.columns:
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            value_col = numeric_cols[0]
        else:
            return None
    
    state_data = df.groupby('state')[value_col].sum().sort_values(ascending=False).head(top_n)
    
    fig = px.bar(
        x=state_data.values,
        y=state_data.index,
        orientation='h',
        title=f"Top {top_n} States by Enrolment",
        labels={'x': 'Total Enrolments', 'y': 'State'},
        color=state_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>%{y}</b><br>Enrolments: %{x:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=100, r=50, t=50, b=50)
    )
    return fig

def create_age_group_chart(df, age_cols):
    """Create age group distribution chart"""
    if df is None or df.empty or not age_cols:
        return None
    
    age_totals = {}
    for col in age_cols:
        if col in df.columns and df[col].dtype in ['int64', 'float64']:
            age_totals[col] = df[col].sum()
    
    if not age_totals:
        return None
    
    # Professional color palette
    colors = ['#667eea', '#764ba2', '#f093fb', '#4facfe', '#00f2fe', '#43e97b']
    
    fig = px.pie(
        values=list(age_totals.values()),
        names=list(age_totals.keys()),
        title="Enrolment Distribution by Age Group",
        color_discrete_sequence=colors[:len(age_totals)]
    )
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Count: %{value:,.0f}<br>Percentage: %{percent}<extra></extra>',
        marker=dict(line=dict(color='white', width=2))
    )
    fig.update_layout(
        template='plotly_white',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Inter, sans-serif", size=12),
        title_font=dict(size=20, color='#1a202c'),
        height=500,
        showlegend=True,
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="left", x=1.1)
    )
    return fig

def create_district_comparison_vertical(df, value_col, state_filter=None, top_n=20):
    """Create vertical bar chart for district comparison"""
    if df is None or df.empty or 'district' not in df.columns:
        return None
    
    df_filtered = df.copy()
    if state_filter and 'state' in df.columns:
        df_filtered = df_filtered[df_filtered['state'] == state_filter]
    
    if value_col not in df_filtered.columns:
        numeric_cols = df_filtered.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            value_col = numeric_cols[0]
        else:
            return None
    
    district_data = df_filtered.groupby('district')[value_col].sum().sort_values(ascending=False).head(top_n)
    
    fig = px.bar(
        x=district_data.index,
        y=district_data.values,
        title=f"Top {top_n} Districts" + (f" ({state_filter})" if state_filter else ""),
        labels={'x': 'District', 'y': 'Total Enrolments'},
        color=district_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>%{x}</b><br>Enrolments: %{y:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            tickangle=-45,
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=50, r=20, t=50, b=120)
    )
    return fig

def create_district_comparison_horizontal(df, value_col, state_filter=None, top_n=20):
    """Create horizontal bar chart for district comparison"""
    if df is None or df.empty or 'district' not in df.columns:
        return None
    
    df_filtered = df.copy()
    if state_filter and 'state' in df.columns:
        df_filtered = df_filtered[df_filtered['state'] == state_filter]
    
    if value_col not in df_filtered.columns:
        numeric_cols = df_filtered.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            value_col = numeric_cols[0]
        else:
            return None
    
    district_data = df_filtered.groupby('district')[value_col].sum().sort_values(ascending=False).head(top_n)
    
    fig = px.bar(
        x=district_data.values,
        y=district_data.index,
        orientation='h',
        title=f"Top {top_n} Districts" + (f" ({state_filter})" if state_filter else ""),
        labels={'x': 'Total Enrolments', 'y': 'District'},
        color=district_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>%{y}</b><br>Enrolments: %{x:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=120, r=50, t=50, b=50)
    )
    return fig

def create_pin_comparison_vertical(pin_data, top_n=20):
    """Create vertical bar chart for PIN code comparison"""
    if pin_data is None or len(pin_data) == 0:
        return None
    
    fig = px.bar(
        x=pin_data.index.astype(str),
        y=pin_data.values,
        title=f"Top {top_n} PIN Codes by Enrolment",
        labels={'x': 'PIN Code', 'y': 'Total Enrolments'},
        color=pin_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>PIN: %{x}</b><br>Enrolments: %{y:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            tickangle=-45,
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=50, r=20, t=50, b=100)
    )
    return fig

def create_pin_comparison_horizontal(pin_data, top_n=20):
    """Create horizontal bar chart for PIN code comparison"""
    if pin_data is None or len(pin_data) == 0:
        return None
    
    fig = px.bar(
        x=pin_data.values,
        y=pin_data.index.astype(str),
        orientation='h',
        title=f"Top {top_n} PIN Codes by Enrolment",
        labels={'x': 'Total Enrolments', 'y': 'PIN Code'},
        color=pin_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>PIN: %{y}</b><br>Enrolments: %{x:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=80, r=50, t=50, b=50)
    )
    return fig

def create_pin_comparison_vertical(pin_data, top_n=20):
    """Create vertical bar chart for PIN code comparison"""
    if pin_data is None or len(pin_data) == 0:
        return None
    
    fig = px.bar(
        x=pin_data.index.astype(str),
        y=pin_data.values,
        title=f"Top {top_n} PIN Codes by Enrolment",
        labels={'x': 'PIN Code', 'y': 'Total Enrolments'},
        color=pin_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>PIN: %{x}</b><br>Enrolments: %{y:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            tickangle=-45,
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=50, r=20, t=50, b=100)
    )
    return fig

def create_pin_comparison_horizontal(pin_data, top_n=20):
    """Create horizontal bar chart for PIN code comparison"""
    if pin_data is None or len(pin_data) == 0:
        return None
    
    fig = px.bar(
        x=pin_data.values,
        y=pin_data.index.astype(str),
        orientation='h',
        title=f"Top {top_n} PIN Codes by Enrolment",
        labels={'x': 'Total Enrolments', 'y': 'PIN Code'},
        color=pin_data.values,
        color_continuous_scale=['#1E88E5', '#1976D2', '#1565C0']
    )
    fig.update_traces(
        hovertemplate='<b>PIN: %{y}</b><br>Enrolments: %{x:,.0f}<extra></extra>',
        marker_line_color='white',
        marker_line_width=1
    )
    fig.update_layout(
        template='plotly_white',
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family="Roboto, sans-serif", size=11),
        title_font=dict(size=16, color='#1F2937'),
        xaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='Total Enrolments',
            tickfont=dict(color='#000000', size=11)
        ),
        yaxis=dict(
            gridcolor='rgba(0,0,0,0.1)',
            title_font=dict(size=12),
            title='',
            tickfont=dict(color='#000000', size=11)
        ),
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(l=80, r=50, t=50, b=50)
    )
    return fig

def generate_insights(df, date_cols, age_cols, count_cols):
    """Generate key insights from the data"""
    insights = []
    
    if df is None or df.empty:
        insights.append("⚠️ No data available for analysis.")
        return insights
    
    # Insight 1: Total records
    insights.append(f"📊 **Total Records**: {len(df):,} enrolment records in the dataset")
    
    # Insight 2: Geographic coverage
    if 'state' in df.columns:
        num_states = df['state'].nunique()
        insights.append(f"🗺️ **Geographic Coverage**: Data spans {num_states} states/UTs")
        
        if num_states > 0:
            top_state = df.groupby('state').size().idxmax()
            insights.append(f"📍 **Highest Activity State**: {top_state}")
    
    if 'district' in df.columns:
        num_districts = df['district'].nunique()
        insights.append(f"🏘️ **District Coverage**: {num_districts} districts represented")
    
    # Insight 3: Time range
    if date_cols and date_cols[0] in df.columns:
        dates = pd.to_datetime(df[date_cols[0]], errors='coerce').dropna()
        if not dates.empty:
            date_range = (dates.max() - dates.min()).days
            insights.append(f"📅 **Time Period**: {date_range} days of data (from {dates.min().strftime('%Y-%m-%d')} to {dates.max().strftime('%Y-%m-%d')})")
    
    # Insight 4: Age group analysis
    if age_cols:
        age_insights = []
        for age_col in age_cols:
            if age_col in df.columns and df[age_col].dtype in ['int64', 'float64']:
                total = df[age_col].sum()
                age_insights.append(f"{age_col}: {total:,.0f}")
        if age_insights:
            insights.append(f"👥 **Age Group Totals**: {', '.join(age_insights)}")
    
    # Insight 5: Growth trend
    if date_cols and date_cols[0] in df.columns:
        dates = pd.to_datetime(df[date_cols[0]], errors='coerce')
        df_with_dates = df.copy()
        df_with_dates['_date'] = dates
        df_with_dates = df_with_dates.dropna(subset=['_date'])
        
        if len(df_with_dates) > 1:
            df_with_dates['_month'] = df_with_dates['_date'].dt.to_period('M')
            monthly_counts = df_with_dates.groupby('_month').size()
            if len(monthly_counts) > 1:
                growth = ((monthly_counts.iloc[-1] - monthly_counts.iloc[0]) / monthly_counts.iloc[0]) * 100
                insights.append(f"📈 **Growth Trend**: {growth:+.1f}% change from first to last month")
    
    return insights
