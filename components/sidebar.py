"""
Sidebar Component for VaultMind
Handles navigation and user information display
"""

import streamlit as st
from typing import Optional
from auth import User, UserRole

class Sidebar:
    """Sidebar component for navigation and user info"""
    
    def __init__(self):
        self.navigation_items = [
            {"name": "Document Upload", "icon": "Upload", "key": "ingestion"},
            {"name": "Query Assistant", "icon": "Search", "key": "query"},
            {"name": "Chat Assistant", "icon": "Chat", "key": "chat"},
            {"name": "Agent Assistant", "icon": "Agent", "key": "agent"},
            {"name": "MCP Dashboard", "icon": "Dashboard", "key": "mcp", "admin_only": True},
            {"name": "Multi-Content Dashboard", "icon": "Content", "key": "multicontent"},
            {"name": "Excel & Data Visualization", "icon": "Chart", "key": "excel_viz"},
            {"name": "PowerBI Analytics", "icon": "Analytics", "key": "powerbi_analytics"},
            {"name": "AWS Credentials", "icon": "Cloud", "key": "aws_credentials"},
            {"name": "Tool Requests", "icon": "Tools", "key": "tool_requests", "non_admin_only": True},
            {"name": "Admin Panel", "icon": "Admin", "key": "admin", "admin_only": True}
        ]
    
    def render(self, current_user: Optional[User], auth_manager) -> str:
        """Render sidebar and return selected tab"""
        with st.sidebar:
            # Header
            st.markdown("""
            <div style="text-align: center; padding: 1rem; background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%); 
                        border-radius: 10px; color: white; margin-bottom: 1rem;">
                <h2>VaultMind</h2>
                <p>GenAI Knowledge Assistant</p>
            </div>
            """, unsafe_allow_html=True)
            
            # User information
            if current_user:
                st.markdown("#### User Information")
                st.info(f"**{current_user.username}**\n\nRole: {current_user.role.value.title()}")
                
                if st.button("Logout", use_container_width=True):
                    auth_manager.logout()
                    st.rerun()
                
                st.markdown("---")
            
            # Navigation
            st.markdown("#### Navigation")
            
            # Filter navigation items based on user role
            available_items = []
            for item in self.navigation_items:
                if item.get("admin_only", False):
                    if current_user and current_user.role == UserRole.ADMIN:
                        available_items.append(item)
                elif item.get("non_admin_only", False):
                    if current_user and current_user.role != UserRole.ADMIN:
                        available_items.append(item)
                else:
                    available_items.append(item)
            
            # Create navigation buttons
            selected_tab = st.session_state.get("selected_tab", "chat")
            
            for item in available_items:
                is_selected = selected_tab == item["key"]
                button_type = "primary" if is_selected else "secondary"
                
                if st.button(
                    f"{item['name']}", 
                    key=f"nav_{item['key']}",
                    type=button_type,
                    use_container_width=True
                ):
                    st.session_state.selected_tab = item["key"]
                    st.rerun()
            
            st.markdown("---")
            
            # System status
            st.markdown("#### System Status")
            st.success("Online")
            st.info("Last Updated: Just now")
            
            # Quick stats
            if current_user and current_user.role == UserRole.ADMIN:
                st.markdown("#### Quick Stats")
                st.metric("Active Users", "12")
                st.metric("Documents", "342")
                st.metric("Queries Today", "89")
            
            # Help section
            st.markdown("---")
            st.markdown("#### Help & Support")
            
            if st.button("Documentation", use_container_width=True):
                st.info("Documentation functionality")
            
            if st.button("Support", use_container_width=True):
                st.info("Support functionality")
            
            # Version info
            st.markdown("---")
            st.markdown("**VaultMind v2.0**")
            st.markdown("*Enterprise Edition*")
        
        return st.session_state.get("selected_tab", "chat")
