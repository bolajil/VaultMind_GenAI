"""
Header Component for VaultMind
Handles main application header and branding
"""

import streamlit as st
from typing import Optional
from auth import User

class Header:
    """Header component for main application branding"""
    
    def __init__(self):
        self.app_name = "VaultMind GenAI Knowledge Assistant"
        self.version = "2.0 Enterprise"
    
    def render(self, current_user: Optional[User] = None):
        """Render application header"""
        # Main header
        st.markdown("""
        <div style="background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%); 
                    padding: 1.5rem; border-radius: 10px; color: white; text-align: center; margin-bottom: 2rem;
                    text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">
            <h1 style="color: white; font-weight: bold; margin-bottom: 0.5rem;">🧠 VaultMind GenAI Knowledge Assistant</h1>
            <h3 style="color: #f1f5f9; font-weight: 600; margin-bottom: 0.5rem;">Enterprise-Ready AI Platform - Multi-Cloud Deployment</h3>
            <p style="color: #e2e8f0; font-weight: 500;">Advanced Document Intelligence & Knowledge Management System</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Status bar
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("System Status", "Online", "🟢")
        
        with col2:
            if current_user:
                st.metric("Current User", current_user.username, f"👤 {current_user.role.value.title()}")
            else:
                st.metric("Authentication", "Required", "🔒")
        
        with col3:
            st.metric("Platform", "Multi-Cloud", "☁️")
        
        with col4:
            st.metric("Version", self.version, "🚀")
    
    def render_tab_header(self, tab_name: str, description: str):
        """Render header for specific tab"""
        st.markdown(f"""
        <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; border-left: 4px solid #3b82f6; margin-bottom: 1rem;">
            <h2>{tab_name}</h2>
            <p style="margin: 0; color: #666;">{description}</p>
        </div>
        """, unsafe_allow_html=True)
