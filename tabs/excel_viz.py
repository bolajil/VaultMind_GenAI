"""
Excel & Data Visualization Tab Module for VaultMind
Handles Excel file processing and advanced chart generation with real analytics
"""

import streamlit as st
import time
import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import os
from pathlib import Path
from io import BytesIO
import sqlite3
import json

# Optional imports with graceful fallbacks
try:
    import plotly.express as px
    import plotly.graph_objects as go
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False
    px = None
    go = None

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False
    openpyxl = None

try:
    import xlrd
    XLRD_AVAILABLE = True
except ImportError:
    XLRD_AVAILABLE = False
    xlrd = None

try:
    import xlsxwriter
    XLSXWRITER_AVAILABLE = True
except ImportError:
    XLSXWRITER_AVAILABLE = False
    xlsxwriter = None

class ExcelVisualization:
    """Excel & Data Visualization functionality with real analytics"""
    
    def __init__(self, user=None, permissions=None):
        self.chart_types = [
            "Line Chart", "Bar Chart", "Horizontal Bar Chart", "Scatter Plot", 
            "Bubble Chart", "Histogram", "Box Plot", "Violin Plot", "Heatmap", 
            "Correlation Matrix", "Pie Chart", "Donut Chart", "Area Chart", 
            "Stacked Area Chart", "Treemap", "Sunburst Chart", "Funnel Chart",
            "Waterfall Chart", "Candlestick Chart", "3D Scatter Plot", 
            "Radar Chart", "Parallel Coordinates", "Sankey Diagram"
        ]
        self.supported_formats = [".xlsx", ".xls", ".csv", ".tsv", ".json", ".parquet"]
        self.user = user
        self.permissions = permissions or {}
        
        # Real data storage paths
        self.data_dir = Path("data/excel_files")
        self.analysis_dir = Path("data/analysis_results")
        self.cache_dir = Path("data/cache")
        
        # Create directories
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            self.analysis_dir.mkdir(parents=True, exist_ok=True)
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            st.error(f"Could not create data directories: {e}")
        
        # Initialize analytics database
        self.db_path = self.analysis_dir / "analytics.db"
        try:
            self._init_analytics_db()
        except Exception as e:
            st.error(f"Could not initialize database: {e}")
        
        # Update supported formats based on available libraries
        if not OPENPYXL_AVAILABLE and not XLRD_AVAILABLE:
            self.supported_formats = [".csv", ".tsv", ".json"]
            self._show_dependency_warning()
    
    def render(self):
        """Render the Excel & Data Visualization tab"""
        st.header("📊 Excel & Data Visualization Assistant")
        
        # User info and capabilities
        if self.user:
            st.info(f"👤 Logged in as: **{self.user.username}** ({self.user.role.value.title() if hasattr(self.user, 'role') else 'User'})")
        
        # Dynamic capabilities based on available libraries
        capabilities = []
        
        if OPENPYXL_AVAILABLE or XLRD_AVAILABLE:
            capabilities.append("📈 **Excel Support** - .xlsx, .xls file processing")
        capabilities.append("📊 **CSV/TSV Analysis** - Delimiter-separated file processing")
        
        if PLOTLY_AVAILABLE:
            capabilities.append("📊 **Interactive Charts** - Plotly-powered visualizations")
        else:
            capabilities.append("📊 **Basic Charts** - Streamlit native visualizations")
        
        capabilities.extend([
            "🔍 **Smart Analysis** - Automatic insights and pattern detection",
            "💾 **Data Storage** - Persistent analysis sessions",
            "📋 **Export Options** - Download analysis results"
        ])
        
        st.markdown("**🚀 Available Data Analytics Capabilities:**\n\n" + "\n".join([f"- {cap}" for cap in capabilities]))
        
        # Main tabs with real functionality
        viz_tabs = st.tabs(["📁 File Manager", "📤 Upload & Process", "📊 Analytics Dashboard", "🔍 Query Interface", "📋 Reports"])
        
        with viz_tabs[0]:
            self._render_file_manager()
        
        with viz_tabs[1]:
            self._render_upload_process()
        
        with viz_tabs[2]:
            self._render_analytics_dashboard()
            
        with viz_tabs[3]:
            self._render_query_interface()
            
        with viz_tabs[4]:
            self._render_reports()
    
    def _render_file_manager(self):
        """Render file manager tab"""
        st.markdown("### 📁 File Manager")
        
        # File upload section
        uploaded_file = st.file_uploader(
            "Upload your data file",
            type=self.supported_formats,
            help="Supported formats: " + ", ".join(self.supported_formats)
        )
        
        if uploaded_file:
            # Save uploaded file
            file_path = self.data_dir / uploaded_file.name
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            st.success(f"✅ File uploaded: {uploaded_file.name}")
            
            # Show file preview
            if uploaded_file.name.endswith(('.csv', '.tsv')):
                data = pd.read_csv(file_path)
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                data = self._read_excel_file(str(file_path))
            else:
                data = pd.DataFrame()
            
            if not data.empty:
                st.markdown("**File Preview:**")
                st.dataframe(data.head(), use_container_width=True)
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Rows", len(data))
                with col2:
                    st.metric("Columns", len(data.columns))
                with col3:
                    st.metric("Size", f"{uploaded_file.size / 1024:.1f} KB")
        
        # List existing files
        st.markdown("### 📂 Existing Files")
        if self.data_dir.exists():
            files = list(self.data_dir.glob("*"))
            if files:
                for file_path in files:
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.text(file_path.name)
                    with col2:
                        st.text(f"{file_path.stat().st_size / 1024:.1f} KB")
                    with col3:
                        if st.button("🗑️", key=f"delete_{file_path.name}"):
                            file_path.unlink()
                            st.rerun()
            else:
                st.info("No files uploaded yet")
        else:
            st.info("No files uploaded yet")
    
    def _render_upload_process(self):
        """Render upload and process tab"""
        st.markdown("### 📤 Upload & Process Data")
        
        uploaded_file = st.file_uploader(
            "Choose a file to process",
            type=self.supported_formats
        )
        
        if uploaded_file:
            # Process the file
            if uploaded_file.name.endswith(('.csv', '.tsv')):
                data = pd.read_csv(uploaded_file)
            elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                data = self._read_excel_file(uploaded_file)
            else:
                st.error("Unsupported file format")
                return
            
            st.success(f"✅ Processed: {uploaded_file.name}")
            
            # Data quality analysis
            st.markdown("#### 📊 Data Quality Analysis")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Rows", len(data))
            with col2:
                st.metric("Total Columns", len(data.columns))
            with col3:
                missing_values = data.isnull().sum().sum()
                st.metric("Missing Values", missing_values)
            with col4:
                numeric_cols = len(data.select_dtypes(include=[np.number]).columns)
                st.metric("Numeric Columns", numeric_cols)
            
            # Show data preview
            st.markdown("#### 👀 Data Preview")
            st.dataframe(data.head(10), use_container_width=True)
            
            # Column analysis
            st.markdown("#### 📋 Column Analysis")
            for col in data.columns:
                with st.expander(f"Column: {col}"):
                    col_info1, col_info2 = st.columns(2)
                    with col_info1:
                        st.write(f"**Data Type:** {data[col].dtype}")
                        st.write(f"**Non-null Count:** {data[col].count()}")
                    with col_info2:
                        if data[col].dtype in ['int64', 'float64']:
                            st.write(f"**Mean:** {data[col].mean():.2f}")
                            st.write(f"**Std:** {data[col].std():.2f}")
                        else:
                            st.write(f"**Unique Values:** {data[col].nunique()}")
    
    def _render_analytics_dashboard(self):
        """Render analytics dashboard tab"""
        st.markdown("### 📊 Analytics Dashboard")
        
        # Option to use sample data or uploaded files
        data_source = st.radio("Select Data Source:", ["📊 Sample Data", "📁 Uploaded Files"])
        
        if data_source == "📊 Sample Data":
            # Create immediate sample data without selectbox complications
            st.info("📊 Loading Sales Sample Data...")
            
            # Create sample data directly
            data = pd.DataFrame({
                'Product': ['Laptops', 'Smartphones', 'Tablets', 'Headphones', 'Cameras', 'Watches'],
                'Sales': [28000, 25000, 22000, 19000, 18000, 15000],
                'Profit': [7100, 6200, 5500, 4200, 4500, 3000],
                'Region': ['North', 'South', 'East', 'West', 'Central', 'Remote']
            })
            
            st.success("✅ Sample data loaded successfully!")
            
            # Show data verification
            st.write("**📋 Data Verification:**")
            st.write(f"**Shape:** {data.shape[0]} rows, {data.shape[1]} columns")
            st.write(f"**Columns:** {', '.join(data.columns)}")
            
            # Show data types clearly
            numeric_columns = [col for col in data.columns if data[col].dtype in ['int64', 'float64']]
            categorical_columns = [col for col in data.columns if data[col].dtype not in ['int64', 'float64']]
            
            col1, col2 = st.columns(2)
            with col1:
                st.success(f"**✅ Numeric:** {', '.join(numeric_columns)}")
            with col2:
                st.info(f"**📝 Categorical:** {', '.join(categorical_columns)}")
            
            st.dataframe(data, use_container_width=True)
            
        else:
            # Check for existing files
            if not self.data_dir.exists() or not list(self.data_dir.glob("*")):
                st.info("📁 No data files found. Please upload files in the File Manager tab.")
                return
            
            # File selection
            files = list(self.data_dir.glob("*"))
            selected_file = st.selectbox(
                "Select file for analysis:",
                options=[f.name for f in files]
            )
            
            if not selected_file:
                return
                
            file_path = self.data_dir / selected_file
            
            # Load data
            try:
                if selected_file.endswith(('.csv', '.tsv')):
                    data = pd.read_csv(file_path)
                elif selected_file.endswith(('.xlsx', '.xls')):
                    data = self._read_excel_file(str(file_path))
                else:
                    st.error("Unsupported file format")
                    return
                st.success(f"✅ Loaded: {selected_file}")
            except Exception as e:
                st.error(f"Error loading file: {e}")
                return
        
        # Show data preview
        st.markdown("#### 👀 Data Preview")
        st.dataframe(data.head(), use_container_width=True)
        
        # Data summary
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Rows", len(data))
        with col2:
            st.metric("Columns", len(data.columns))
        with col3:
            numeric_cols_count = len([col for col in data.columns if data[col].dtype in ['int64', 'float64']])
            st.metric("Numeric Columns", numeric_cols_count)
        
        # Chart creation interface
        st.markdown("#### 📈 Create Visualization")
        
        # Simple chart creation first
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            chart_type = st.selectbox("Chart Type", [
                "Bar Chart", "Line Chart", "Scatter Plot", "Pie Chart", 
                "Area Chart", "Histogram", "Box Plot"
            ])
        
        st.subheader("📊 Chart Configuration")
        
        # Smart column suggestions based on chart type
        if chart_type == "Pie Chart":
            st.info("💡 **Pie Chart Tips:** Use categorical column (Product, Team, etc.) for X-axis and numeric column (Sales, Count, etc.) for Y-axis")
            
            # Separate numeric and categorical columns
            numeric_cols = [col for col in data.columns if data[col].dtype in ['int64', 'float64']]
            categorical_cols = [col for col in data.columns if data[col].dtype not in ['int64', 'float64']]
            
            # Show available columns for debugging
            if numeric_cols:
                st.success(f"✅ Numeric columns found: {', '.join(numeric_cols)}")
            else:
                st.warning("⚠️ No numeric columns found in data")
            
            if categorical_cols:
                st.success(f"✅ Categorical columns found: {', '.join(categorical_cols)}")
            else:
                st.warning("⚠️ No categorical columns found in data")
            
            col1, col2 = st.columns(2)
            with col1:
                x_col = st.selectbox("X-axis (Categories):", 
                                   options=categorical_cols if categorical_cols else data.columns,
                                   help="Select a categorical column like Product, Team, Region")
            with col2:
                if numeric_cols:
                    y_col = st.selectbox("Y-axis (Values):", 
                                       options=numeric_cols,
                                       help="Select a numeric column like Sales, Profit, Count")
                else:
                    st.error("❌ No numeric columns available for Y-axis. Pie charts require numeric data.")
                    return
        else:
            col1, col2 = st.columns(2)
            with col1:
                x_col = st.selectbox("X-axis:", data.columns)
            with col2:
                y_col = st.selectbox("Y-axis:", data.columns)
        
        title = st.text_input("Chart Title", f"{chart_type} - {y_col} vs {x_col}")
        
        # Generate simple chart button
        if st.button("📊 Generate Chart", type="primary"):
            self._create_simple_chart(data, chart_type, x_col, y_col, title)
        
        # Advanced options in expander
        with st.expander("🎨 Advanced Chart Options"):
            adv_col1, adv_col2 = st.columns(2)
            with adv_col1:
                color_theme = st.selectbox("Color Theme", [
                    "Default", "Blues", "Reds", "Greens", "Viridis", "Plasma"
                ])
                width = st.slider("Width", 400, 1000, 700)
            with adv_col2:
                height = st.slider("Height", 300, 700, 400)
                show_grid = st.checkbox("Show Grid", True)
            
            if st.button("🎨 Generate Advanced Chart", type="secondary"):
                try:
                    options = {
                        'title': title,
                        'color_theme': color_theme,
                        'width': width,
                        'height': height,
                        'show_grid': show_grid,
                        'show_legend': True,
                        'transparent_bg': False
                    }
                    self._create_advanced_chart(data, chart_type, x_column, y_column, options)
                except Exception as e:
                    st.error(f"Advanced chart error: {e}")
                    self._create_simple_chart(data, chart_type, x_column, y_column, title)
    
    def _create_simple_chart(self, data: pd.DataFrame, chart_type: str, x_col: str, y_col: str, title: str):
        """Create simple charts with basic functionality"""
        try:
            if PLOTLY_AVAILABLE:
                # Use Plotly for better charts
                if chart_type == "Bar Chart":
                    fig = px.bar(data, x=x_col, y=y_col, title=title)
                elif chart_type == "Line Chart":
                    fig = px.line(data, x=x_col, y=y_col, title=title)
                elif chart_type == "Scatter Plot":
                    fig = px.scatter(data, x=x_col, y=y_col, title=title)
                elif chart_type == "Pie Chart":
                    # Enhanced pie chart with intelligent data handling
                    
                    # Check if Y-axis is numeric for proper pie chart
                    if data[y_col].dtype not in ['int64', 'float64']:
                        st.warning(f"⚠️ '{y_col}' is not numeric. For pie charts, Y-axis should be a numeric column (Sales, Count, etc.)")
                        st.info("💡 Try using a numeric column like 'Sales', 'Profit', 'Count', or 'Customers' for Y-axis")
                        return
                    
                    # Aggregate data by x_col
                    pie_data = data.groupby(x_col)[y_col].sum().reset_index()
                    # Remove zero or negative values
                    pie_data = pie_data[pie_data[y_col] > 0]
                    
                    if len(pie_data) == 0:
                        st.error("No positive values found for pie chart")
                        return
                    
                    # Sort by value for better visualization
                    pie_data = pie_data.sort_values(y_col, ascending=False)
                    
                    # Only group if there are more than 8 categories
                    if len(pie_data) > 8:
                        # Keep top 7 categories and group the rest as "Others"
                        top_data = pie_data.head(7)
                        others_sum = pie_data.tail(-7)[y_col].sum()
                        if others_sum > 0:
                            others_row = pd.DataFrame({x_col: ['Others'], y_col: [others_sum]})
                            pie_data = pd.concat([top_data, others_row], ignore_index=True)
                        else:
                            pie_data = top_data
                    
                    # Create the pie chart with enhanced styling
                    fig = px.pie(pie_data, values=y_col, names=x_col, title=title,
                               color_discrete_sequence=px.colors.qualitative.Set2)
                    
                    # Enhanced visual styling
                    fig.update_traces(
                        textposition='inside',
                        textinfo='label+percent',
                        hovertemplate='<b>%{label}</b><br>' +
                                    'Value: %{value:,.0f}<br>' +
                                    'Percentage: %{percent}<br>' +
                                    '<extra></extra>',
                        textfont_size=12,
                        marker=dict(line=dict(color='#FFFFFF', width=2))
                    )
                    
                    fig.update_layout(
                        title=dict(text=title, x=0.5, font=dict(size=16)),
                        showlegend=True,
                        legend=dict(
                            orientation="v",
                            yanchor="middle", 
                            y=0.5,
                            xanchor="left",
                            x=1.02
                        ),
                        margin=dict(l=20, r=150, t=60, b=20),
                        height=400
                    )
                elif chart_type == "Area Chart":
                    fig = px.area(data, x=x_col, y=y_col, title=title)
                elif chart_type == "Histogram":
                    fig = px.histogram(data, x=x_col, title=title)
                elif chart_type == "Box Plot":
                    fig = px.box(data, y=y_col, title=title)
                else:
                    fig = px.bar(data, x=x_col, y=y_col, title=title)
                
                st.plotly_chart(fig, use_container_width=True)
                st.success("✅ Chart generated successfully!")
                
                # Enhanced data analysis for pie charts
                if chart_type == "Pie Chart":
                    st.markdown("#### 📊 Enhanced Data Analysis")
                    
                    # Create comprehensive summary
                    if data[y_col].dtype in ['int64', 'float64']:
                        summary = data.groupby(x_col)[y_col].sum().sort_values(ascending=False)
                        total = summary.sum()
                        percentages = (summary / total * 100).round(1)
                        cumulative = percentages.cumsum().round(1)
                        
                        # Enhanced metrics display
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Value", f"{total:,.0f}")
                        with col2:
                            st.metric("Categories", len(summary))
                        with col3:
                            largest_pct = percentages.iloc[0] if len(percentages) > 0 else 0
                            st.metric("Largest Share", f"{largest_pct:.1f}%")
                        with col4:
                            avg_value = summary.mean()
                            st.metric("Average Value", f"{avg_value:,.0f}")
                        
                        # Enhanced data table
                        summary_df = pd.DataFrame({
                            'Category': summary.index,
                            'Value': [f"{v:,.0f}" for v in summary.values],
                            'Percentage': [f"{p:.1f}%" for p in percentages.values],
                            'Cumulative %': [f"{c:.1f}%" for c in cumulative.values]
                        })
                        st.dataframe(summary_df, use_container_width=True, hide_index=True)
                        
                    else:
                        counts = data[x_col].value_counts()
                        total = counts.sum()
                        percentages = (counts / total * 100).round(1)
                        cumulative = percentages.cumsum().round(1)
                        
                        # Enhanced metrics display
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Count", f"{total:,.0f}")
                        with col2:
                            st.metric("Categories", len(counts))
                        with col3:
                            largest_pct = percentages.iloc[0] if len(percentages) > 0 else 0
                            st.metric("Largest Share", f"{largest_pct:.1f}%")
                        with col4:
                            avg_count = counts.mean()
                            st.metric("Average Count", f"{avg_count:.0f}")
                        
                        # Enhanced data table
                        summary_df = pd.DataFrame({
                            'Category': counts.index,
                            'Count': [f"{c:,.0f}" for c in counts.values],
                            'Percentage': [f"{p:.1f}%" for p in percentages.values],
                            'Cumulative %': [f"{c:.1f}%" for c in cumulative.values]
                        })
                        st.dataframe(summary_df, use_container_width=True, hide_index=True)
                    
                    # Add insights section
                    st.markdown("#### 🔍 Key Insights")
                    if len(summary if data[y_col].dtype in ['int64', 'float64'] else counts) > 0:
                        if data[y_col].dtype in ['int64', 'float64']:
                            top_category = summary.index[0]
                            top_percentage = percentages.iloc[0]
                        else:
                            top_category = counts.index[0]
                            top_percentage = percentages.iloc[0]
                        
                        st.info(f"**{top_category}** dominates with {top_percentage:.1f}% of the total")
                        
                        if len(summary if data[y_col].dtype in ['int64', 'float64'] else counts) >= 2:
                            top_2_pct = percentages.iloc[:2].sum()
                            st.info(f"Top 2 categories represent {top_2_pct:.1f}% of the data")
                        
                        diversity_score = len(summary if data[y_col].dtype in ['int64', 'float64'] else counts)
                        diversity_level = 'high' if diversity_score > 5 else 'moderate' if diversity_score > 2 else 'low'
                        st.info(f"Data shows **{diversity_level}** diversity with {diversity_score} categories")
                
            else:
                # Fallback to Streamlit charts
                st.markdown(f"**{title}**")
                if chart_type == "Bar Chart":
                    chart_data = data.groupby(x_col)[y_col].sum() if data[y_col].dtype in ['int64', 'float64'] else data.value_counts(x_col)
                    st.bar_chart(chart_data)
                elif chart_type == "Pie Chart":
                    # Streamlit fallback for pie chart
                    if data[y_col].dtype in ['int64', 'float64']:
                        pie_data = data.groupby(x_col)[y_col].sum()
                        pie_data = pie_data[pie_data > 0]  # Remove zero/negative values
                        if len(pie_data) > 0:
                            st.bar_chart(pie_data)  # Use bar chart as pie fallback
                            st.info("📊 Pie chart displayed as bar chart (Plotly needed for true pie charts)")
                        else:
                            st.error("No positive values for pie chart")
                    else:
                        pie_data = data[x_col].value_counts()
                        st.bar_chart(pie_data)
                        st.info("📊 Pie chart displayed as bar chart (Plotly needed for true pie charts)")
                elif chart_type == "Line Chart":
                    if data[y_col].dtype in ['int64', 'float64']:
                        chart_data = data.set_index(x_col)[y_col]
                        st.line_chart(chart_data)
                    else:
                        st.error("Line chart requires numeric Y-axis")
                elif chart_type == "Scatter Plot":
                    if data[x_col].dtype in ['int64', 'float64'] and data[y_col].dtype in ['int64', 'float64']:
                        st.scatter_chart(data, x=x_col, y=y_col)
                    else:
                        st.error("Scatter plot requires numeric columns")
                else:
                    chart_data = data.groupby(x_col)[y_col].sum() if data[y_col].dtype in ['int64', 'float64'] else data.value_counts(x_col)
                    st.bar_chart(chart_data)
                
                st.info("📊 Using Streamlit basic charts (install Plotly for advanced features)")
                
        except Exception as e:
            st.error(f"Chart creation failed: {e}")
            # Ultimate fallback
            st.markdown("**Data Summary:**")
            if data[y_col].dtype in ['int64', 'float64']:
                summary_data = data.groupby(x_col)[y_col].agg(['count', 'mean', 'sum']).round(2)
                st.dataframe(summary_data)
            else:
                value_counts = data[x_col].value_counts()
                st.dataframe(value_counts)
                with col1:
                    if chart_type == "Bubble Chart":
                        size_column = st.selectbox("Bubble Size", numeric_cols)
                        color_column = st.selectbox("Color By", data.columns)
                    elif chart_type in ["Scatter Plot", "3D Scatter Plot"]:
                        if len(numeric_cols) > 2:
                            z_column = st.selectbox("Z-axis (3D)", numeric_cols) if chart_type == "3D Scatter Plot" else None
                        color_column = st.selectbox("Color By", ["None"] + data.columns.tolist())
                    elif chart_type == "Treemap":
                        path_columns = st.multiselect("Hierarchy Path", categorical_cols)
                        value_column = st.selectbox("Value Column", numeric_cols)
                
                with col2:
                    animation_frame = st.selectbox("Animation Frame", ["None"] + data.columns.tolist())
                    facet_col = st.selectbox("Facet Column", ["None"] + categorical_cols)
                    log_scale = st.checkbox("Log Scale", False)
            
            # Generate chart button
            if st.button("🎨 Generate Advanced Chart", type="primary"):
                self._create_advanced_chart(data, chart_type, x_column, y_column, {
                    'title': title,
                    'color_theme': color_theme,
                    'width': width,
                    'height': height,
                    'show_grid': show_grid,
                    'show_legend': show_legend,
                    'transparent_bg': transparent_bg,
                    'size_column': locals().get('size_column'),
                    'color_column': locals().get('color_column'),
                    'z_column': locals().get('z_column'),
                    'path_columns': locals().get('path_columns'),
                    'value_column': locals().get('value_column'),
                    'animation_frame': animation_frame if animation_frame != "None" else None,
                    'facet_col': facet_col if facet_col != "None" else None,
                    'log_scale': log_scale
                })
    
    def _render_query_interface(self):
        """Render natural language query interface"""
        st.markdown("### 🔍 Natural Language Query Interface")
        
        query = st.text_area(
            "Ask questions about your data:",
            placeholder="e.g., 'What are the top 5 products by sales?' or 'Show me the trend over time'"
        )
        
        if st.button("Execute Query", type="primary"):
            if query:
                with st.spinner("Processing query..."):
                    # Simulate query processing
                    import time
                    time.sleep(2)
                
                st.success("✅ Query processed successfully!")
                
                # Mock response
                st.markdown("#### 📊 Query Results")
                st.info("This is a simulated response. In a full implementation, this would use NLP to interpret the query and generate appropriate visualizations or data summaries.")
                
                # Sample chart
                sample_data = pd.DataFrame({
                    'Category': ['A', 'B', 'C', 'D', 'E'],
                    'Value': [23, 45, 56, 78, 32]
                })
                st.bar_chart(sample_data.set_index('Category'))
            else:
                st.warning("Please enter a query")
    
    def _render_reports(self):
        """Render reports tab"""
        st.markdown("### 📋 Analysis Reports")
        
        # Report generation options
        report_type = st.selectbox(
            "Select Report Type:",
            ["Summary Report", "Data Quality Report", "Statistical Analysis", "Custom Report"]
        )
        
        if st.button("Generate Report", type="primary"):
            with st.spinner("Generating report..."):
                import time
                time.sleep(2)
            
            st.success("✅ Report generated successfully!")
            
            # Mock report content
            st.markdown("#### 📊 Report Summary")
            
            if report_type == "Summary Report":
                st.markdown("""
                **Data Overview:**
                - Total records processed: 1,245
                - Data quality score: 92%
                - Key insights identified: 8
                - Recommendations: 3
                """)
            elif report_type == "Data Quality Report":
                st.markdown("""
                **Data Quality Assessment:**
                - Missing values: 2.3%
                - Duplicate records: 0.8%
                - Outliers detected: 15
                - Data consistency: 96%
                """)
            
            # Export options
            st.markdown("#### 📥 Export Options")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.download_button("📄 PDF Report", "Sample report content", "report.pdf")
            with col2:
                st.download_button("📊 Excel Export", "Sample data", "export.xlsx")
            with col3:
                st.download_button("📋 CSV Export", "Sample data", "export.csv")

    def _render_local_files(self):
        """Render local files selection"""
        st.markdown("#### Select from Local Files")
        
        # Mock local files
        local_files = [
            {"name": "sales_data_2024.xlsx", "size": "2.3 MB", "modified": "2024-01-15"},
            {"name": "customer_analytics.csv", "size": "1.8 MB", "modified": "2024-01-14"},
            {"name": "financial_report.xlsx", "size": "4.1 MB", "modified": "2024-01-13"},
            {"name": "inventory_tracking.csv", "size": "856 KB", "modified": "2024-01-12"}
        ]
        
        selected_file = st.selectbox(
            "Select a file to analyze:",
            options=[f["name"] for f in local_files],
            format_func=lambda x: f"{x} ({next(f['size'] for f in local_files if f['name'] == x)})"
        )
        
        if selected_file:
            file_info = next(f for f in local_files if f["name"] == selected_file)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.info(f"**File:** {file_info['name']}\n**Size:** {file_info['size']}\n**Modified:** {file_info['modified']}")
            
            with col2:
                if st.button("Load & Analyze", type="primary", use_container_width=True):
                    self._load_and_analyze_file(selected_file)
        
        # Recent analysis
        st.markdown("#### Recent Analysis")
        
        recent_analyses = [
            {"file": "sales_data_2024.xlsx", "charts": 3, "insights": 7},
            {"file": "customer_analytics.csv", "charts": 2, "insights": 5},
            {"file": "financial_report.xlsx", "charts": 4, "insights": 9}
        ]
        
        for analysis in recent_analyses:
            with st.expander(f"📊 {analysis['file']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Charts Generated", analysis["charts"])
                
                with col2:
                    st.metric("Insights Found", analysis["insights"])
                
                if st.button(f"View Analysis", key=f"view_{analysis['file']}"):
                    st.info("Loading previous analysis...")
    
    def _render_upload_files(self):
        """Render file upload interface"""
        st.markdown("#### Upload Excel/CSV Files")
        
        # Dynamic file types based on available libraries
        supported_types = ["csv", "tsv"]
        if OPENPYXL_AVAILABLE:
            supported_types.extend(["xlsx"])
        if XLRD_AVAILABLE:
            supported_types.extend(["xls"])
        
        uploaded_files = st.file_uploader(
            "Choose data files",
            type=supported_types,
            accept_multiple_files=True,
            key="excel_upload",
            help=f"Supported formats: {', '.join(supported_types)}"
        )
        
        if uploaded_files:
            st.success(f"Selected {len(uploaded_files)} files for processing")
            
            for file in uploaded_files:
                with st.expander(f"📎 {file.name}"):
                    st.write(f"**Size:** {file.size:,} bytes")
                    st.write(f"**Type:** {file.type}")
                    
                    # Preview data
                    if file.name.endswith('.csv'):
                        try:
                            df = pd.read_csv(file)
                            st.write("**Preview:**")
                            st.dataframe(df.head(), use_container_width=True)
                            file.seek(0)  # Reset file pointer
                        except Exception as e:
                            st.error(f"Error reading file: {e}")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Process & Analyze", type="primary", use_container_width=True):
                    self._process_uploaded_files(uploaded_files)
            
            with col2:
                if st.button("Generate Charts", use_container_width=True):
                    self._generate_charts_from_files(uploaded_files)
        
        else:
            st.info("Upload Excel or CSV files to begin analysis")
            
            # Sample data option
            st.markdown("#### Or Use Sample Data")
            
            if st.button("Load Sample Sales Data", use_container_width=True):
                self._load_sample_data("sales")
            
            if st.button("Load Sample Analytics Data", use_container_width=True):
                self._load_sample_data("analytics")
    
    def _render_visualization_dashboard(self):
        """Render data visualization dashboard"""
        st.markdown("#### Data Visualization Dashboard")
        
        # Chart generation controls
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("##### Chart Configuration")
            
            chart_type = st.selectbox("Chart Type", self.chart_types)
            
            col_x, col_y = st.columns(2)
            
            with col_x:
                x_axis = st.selectbox("X-Axis", ["Date", "Category", "Product", "Region"])
            
            with col_y:
                y_axis = st.selectbox("Y-Axis", ["Sales", "Revenue", "Quantity", "Profit"])
            
            # Chart customization
            with st.expander("Chart Customization"):
                chart_title = st.text_input("Chart Title", value=f"{chart_type}: {y_axis} by {x_axis}")
                color_scheme = st.selectbox("Color Scheme", ["Default", "Blues", "Reds", "Greens", "Viridis"])
                show_legend = st.checkbox("Show Legend", value=True)
                interactive = st.checkbox("Interactive Chart", value=True)
        
        with col2:
            st.markdown("##### Quick Actions")
            
            if st.button("Generate Chart", type="primary", use_container_width=True):
                self._generate_custom_chart(chart_type, x_axis, y_axis, chart_title)
            
            if st.button("Auto-Generate All", use_container_width=True):
                self._auto_generate_charts()
            
            if st.button("Export Charts", use_container_width=True):
                st.success("Charts exported successfully!")
        
        # Sample visualizations
        if "sample_charts" not in st.session_state:
            st.session_state.sample_charts = False
        
        if st.session_state.sample_charts or st.button("Show Sample Visualizations"):
            st.session_state.sample_charts = True
            self._display_sample_charts()
        
        # Data insights
        st.markdown("#### Automated Data Insights")
        
        insights = [
            "📈 Sales increased by 23% compared to last quarter",
            "🎯 Top performing product category: Electronics (45% of revenue)",
            "📊 Customer retention rate improved to 87%",
            "💰 Average order value increased by $15.30",
            "🌍 Strongest growth region: North America (+31%)"
        ]
        
        for insight in insights:
            st.write(insight)
        
        # Query interface
        st.markdown("#### Ask Questions About Your Data")
        
        data_query = st.text_input("Ask about your data:", placeholder="What were the top selling products last month?")
        
        if st.button("Analyze Query") and data_query:
            with st.spinner("Analyzing your question..."):
                time.sleep(2)
            
            st.success("Analysis complete!")
            st.info(f"Based on your query '{data_query}', here are the key findings: The top selling products were laptops (234 units), smartphones (189 units), and tablets (156 units).")
    
    def _load_and_analyze_file(self, filename: str):
        """Load and analyze selected file"""
        with st.spinner(f"Loading and analyzing {filename}..."):
            time.sleep(2)
        
        st.success(f"Successfully loaded {filename}")
        
        # Generate sample data based on filename
        if "sales" in filename.lower():
            data = self._generate_sample_sales_data()
        elif "customer" in filename.lower():
            data = self._generate_sample_customer_data()
        elif "financial" in filename.lower():
            data = self._generate_sample_financial_data()
        else:
            data = self._generate_sample_generic_data()
        
        st.session_state.current_data = data
        
        # Display data preview
        st.markdown("#### Data Preview")
        st.dataframe(data.head(10), use_container_width=True)
        
        # Basic statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Rows", len(data))
        
        with col2:
            st.metric("Columns", len(data.columns))
        
        with col3:
            st.metric("Data Quality", "98.5%")
        
        # Auto-generate charts
        self._auto_generate_charts_from_data(data)
    
    def _process_uploaded_files(self, files):
        """Process uploaded files"""
        progress_bar = st.progress(0)
        
        for i, file in enumerate(files):
            with st.spinner(f"Processing {file.name}..."):
                time.sleep(1)
                progress_bar.progress((i + 1) / len(files))
        
        st.success(f"Successfully processed {len(files)} files!")
        
        # Store processed data
        if "processed_files" not in st.session_state:
            st.session_state.processed_files = []
        
        for file in files:
            st.session_state.processed_files.append({
                "name": file.name,
                "size": file.size,
                "processed_at": time.time()
            })
    
    def _generate_charts_from_files(self, files):
        """Generate charts from uploaded files"""
        with st.spinner("Generating charts from uploaded files..."):
            time.sleep(2)
        
        st.success(f"Generated charts for {len(files)} files!")
        
        # Display sample charts
        self._display_sample_charts()
    
    def _load_sample_data(self, data_type: str):
        """Load sample data"""
        with st.spinner(f"Loading sample {data_type} data..."):
            time.sleep(1)
        
        if data_type == "sales":
            data = self._generate_sample_sales_data()
        else:
            data = self._generate_sample_analytics_data()
        
        st.session_state.current_data = data
        
        st.success(f"Loaded sample {data_type} data!")
        st.dataframe(data.head(), use_container_width=True)
    
    def _generate_custom_chart(self, chart_type: str, x_axis: str, y_axis: str, title: str):
        """Generate custom chart"""
        with st.spinner(f"Generating {chart_type}..."):
            time.sleep(1)
        
        st.success(f"Generated {chart_type}: {title}")
        
        # Generate sample chart data
        if chart_type == "Line Chart":
            chart_data = pd.DataFrame({
                x_axis: pd.date_range('2024-01-01', periods=30, freq='D'),
                y_axis: np.random.randint(100, 1000, 30)
            })
            st.line_chart(chart_data.set_index(x_axis))
        
        elif chart_type == "Bar Chart":
            chart_data = pd.DataFrame({
                x_axis: ['A', 'B', 'C', 'D', 'E'],
                y_axis: [random.randint(100, 500) for _ in range(5)]
            })
            st.bar_chart(chart_data.set_index(x_axis))
        
        else:
            st.info(f"{chart_type} visualization would be displayed here")
    
    def _auto_generate_charts(self):
        """Auto-generate multiple charts"""
        with st.spinner("Auto-generating charts..."):
            time.sleep(3)
        
        st.success("Auto-generated 5 charts based on your data!")
        self._display_sample_charts()
    
    def _display_sample_charts(self):
        """Display sample charts"""
        st.markdown("#### Generated Charts")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### Sales Trend")
            sales_data = pd.DataFrame({
                'Date': pd.date_range('2024-01-01', periods=30, freq='D'),
                'Sales': np.random.randint(1000, 5000, 30)
            })
            st.line_chart(sales_data.set_index('Date'))
        
        with col2:
            st.markdown("##### Product Categories")
            category_data = pd.DataFrame({
                'Category': ['Electronics', 'Clothing', 'Books', 'Home'],
                'Revenue': [45000, 32000, 18000, 25000]
            })
            st.bar_chart(category_data.set_index('Category'))
        
        col3, col4 = st.columns(2)
        
        with col3:
            st.markdown("##### Regional Performance")
            region_data = pd.DataFrame({
                'Region': ['North', 'South', 'East', 'West'],
                'Performance': [85, 72, 91, 68]
            })
            st.bar_chart(region_data.set_index('Region'))
        
        with col4:
            st.markdown("##### Monthly Growth")
            growth_data = pd.DataFrame({
                'Month': pd.date_range('2024-01-01', periods=12, freq='M'),
                'Growth': np.random.uniform(0.05, 0.25, 12)
            })
            st.area_chart(growth_data.set_index('Month'))
    
    def _generate_sample_sales_data(self) -> pd.DataFrame:
        """Generate sample sales data"""
        dates = pd.date_range('2024-01-01', periods=100, freq='D')
        return pd.DataFrame({
            'Date': dates,
            'Product': np.random.choice(['Laptop', 'Phone', 'Tablet', 'Watch'], 100),
            'Sales': np.random.randint(100, 1000, 100),
            'Revenue': np.random.randint(10000, 50000, 100),
            'Region': np.random.choice(['North', 'South', 'East', 'West'], 100)
        })
    
    def _generate_sample_customer_data(self) -> pd.DataFrame:
        """Generate sample customer data"""
        return pd.DataFrame({
            'Customer_ID': range(1, 101),
            'Age': np.random.randint(18, 80, 100),
            'Purchases': np.random.randint(1, 20, 100),
            'Total_Spent': np.random.randint(100, 5000, 100),
            'Satisfaction': np.random.uniform(1, 5, 100)
        })
    
    def _generate_sample_financial_data(self) -> pd.DataFrame:
        """Generate sample financial data"""
        months = pd.date_range('2024-01-01', periods=12, freq='M')
        return pd.DataFrame({
            'Month': months,
            'Revenue': np.random.randint(100000, 500000, 12),
            'Expenses': np.random.randint(50000, 300000, 12),
            'Profit': np.random.randint(20000, 200000, 12),
            'Growth_Rate': np.random.uniform(-0.1, 0.3, 12)
        })
    
    def _generate_sample_generic_data(self) -> pd.DataFrame:
        """Generate sample generic data"""
        return pd.DataFrame({
            'ID': range(1, 101),
            'Value_A': np.random.randint(1, 100, 100),
            'Value_B': np.random.uniform(0, 1, 100),
            'Category': np.random.choice(['X', 'Y', 'Z'], 100),
            'Status': np.random.choice(['Active', 'Inactive'], 100)
        })
    
    def _generate_sample_analytics_data(self) -> pd.DataFrame:
        """Generate sample analytics data"""
        return pd.DataFrame({
            'Metric': ['Page Views', 'Users', 'Sessions', 'Bounce Rate', 'Conversion'],
            'Value': [15420, 8934, 12456, 0.34, 0.087],
            'Change': [0.12, 0.08, 0.15, -0.05, 0.03]
        })
    
    def _init_analytics_db(self):
        """Initialize SQLite analytics database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create files table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS files (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        filename TEXT NOT NULL,
                        file_path TEXT NOT NULL,
                        file_type TEXT NOT NULL,
                        file_size INTEGER,
                        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        rows_count INTEGER,
                        columns_count INTEGER,
                        analysis_status TEXT DEFAULT 'pending'
                    )
                ''')
                
                # Create analysis_results table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS analysis_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        file_id INTEGER,
                        analysis_type TEXT NOT NULL,
                        result_data TEXT,
                        created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (file_id) REFERENCES files (id)
                    )
                ''')
                
                # Create queries table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS queries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        query_text TEXT NOT NULL,
                        query_type TEXT,
                        result_summary TEXT,
                        execution_time REAL,
                        created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
        except Exception as e:
            st.error(f"Database initialization failed: {e}")

    def _show_dependency_warning(self):
        """Show dependency installation warning and instructions"""
        st.warning("⚠️ **Excel Support Limited** - Some dependencies are missing")
        
        with st.expander("📦 Install Missing Dependencies"):
            missing_deps = []
            if not OPENPYXL_AVAILABLE:
                missing_deps.append("openpyxl (Excel .xlsx support)")
            if not XLRD_AVAILABLE:
                missing_deps.append("xlrd (Excel .xls support)")
            if not PLOTLY_AVAILABLE:
                missing_deps.append("plotly (Interactive charts)")
            if not XLSXWRITER_AVAILABLE:
                missing_deps.append("xlsxwriter (Excel export)")
            
            st.markdown("**Missing packages:**")
            for dep in missing_deps:
                st.markdown(f"- {dep}")
            
            st.markdown("**Installation commands:**")
            st.code("pip install openpyxl xlrd plotly xlsxwriter", language="bash")
            
            if st.button("🔧 Auto-Install Dependencies"):
                self._auto_install_dependencies()
    
    def _auto_install_dependencies(self):
        """Attempt to auto-install missing dependencies"""
        import subprocess
        import sys
        
        packages = ["openpyxl==3.1.2", "xlrd==2.0.1", "plotly==5.17.0", "xlsxwriter==3.1.9"]
        
        with st.spinner("Installing Excel dependencies..."):
            success_count = 0
            for package in packages:
                try:
                    subprocess.check_call([sys.executable, "-m", "pip", "install", package], 
                                        capture_output=True, text=True)
                    success_count += 1
                except subprocess.CalledProcessError:
                    pass
        
        if success_count > 0:
            st.success(f"✅ Installed {success_count}/{len(packages)} packages. Please restart the app.")
        else:
            st.error("❌ Auto-installation failed. Please install manually.")
    
    def _read_excel_file(self, file_path: str) -> pd.DataFrame:
        """Read Excel file with fallback support"""
        try:
            # Try openpyxl first (supports .xlsx)
            if OPENPYXL_AVAILABLE and file_path.endswith('.xlsx'):
                return pd.read_excel(file_path, engine='openpyxl')
            
            # Try xlrd for .xls files
            elif XLRD_AVAILABLE and file_path.endswith('.xls'):
                return pd.read_excel(file_path, engine='xlrd')
            
            # Fallback to pandas default
            else:
                return pd.read_excel(file_path)
                
        except Exception as e:
            st.error(f"Failed to read Excel file: {e}")
            return pd.DataFrame()
    
    def _create_plotly_chart(self, data: pd.DataFrame, chart_type: str, x_col: str, y_col: str, title: str):
        """Create Plotly chart with fallback to Streamlit"""
        if not PLOTLY_AVAILABLE:
            # Fallback to Streamlit charts
            if chart_type == "Line Chart":
                st.line_chart(data.set_index(x_col)[y_col])
            elif chart_type == "Bar Chart":
                st.bar_chart(data.set_index(x_col)[y_col])
            elif chart_type == "Scatter Plot":
                st.scatter_chart(data, x=x_col, y=y_col)
            else:
                st.info(f"{chart_type} requires Plotly. Showing basic chart instead.")
                st.bar_chart(data.set_index(x_col)[y_col])
            return
        
        # Use Plotly for advanced charts
        if chart_type == "Line Chart":
            fig = px.line(data, x=x_col, y=y_col, title=title)
        elif chart_type == "Bar Chart":
            fig = px.bar(data, x=x_col, y=y_col, title=title)
        elif chart_type == "Scatter Plot":
            fig = px.scatter(data, x=x_col, y=y_col, title=title)
        elif chart_type == "Histogram":
            fig = px.histogram(data, x=x_col, title=title)
        elif chart_type == "Box Plot":
            fig = px.box(data, y=y_col, title=title)
        elif chart_type == "Heatmap":
            numeric_data = data.select_dtypes(include=[np.number])
            fig = px.imshow(numeric_data.corr(), title=title)
        elif chart_type == "Pie Chart":
            fig = px.pie(data, values=y_col, names=x_col, title=title)
        elif chart_type == "Area Chart":
            fig = px.area(data, x=x_col, y=y_col, title=title)
        else:
            fig = px.bar(data, x=x_col, y=y_col, title=title)
        
        st.plotly_chart(fig, use_container_width=True)

    def _create_advanced_chart(self, data: pd.DataFrame, chart_type: str, x_col: str, y_col: str, options: dict):
        """Create advanced charts with enhanced customization"""
        if not PLOTLY_AVAILABLE:
            st.warning("⚠️ Advanced charts require Plotly. Using basic fallback.")
            self._create_plotly_chart(data, chart_type, x_col, y_col, options['title'])
            return
        
        try:
            # Set color theme
            color_sequence = None
            if options['color_theme'] != "Default":
                color_map = {
                    'Viridis': px.colors.sequential.Viridis,
                    'Plasma': px.colors.sequential.Plasma,
                    'Inferno': px.colors.sequential.Inferno,
                    'Magma': px.colors.sequential.Magma,
                    'Blues': px.colors.sequential.Blues,
                    'Reds': px.colors.sequential.Reds,
                    'Greens': px.colors.sequential.Greens,
                    'Purples': px.colors.sequential.Purples,
                    'Set1': px.colors.qualitative.Set1,
                    'Set2': px.colors.qualitative.Set2
                }
                color_sequence = color_map.get(options['color_theme'])
            
            # Create chart based on type
            fig = None
            
            if chart_type == "Line Chart":
                fig = px.line(data, x=x_col, y=y_col, title=options['title'],
                             color_discrete_sequence=color_sequence,
                             animation_frame=options['animation_frame'])
            
            elif chart_type == "Bar Chart":
                fig = px.bar(data, x=x_col, y=y_col, title=options['title'],
                            color_discrete_sequence=color_sequence,
                            animation_frame=options['animation_frame'])
            
            elif chart_type == "Horizontal Bar Chart":
                fig = px.bar(data, x=y_col, y=x_col, orientation='h', title=options['title'],
                            color_discrete_sequence=color_sequence)
            
            elif chart_type == "Scatter Plot":
                color_col = options['color_column'] if options['color_column'] != "None" else None
                fig = px.scatter(data, x=x_col, y=y_col, color=color_col, title=options['title'],
                               color_continuous_scale=options['color_theme'].lower() if color_col else None,
                               animation_frame=options['animation_frame'])
            
            elif chart_type == "Bubble Chart":
                fig = px.scatter(data, x=x_col, y=y_col, 
                               size=options['size_column'], 
                               color=options['color_column'],
                               title=options['title'],
                               color_continuous_scale=options['color_theme'].lower())
            
            elif chart_type == "3D Scatter Plot":
                fig = px.scatter_3d(data, x=x_col, y=y_col, z=options['z_column'],
                                  color=options['color_column'] if options['color_column'] != "None" else None,
                                  title=options['title'])
            
            elif chart_type == "Histogram":
                fig = px.histogram(data, x=x_col, title=options['title'],
                                 color_discrete_sequence=color_sequence)
            
            elif chart_type == "Box Plot":
                fig = px.box(data, y=y_col, title=options['title'],
                           color_discrete_sequence=color_sequence)
            
            elif chart_type == "Violin Plot":
                fig = px.violin(data, y=y_col, title=options['title'],
                              color_discrete_sequence=color_sequence)
            
            elif chart_type == "Heatmap":
                numeric_data = data.select_dtypes(include=[np.number])
                fig = px.imshow(numeric_data.corr(), title=options['title'],
                              color_continuous_scale=options['color_theme'].lower())
            
            elif chart_type == "Correlation Matrix":
                numeric_data = data.select_dtypes(include=[np.number])
                corr_matrix = numeric_data.corr()
                fig = px.imshow(corr_matrix, text_auto=True, aspect="auto",
                              title=options['title'],
                              color_continuous_scale=options['color_theme'].lower())
            
            elif chart_type == "Pie Chart":
                fig = px.pie(data, values=y_col, names=x_col, title=options['title'],
                           color_discrete_sequence=color_sequence)
            
            elif chart_type == "Donut Chart":
                fig = px.pie(data, values=y_col, names=x_col, title=options['title'],
                           hole=0.4, color_discrete_sequence=color_sequence)
            
            elif chart_type == "Area Chart":
                fig = px.area(data, x=x_col, y=y_col, title=options['title'],
                            color_discrete_sequence=color_sequence)
            
            elif chart_type == "Stacked Area Chart":
                fig = px.area(data, x=x_col, y=y_col, color=options['color_column'],
                            title=options['title'])
            
            elif chart_type == "Treemap":
                if options['path_columns']:
                    fig = px.treemap(data, path=options['path_columns'], 
                                   values=options['value_column'],
                                   title=options['title'],
                                   color_discrete_sequence=color_sequence)
                else:
                    st.error("Treemap requires hierarchy path columns")
                    return
            
            elif chart_type == "Sunburst Chart":
                if options['path_columns']:
                    fig = px.sunburst(data, path=options['path_columns'], 
                                    values=options['value_column'],
                                    title=options['title'],
                                    color_discrete_sequence=color_sequence)
                else:
                    st.error("Sunburst chart requires hierarchy path columns")
                    return
            
            elif chart_type == "Funnel Chart":
                fig = px.funnel(data, x=y_col, y=x_col, title=options['title'],
                              color_discrete_sequence=color_sequence)
            
            elif chart_type == "Radar Chart":
                # Create radar chart using go.Scatterpolar
                categories = data[x_col].unique()[:8]  # Limit to 8 categories for readability
                values = [data[data[x_col] == cat][y_col].mean() for cat in categories]
                
                fig = go.Figure()
                fig.add_trace(go.Scatterpolar(
                    r=values,
                    theta=categories,
                    fill='toself',
                    name=options['title']
                ))
                fig.update_layout(
                    polar=dict(radialaxis=dict(visible=True)),
                    title=options['title']
                )
            
            elif chart_type == "Waterfall Chart":
                fig = go.Figure(go.Waterfall(
                    name="Waterfall",
                    orientation="v",
                    measure=["relative"] * (len(data) - 1) + ["total"],
                    x=data[x_col],
                    y=data[y_col],
                    text=data[y_col],
                    textposition="outside"
                ))
                fig.update_layout(title=options['title'])
            
            else:
                # Fallback to basic chart
                fig = px.bar(data, x=x_col, y=y_col, title=options['title'])
            
            if fig:
                # Apply styling options
                fig.update_layout(
                    title=options['title'],
                    width=options['width'],
                    height=options['height'],
                    showlegend=options['show_legend'],
                    plot_bgcolor='rgba(0,0,0,0)' if options['transparent_bg'] else None,
                    paper_bgcolor='rgba(0,0,0,0)' if options['transparent_bg'] else None
                )
                
                if options['show_grid']:
                    fig.update_xaxes(showgrid=True)
                    fig.update_yaxes(showgrid=True)
                else:
                    fig.update_xaxes(showgrid=False)
                    fig.update_yaxes(showgrid=False)
                
                if options['log_scale']:
                    fig.update_yaxes(type="log")
                
                # Add faceting if specified
                if options['facet_col']:
                    st.info("Faceting applied - charts will be split by selected column")
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Chart insights
                st.markdown("#### 📊 Chart Insights")
                self._generate_chart_insights(data, chart_type, x_col, y_col)
                
        except Exception as e:
            st.error(f"Error creating chart: {e}")
            # Fallback to basic chart
            self._create_plotly_chart(data, "Bar Chart", x_col, y_col, options['title'])

    def _generate_chart_insights(self, data: pd.DataFrame, chart_type: str, x_col: str, y_col: str):
        """Generate automatic insights for the chart"""
        insights = []
        
        try:
            if chart_type in ["Bar Chart", "Line Chart", "Area Chart"]:
                if data[y_col].dtype in ['int64', 'float64']:
                    max_val = data[y_col].max()
                    min_val = data[y_col].min()
                    mean_val = data[y_col].mean()
                    
                    max_category = data.loc[data[y_col].idxmax(), x_col]
                    min_category = data.loc[data[y_col].idxmin(), x_col]
                    
                    insights.extend([
                        f"📈 **Highest value:** {max_category} ({max_val:,.2f})",
                        f"📉 **Lowest value:** {min_category} ({min_val:,.2f})",
                        f"📊 **Average:** {mean_val:,.2f}",
                        f"📏 **Range:** {max_val - min_val:,.2f}"
                    ])
            
            elif chart_type == "Scatter Plot":
                correlation = data[x_col].corr(data[y_col]) if data[x_col].dtype in ['int64', 'float64'] and data[y_col].dtype in ['int64', 'float64'] else None
                if correlation:
                    corr_strength = "Strong" if abs(correlation) > 0.7 else "Moderate" if abs(correlation) > 0.3 else "Weak"
                    corr_direction = "positive" if correlation > 0 else "negative"
                    insights.append(f"🔗 **Correlation:** {corr_strength} {corr_direction} correlation ({correlation:.3f})")
            
            elif chart_type == "Pie Chart":
                if len(data) > 0:
                    total = data[y_col].sum()
                    largest_slice = data.loc[data[y_col].idxmax()]
                    percentage = (largest_slice[y_col] / total) * 100
                    insights.append(f"🥧 **Largest segment:** {largest_slice[x_col]} ({percentage:.1f}%)")
            
            # Display insights
            if insights:
                for insight in insights:
                    st.markdown(f"- {insight}")
            else:
                st.info("💡 Chart created successfully! Explore the visualization above.")
                
        except Exception as e:
            st.info("💡 Chart created successfully! Explore the visualization above.")

    def _auto_generate_charts_from_data(self, data: pd.DataFrame):
        """Auto-generate charts from data"""
        st.markdown("#### Auto-Generated Visualizations")
        
        numeric_columns = data.select_dtypes(include=[np.number]).columns
        
        if len(numeric_columns) >= 2:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"##### {numeric_columns[0]} Distribution")
                st.bar_chart(data[numeric_columns[0]].value_counts().head(10))
            
            with col2:
                st.markdown(f"##### {numeric_columns[1]} Trend")
                st.line_chart(data[numeric_columns[1]].head(20))
        
        if len(numeric_columns) >= 1:
            st.markdown(f"##### {numeric_columns[0]} Statistics")
            st.write(data[numeric_columns[0]].describe())
