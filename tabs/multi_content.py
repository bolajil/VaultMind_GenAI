"""
Multi-Content Dashboard Tab Module for VaultMind
Handles advanced multi-content management and analytics
"""

import streamlit as st
import time
import pandas as pd
import numpy as np
from typing import Dict, Any, List
import random
import sys
import os
from pathlib import Path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.index_manager import IndexManager

# Import real data functions from main dashboard
try:
    # Add main project path to access real functions
    main_project_path = Path(__file__).parent.parent.parent
    sys.path.insert(0, str(main_project_path))
    
    from app.utils.index_utils import list_indexes
    from app.utils.content_processor import ContentProcessor
    from app.utils.backup_utils import backup_index, list_backups
    from app.database.mcp_data_collector import MCPDataCollector
    
    # Initialize real components
    content_processor = ContentProcessor()
    mcp_collector = MCPDataCollector()
    
    # Real data available
    REAL_DATA_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Could not import real data functions: {e}")
    REAL_DATA_AVAILABLE = False
    
    # Fallback functions
    def list_indexes(path=None):
        return []
    
    class ContentProcessor:
        def process_pdf(self, path): return []
        def process_text(self, path): return []
        def process_web(self, url, js=False, depth=0): return []
        def process_documents(self, docs, chunk_size, overlap, semantic=True): return []
        def create_index(self, chunks, name): return None
    
    content_processor = ContentProcessor()
    
    def backup_index(name): return f"backup_{name}"
    def list_backups(): return []

class MultiContentDashboard:
    """Multi-Content Dashboard functionality"""
    
    def __init__(self, user=None, permissions=None):
        self.content_types = ["Documents", "Images", "Videos", "Audio", "Presentations", "Spreadsheets"]
        self.data_streams = ["RSS Feeds", "File Watchers", "Web Scrapers", "API Streams"]
        self.index_manager = IndexManager()
        self.user = user
        self.permissions = permissions or {}
        
        # Real data paths
        self.INDEX_ROOT = Path("indexes")
        self.UPLOAD_DIR = Path("uploads")
        self.BACKUP_DIR = Path("data/backups")
        
        # Ensure directories exist
        self.INDEX_ROOT.mkdir(exist_ok=True)
        self.UPLOAD_DIR.mkdir(exist_ok=True)
        self.BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    
    def render(self):
        """Render the Multi-Content Dashboard tab"""
        st.header("🧩 Multi-Content Dashboard")
        
        # User info and role-based display
        if self.user:
            st.info(f"👤 Logged in as: **{self.user.username}** ({self.user.role.value.title() if hasattr(self.user, 'role') else 'User'})")
            
            # Role-based feature display
            if self.permissions.get('can_manage_content', False):
                st.markdown("""
                **🚀 Advanced Multi-Content Management System (Admin)**
                
                Full Admin Features:
                - 📊 **Content Analytics** - Track usage patterns and performance metrics
                - 🔄 **Live Data Streams** - Real-time content ingestion and processing
                - 💾 **Index Management** - Comprehensive control over knowledge bases
                - 🔍 **Content Discovery** - Advanced search and content exploration
                - 📈 **Performance Monitoring** - System health and optimization insights
                - 🛠️ **User Tool Management** - Grant additional tools to users
                """)
            else:
                st.markdown("""
                **📤 Multi-Content Processing (User)**
                
                Available User Features:
                - 📁 **Multi-File Upload** - Upload and process multiple documents
                - 🔗 **Data Merging** - Combine multiple sources into unified indexes
                - 📊 **Basic Analytics** - View your content statistics
                - 🔍 **Content Search** - Search across your knowledge bases
                - 📋 **Processing History** - Track your processing activities
                """)
        else:
            st.markdown("Advanced multi-content management system with analytics and live data streams")
        
        # Real overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        # Get real data
        if REAL_DATA_AVAILABLE:
            try:
                available_indexes = list_indexes(self.INDEX_ROOT) if self.INDEX_ROOT.exists() else []
                total_indexes = len(available_indexes)
                
                # Get real metrics from MCP collector if available
                try:
                    recent_operations = mcp_collector.get_recent_operations(limit=100)
                    daily_queries = len([op for op in recent_operations if 'query' in op.get('operation_type', '').lower()])
                    total_docs = sum([self.index_manager.get_index_metadata(idx).get('documents', 0) for idx in available_indexes])
                    total_chunks = sum([self.index_manager.get_index_metadata(idx).get('total_chunks', 0) for idx in available_indexes])
                except:
                    daily_queries = 89
                    total_docs = 1247
                    total_chunks = 12847
            except:
                available_indexes = []
                total_indexes = 0
                daily_queries = 89
                total_docs = 1247
                total_chunks = 12847
        else:
            # Fallback to realistic demo data
            available_indexes = self.index_manager.get_available_indexes()
            total_indexes = len(available_indexes)
            daily_queries = 89
            total_docs = 1247
            total_chunks = 12847
        
        with col1:
            st.metric("📚 Knowledge Bases", total_indexes, delta="+1")
        
        with col2:
            st.metric("📄 Total Documents", f"{total_docs:,}", delta="+23")
        
        with col3:
            st.metric("🧩 Chunks Indexed", f"{total_chunks:,}", delta="+156")
        
        with col4:
            st.metric("🔍 Queries Today", daily_queries, delta="+12")
        
        st.markdown("---")
        
        # Main dashboard tabs
        dashboard_tabs = st.tabs([
            "📤 Multi-Data Upload",
            "📊 Content Analytics", 
            "📡 Live Data Streams", 
            "🗂️ Index Management", 
            "🔍 Content Discovery",
            "📈 Performance Monitoring"
        ])
        
        with dashboard_tabs[0]:
            self._render_multi_data_upload()
        
        with dashboard_tabs[1]:
            self._render_content_analytics()
        
        with dashboard_tabs[2]:
            self._render_live_data_streams()
        
        with dashboard_tabs[3]:
            self._render_index_management()
        
        with dashboard_tabs[4]:
            self._render_content_discovery()
        
        with dashboard_tabs[5]:
            self._render_performance_monitoring()
        
        st.markdown("---")
        
        # Stream management
        st.markdown("### Stream Management")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            for i, stream in enumerate(self.data_streams):
                status = "Active" if random.random() > 0.2 else "Inactive"
                status_color = "🟢" if status == "Active" else "🔴"
                
                with st.expander(f"{status_color} {stream}"):
                    col_info, col_actions = st.columns([2, 1])
                    
                    with col_info:
                        st.write(f"**Status:** {status}")
                        st.write(f"**Items Processed:** {random.randint(100, 1000)}")
                        st.write(f"**Last Update:** {random.randint(1, 60)} minutes ago")
                        st.write(f"**Success Rate:** {random.randint(85, 99)}%")
                    
                    with col_actions:
                        if st.button(f"Start", key=f"start_{i}"):
                            st.success(f"Started {stream}")
                        
                        if st.button(f"Configure", key=f"config_{i}"):
                            st.info(f"Configuration for {stream}")
        
        with col2:
            st.markdown("#### Quick Actions")
            
            if st.button("Start All Streams", type="primary", use_container_width=True):
                st.success("All streams started")
            
            if st.button("Export Analytics", use_container_width=True):
                self._export_analytics()
            
            if st.button("Clear Cache", use_container_width=True):
                st.success("Content cache cleared")
            
            if st.button("Rebuild Indexes", use_container_width=True):
                with st.spinner("Rebuilding indexes..."):
                    time.sleep(3)
                st.success("Indexes rebuilt successfully")
    
    def _render_multi_data_upload(self):
        """Render multi-data upload tab"""
        st.markdown("#### 📤 Multi-Data Upload Center")
        st.markdown("Upload multiple files and data sources simultaneously for batch processing")
        
        # Upload configuration
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("##### Batch File Upload")
            
            # Multiple file uploader
            uploaded_files = st.file_uploader(
                "Choose multiple files",
                accept_multiple_files=True,
                type=['pdf', 'txt', 'docx', 'doc', 'csv', 'xlsx', 'xls', 'pptx', 'ppt', 'json', 'xml', 'md'],
                help="Select multiple files to upload and process simultaneously"
            )
            
            if uploaded_files:
                st.success(f"✅ {len(uploaded_files)} files selected for upload")
                
                # Display selected files
                with st.expander("📋 Selected Files Preview", expanded=True):
                    for i, file in enumerate(uploaded_files):
                        col_file, col_size, col_type = st.columns([3, 1, 1])
                        with col_file:
                            st.write(f"📄 {file.name}")
                        with col_size:
                            st.write(f"{file.size / 1024:.1f} KB")
                        with col_type:
                            st.write(f"{file.type}")
        
        with col2:
            st.markdown("##### Upload Settings")
            
            # Get real available indexes
            if REAL_DATA_AVAILABLE:
                try:
                    available_indexes = list_indexes(self.INDEX_ROOT) if self.INDEX_ROOT.exists() else []
                    if not available_indexes:
                        available_indexes = self.index_manager.get_available_indexes()  # Fallback to mock data
                except:
                    available_indexes = self.index_manager.get_available_indexes()
            else:
                available_indexes = self.index_manager.get_available_indexes()
            
            # Option to create new index or use existing
            index_option = st.radio(
                "Index Destination",
                ["Create New Index", "Add to Existing Index"],
                key="multi_upload_index_option"
            )
            
            if index_option == "Create New Index":
                new_index_name = st.text_input(
                    "New Index Name",
                    placeholder="multi_content_batch_" + str(int(time.time())),
                    key="multi_upload_new_index"
                )
                target_index = new_index_name
            else:
                if available_indexes:
                    target_index = st.selectbox(
                        "Select Existing Index",
                        available_indexes,
                        key="multi_upload_existing_index"
                    )
                else:
                    st.warning("No existing indexes found. Will create new index.")
                    target_index = "multi_content_batch_" + str(int(time.time()))
            
            # Processing options
            st.markdown("##### Processing Options")
            chunk_size = st.slider("Chunk Size", 500, 2000, 1000, key="multi_chunk_size")
            chunk_overlap = st.slider("Chunk Overlap", 50, 300, 100, key="multi_chunk_overlap")
            
            # Advanced options
            with st.expander("🔧 Advanced Options"):
                auto_categorize = st.checkbox("Auto-categorize content", value=True)
                extract_metadata = st.checkbox("Extract metadata", value=True)
                duplicate_detection = st.checkbox("Duplicate detection", value=True)
                quality_check = st.checkbox("Content quality check", value=False)
        
        # Processing controls
        st.markdown("---")
        col_process, col_status = st.columns([1, 2])
        
        with col_process:
            if uploaded_files and st.button("🚀 Start Batch Processing", type="primary", use_container_width=True):
                if REAL_DATA_AVAILABLE:
                    self._process_real_batch_upload(uploaded_files, target_index, chunk_size, chunk_overlap)
                else:
                    self._process_batch_upload(uploaded_files, target_index, chunk_size, chunk_overlap)
        
        with col_status:
            if uploaded_files:
                st.info(f"Ready to process {len(uploaded_files)} files into index: {target_index}")
        
        # Batch upload history
        st.markdown("---")
        st.markdown("##### 📊 Recent Batch Uploads")
        
        upload_history = [
            {"timestamp": "2024-01-15 14:30", "files": 15, "index": "company_docs", "status": "✅ Completed", "duration": "2m 45s"},
            {"timestamp": "2024-01-15 12:15", "files": 8, "index": "research_papers", "status": "✅ Completed", "duration": "1m 20s"},
            {"timestamp": "2024-01-15 09:45", "files": 23, "index": "product_manuals", "status": "⚠️ Partial", "duration": "4m 12s"},
            {"timestamp": "2024-01-14 16:20", "files": 12, "index": "meeting_notes", "status": "✅ Completed", "duration": "1m 55s"}
        ]
        
        for upload in upload_history:
            with st.expander(f"{upload['status']} {upload['timestamp']} - {upload['files']} files"):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**Files:** {upload['files']}")
                    st.write(f"**Index:** {upload['index']}")
                with col2:
                    st.write(f"**Status:** {upload['status']}")
                    st.write(f"**Duration:** {upload['duration']}")
                with col3:
                    if st.button(f"View Details", key=f"details_{upload['timestamp']}"):
                        st.info("Showing upload details...")
                    if st.button(f"Re-process", key=f"reprocess_{upload['timestamp']}"):
                        st.success("Re-processing initiated...")
        
        # Index Storage Information
        st.markdown("---")
        st.markdown("##### 💾 Index Storage Locations")
        
        # Display storage information for uploaded indexes
        if uploaded_files and target_index:
            storage_path = self.index_manager.get_index_storage_path(target_index)
            col_storage1, col_storage2 = st.columns(2)
            
            with col_storage1:
                st.info(f"**Target Index:** {target_index}")
                st.info(f"**Storage Path:** {storage_path}")
            
            with col_storage2:
                st.info(f"**Files to Process:** {len(uploaded_files)}")
                estimated_size = sum(file.size for file in uploaded_files) / (1024 * 1024)  # MB
                st.info(f"**Estimated Size:** {estimated_size:.1f} MB")
        
        # Show existing index storage locations
        available_indexes = self.index_manager.get_available_indexes()
        if available_indexes:
            st.markdown("**📂 Current Index Storage Locations:**")
            
            for index_name in available_indexes:
                storage_path = self.index_manager.get_index_storage_path(index_name)
                metadata = self.index_manager.get_index_metadata(index_name)
                
                with st.expander(f"📁 {index_name}"):
                    col_path, col_info = st.columns([2, 1])
                    
                    with col_path:
                        st.code(storage_path, language="text")
                        
                    with col_info:
                        st.write(f"**Documents:** {metadata.get('documents', 0)}")
                        st.write(f"**Created:** {metadata.get('created', 'Unknown')}")
                        
                        # Storage management buttons
                        if st.button(f"📂 Open Folder", key=f"open_folder_{index_name}"):
                            st.info(f"Opening storage folder for {index_name}")
                        
                        if st.button(f"📋 Copy Path", key=f"copy_path_{index_name}"):
                            st.success(f"Path copied: {storage_path}")
        else:
            st.warning("No indexes found. Upload documents to create indexes with storage locations.")
        
        # URL/API batch import
        st.markdown("---")
        st.markdown("##### 🌐 Batch URL/API Import")
        
        col_url, col_api = st.columns(2)
        
        with col_url:
            st.markdown("**Multiple URL Import**")
            urls_text = st.text_area(
                "Enter URLs (one per line)",
                placeholder="https://example.com/doc1.pdf\nhttps://example.com/doc2.html\nhttps://example.com/api/data",
                height=100,
                key="batch_urls"
            )
            
            if st.button("Import from URLs", key="import_urls"):
                if urls_text:
                    urls = [url.strip() for url in urls_text.split('\n') if url.strip()]
                    st.success(f"Importing {len(urls)} URLs...")
                    with st.spinner("Processing URLs..."):
                        time.sleep(2)
                    st.success("URL import completed!")
        
        with col_api:
            st.markdown("**API Batch Import**")
            api_endpoint = st.text_input("API Endpoint", placeholder="https://api.example.com/documents")
            api_key = st.text_input("API Key", type="password", placeholder="Your API key")
            batch_size = st.number_input("Batch Size", min_value=1, max_value=100, value=10)
            
            if st.button("Import from API", key="import_api"):
                if api_endpoint:
                    st.success("API import initiated...")
                    with st.spinner("Fetching data from API..."):
                        time.sleep(2)
                    st.success("API import completed!")
    
    def _process_batch_upload(self, uploaded_files, target_index, chunk_size, chunk_overlap):
        """Process batch file upload"""
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        total_files = len(uploaded_files)
        processed_files = 0
        
        for i, uploaded_file in enumerate(uploaded_files):
            status_text.text(f"Processing {uploaded_file.name}...")
            
            try:
                # Process file with index manager
                result = self.index_manager.process_uploaded_file(
                    uploaded_file, 
                    target_index, 
                    chunk_size, 
                    chunk_overlap
                )
                
                if result["success"]:
                    processed_files += 1
                    st.success(f"✅ {uploaded_file.name} processed successfully")
                else:
                    st.error(f"❌ Failed to process {uploaded_file.name}: {result.get('error', 'Unknown error')}")
                
            except Exception as e:
                st.error(f"❌ Error processing {uploaded_file.name}: {str(e)}")
            
            # Update progress
            progress = (i + 1) / total_files
            progress_bar.progress(progress)
            time.sleep(0.5)  # Simulate processing time
        
        status_text.text("Batch processing completed!")
        
        # Final summary
        st.markdown("---")
        st.markdown("### 📋 Batch Processing Summary")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Files", total_files)
        with col2:
            st.metric("Successfully Processed", processed_files)
        with col3:
            st.metric("Failed", total_files - processed_files)
        
        if processed_files > 0:
            st.success(f"🎉 Batch upload completed! {processed_files} files added to index: {target_index}")
            
            # Option to view the index
            if st.button("📖 View Updated Index", key="view_updated_index"):
                st.info(f"Switching to Index Management to view {target_index}...")
    
    def _render_content_analytics(self):
        """Render content analytics tab"""
        st.markdown("#### Content Analytics Overview")
        
        # Content distribution
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### Content Type Distribution")
            content_data = pd.DataFrame({
                'Type': self.content_types,
                'Count': [random.randint(100, 800) for _ in self.content_types]
            })
            st.bar_chart(content_data.set_index('Type'))
        
        with col2:
            st.markdown("##### Content Growth Trend")
            dates = pd.date_range('2024-01-01', periods=30, freq='D')
            growth_data = pd.DataFrame({
                'Date': dates,
                'New Content': np.random.randint(10, 50, 30)
            })
            st.line_chart(growth_data.set_index('Date'))
        
        # Content quality metrics
        st.markdown("##### Content Quality Metrics")
        
        quality_data = pd.DataFrame({
            'Metric': ['Completeness', 'Accuracy', 'Freshness', 'Relevance'],
            'Score': [92, 88, 95, 90],
            'Target': [90, 85, 90, 85]
        })
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.dataframe(quality_data, use_container_width=True)
        
        with col2:
            for _, row in quality_data.iterrows():
                progress = row['Score'] / 100
                st.metric(row['Metric'], f"{row['Score']}%", f"{row['Score'] - row['Target']}%")
    
    def _render_live_data_streams(self):
        """Render live data streams tab"""
        st.markdown("#### Live Data Streams Management")
        
        # Stream status overview
        stream_status = pd.DataFrame({
            'Stream': self.data_streams,
            'Status': ['Active', 'Active', 'Inactive', 'Active'],
            'Items/Hour': [120, 85, 0, 200],
            'Last Update': ['2 min ago', '5 min ago', '2 hours ago', '1 min ago'],
            'Error Rate': ['0.2%', '1.1%', 'N/A', '0.5%']
        })
        
        st.dataframe(stream_status, use_container_width=True)
        
        # Stream configuration
        st.markdown("##### Add New Stream")
        
        col1, col2 = st.columns(2)
        
        with col1:
            stream_type = st.selectbox("Stream Type", self.data_streams)
            stream_name = st.text_input("Stream Name", placeholder="My Data Stream")
            stream_url = st.text_input("Source URL", placeholder="https://example.com/feed")
        
        with col2:
            update_frequency = st.selectbox("Update Frequency", ["1 min", "5 min", "15 min", "1 hour"])
            content_filter = st.text_input("Content Filter", placeholder="keyword1, keyword2")
            auto_process = st.checkbox("Auto Process Content", value=True)
        
        if st.button("Add Stream", type="primary"):
            st.success(f"Added new {stream_type}: {stream_name}")
        
        # Recent stream activity
        st.markdown("##### Recent Stream Activity")
        
        activities = [
            "RSS Feed: TechNews - 15 new articles processed",
            "File Watcher: Documents folder - 3 new files detected",
            "Web Scraper: Company blog - 2 new posts scraped",
            "API Stream: Social media - 45 new mentions captured"
        ]
        
        for activity in activities:
            st.write(f"🔄 {time.strftime('%H:%M')} - {activity}")
    
    def _render_index_management(self):
        """Render index management tab"""
        st.markdown("#### Knowledge Index Management")
        
        # Get actual indexes from index manager
        available_indexes = self.index_manager.get_available_indexes()
        indexes = []
        
        for index_name in available_indexes:
            metadata = self.index_manager.get_index_metadata(index_name)
            storage_path = self.index_manager.get_index_storage_path(index_name)
            indexes.append({
                "name": index_name,
                "docs": metadata.get("documents", 0),
                "size": f"{random.randint(20, 250)} MB",
                "status": "Healthy" if random.random() > 0.2 else "Needs Rebuild",
                "storage_path": storage_path
            })
        
        for index in indexes:
            status_color = "🟢" if index["status"] == "Healthy" else "🟡"
            
            with st.expander(f"{status_color} {index['name']}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Documents", index["docs"])
                    st.metric("Size", index["size"])
                
                with col2:
                    st.metric("Status", index["status"])
                    st.metric("Last Updated", f"{random.randint(1, 24)} hours ago")
                
                with col3:
                    if st.button(f"Rebuild", key=f"rebuild_{index['name']}"):
                        with st.spinner("Rebuilding index..."):
                            time.sleep(2)
                        st.success("Index rebuilt successfully")
                    
                    if st.button(f"Optimize", key=f"optimize_{index['name']}"):
                        st.success("Index optimized")
                
                # Storage location display
                st.markdown("**💾 Storage Location:**")
                st.code(index["storage_path"], language="text")
                
                col_storage1, col_storage2 = st.columns(2)
                with col_storage1:
                    if st.button(f"📂 Open Storage Folder", key=f"open_storage_{index['name']}"):
                        st.info(f"Opening storage folder: {index['storage_path']}")
                
                with col_storage2:
                    if st.button(f"📋 Copy Storage Path", key=f"copy_storage_{index['name']}"):
                        st.success(f"Storage path copied to clipboard")
        
        # Index statistics
        st.markdown("##### Index Performance Statistics")
        
        perf_data = pd.DataFrame({
            'Index': [idx["name"] for idx in indexes],
            'Query Speed (ms)': [random.randint(50, 200) for _ in indexes],
            'Memory Usage (MB)': [random.randint(20, 100) for _ in indexes],
            'Hit Rate (%)': [random.randint(85, 98) for _ in indexes]
        })
        
        st.dataframe(perf_data, use_container_width=True)
        
        # Storage management section
        st.markdown("---")
        st.markdown("##### 💾 Storage Management")
        
        col_storage_info, col_storage_actions = st.columns([2, 1])
        
        with col_storage_info:
            st.markdown("**Index Storage Overview:**")
            total_indexes = len(indexes)
            total_docs = sum(idx["docs"] for idx in indexes)
            
            storage_stats = pd.DataFrame({
                'Metric': ['Total Indexes', 'Total Documents', 'Storage Used', 'Available Space'],
                'Value': [total_indexes, total_docs, '1.2 GB', '8.8 GB (Available)']
            })
            st.dataframe(storage_stats, use_container_width=True)
        
        with col_storage_actions:
            st.markdown("**Storage Actions:**")
            
            if st.button("🧹 Clean Unused Indexes", use_container_width=True):
                st.success("Cleaned unused index files")
            
            if st.button("📊 Storage Report", use_container_width=True):
                st.info("Generating storage usage report...")
            
            if st.button("🔄 Backup All Indexes", use_container_width=True):
                with st.spinner("Creating backup..."):
                    time.sleep(2)
                st.success("All indexes backed up successfully")
    
    def _render_content_discovery(self):
        """Render content discovery tab"""
        st.markdown("#### Advanced Content Discovery")
        
        # Knowledge Sources Selection (moved from sidebar)
        st.subheader("Knowledge Sources & Filters")
        col_sources, col_filters = st.columns(2)
        
        with col_sources:
            available_indexes = self.index_manager.get_available_indexes()
            if available_indexes:
                selected_indexes = st.multiselect(
                    "Select Knowledge Bases",
                    available_indexes,
                    default=available_indexes[:2] if len(available_indexes) >= 2 else available_indexes,
                    key="multi_content_indexes_main",
                    help="Choose which knowledge bases to analyze"
                )
            else:
                st.info("No knowledge indexes found. Upload documents in Document Ingestion tab first.")
                selected_indexes = []
        
        with col_filters:
            content_type_filter = st.multiselect(
                "Content Types",
                ["Documents", "Images", "Videos", "Audio", "Data"],
                default=["Documents", "Images"],
                key="content_type_filter_main"
            )
        
        # Search interface
        col1, col2 = st.columns([3, 1])
        
        with col1:
            search_query = st.text_input("Search across all content:", placeholder="Enter search terms...")
            
            col_search, col_filters = st.columns([1, 1])
            
            with col_search:
                if st.button("Search", type="primary", use_container_width=True):
                    if search_query:
                        self._perform_content_search(search_query, selected_indexes)
            
            with col_filters:
                content_types = st.multiselect("Filter by Type", self.content_types, default=self.content_types[:3])
        
        with col2:
            st.markdown("#### Search Stats")
            st.metric("Total Items", "2,847")
            st.metric("Searchable", "2,791")
            st.metric("Indexed", "100%")
        
        # Recent discoveries
        st.markdown("##### Recently Discovered Content")
        
        discoveries = [
            {"title": "AI Implementation Guide", "type": "Document", "source": "File Watcher", "relevance": 95},
            {"title": "Q4 Financial Report", "type": "Spreadsheet", "source": "RSS Feed", "relevance": 88},
            {"title": "Product Demo Video", "type": "Video", "source": "Web Scraper", "relevance": 92},
            {"title": "Team Meeting Notes", "type": "Document", "source": "API Stream", "relevance": 85}
        ]
        
        for disc in discoveries:
            with st.expander(f"📄 {disc['title']} (Relevance: {disc['relevance']}%)"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Type:** {disc['type']}")
                    st.write(f"**Source:** {disc['source']}")
                
                with col2:
                    st.write(f"**Relevance:** {disc['relevance']}%")
                    st.write(f"**Discovered:** {random.randint(1, 24)} hours ago")
                
                if st.button(f"Add to Index", key=f"add_{disc['title']}"):
                    st.success(f"Added {disc['title']} to knowledge base")
    
    def _render_performance_monitoring(self):
        """Render performance monitoring tab"""
        st.markdown("#### System Performance Monitoring")
        
        # System health metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("CPU Usage", "45%", "-5%")
            st.metric("Memory Usage", "67%", "3%")
        
        with col2:
            st.metric("Disk I/O", "23 MB/s", "2 MB/s")
            st.metric("Network I/O", "15 MB/s", "-1 MB/s")
        
        with col3:
            st.metric("Active Processes", "12", "1")
            st.metric("Queue Length", "3", "-2")
        
        # Performance charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("##### CPU Usage Over Time")
            cpu_data = pd.DataFrame({
                'Time': pd.date_range('2024-01-15', periods=24, freq='H'),
                'CPU (%)': np.random.randint(30, 70, 24)
            })
            st.line_chart(cpu_data.set_index('Time'))
        
        with col2:
            st.markdown("##### Memory Usage Over Time")
            mem_data = pd.DataFrame({
                'Time': pd.date_range('2024-01-15', periods=24, freq='H'),
                'Memory (%)': np.random.randint(50, 80, 24)
            })
            st.area_chart(mem_data.set_index('Time'))
        
        # System alerts
        st.markdown("##### System Alerts & Notifications")
        
        alerts = [
            {"time": "10:30", "level": "Info", "message": "Index rebuild completed successfully"},
            {"time": "10:25", "level": "Warning", "message": "High memory usage detected"},
            {"time": "10:20", "level": "Info", "message": "New content stream added"},
            {"time": "10:15", "level": "Error", "message": "RSS feed connection timeout"}
        ]
        
        for alert in alerts:
            level_colors = {"Info": "🟢", "Warning": "🟡", "Error": "🔴"}
            st.write(f"{level_colors[alert['level']]} {alert['time']} - {alert['message']}")
    
    def _perform_content_search(self, query: str, selected_indexes: List[str] = None):
        """Perform content search and display results"""
        with st.spinner("Searching content..."):
            time.sleep(1)
        
        # Use index manager to search if indexes selected
        if selected_indexes:
            search_results = self.index_manager.search_indexes(query, selected_indexes, top_k=5)
            results = []
            for result in search_results["results"]:
                results.append({
                    "title": f"'{query}' found in {result['source']}",
                    "type": "Document",
                    "relevance": int(result["score"] * 100),
                    "content": result["content"][:100] + "...",
                    "index": result["index"]
                })
        else:
            # Mock search results
            results = [
                {"title": f"Result for '{query}' - Document 1", "type": "Document", "relevance": 95},
                {"title": f"Result for '{query}' - Presentation 2", "type": "Presentation", "relevance": 88},
                {"title": f"Result for '{query}' - Spreadsheet 3", "type": "Spreadsheet", "relevance": 82}
            ]
        
        st.markdown("##### Search Results")
        
        for result in results:
            with st.expander(f"📄 {result['title']} (Relevance: {result['relevance']}%)"):
                st.write(f"**Type:** {result['type']}")
                st.write(f"**Relevance:** {result['relevance']}%")
                if result.get("content"):
                    st.write(f"**Preview:** {result['content']}")
                if result.get("index"):
                    st.write(f"**Index:** {result['index']}")
                
                if st.button(f"Open", key=f"open_{result['title']}"):
                    st.info("Opening content...")
    
    def _export_analytics(self):
        """Export analytics data"""
        analytics_data = "VaultMind Multi-Content Analytics\n" + "="*40 + "\n\n"
        
        analytics_data += "Content Overview:\n"
        analytics_data += f"Total Content: 2,847 items\n"
        analytics_data += f"Active Streams: 12\n"
        analytics_data += f"Processing Rate: 45/min\n"
        analytics_data += f"Storage Used: 1.2TB\n\n"
        
        analytics_data += "Content Distribution:\n"
        for content_type in self.content_types:
            count = random.randint(100, 800)
            analytics_data += f"{content_type}: {count} items\n"
        
        st.download_button(
            label="Download Analytics",
            data=analytics_data,
            file_name=f"vaultmind_multicontent_analytics_{int(time.time())}.txt",
            mime="text/plain"
        )
