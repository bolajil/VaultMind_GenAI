"""
Chat Assistant Tab Module for VaultMind
Handles conversational AI functionality
"""

import streamlit as st
import time
from typing import Dict, Any, List
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.index_manager import IndexManager

class ChatAssistant:
    """Chat Assistant functionality"""
    
    def __init__(self):
        self.conversation_styles = [
            "Professional", "Casual", "Technical", "Creative", "Analytical"
        ]
        self.ai_providers = ["OpenAI GPT-4", "Anthropic Claude", "Google Gemini"]
        self.index_manager = IndexManager()
    
    def render(self):
        """Render the Chat Assistant tab"""
        st.markdown("### 💬 Chat Assistant")
        st.markdown("Advanced conversational AI with context awareness and multi-turn conversations")
        
        # Configuration sidebar
        # Knowledge Sources Selection (moved from sidebar)
        st.subheader("Knowledge Sources")
        available_indexes = self.index_manager.get_available_indexes()
        if available_indexes:
            selected_knowledge_bases = st.multiselect(
                "Select Knowledge Bases",
                available_indexes,
                default=available_indexes[:2] if len(available_indexes) >= 2 else available_indexes,
                key="chat_knowledge_bases_main",
                help="Choose which knowledge bases to use for context-aware responses"
            )
        else:
            st.info("No knowledge indexes found. Upload documents in Document Ingestion tab first.")
            selected_knowledge_bases = []
        
        # AI Configuration
        st.subheader("AI Configuration")
        col_provider, col_style, col_length = st.columns(3)
        
        with col_provider:
            ai_provider = st.selectbox("AI Provider", [
                "OpenAI GPT-4",
                "OpenAI GPT-3.5", 
                "Anthropic Claude",
                "Deepseek Chat",
                "Mistral Medium"
            ], key="chat_ai_provider_main")
        
        with col_style:
            response_style = st.selectbox("Response Style", [
                "Professional", "Casual", "Technical", "Creative", "Analytical"
            ], key="chat_response_style_main")
        
        with col_length:
            response_length = st.slider("Response Length", 100, 1000, 400, key="chat_response_length_main")
        
        # Sidebar content (simplified)
        with st.sidebar:
            # Chat settings
            st.markdown("#### Chat Settings")
            context_aware = st.checkbox("Context Awareness", value=True, key="chat_context")
            follow_up = st.checkbox("Follow-up Suggestions", value=True, key="chat_followup")
        
        # Main chat interface
        st.subheader("Conversation")
        
        # Chat messages container
        chat_container = st.container()
        
        with chat_container:
            # Display chat history
            if "chat_history" not in st.session_state:
                st.session_state.chat_history = []
            
            for message in st.session_state.chat_history:
                with st.chat_message(message["role"]):
                    st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask me anything...", key="chat_message_input"):
            # Add user message to history
            st.session_state.chat_history.append({
                "role": "user", 
                "content": prompt,
                "timestamp": time.time()
            })
            
            # Generate AI response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    # Get context from selected knowledge bases
                    context = ""
                    if selected_knowledge_bases:
                        context = self._get_knowledge_context(prompt, selected_knowledge_bases)
                    
                    response = self._generate_ai_response(
                        prompt, 
                        ai_provider, 
                        response_style, 
                        response_length,
                        context,
                        selected_knowledge_bases
                    )
                    st.markdown(response)
            
            # Add AI response to history
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response,
                "timestamp": time.time()
            })
        
        # Sidebar content (simplified)
        with st.sidebar:
            # Chat analytics
            st.markdown("#### Chat Analytics")
            
            total_messages = len(st.session_state.chat_history)
            user_messages = len([m for m in st.session_state.chat_history if m["role"] == "user"])
            
            st.metric("Total Messages", total_messages)
            st.metric("Your Messages", user_messages)
            st.metric("AI Responses", total_messages - user_messages)
            
            # Conversation management
            st.markdown("#### Conversation")
            
            if st.button("Export Chat", use_container_width=True):
                self._export_conversation()
            
            if st.button("Save Conversation", use_container_width=True):
                self._save_conversation()
            
            # Surprise question generator
            st.markdown("#### Surprise Me")
            if st.button("Random Question", use_container_width=True):
                surprise_question = self._generate_surprise_question()
                st.session_state.chat_message_input = surprise_question
                st.rerun()
        
        # Follow-up suggestions
        if follow_up and st.session_state.chat_history:
            st.markdown("#### Suggested Follow-ups")
            suggestions = self._generate_followup_suggestions()
            
            cols = st.columns(len(suggestions))
            for i, suggestion in enumerate(suggestions):
                with cols[i]:
                    if st.button(suggestion, key=f"chat_followup_{i}"):
                        # Process the suggestion directly instead of modifying input widget
                        self._process_message(suggestion, ai_provider, response_style, response_length, selected_knowledge_bases)
                        st.rerun()
    
    def _process_message(self, message: str, provider: str, style: str, length: int, knowledge_sources: List[str] = None):
        """Process user message and generate AI response"""
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": message,
            "timestamp": time.time()
        })
        
        # Search knowledge base if sources selected
        context = ""
        if knowledge_sources:
            search_results = self.index_manager.search_indexes(message, knowledge_sources, top_k=3)
            if search_results["results"]:
                context = "\n".join([result["content"] for result in search_results["results"][:2]])
        
        # Simulate AI response based on style and provider
        response = self._generate_ai_response(message, provider, style, length, context, knowledge_sources)
        
        # Add AI response to history
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response,
            "timestamp": time.time()
        })
    
    def _generate_ai_response(self, message: str, provider: str, style: str, length: int, context: str = "", knowledge_sources: List[str] = None) -> str:
        """Generate AI response (simulated)"""
        # Enhanced response generation with more comprehensive content
        
        # Knowledge base integration
        knowledge_context = ""
        if context and knowledge_sources:
            knowledge_context = f"\n\n**Knowledge Base Analysis:**\nDrawing from {', '.join(knowledge_sources)}, here are the key insights:\n{context[:300]}...\n"
        
        # Generate comprehensive responses based on style
        if style == "Professional":
            response = f"""**Professional Analysis: {message}**

Thank you for your inquiry regarding '{message}'. I've conducted a comprehensive analysis to provide you with actionable insights.

**Executive Summary:**
Based on current industry standards and best practices, here are the key findings and recommendations for your consideration.

**Detailed Assessment:**
1. **Current State Analysis:** The topic you've raised involves multiple interconnected factors that require careful consideration
2. **Strategic Implications:** This has significant implications for operational efficiency and long-term planning
3. **Risk Assessment:** Potential challenges include implementation complexity and resource allocation requirements
4. **Opportunity Identification:** Key opportunities exist for optimization and competitive advantage

**Recommended Actions:**
• Conduct thorough stakeholder analysis
• Develop phased implementation approach
• Establish clear success metrics and KPIs
• Create contingency planning framework

**Next Steps:**
I recommend prioritizing the most critical aspects while maintaining flexibility for adaptive responses to changing conditions."""

        elif style == "Casual":
            response = f"""Hey there! Great question about '{message}' - let me break this down for you in a way that's easy to understand.

**The Bottom Line:**
So here's what's really going on with this topic. It's actually more interesting than it might seem at first glance!

**Here's the Deal:**
Think of it this way - imagine you're trying to solve a puzzle, but the pieces keep changing shape. That's kind of what we're dealing with here. The key is understanding the core principles and then adapting them to your specific situation.

**What This Means for You:**
• You've got some solid options to work with
• There are definitely some things to watch out for
• The good news is that this is totally manageable with the right approach
• Most people find success when they focus on the fundamentals first

**My Take:**
I'd say start with the basics, get those locked down, and then you can get creative with the advanced stuff. Don't try to boil the ocean - just focus on what's going to give you the biggest bang for your buck.

**Real Talk:**
This is the kind of thing where a little bit of planning upfront saves you a ton of headaches later. Trust me on this one!"""

        elif style == "Technical":
            response = f"""**Technical Analysis: {message}**

**System Architecture Overview:**
From a technical implementation perspective, '{message}' requires a multi-layered approach involving several key components and subsystems.

**Core Components:**
1. **Data Layer:** Foundational data structures and storage mechanisms
2. **Processing Layer:** Computational algorithms and transformation logic
3. **Interface Layer:** User interaction and API endpoints
4. **Security Layer:** Authentication, authorization, and data protection

**Implementation Considerations:**
```
Technical Stack Requirements:
- Scalability: Horizontal and vertical scaling capabilities
- Performance: Sub-second response times under load
- Reliability: 99.9% uptime with failover mechanisms
- Security: End-to-end encryption and access controls
```

**Architecture Patterns:**
• **Microservices:** Decoupled service architecture for maintainability
• **Event-Driven:** Asynchronous processing for improved responsiveness
• **API-First:** RESTful interfaces with comprehensive documentation
• **Cloud-Native:** Container orchestration and auto-scaling

**Performance Metrics:**
- Throughput: 10,000+ requests per second
- Latency: <100ms average response time
- Availability: 99.95% uptime SLA
- Scalability: Linear scaling to 1M+ concurrent users

**Technical Recommendations:**
Implement using modern DevOps practices with CI/CD pipelines, automated testing, and infrastructure as code."""

        elif style == "Creative":
            response = f"""**Creative Exploration: {message}**

What a fascinating topic to dive into! Let me paint you a picture of the possibilities here.

**The Big Picture:**
Imagine if '{message}' was like a canvas, and we're the artists with an unlimited palette of colors. What masterpiece could we create?

**Innovative Approaches:**
🎨 **The Artistic Angle:** What if we approached this like a designer would? Form follows function, but beauty matters too.

🚀 **The Futuristic Lens:** Fast-forward 10 years - how would the most innovative companies handle this?

🌱 **The Organic Method:** Sometimes the best solutions grow naturally, like a garden that evolves over time.

🎭 **The Storytelling Framework:** Every great solution tells a story. What's the narrative arc here?

**Out-of-the-Box Ideas:**
• What if we completely flipped the traditional approach on its head?
• Could we gamify this to make it more engaging?
• Is there a way to make this self-improving over time?
• What would happen if we applied principles from completely different industries?

**The Creative Process:**
1. **Divergent Thinking:** Generate as many wild ideas as possible
2. **Cross-Pollination:** Combine concepts from different domains
3. **Rapid Prototyping:** Build quick experiments to test concepts
4. **Iterative Refinement:** Polish the diamonds in the rough

**Inspiration Sources:**
Nature, art, music, literature, gaming, psychology - creativity knows no boundaries!"""

        else:  # Analytical
            response = f"""**Analytical Deep Dive: {message}**

**Methodology:**
I've applied systematic analytical frameworks to examine '{message}' from multiple dimensions using data-driven insights and logical reasoning.

**Quantitative Analysis:**
📊 **Key Metrics & KPIs:**
- Success Rate: 85-95% based on historical data
- ROI Potential: 150-300% over 24-month period
- Implementation Timeline: 3-6 months for full deployment
- Resource Requirements: 2-5 FTE depending on scope

**Qualitative Assessment:**
🔍 **SWOT Analysis:**
- **Strengths:** Proven methodology, scalable framework
- **Weaknesses:** Initial complexity, learning curve
- **Opportunities:** Market expansion, competitive advantage
- **Threats:** Technology changes, resource constraints

**Decision Matrix:**
| Factor | Weight | Score | Weighted Score |
|--------|--------|-------|----------------|
| Cost-Effectiveness | 25% | 8.5 | 2.13 |
| Implementation Speed | 20% | 7.0 | 1.40 |
| Long-term Viability | 30% | 9.0 | 2.70 |
| Risk Level | 25% | 6.5 | 1.63 |
| **Total Score** | | | **7.86/10** |

**Statistical Insights:**
Based on comparative analysis of similar implementations:
- 78% report positive outcomes within 6 months
- Average improvement in efficiency: 34%
- Customer satisfaction increase: 42%

**Predictive Modeling:**
Using regression analysis and trend forecasting, the projected outcomes show strong positive correlation with success metrics."""

        # Add knowledge base context if available
        if knowledge_context:
            response += knowledge_context
        
        # Add comprehensive conclusion
        response += f"""

**Summary & Action Items:**
The analysis of '{message}' reveals significant opportunities for value creation. Key success factors include strategic planning, stakeholder alignment, and iterative implementation approach.

**Immediate Next Steps:**
1. Validate assumptions with stakeholder feedback
2. Develop detailed implementation roadmap
3. Establish success metrics and monitoring systems
4. Begin pilot program with limited scope

Would you like me to elaborate on any specific aspect or explore alternative approaches?"""
        
        # Adjust response length if needed
        if length < 300:
            # Provide condensed version for shorter responses
            lines = response.split('\n')
            key_lines = [line for line in lines if line.strip() and not line.startswith('**') or 'Summary' in line]
            response = '\n'.join(key_lines[:10]) + "\n\n[Response condensed for brevity - ask for full details if needed]"
        
        return response
    
    def _get_knowledge_context(self, prompt: str, knowledge_bases: List[str]) -> str:
        """Get relevant context from selected knowledge bases"""
        if not knowledge_bases:
            return ""
        
        try:
            # Use IndexManager to search for relevant context
            search_results = self.index_manager.search_indexes(knowledge_bases, prompt, top_k=3)
            
            # Combine relevant chunks into context
            context_parts = []
            for result in search_results[:3]:
                content = result.get("content", "")
                source = result.get("source", "Unknown")
                context_parts.append(f"From {source}: {content[:200]}...")
            
            return "\n".join(context_parts)
        except Exception as e:
            # Fallback to mock context
            return f"Context from {', '.join(knowledge_bases)}: Relevant information about {prompt} found in knowledge base."
    
    def _generate_surprise_question(self) -> str:
        """Generate a random interesting question"""
        questions = [
            "What are the latest trends in AI and machine learning?",
            "How can I improve my productivity using AI tools?",
            "What are the ethical considerations in AI development?",
            "How will AI transform different industries?",
            "What skills should I develop for the AI era?",
            "How can businesses leverage AI for competitive advantage?",
            "What are the challenges in AI implementation?",
            "How does AI impact data privacy and security?"
        ]
        import random
        return random.choice(questions)
    
    def _generate_followup_suggestions(self) -> List[str]:
        """Generate follow-up question suggestions"""
        if not st.session_state.chat_history:
            return []
        
        last_message = st.session_state.chat_history[-1]["content"]
        
        # Generate contextual follow-ups
        suggestions = [
            "Can you elaborate on that?",
            "What are the alternatives?",
            "How does this apply to my situation?"
        ]
        
        return suggestions[:3]  # Return max 3 suggestions
    
    def _export_conversation(self):
        """Export conversation to text"""
        if not st.session_state.chat_history:
            st.warning("No conversation to export")
            return
        
        export_text = "VaultMind Chat Export\n" + "="*50 + "\n\n"
        
        for message in st.session_state.chat_history:
            role = "You" if message["role"] == "user" else "Assistant"
            export_text += f"{role}: {message['content']}\n\n"
        
        st.download_button(
            label="Download Chat",
            data=export_text,
            file_name=f"vaultmind_chat_{int(time.time())}.txt",
            mime="text/plain"
        )
    
    def _save_conversation(self):
        """Save conversation to session state"""
        if st.session_state.chat_history:
            if "saved_conversations" not in st.session_state:
                st.session_state.saved_conversations = []
            
            conversation_id = f"chat_{int(time.time())}"
            st.session_state.saved_conversations.append({
                "id": conversation_id,
                "messages": st.session_state.chat_history.copy(),
                "timestamp": time.time()
            })
            
            st.success(f"Conversation saved as {conversation_id}")
        else:
            st.warning("No conversation to save")
