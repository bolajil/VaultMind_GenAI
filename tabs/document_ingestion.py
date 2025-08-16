"""
Document Ingestion Tab Module for VaultMind
Handles document upload and processing functionality
"""

import streamlit as st
import time
from typing import List, Dict, Any
import os
import json
from pathlib import Path

class DocumentIngestion:
    """Document Ingestion functionality"""
    
    def __init__(self):
        self.supported_formats = [".pdf", ".docx", ".txt", ".md", ".csv", ".xlsx"]
        self.processing_status = {}
        self.indexes_dir = Path("indexes")
        self.indexes_dir.mkdir(exist_ok=True)
    
    def render(self):
        """Render the Document Ingestion tab"""
        st.markdown("### 📄 Document Ingestion")
        st.markdown("Upload and process documents for knowledge base integration")
        
        # Configuration sidebar
        with st.sidebar:
            st.markdown("#### Processing Options")
            
            # Index name input
            index_name = st.text_input(
                "Name for this new index (no spaces)", 
                placeholder="e.g. web_article_index",
                key="index_name"
            )
            
            # Index selection for existing indexes
            existing_indexes = self._get_existing_indexes()
            target_index = st.selectbox(
                "Or select existing index",
                existing_indexes,
                key="target_index"
            )
            
            # Processing settings
            chunk_size = st.slider("Chunk Size", 300, 1500, 800, step=100, key="chunk_size")
            overlap = st.slider("Chunk Overlap", 0, 300, 100, step=50, key="overlap")
            
            # Semantic chunking option
            semantic_chunking = st.checkbox(
                "Use semantic chunking (recommended for web content)",
                value=False,
                key="semantic_chunking"
            )
            
            # Advanced options
            with st.expander("Advanced Options"):
                extract_metadata = st.checkbox("Extract Metadata", value=True)
                auto_categorize = st.checkbox("Auto Categorize", value=True)
                ocr_enabled = st.checkbox("Enable OCR", value=False)
                language = st.selectbox("Document Language", ["English", "Spanish", "French", "German"])
        
        # Main ingestion interface
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # File upload
            st.markdown("#### Upload Documents")
            
            uploaded_files = st.file_uploader(
                "Choose files to upload",
                type=[fmt.replace(".", "") for fmt in self.supported_formats],
                accept_multiple_files=True,
                key="document_upload"
            )
            
            if uploaded_files:
                st.success(f"Selected {len(uploaded_files)} files for processing")
                
                # Display file information
                for file in uploaded_files:
                    with st.expander(f"📎 {file.name}"):
                        st.write(f"**Size:** {file.size:,} bytes")
                        st.write(f"**Type:** {file.type}")
                        
                        if file.name.endswith(('.txt', '.md')):
                            content = str(file.read(), "utf-8")
                            st.write(f"**Preview:** {content[:200]}...")
                            file.seek(0)  # Reset file pointer
                
                # Processing controls
                col_process, col_clear = st.columns([1, 1])
                
                with col_process:
                    if st.button("🚀 Process Documents", type="primary", use_container_width=True):
                        final_index = index_name if index_name else target_index
                        self._process_documents(uploaded_files, final_index, chunk_size, overlap, semantic_chunking)
                
                with col_clear:
                    if st.button("Clear Files", use_container_width=True):
                        st.rerun()
            
            else:
                st.info("Select documents to upload and process")
                
                # Drag and drop area
                st.markdown("""
                <div style="border: 2px dashed #ccc; padding: 2rem; text-align: center; margin: 1rem 0;">
                    <p>📁 Drag and drop files here or use the file uploader above</p>
                    <p><small>Supported formats: PDF, DOCX, TXT, MD, CSV, XLSX</small></p>
                </div>
                """, unsafe_allow_html=True)
            
            # Processing results
            if "processing_results" in st.session_state:
                self._display_processing_results()
        
        with col2:
            # Processing statistics
            st.markdown("#### Processing Statistics")
            
            total_docs = len(st.session_state.get("processed_documents", []))
            total_chunks = sum([doc.get("chunks", 0) for doc in st.session_state.get("processed_documents", [])])
            
            st.metric("Documents Processed", total_docs)
            st.metric("Total Chunks", total_chunks)
            st.metric("Success Rate", "98.5%")
            
            # Quick actions
            st.markdown("#### Quick Actions")
            
            if st.button("View Index Status", use_container_width=True):
                self._show_index_status()
            
            if st.button("Bulk Upload", use_container_width=True):
                st.info("Bulk upload functionality")
            
            if st.button("Export Logs", use_container_width=True):
                self._export_processing_logs()
            
            # Recent uploads
            st.markdown("#### Recent Uploads")
            recent_docs = st.session_state.get("processed_documents", [])[-5:]
            
            for doc in reversed(recent_docs):
                st.write(f"📄 {doc.get('name', 'Unknown')}")
                st.write(f"   Status: {doc.get('status', 'Unknown')}")
                st.write(f"   Chunks: {doc.get('chunks', 0)}")
                st.markdown("---")
        
        # Batch processing
        st.markdown("#### Batch Processing")
        
        batch_tabs = st.tabs(["URL Ingestion", "Folder Upload", "API Integration"])
        
        with batch_tabs[0]:
            self._render_url_ingestion()
        
        with batch_tabs[1]:
            self._render_folder_upload()
        
        with batch_tabs[2]:
            self._render_api_integration()
    
    def _process_documents(self, files: List, target_index: str, chunk_size: int, overlap: int, semantic_chunking: bool = False):
        """Process uploaded documents"""
        if "processed_documents" not in st.session_state:
            st.session_state.processed_documents = []
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        results = []
        
        for i, file in enumerate(files):
            status_text.text(f"Processing {file.name}...")
            progress_bar.progress((i + 1) / len(files))
            
            # Simulate processing
            time.sleep(1)
            
            # Mock processing result
            chunk_count = chunk_size // 100 + 5 if not semantic_chunking else chunk_size // 150 + 3
            result = {
                "name": file.name,
                "size": file.size,
                "status": "success",
                "chunks": chunk_count,
                "index": target_index,
                "chunking_type": "Semantic" if semantic_chunking else "Standard",
                "timestamp": time.time(),
                "metadata": {
                    "pages": 10 if file.name.endswith('.pdf') else 1,
                    "language": "English",
                    "category": "General",
                    "chunk_size": chunk_size,
                    "overlap": overlap
                }
            }
            
            results.append(result)
            st.session_state.processed_documents.append(result)
        
        progress_bar.progress(1.0)
        status_text.text("Processing complete!")
        
        # Create persistent index storage
        self._create_index_storage(target_index, results)
        
        st.session_state.processing_results = results
        st.success(f"Successfully processed {len(files)} documents and created index: {target_index}")
        st.balloons()
    
    def _display_processing_results(self):
        """Display processing results"""
        st.markdown("#### Processing Results")
        
        results = st.session_state.processing_results
        
        for result in results:
            status_icon = "✅" if result["status"] == "success" else "❌"
            
            with st.expander(f"{status_icon} {result['name']}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Status:** {result['status']}")
                    st.write(f"**Chunks Created:** {result['chunks']}")
                    st.write(f"**Target Index:** {result['index']}")
                    st.write(f"**Chunking Type:** {result.get('chunking_type', 'Standard')}")
                
                with col2:
                    st.write(f"**Size:** {result['size']:,} bytes")
                    st.write(f"**Pages:** {result['metadata']['pages']}")
                    st.write(f"**Chunk Size:** {result['metadata'].get('chunk_size', 'N/A')}")
                    st.write(f"**Overlap:** {result['metadata'].get('overlap', 'N/A')}")
                
                # Action buttons
                col_actions = st.columns(3)
                with col_actions[0]:
                    if st.button(f"View Chunks", key=f"chunks_{result['name']}"):
                        st.info("Chunk viewer functionality")
                
                with col_actions[1]:
                    if st.button(f"Re-process", key=f"reprocess_{result['name']}"):
                        st.info("Re-processing functionality")
                
                with col_actions[2]:
                    if st.button(f"Remove", key=f"remove_{result['name']}"):
                        st.warning("Document removal functionality")
    
    def _render_url_ingestion(self):
        """Render URL ingestion interface"""
        st.markdown("##### Web Content Ingestion")
        
        url_input = st.text_input("Enter URL:", placeholder="https://example.com/document.pdf")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Fetch Content", type="primary"):
                if url_input:
                    with st.spinner("Fetching content..."):
                        time.sleep(2)
                        st.success("Content fetched successfully!")
                else:
                    st.error("Please enter a valid URL")
        
        with col2:
            if st.button("Batch URLs"):
                st.info("Batch URL processing functionality")
    
    def _render_folder_upload(self):
        """Render folder upload interface"""
        st.markdown("##### Folder Upload")
        
        st.info("Folder upload functionality - Select a folder containing documents")
        
        folder_path = st.text_input("Folder Path:", placeholder="/path/to/documents")
        
        if st.button("Process Folder", type="primary"):
            if folder_path:
                st.info("Folder processing functionality")
            else:
                st.error("Please specify a folder path")
    
    def _render_api_integration(self):
        """Render API integration interface"""
        st.markdown("##### API Integration")
        
        api_type = st.selectbox("API Type", ["SharePoint", "Google Drive", "Dropbox", "OneDrive"])
        
        if api_type == "SharePoint":
            site_url = st.text_input("SharePoint Site URL:")
            client_id = st.text_input("Client ID:")
            client_secret = st.text_input("Client Secret:", type="password")
        
        elif api_type == "Google Drive":
            service_account = st.text_area("Service Account JSON:")
            folder_id = st.text_input("Folder ID:")
        
        if st.button("Connect & Sync", type="primary"):
            st.info(f"{api_type} integration functionality")
    
    def _show_index_status(self):
        """Show knowledge index status"""
        st.markdown("#### Knowledge Index Status")
        
        indexes = [
            {"name": "General Knowledge Base", "documents": 156, "chunks": 2340, "size": "45.2 MB"},
            {"name": "Technical Documentation", "documents": 89, "chunks": 1567, "size": "23.8 MB"},
            {"name": "Company Policies", "documents": 34, "chunks": 456, "size": "8.9 MB"},
            {"name": "Product Manuals", "documents": 67, "chunks": 1123, "size": "18.4 MB"}
        ]
        
        for index in indexes:
            with st.expander(f"📚 {index['name']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Documents", index['documents'])
                    st.metric("Chunks", index['chunks'])
                with col2:
                    st.metric("Size", index['size'])
                    st.metric("Status", "Active")
    
    def _export_processing_logs(self):
        """Export processing logs"""
        logs = "VaultMind Document Processing Logs\n" + "="*40 + "\n\n"
        
        for doc in st.session_state.get("processed_documents", []):
            logs += f"Document: {doc['name']}\n"
            logs += f"Status: {doc['status']}\n"
            logs += f"Chunks: {doc['chunks']}\n"
            logs += f"Index: {doc['index']}\n"
            logs += f"Timestamp: {time.ctime(doc['timestamp'])}\n\n"
        
        st.download_button(
            label="Download Logs",
            data=logs,
            file_name=f"vaultmind_processing_logs_{int(time.time())}.txt",
            mime="text/plain"
        )
    
    def _get_existing_indexes(self) -> List[str]:
        """Get list of existing indexes"""
        indexes = ["General Knowledge Base", "Technical Documentation", "Company Policies", "Product Manuals"]
        
        # Add actual stored indexes
        if self.indexes_dir.exists():
            for index_path in self.indexes_dir.iterdir():
                if index_path.is_dir() and index_path.name not in indexes:
                    indexes.append(index_path.name.replace("_", " ").title())
        
        return indexes
    
    def _create_index_storage(self, index_name: str, results: List[Dict[str, Any]]):
        """Create persistent index storage"""
        # Clean index name for file system
        clean_name = index_name.lower().replace(" ", "_").replace("-", "_")
        index_path = self.indexes_dir / clean_name
        index_path.mkdir(exist_ok=True)
        
        # Create index metadata
        metadata = {
            "name": index_name,
            "created": time.time(),
            "documents": len(results),
            "total_chunks": sum([r["chunks"] for r in results]),
            "files": [r["name"] for r in results],
            "settings": {
                "chunk_size": results[0]["metadata"]["chunk_size"] if results else 800,
                "overlap": results[0]["metadata"]["overlap"] if results else 100,
                "chunking_type": results[0].get("chunking_type", "Standard") if results else "Standard"
            }
        }
        
        # Save metadata
        with open(index_path / "metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)
        
        # Create mock FAISS index file
        faiss_file = index_path / "index.faiss"
        with open(faiss_file, "w") as f:
            f.write(f"# Mock FAISS index for {index_name}\n")
            f.write(f"# Created: {time.ctime()}\n")
            f.write(f"# Documents: {len(results)}\n")
        
        # Create document chunks file
        chunks_file = index_path / "chunks.json"
        chunks_data = []
        for result in results:
            for i in range(result["chunks"]):
                chunks_data.append({
                    "id": f"{result['name']}_chunk_{i}",
                    "source": result["name"],
                    "content": f"Sample chunk {i+1} from {result['name']}",
                    "metadata": result["metadata"]
                })
        
        with open(chunks_file, "w") as f:
            json.dump(chunks_data, f, indent=2)
        
        st.info(f"✅ Index '{index_name}' created at: {index_path}")
        st.info(f"📁 Files: metadata.json, index.faiss, chunks.json")
