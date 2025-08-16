"""
Tabs package for VaultMind modular dashboard
"""

from .chat_assistant import ChatAssistant
from .query_assistant import QueryAssistant  
from .document_ingestion import DocumentIngestion
from .admin_panel import AdminPanel
from .agent_assistant import AgentAssistant
from .mcp_dashboard import MCPDashboard
from .multi_content import MultiContentDashboard
from .excel_viz import ExcelVisualization
from .powerbi_analytics import PowerBIAnalytics

__all__ = ['ChatAssistant', 'AdminPanel', 'QueryAssistant', 'DocumentIngestion', 'AgentAssistant', 'MCPDashboard', 'MultiContentDashboard', 'ExcelVisualization', 'PowerBIAnalytics']
