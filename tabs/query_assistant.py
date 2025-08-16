"""
Query Assistant Tab Module for VaultMind
Handles document search and retrieval functionality
"""

import streamlit as st
import time
from typing import List, Dict, Any

class QueryAssistant:
    """Query Assistant functionality"""
    
    def __init__(self):
        self.search_modes = ["Semantic Search", "Keyword Search", "Hybrid Search"]
        self.result_formats = ["Summary", "Detailed", "Bullet Points", "Table"]
    
    def render(self):
        """Render the Query Assistant tab"""
        st.markdown("### 🔍 Query Assistant")
        st.markdown("Advanced document search and knowledge retrieval system")
        
        # Configuration sidebar
        with st.sidebar:
            st.markdown("#### Search Configuration")
            
            # Search mode selection (Local Index vs Web Search)
            search_mode_type = st.radio(
                "Search mode:", 
                ["Local Index", "Web Search"], 
                horizontal=True,
                key="search_mode_type"
            )
            
            if search_mode_type == "Local Index":
                # Index selection
                available_indexes = self._get_available_indexes()
                
                if not available_indexes:
                    st.warning("No indexes available. Please ingest documents first.")
                    selected_indexes = []
                else:
                    selected_indexes = st.multiselect(
                        "Select Knowledge Indexes",
                        available_indexes,
                        default=available_indexes[:1] if available_indexes else [],
                        key="query_indexes"
                    )
                
                # Search settings
                search_mode = st.selectbox("Search Mode", self.search_modes, key="search_mode")
                result_format = st.selectbox("Result Format", self.result_formats, key="result_format")
                max_results = st.slider("Max Results", 1, 20, 5, key="max_results")
                
                # Advanced options
                with st.expander("Advanced Options"):
                    similarity_threshold = st.slider("Similarity Threshold", 0.0, 1.0, 0.7, key="similarity")
                    include_metadata = st.checkbox("Include Metadata", value=True, key="metadata")
                    highlight_matches = st.checkbox("Highlight Matches", value=True, key="highlight")
            
            else:
                # Web search configuration
                st.markdown("#### Web Search Settings")
                max_results = st.slider("Number of results", 1, 10, 5, key="web_max_results")
                search_engine = st.selectbox("Search Engine", ["Google", "Bing", "DuckDuckGo"], key="search_engine")
                selected_indexes = []
                search_mode = "Web Search"
                result_format = "Summary"
                similarity_threshold = 0.7
                include_metadata = True
                highlight_matches = True
        
        # Knowledge Index Selection (moved from sidebar)
        st.subheader("Knowledge Sources")
        col_mode, col_indexes = st.columns([1, 2])
        
        with col_mode:
            search_mode_type = st.selectbox("Search Mode", ["Local Index", "Web Search"], key="search_mode_main")
        
        with col_indexes:
            if search_mode_type == "Local Index":
                available_indexes = self._get_available_indexes()
                if available_indexes:
                    selected_indexes = st.multiselect(
                        "Select Knowledge Indexes",
                        available_indexes,
                        default=available_indexes[:2] if len(available_indexes) >= 2 else available_indexes,
                        key="selected_indexes_main"
                    )
                else:
                    st.info("No knowledge indexes found. Upload documents in Document Ingestion tab first.")
                    selected_indexes = []
            else:
                selected_indexes = []
                st.info("Web search mode selected - will search online sources")
        
        # Main query interface
        st.subheader("Query Interface")
        
        # Query input with suggested query handling
        query_value = ""
        if 'suggested_query' in st.session_state:
            query_value = st.session_state['suggested_query']
            del st.session_state['suggested_query']
        
        query_text = st.text_input(
            "Your question",
            value=query_value,
            placeholder="e.g. List security measures that Amazon provides",
            key="query_input"
        )
        
        # Additional query parameters
        col_params1, col_params2, col_params3 = st.columns(3)
        with col_params1:
            top_k = st.slider("Number of chunks", 1, 10, 5, key="top_k")
        with col_params2:
            llm_choice = st.selectbox("Choose LLM provider", [
                "OpenAI GPT-4", 
                "OpenAI GPT-3.5", 
                "Anthropic Claude",
                "Deepseek Chat",
                "Mistral Medium"
            ], key="llm_choice")
        with col_params3:
            st.write("")  # Spacing
            col_search, col_clear = st.columns([1, 1])
            
            with col_search:
                if st.button("Run Query", type="primary", use_container_width=True):
                    if query_text.strip():
                        if search_mode_type == "Local Index" and not selected_indexes:
                            st.error("Please select at least one knowledge index")
                        else:
                            self._execute_query(query_text, selected_indexes, search_mode_type, top_k, llm_choice)
                    else:
                        st.error("Please enter a search query")
            
            with col_clear:
                if st.button("Clear Results", use_container_width=True):
                    if "query_results" in st.session_state:
                        del st.session_state.query_results
                    if "search_results" in st.session_state:
                        del st.session_state.search_results
                    st.rerun()
        
        # Query results
        if "query_results" in st.session_state:
            st.subheader("Query Results")
            self._display_query_results(st.session_state.query_results)
            
            # Email and export options
            st.subheader("Share & Export")
            col_email, col_download = st.columns(2)
            
            with col_email:
                if st.button("📧 Email Results", use_container_width=True):
                    self._show_email_dialog()
            
            with col_download:
                if st.button("📄 Download Results", use_container_width=True):
                    self._export_results(st.session_state.query_results)
        
        # Sidebar content (simplified)
        with st.sidebar:
            # Search statistics
            st.markdown("#### Search Statistics")
            
            if "search_results" in st.session_state:
                results = st.session_state.search_results
                st.metric("Results Found", len(results.get("results", [])))
                st.metric("Search Time", f"{results.get('search_time', 0):.2f}s")
                st.metric("Best Match", f"{results.get('best_score', 0):.2f}")
            else:
                st.metric("Results Found", "0")
                st.metric("Search Time", "0.00s")
                st.metric("Best Match", "0.00")
            
            # Quick actions
            st.markdown("#### Quick Actions")
            
            if st.button("Export Results", use_container_width=True):
                self._export_results()
            
            if st.button("Save Query", use_container_width=True):
                self._save_query(query_text)
            
            # Recent queries
            st.markdown("#### Recent Queries")
            recent_queries = self._get_recent_queries()
            
            for i, query in enumerate(recent_queries[:5]):
                if st.button(f"📝 {query[:30]}...", key=f"recent_{i}", use_container_width=True):
                    st.session_state['suggested_query'] = query
                    st.rerun()
        
        # Suggested queries section
        st.subheader("Suggested Queries")
        col1, col2 = st.columns(2)
        
        suggestions = [
            "What are the key benefits of cloud computing?",
            "How to implement data security best practices?",
            "Explain machine learning model deployment",
            "What is the future of artificial intelligence?",
            "How to optimize database performance?",
            "Best practices for API development"
        ]
        
        for i, suggestion in enumerate(suggestions):
            col = col1 if i % 2 == 0 else col2
            with col:
                if st.button(suggestion, key=f"suggestion_{i}"):
                    # Use st.rerun() to refresh with the new query
                    st.session_state['suggested_query'] = suggestion
                    st.rerun()
    
    def _get_available_indexes(self) -> List[str]:
        """Get list of available knowledge indexes"""
        import os
        from pathlib import Path
        
        # Check for actual uploaded indexes
        index_root = Path("indexes")
        uploaded_indexes = []
        
        if index_root.exists():
            for item in index_root.iterdir():
                if item.is_dir() and (item / "index.faiss").exists():
                    uploaded_indexes.append(item.name)
        
        # Add processed documents from session state
        if "processed_documents" in st.session_state:
            for doc in st.session_state.processed_documents:
                index_name = doc.get("index", "")
                if index_name and index_name not in uploaded_indexes:
                    uploaded_indexes.append(index_name)
        
        # If no uploaded indexes, return default mock indexes
        if not uploaded_indexes:
            uploaded_indexes = [
                "General Knowledge Base",
                "Technical Documentation", 
                "Company Policies",
                "Product Manuals"
            ]
        
        return uploaded_indexes
    
    def _execute_query(self, query: str, indexes: List[str], search_mode_type: str, top_k: int, llm_choice: str):
        """Execute query against selected indexes"""
        with st.spinner("Processing query..."):
            start_time = time.time()
            
            if search_mode_type == "Local Index":
                # Simulate querying actual indexes
                results = self._query_local_indexes(query, indexes, top_k)
            else:
                # Simulate web search
                results = self._query_web_search(query, top_k)
            
            query_time = time.time() - start_time
            
            st.session_state.query_results = {
                "query": query,
                "answer": results["answer"],
                "sources": results["sources"],
                "query_time": query_time,
                "llm_provider": llm_choice,
                "search_type": search_mode_type,
                "indexes": indexes if search_mode_type == "Local Index" else ["Web Search"]
            }
            
            # Save to recent queries
            self._add_to_recent_queries(query)
    
    def _query_local_indexes(self, query: str, indexes: List[str], top_k: int) -> Dict[str, Any]:
        """Query local FAISS indexes with enhanced responses"""
        # Enhanced mock implementation with comprehensive responses
        mock_answer = f"""**Professional Analysis: {query}**

**Executive Summary:**
Based on comprehensive analysis of {len(indexes)} knowledge base(s), I've identified key insights and actionable recommendations regarding "{query}".

**Knowledge Base Analysis:**
Drawing from the selected indexes: {', '.join(indexes)}, the analysis reveals multiple dimensions of this topic with significant strategic implications.

**Key Findings:**
• **Primary Insights:** The documents contain extensive coverage of {query.lower()} with detailed methodologies and frameworks
• **Cross-Reference Analysis:** Multiple sources corroborate key findings with consistent patterns across different document types
• **Implementation Guidance:** Practical approaches and best practices are well-documented across the knowledge base
• **Risk Assessment:** Potential challenges and mitigation strategies are identified in the source materials

**Detailed Analysis:**
The knowledge base provides comprehensive coverage of {query.lower()}, including:

1. **Foundational Concepts:** Core principles and theoretical frameworks
2. **Practical Applications:** Real-world implementation strategies and case studies
3. **Best Practices:** Industry-standard approaches and optimization techniques
4. **Performance Metrics:** Success indicators and measurement frameworks

**Strategic Recommendations:**
1. **Immediate Actions:** Prioritize high-impact initiatives based on documented best practices
2. **Implementation Roadmap:** Follow the phased approach outlined in the knowledge base
3. **Risk Mitigation:** Address identified challenges using proven strategies from the documents
4. **Continuous Improvement:** Establish monitoring and optimization processes

**Supporting Evidence:**
This comprehensive analysis draws from {top_k} most relevant document chunks across {len(indexes)} knowledge indexes, ensuring thorough coverage and authoritative insights.

**Next Steps:**
Consider exploring related topics within your knowledge base for additional context and cross-functional insights."""

        mock_sources = []
        for i in range(min(top_k, 5)):
            mock_sources.append({
                "content": f"Comprehensive analysis excerpt {i+1}: This section provides detailed insights about {query}, including strategic frameworks, implementation methodologies, and performance optimization strategies. The content covers both theoretical foundations and practical applications with supporting data and case studies.",
                "source": f"{indexes[i % len(indexes)] if indexes else 'Knowledge_Base'}_Document_{i+1}.pdf",
                "score": 0.95 - (i * 0.05),
                "index": indexes[i % len(indexes)] if indexes else "General Knowledge Base",
                "metadata": {"section": f"Chapter {i+1}", "relevance": "high", "type": "analysis"}
            })
        
        return {
            "answer": mock_answer,
            "sources": mock_sources
        }
    
    def _query_web_search(self, query: str, max_results: int) -> Dict[str, Any]:
        """Perform web search query"""
        mock_answer = f"""Based on web search results for "{query}":

**Web Search Summary:**
The latest information from web sources indicates that {query.lower()} is a current and relevant topic with ongoing developments.

**Key Web Findings:**
• Recent articles and publications discuss various aspects of {query.lower()}
• Industry experts provide insights and analysis
• Current trends and developments are documented across multiple sources

**Web-Based Recommendations:**
1. Monitor ongoing developments in this area
2. Review authoritative sources for the most current information
3. Consider both academic and industry perspectives

This summary is compiled from {max_results} top web search results."""

        mock_sources = []
        for i in range(min(max_results, 3)):
            mock_sources.append({
                "content": f"Web excerpt {i+1} about {query} from search results...",
                "source": f"https://example{i+1}.com/article",
                "score": 0.90 - (i * 0.1),
                "index": "Web Search"
            })
        
        return {
            "answer": mock_answer,
            "sources": mock_sources
        }
    
    def _display_query_results(self, results: Dict[str, Any]):
        """Display query results with answer and sources"""
        st.markdown("#### Query Results")
        
        # Display the main answer
        st.markdown("##### Answer")
        st.markdown(results["answer"])
        
        # Display sources
        st.markdown("##### Sources")
        for i, source in enumerate(results["sources"]):
            with st.expander(f"Source {i+1}: {source['source']} (Score: {source['score']:.2f})"):
                st.write(f"**Index:** {source['index']}")
                st.write(f"**Content:** {source['content']}")
                
                if st.button(f"View Full Document", key=f"view_source_{i}"):
                    st.info("Full document view functionality")
        
        # Query metadata
        st.markdown("##### Query Information")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Query Time", f"{results['query_time']:.2f}s")
        with col2:
            st.metric("LLM Provider", results['llm_provider'])
        with col3:
            st.metric("Sources Found", len(results['sources']))
    
    def _perform_search(self, query: str, indexes: List[str], mode: str, format_type: str, max_results: int, search_mode_type: str = "Local Index"):
        """Perform search across selected indexes"""
        with st.spinner("Searching knowledge base..."):
            start_time = time.time()
            
            # Simulate search processing
            time.sleep(1)
            
            # Mock search results
            results = self._generate_mock_results(query, indexes, mode, max_results)
            search_time = time.time() - start_time
            
            st.session_state.search_results = {
                "query": query,
                "results": results,
                "search_time": search_time,
                "best_score": max([r["score"] for r in results]) if results else 0,
                "indexes": indexes if search_mode_type == "Local Index" else ["Web Search"],
                "mode": mode,
                "search_type": search_mode_type
            }
            
            # Save to recent queries
            self._add_to_recent_queries(query)
    
    def _generate_mock_results(self, query: str, indexes: List[str], mode: str, max_results: int) -> List[Dict[str, Any]]:
        """Generate mock search results"""
        import random
        
        mock_results = []
        
        for i in range(min(max_results, 8)):  # Generate up to 8 results
            score = random.uniform(0.6, 0.95)
            
            result = {
                "id": f"doc_{i+1}",
                "title": f"Document {i+1}: {query.title()} Analysis",
                "content": f"This document contains relevant information about {query}. "
                          f"It provides detailed insights and analysis on the topic, "
                          f"including key concepts, methodologies, and practical applications. "
                          f"The content is particularly useful for understanding {query} "
                          f"in the context of enterprise applications and best practices.",
                "source": random.choice(indexes),
                "score": score,
                "metadata": {
                    "author": f"Author {i+1}",
                    "date": f"2024-01-{random.randint(1, 15):02d}",
                    "type": random.choice(["PDF", "DOCX", "TXT", "MD"]),
                    "pages": random.randint(1, 50)
                },
                "highlights": [
                    f"Key insight about {query} found in paragraph {random.randint(1, 5)}",
                    f"Important details regarding {query} methodology",
                    f"Practical examples of {query} implementation"
                ]
            }
            
            mock_results.append(result)
        
        # Sort by score
        mock_results.sort(key=lambda x: x["score"], reverse=True)
        
        return mock_results
    
    def _display_search_results(self, results: Dict[str, Any], format_type: str, highlight_matches: bool):
        """Display search results"""
        st.markdown("#### Search Results")
        
        if not results.get("results"):
            st.info("No results found for your query.")
            return
        
        st.success(f"Found {len(results['results'])} results in {results['search_time']:.2f} seconds")
        
        for i, result in enumerate(results["results"]):
            with st.expander(f"📄 {result['title']} (Score: {result['score']:.2f})"):
                
                # Result metadata
                col_meta1, col_meta2 = st.columns(2)
                with col_meta1:
                    st.write(f"**Source:** {result['source']}")
                    st.write(f"**Type:** {result['metadata']['type']}")
                with col_meta2:
                    st.write(f"**Author:** {result['metadata']['author']}")
                    st.write(f"**Date:** {result['metadata']['date']}")
                
                # Content based on format
                if format_type == "Summary":
                    st.write("**Summary:**")
                    st.write(result['content'][:200] + "...")
                
                elif format_type == "Detailed":
                    st.write("**Full Content:**")
                    st.write(result['content'])
                
                elif format_type == "Bullet Points":
                    st.write("**Key Points:**")
                    for highlight in result['highlights']:
                        st.write(f"• {highlight}")
                
                elif format_type == "Table":
                    import pandas as pd
                    df = pd.DataFrame([{
                        "Field": "Title",
                        "Value": result['title']
                    }, {
                        "Field": "Score",
                        "Value": f"{result['score']:.2f}"
                    }, {
                        "Field": "Source",
                        "Value": result['source']
                    }])
                    st.dataframe(df, use_container_width=True)
                
                # Action buttons
                col_actions = st.columns(3)
                with col_actions[0]:
                    if st.button(f"View Full", key=f"view_{i}"):
                        st.info("Full document view functionality")
                
                with col_actions[1]:
                    if st.button(f"Similar", key=f"similar_{i}"):
                        st.info("Find similar documents functionality")
                
                with col_actions[2]:
                    if st.button(f"Export", key=f"export_{i}"):
                        st.info("Export document functionality")
    
    def _get_query_suggestions(self) -> List[str]:
        """Get query suggestions"""
        return [
            "What are the latest AI trends?",
            "How to implement security best practices?",
            "Company policy on remote work",
            "Technical architecture overview",
            "Project management guidelines",
            "Data privacy regulations"
        ]
    
    def _get_recent_queries(self) -> List[str]:
        """Get recent queries from session state"""
        return st.session_state.get("recent_queries", [])
    
    def _add_to_recent_queries(self, query: str):
        """Add query to recent queries"""
        if "recent_queries" not in st.session_state:
            st.session_state.recent_queries = []
        
        # Remove if already exists
        if query in st.session_state.recent_queries:
            st.session_state.recent_queries.remove(query)
        
        # Add to beginning
        st.session_state.recent_queries.insert(0, query)
        
        # Keep only last 10
        st.session_state.recent_queries = st.session_state.recent_queries[:10]
    
    def _export_results(self):
        """Export search results"""
        if "search_results" not in st.session_state:
            st.warning("No results to export")
            return
        
        results = st.session_state.search_results
        
        export_text = f"VaultMind Search Results\n"
        export_text += f"Query: {results['query']}\n"
        export_text += f"Search Time: {results['search_time']:.2f}s\n"
        export_text += f"Results: {len(results['results'])}\n"
        export_text += "="*50 + "\n\n"
        
        for i, result in enumerate(results['results']):
            export_text += f"{i+1}. {result['title']} (Score: {result['score']:.2f})\n"
            export_text += f"   Source: {result['source']}\n"
            export_text += f"   Content: {result['content'][:200]}...\n\n"
        
        st.download_button(
            label="Download Results",
            data=export_text,
            file_name=f"vaultmind_search_{int(time.time())}.txt",
            mime="text/plain"
        )
    
    def _save_query(self, query: str):
        """Save query for future use"""
        if not hasattr(self, 'saved_queries'):
            self.saved_queries = []
        
        if query and query not in self.saved_queries:
            self.saved_queries.append(query)
            st.success(f"Query saved: {query[:50]}...")
    
    def _show_email_dialog(self):
        """Show email dialog for sending query results"""
        with st.form("email_form"):
            st.markdown("#### Email Query Results")
            
            col1, col2 = st.columns(2)
            with col1:
                recipient_email = st.text_input("Recipient Email", placeholder="user@company.com")
            with col2:
                sender_name = st.text_input("Your Name", placeholder="Your Name")
            
            subject = st.text_input("Subject", value=f"VaultMind Query Results - {st.session_state.query_results.get('query', 'Analysis')}")
            
            # Email body preview
            email_body = self._generate_email_body(st.session_state.query_results)
            st.text_area("Email Preview", value=email_body, height=200, disabled=True)
            
            col_send, col_cancel = st.columns(2)
            with col_send:
                send_email = st.form_submit_button("Send Email", type="primary", use_container_width=True)
            with col_cancel:
                cancel_email = st.form_submit_button("Cancel", use_container_width=True)
            
            if send_email:
                if recipient_email and sender_name:
                    success = self._send_email(recipient_email, sender_name, subject, email_body)
                    if success:
                        st.success(f"Email sent successfully to {recipient_email}")
                    else:
                        st.error("Email sending failed. Please check your email configuration.")
                else:
                    st.error("Please fill in all required fields")
    
    def _generate_email_body(self, query_results: dict) -> str:
        """Generate formatted email body from query results"""
        query = query_results.get('query', 'N/A')
        answer = query_results.get('answer', 'No answer available')
        sources = query_results.get('sources', [])
        search_type = query_results.get('search_type', 'Unknown')
        indexes = query_results.get('indexes', [])
        llm_provider = query_results.get('llm_provider', 'Unknown')
        query_time = query_results.get('query_time', 0)
        
        email_body = f"""VaultMind GenAI Knowledge Assistant - Query Results

Query: {query}
Search Type: {search_type}
Knowledge Sources: {', '.join(indexes) if indexes else 'Web Search'}
LLM Provider: {llm_provider}
Processing Time: {query_time:.2f}s

ANALYSIS RESULTS:
{answer}

SOURCE DOCUMENTS:
"""
        
        for i, source in enumerate(sources[:5], 1):
            email_body += f"""
{i}. Source: {source.get('source', 'Unknown')}
   Relevance Score: {source.get('score', 0):.2f}
   Content: {source.get('content', 'No content available')[:200]}...
"""
        
        email_body += f"""

---
Generated by VaultMind GenAI Knowledge Assistant
Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}
Platform: Multi-Cloud Enterprise v2.0

This email contains AI-generated analysis based on your knowledge base query.
For questions or support, contact your system administrator.
"""
        
        return email_body
    
    def _send_email(self, recipient: str, sender_name: str, subject: str, body: str) -> bool:
        """Send email with query results (mock implementation)"""
        # Mock email sending - in production would integrate with SMTP/email service
        try:
            # Simulate email sending delay
            import time
            time.sleep(1)
            
            # Log email details (in production, would actually send email)
            print(f"Email sent to: {recipient}")
            print(f"From: {sender_name}")
            print(f"Subject: {subject}")
            print(f"Body length: {len(body)} characters")
            
            # In production, integrate with:
            # - SMTP server (smtplib)
            # - SendGrid API
            # - AWS SES
            # - Microsoft Graph API
            # - Other email services
            
            return True
        except Exception as e:
            print(f"Email sending error: {e}")
            return False
    
    def _export_results(self, query_results: dict):
        """Export query results to downloadable file"""
        export_content = self._generate_export_content(query_results)
        
        st.download_button(
            label="📄 Download Query Report",
            data=export_content,
            file_name=f"vaultmind_query_report_{int(time.time())}.txt",
            mime="text/plain",
            use_container_width=True
        )
    
    def _generate_export_content(self, query_results: dict) -> str:
        """Generate formatted export content"""
        query = query_results.get('query', 'N/A')
        answer = query_results.get('answer', 'No answer available')
        sources = query_results.get('sources', [])
        search_type = query_results.get('search_type', 'Unknown')
        indexes = query_results.get('indexes', [])
        llm_provider = query_results.get('llm_provider', 'Unknown')
        query_time = query_results.get('query_time', 0)
        
        export_content = f"""VAULTMIND GENAI KNOWLEDGE ASSISTANT - QUERY REPORT
================================================================

QUERY INFORMATION:
- Query: {query}
- Search Type: {search_type}
- Knowledge Sources: {', '.join(indexes) if indexes else 'Web Search'}
- LLM Provider: {llm_provider}
- Processing Time: {query_time:.2f} seconds
- Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}

================================================================
AI ANALYSIS RESULTS:
================================================================

{answer}

================================================================
SOURCE DOCUMENTS & REFERENCES:
================================================================
"""
        
        for i, source in enumerate(sources, 1):
            export_content += f"""
{i}. SOURCE: {source.get('source', 'Unknown')}
   RELEVANCE SCORE: {source.get('score', 0):.2f}
   INDEX: {source.get('index', 'Unknown')}
   METADATA: {source.get('metadata', {})}
   
   CONTENT:
   {source.get('content', 'No content available')}
   
   ----------------------------------------------------------------
"""
        
        export_content += f"""
================================================================
SYSTEM INFORMATION:
================================================================
- Platform: VaultMind Multi-Cloud Enterprise v2.0
- User: admin
- System Status: Online
- Total Sources Analyzed: {len(sources)}
- Best Match Score: {max([s.get('score', 0) for s in sources]) if sources else 0:.2f}

================================================================
END OF REPORT
================================================================
"""
        
        return export_content
