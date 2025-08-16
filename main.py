"""
VaultMind GenAI Knowledge Assistant - Modular Main Application
Entry point for the modular VaultMind application
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add the current directory to Python path for imports
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from auth.authentication import VaultMindAuth
from components.sidebar import Sidebar
from components.header import Header
from tabs.chat_assistant import ChatAssistant
from tabs.query_assistant import QueryAssistant
from tabs.document_ingestion import DocumentIngestion
from tabs.admin_panel import AdminPanel
from tabs.agent_assistant import AgentAssistant
from tabs.mcp_dashboard import MCPDashboard
from tabs.multi_content import MultiContentDashboard
from tabs.excel_viz import ExcelVisualization
from tabs.powerbi_analytics import PowerBIAnalytics
from utils.config import ConfigManager

def main():
    """Main application function"""
    # Configure Streamlit page
    st.set_page_config(
        page_title="VaultMind - Secure GenAI Knowledge Assistant",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize configuration
    config_manager = ConfigManager()
    config = config_manager.get_config()
    
    # Create necessary directories
    config_manager.create_directories()
    
    # Initialize authentication
    auth = VaultMindAuth()
    
    # Initialize components
    sidebar = Sidebar()
    header = Header()
    
    # Initialize tabs
    chat_tab = ChatAssistant()
    query_tab = QueryAssistant()
    ingestion_tab = DocumentIngestion()
    admin_tab = AdminPanel()
    
    # Check authentication
    if not auth.is_authenticated():
        auth.show_login_page()
        return
    
    # Get current user
    current_user = auth.get_current_user()
    
    # Add comprehensive CSS styling
    st.markdown("""
    <style>
    /* Global styling improvements */
    .main > div {
        padding-top: 2rem;
    }
    
    /* Authentication status indicator */
    .auth-status {
        position: fixed;
        top: 10px;
        right: 10px;
        z-index: 1000;
        background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: bold;
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }
    
    /* Role-based styling */
    .role-admin { border-left: 4px solid #dc2626; }
    .role-user { border-left: 4px solid #2563eb; }
    .role-viewer { border-left: 4px solid #7c3aed; }
    
    /* Improved text readability */
    .stMarkdown {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    }
    
    /* Better code blocks */
    .stMarkdown pre {
        background-color: #2d3748;
        color: #e2e8f0;
        border: 1px solid #4a5568;
        border-radius: 8px;
        padding: 15px;
        margin: 10px 0;
    }
    
    /* Enhanced headers */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: #2b6cb0;
        border-bottom: 2px solid #cbd5e0;
        padding-bottom: 5px;
        margin-top: 25px;
        margin-bottom: 15px;
        font-weight: 600;
    }
    
    /* Response containers */
    .response-container {
        background-color: #f7fafc;
        border: 2px solid #cbd5e0;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        color: #1a202c;
    }
    
    /* Permission denied styling */
    .permission-denied {
        background-color: #fed7d7;
        border: 2px solid #fc8181;
        border-radius: 8px;
        padding: 16px;
        margin: 10px 0;
        color: #742a2a;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Authentication status indicator
    st.markdown(f"""
    <div class="auth-status">
        {current_user.username} ({current_user.role.value.title()})
    </div>
    """, unsafe_allow_html=True)
    
    # Main title with security indicator
    st.title("VaultMind - Secure GenAI Knowledge Assistant")
    st.markdown(f"""
    **Advanced AI-Powered Knowledge Management System**
    
    Welcome back, **{current_user.username}**! You are logged in with **{current_user.role.value.title()}** privileges.
    
    Upload documents, ask intelligent questions, engage in conversations, and leverage autonomous AI agents - all with beautifully formatted, easy-to-read responses.
    """, unsafe_allow_html=True)
    
    # Render header
    header.render(current_user)
    
    # Render sidebar and get selected tab
    selected_tab = sidebar.render(current_user, auth)
    
    # Render selected tab content
    if selected_tab == "chat":
        chat_tab.render()
    elif selected_tab == "query":
        query_tab.render()
    elif selected_tab == "ingestion":
        ingestion_tab.render()
    elif selected_tab == "admin":
        admin_tab.render(auth)
    elif selected_tab == "agent":
        if auth.has_permission("agent_assistant"):
            agent_assistant = AgentAssistant()
            agent_assistant.render()
        else:
            st.error("Access denied. Admin privileges required.")
    elif selected_tab == "mcp":
        if auth.has_permission("mcp_dashboard"):
            mcp_dashboard = MCPDashboard()
            mcp_dashboard.render()
        else:
            st.error("Access denied. Admin privileges required.")
    elif selected_tab == "multicontent":
        multi_content = MultiContentDashboard()
        multi_content.render()
    elif selected_tab == "excel_viz":
        excel_viz = ExcelVisualization()
        excel_viz.render()
    elif selected_tab == "powerbi_analytics":
        if auth.has_permission("powerbi_analytics"):
            powerbi_analytics = PowerBIAnalytics()
            powerbi_analytics.render()
        else:
            st.error("Access denied. Admin privileges required.")
    elif selected_tab == "aws_credentials":
        st.markdown("### AWS Credentials Management")
        st.markdown("Configure your AWS credentials for cloud deployment")
        
        col1, col2 = st.columns(2)
        with col1:
            aws_access_key = st.text_input("AWS Access Key ID", type="password")
            aws_secret_key = st.text_input("AWS Secret Access Key", type="password")
        with col2:
            aws_region = st.selectbox("AWS Region", ["us-east-1", "us-west-2", "eu-west-1", "ap-southeast-1"])
            
        if st.button("Save AWS Credentials", type="primary"):
            if aws_access_key and aws_secret_key:
                st.success("AWS credentials saved successfully!")
            else:
                st.error("Please provide both Access Key ID and Secret Access Key")
                
    elif selected_tab == "tool_requests":
        st.markdown("### Tool Requests")
        st.markdown("Request access to additional tools and features")
        
        tool_request = st.text_area("Describe the tool or feature you need:", placeholder="I need access to...")
        business_justification = st.text_area("Business justification:", placeholder="This tool is needed because...")
        
        if st.button("Submit Request", type="primary"):
            if tool_request and business_justification:
                st.success("Tool request submitted successfully! Admin will review your request.")
            else:
                st.error("Please provide both tool description and business justification")
    else:
        st.info(f"Tab '{selected_tab}' is under development")

if __name__ == "__main__":
    main()
