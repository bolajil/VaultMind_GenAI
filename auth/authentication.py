"""
VaultMind Authentication Module
Handles user authentication and session management
"""

import streamlit as st
import hashlib
from enum import Enum
from dataclasses import dataclass
from typing import Optional

class UserRole(Enum):
    VIEWER = "viewer"
    USER = "user"
    ADMIN = "admin"

@dataclass
class User:
    username: str
    role: UserRole
    email: Optional[str] = None

class VaultMindAuth:
    """Authentication manager for VaultMind"""
    
    def __init__(self):
        self.users = {
            "admin": {"password": "VaultMind2025!", "role": UserRole.ADMIN, "email": "admin@vaultmind.org"},
            "lanre": {"password": "lanre", "role": UserRole.USER, "email": "lanre@vaultmind.org"},
            "user": {"password": "user", "role": UserRole.USER, "email": "user@vaultmind.org"},
            "viewer": {"password": "viewer", "role": UserRole.VIEWER, "email": "viewer@vaultmind.org"}
        }
    
    def _hash_password(self, password: str) -> str:
        """Hash password for security"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username: str, password: str) -> bool:
        """Authenticate user credentials"""
        if username in self.users:
            return self.users[username]["password"] == password
        return False
    
    def get_user(self, username: str) -> Optional[User]:
        """Get user object by username"""
        if username in self.users:
            user_data = self.users[username]
            return User(
                username=username,
                role=user_data["role"],
                email=user_data.get("email")
            )
        return None
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get("authenticated", False)
    
    def get_current_user(self) -> Optional[User]:
        """Get current authenticated user"""
        if self.is_authenticated():
            username = st.session_state.get("username")
            return self.get_user(username)
        return None
    
    def login(self, username: str, password: str) -> bool:
        """Login user"""
        if self.authenticate(username, password):
            st.session_state.authenticated = True
            st.session_state.username = username
            user = self.get_user(username)
            st.session_state.user_role = user.role
            return True
        return False
    
    def logout(self):
        """Logout current user"""
        for key in ["authenticated", "username", "user_role"]:
            if key in st.session_state:
                del st.session_state[key]
    
    def show_login_page(self):
        """Display login page"""
        # Simple header with blue background instead of green
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 50%, #1e40af 100%); 
                    padding: 2rem; border-radius: 15px; color: white; text-align: center; margin-bottom: 2rem;
                    box-shadow: 0 8px 32px rgba(0,0,0,0.1);">
            <h1>VaultMind GenAI Knowledge Assistant</h1>
            <h3>Enterprise-Ready AI Platform</h3>
            <p>Secure Authentication Portal</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Login options tabs
        login_tabs = st.tabs(["Standard Login", "SSO Login", "Active Directory"])
        
        with login_tabs[0]:
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col2:
                st.markdown("### Standard Authentication")
                
                with st.form("login_form"):
                    username = st.text_input("Username", placeholder="Enter username")
                    password = st.text_input("Password", type="password", placeholder="Enter password")
                    remember_me = st.checkbox("Remember me")
                    submit = st.form_submit_button("Login", type="primary", use_container_width=True)
                    
                    if submit:
                        if self.login(username, password):
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.error("Invalid credentials")
                
                # Show available accounts for demo
                with st.expander("Demo Accounts"):
                    st.info("""
                    **Admin Account:** admin / VaultMind2025!
                    **User Account:** lanre / lanre
                    **Viewer Account:** viewer / viewer
                    """)
        
        with login_tabs[1]:
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col2:
                st.markdown("### Single Sign-On (SSO)")
                st.info("Enterprise SSO integration for seamless authentication")
                
                sso_provider = st.selectbox(
                    "Select SSO Provider",
                    ["Microsoft Azure AD", "Google Workspace", "Okta", "SAML 2.0", "OAuth 2.0"]
                )
                
                if st.button("Login with SSO", type="primary", use_container_width=True):
                    st.info(f"Redirecting to {sso_provider} authentication...")
                    st.warning("SSO integration requires enterprise configuration")
                
                st.markdown("---")
                st.markdown("**Benefits of SSO:**")
                st.write("• Single credentials across all enterprise applications")
                st.write("• Enhanced security with multi-factor authentication")
                st.write("• Centralized access management")
                st.write("• Compliance with enterprise security policies")
        
        with login_tabs[2]:
            col1, col2, col3 = st.columns([1, 2, 1])
            
            with col2:
                st.markdown("### Active Directory Integration")
                st.info("Connect with your organization's Active Directory")
                
                ad_domain = st.text_input("Domain", placeholder="company.com")
                ad_username = st.text_input("AD Username", placeholder="domain\\username")
                ad_password = st.text_input("AD Password", type="password")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    use_ldap = st.checkbox("Use LDAP")
                with col_b:
                    use_kerberos = st.checkbox("Use Kerberos")
                
                if st.button("Login with Active Directory", type="primary", use_container_width=True):
                    if ad_domain and ad_username and ad_password:
                        st.info("Authenticating with Active Directory...")
                        st.warning("AD integration requires enterprise configuration")
                    else:
                        st.error("Please provide domain, username, and password")
                
                st.markdown("---")
                st.markdown("**Active Directory Features:**")
                st.write("• Seamless integration with Windows environments")
                st.write("• Group-based role assignment")
                st.write("• Centralized user management")
                st.write("• Support for LDAP and Kerberos protocols")
    
    def has_permission(self, permission_or_role) -> bool:
        """Check if current user has required permission level"""
        if not self.is_authenticated():
            return False
        
        current_user = self.get_current_user()
        if not current_user:
            return False
        
        # Handle string permissions
        if isinstance(permission_or_role, str):
            # Admin has access to everything
            if current_user.role == UserRole.ADMIN:
                return True
            # Map string permissions to role requirements
            permission_map = {
                "agent_assistant": UserRole.ADMIN,
                "mcp_dashboard": UserRole.ADMIN,
                "powerbi_analytics": UserRole.ADMIN,
                "admin_panel": UserRole.ADMIN
            }
            required_role = permission_map.get(permission_or_role, UserRole.USER)
        else:
            required_role = permission_or_role
        
        role_hierarchy = {
            UserRole.VIEWER: 1,
            UserRole.USER: 2,
            UserRole.ADMIN: 3
        }
        
        return role_hierarchy.get(current_user.role, 0) >= role_hierarchy.get(required_role, 0)
