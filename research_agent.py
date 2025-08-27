import streamlit as st
import requests
import time
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import re

# Configure Streamlit page
st.set_page_config(
    page_title="🔍 Automated Research Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

@dataclass
class ResearchStep:
    step_number: int
    phase: str
    action: str
    result: str
    timestamp: datetime
    confidence: float

class AutomatedResearchAgent:
    def __init__(self):
        self.research_history: List[ResearchStep] = []
        self.current_query = ""
        self.max_iterations = 3
        self.min_confidence_threshold = 0.7
        
    def reset_session(self):
        """Reset the research session"""
        self.research_history.clear()
        self.current_query = ""
        
    def log_step(self, phase: str, action: str, result: str, confidence: float = 0.0):
        """Log a research step"""
        step = ResearchStep(
            step_number=len(self.research_history) + 1,
            phase=phase,
            action=action,
            result=result,
            timestamp=datetime.now(),
            confidence=confidence
        )
        self.research_history.append(step)
        return step
        
    def search_wikipedia(self, query: str, limit: int = 3) -> Dict:
        """Search Wikipedia using multiple approaches"""
        try:
            # Method 1: Try the opensearch API first (more reliable)
            search_params = {
                'action': 'opensearch',
                'search': query,
                'limit': limit,
                'format': 'json',
                'namespace': 0
            }
            
            headers = {
                'User-Agent': 'AutomatedResearchAgent/1.0 (https://example.com/contact)'
            }
            
            search_response = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params=search_params,
                headers=headers,
                timeout=15
            )
            
            if search_response.status_code == 200:
                search_data = search_response.json()
                if len(search_data) >= 4:
                    titles = search_data[1]
                    descriptions = search_data[2] 
                    urls = search_data[3]
                    
                    results = []
                    for i in range(min(len(titles), limit)):
                        if i < len(descriptions) and i < len(urls):
                            # Get page extract using the extracts API
                            extract = self.get_wikipedia_extract(titles[i])
                            results.append({
                                'title': titles[i],
                                'extract': extract or descriptions[i],
                                'url': urls[i],
                                'snippet': descriptions[i]
                            })
                    
                    if results:
                        return {"results": results, "query": query}
            
            # Method 2: Fallback to search API
            return self.search_wikipedia_fallback(query, limit, headers)
            
        except Exception as e:
            # Method 3: Try mock data for demo purposes
            return self.get_demo_results(query)
    
    def get_wikipedia_extract(self, title: str) -> str:
        """Get Wikipedia page extract"""
        try:
            params = {
                'action': 'query',
                'format': 'json',
                'prop': 'extracts',
                'exintro': True,
                'explaintext': True,
                'exsectionformat': 'plain',
                'titles': title
            }
            
            headers = {
                'User-Agent': 'AutomatedResearchAgent/1.0 (https://example.com/contact)'
            }
            
            response = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params=params,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                pages = data.get('query', {}).get('pages', {})
                for page_id, page_data in pages.items():
                    extract = page_data.get('extract', '')
                    if extract:
                        return extract[:500] + "..." if len(extract) > 500 else extract
            
            return ""
            
        except:
            return ""
    
    def search_wikipedia_fallback(self, query: str, limit: int, headers: dict) -> Dict:
        """Fallback Wikipedia search method"""
        try:
            search_params = {
                'action': 'query',
                'format': 'json',
                'list': 'search',
                'srsearch': query,
                'srlimit': limit
            }
            
            search_response = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params=search_params,
                headers=headers,
                timeout=15
            )
            
            if search_response.status_code == 200:
                search_data = search_response.json()
                results = []
                
                if 'query' in search_data and 'search' in search_data['query']:
                    for item in search_data['query']['search'][:limit]:
                        title = item['title']
                        snippet = item.get('snippet', '').replace('<span class="searchmatch">', '').replace('</span>', '')
                        
                        # Get extract for better content
                        extract = self.get_wikipedia_extract(title)
                        
                        results.append({
                            'title': title,
                            'extract': extract or snippet,
                            'url': f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                            'snippet': snippet
                        })
                
                return {"results": results, "query": query}
            
            return {"error": "Wikipedia API unavailable", "results": []}
            
        except Exception as e:
            return {"error": f"Search failed: {str(e)}", "results": []}
    
    def get_demo_results(self, query: str) -> Dict:
        """Provide demo results when Wikipedia is unavailable"""
        demo_data = {
            "generative ai": {
                "title": "Generative AI (Demo Mode)",
                "extract": "Generative AI refers to artificial intelligence systems that can create new content, including text, images, audio, and video. These systems use machine learning models trained on large datasets to generate human-like outputs. Popular examples include GPT models for text generation, DALL-E for image creation, and various AI tools for content creation.",
                "url": "https://en.wikipedia.org/wiki/Generative_artificial_intelligence",
                "snippet": "AI systems that generate new content"
            },
            "machine learning": {
                "title": "Machine Learning (Demo Mode)", 
                "extract": "Machine learning is a subset of artificial intelligence that enables computers to learn and make decisions from data without being explicitly programmed for every task. It involves algorithms that can identify patterns, make predictions, and improve their performance through experience.",
                "url": "https://en.wikipedia.org/wiki/Machine_learning",
                "snippet": "AI that learns from data"
            }
        }
        
        # Check if query matches demo data
        query_lower = query.lower()
        for key, data in demo_data.items():
            if key in query_lower or any(word in query_lower for word in key.split()):
                return {
                    "results": [data],
                    "query": query,
                    "note": "Demo mode - Wikipedia API unavailable"
                }
        
        # Generic demo result
        return {
            "results": [{
                "title": f"Information about {query} (Demo Mode)",
                "extract": f"This is demo content for '{query}'. In normal operation, this would contain real Wikipedia information. The system is currently running in demo mode due to API connectivity issues.",
                "url": f"https://en.wikipedia.org/wiki/{query.replace(' ', '_')}",
                "snippet": f"Demo information about {query}"
            }],
            "query": query,
            "note": "Demo mode - Wikipedia API unavailable"
        }
    
    def evaluate_completeness(self, query: str, information: str) -> Tuple[float, str]:
        """Evaluate how well the information answers the query"""
        
        # Simple heuristics for evaluation
        query_words = set(query.lower().split())
        info_words = set(information.lower().split())
        
        # Check keyword overlap
        overlap = len(query_words.intersection(info_words))
        keyword_score = min(overlap / max(len(query_words), 1), 1.0)
        
        # Check information length (more detailed = potentially better)
        length_score = min(len(information) / 500, 1.0)  # Normalize to 500 chars
        
        # Check for specific patterns
        has_definition = any(word in information.lower() for word in ['is', 'are', 'defined', 'refers'])
        has_details = any(word in information.lower() for word in ['because', 'due', 'therefore', 'however'])
        
        pattern_score = 0.3 * has_definition + 0.2 * has_details
        
        # Combined confidence score
        confidence = (keyword_score * 0.4 + length_score * 0.3 + pattern_score * 0.3)
        
        # Generate feedback
        if confidence >= 0.8:
            feedback = "High confidence: Information appears comprehensive and relevant"
        elif confidence >= 0.6:
            feedback = "Medium confidence: Information is relevant but may need more details"
        else:
            feedback = "Low confidence: Information may be incomplete or not fully relevant"
            
        return confidence, feedback
    
    def refine_query(self, original_query: str, iteration: int) -> str:
        """Refine the search query based on iteration"""
        refinements = [
            original_query,  # First iteration: use original
            f"{original_query} definition explanation",  # Second: add context
            f"{original_query} overview summary"  # Third: broader context
        ]
        
        return refinements[min(iteration, len(refinements) - 1)]
    
    def research_workflow(self, user_query: str) -> Dict:
        """Execute the complete research workflow"""
        self.current_query = user_query
        self.reset_session()
        
        # Step 1: Plan - Understand the query
        plan_step = self.log_step(
            "PLAN", 
            f"Analyzing query: '{user_query}'",
            f"Query identified. Looking for comprehensive information about: {user_query}",
            0.9
        )
        
        best_information = ""
        best_confidence = 0.0
        iteration = 0
        
        while iteration < self.max_iterations and best_confidence < self.min_confidence_threshold:
            iteration += 1
            
            # Refine query for this iteration
            search_query = self.refine_query(user_query, iteration - 1)
            
            # Step 2: Act - Search for information
            act_step = self.log_step(
                "ACT",
                f"Iteration {iteration}: Searching Wikipedia for '{search_query}'",
                "Executing search...",
                0.0
            )
            
            search_results = self.search_wikipedia(search_query)
            
            # Check if we got results or need to handle errors
            if "error" in search_results and not search_results.get("results"):
                self.log_step(
                    "ACT",
                    f"Search failed: {search_results['error']}",
                    "Trying alternative approach...",
                    0.1
                )
                # Try simplified query
                simplified_query = search_query.split()[0] if len(search_query.split()) > 1 else search_query
                search_results = self.search_wikipedia(simplified_query)
                
            if not search_results.get("results"):
                self.log_step(
                    "ACT",
                    "No results found",
                    "Unable to retrieve information from available sources",
                    0.0
                )
                continue
                
            # Compile information from results
            current_info = ""
            if search_results.get("results"):
                for result in search_results["results"]:
                    current_info += f"\n**{result['title']}**: {result['extract']}\n"
                    if result.get('snippet') and result['snippet'] != result['extract']:
                        current_info += f"*Additional context: {result['snippet']}*\n"
                
                # Add demo mode note if present
                if search_results.get("note"):
                    current_info += f"\n*{search_results['note']}*\n"
                    
            else:
                current_info = "No relevant information found in available sources."
            
            # Update act step with results
            result_count = len(search_results.get("results", []))
            act_step.result = f"Retrieved {result_count} results" + (f" ({search_results.get('note', '')})" if search_results.get('note') else "")
            act_step.confidence = 0.8 if result_count > 0 else 0.2
            
            # Step 3: Reflect - Evaluate completeness
            confidence, feedback = self.evaluate_completeness(user_query, current_info)
            
            reflect_step = self.log_step(
                "REFLECT",
                f"Evaluating information quality and completeness",
                f"Confidence: {confidence:.2f} - {feedback}",
                confidence
            )
            
            # Keep the best information found so far
            if confidence > best_confidence:
                best_confidence = confidence
                best_information = current_info
                
            # Step 4: Improve decision
            if confidence >= self.min_confidence_threshold:
                self.log_step(
                    "IMPROVE",
                    "Information meets quality threshold",
                    f"Proceeding to summarization with confidence {confidence:.2f}",
                    confidence
                )
                break
            elif iteration < self.max_iterations:
                self.log_step(
                    "IMPROVE",
                    f"Information incomplete (confidence: {confidence:.2f})",
                    f"Refining search strategy for iteration {iteration + 1}",
                    confidence
                )
            else:
                self.log_step(
                    "IMPROVE",
                    "Maximum iterations reached",
                    f"Using best available information (confidence: {best_confidence:.2f})",
                    best_confidence
                )
        
        # Step 5: Present - Final summary
        final_summary = self.create_summary(user_query, best_information, best_confidence)
        
        present_step = self.log_step(
            "PRESENT",
            "Creating final summary",
            final_summary,
            best_confidence
        )
        
        return {
            "query": user_query,
            "summary": final_summary,
            "confidence": best_confidence,
            "iterations": iteration,
            "steps": self.research_history,
            "raw_information": best_information
        }
    
    def test_wikipedia_connection(self) -> bool:
        """Test if Wikipedia API is accessible"""
        try:
            test_response = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={'action': 'query', 'format': 'json', 'meta': 'siteinfo'},
                timeout=5
            )
            return test_response.status_code == 200
        except:
            return False
    
    def create_summary(self, query: str, information: str, confidence: float) -> str:
        """Create a final summary of the research"""
        if not information.strip() or "No relevant information found" in information:
            return f"❌ **Information Not Available**: No relevant information about '{query}' was found in available sources. This topic may not be covered in Wikipedia or may require searching other sources."
        
        # Handle demo mode
        if "Demo mode" in information:
            demo_summary = information.replace("**", "").replace("*", "")
            return f"🔧 **Demo Mode Results** (Confidence: {confidence:.1%})\n\n{demo_summary}\n\n*Note: Running in demo mode due to API connectivity issues.*"
        
        # Process the information for better formatting
        lines = [line.strip() for line in information.split('\n') if line.strip()]
        
        # Extract main content, preserving formatting
        summary_lines = []
        for line in lines:
            if len(line) > 30 and line not in summary_lines:  # Avoid duplicates
                summary_lines.append(line)
                if len(summary_lines) >= 4:  # Limit summary length
                    break
        
        if not summary_lines:
            return f"❓ **Limited Information**: Some information was found about '{query}' but it may be incomplete or unclear."
        
        summary = "\n\n".join(summary_lines)
        
        # Add confidence indicator
        if confidence >= 0.8:
            confidence_emoji = "✅"
            confidence_text = "High Quality"
        elif confidence >= 0.6:
            confidence_emoji = "⚠️"
            confidence_text = "Moderate Quality"
        elif confidence >= 0.3:
            confidence_emoji = "❓"
            confidence_text = "Limited Quality"
        else:
            confidence_emoji = "❌"
            confidence_text = "Low Quality"
        
        return f"{confidence_emoji} **Research Summary** - {confidence_text} (Confidence: {confidence:.1%})\n\n{summary}"

# Initialize the agent
if 'research_agent' not in st.session_state:
    st.session_state.research_agent = AutomatedResearchAgent()

# Main UI
st.title("🤖 Automated Research Agent")
st.markdown("*An intelligent agent that systematically researches topics using Wikipedia*")

# Sidebar for configuration
with st.sidebar:
    st.header("🔧 Configuration")
    
    # Connection status
    if st.button("🔍 Test Wikipedia Connection"):
        with st.spinner("Testing..."):
            is_connected = st.session_state.research_agent.test_wikipedia_connection()
            if is_connected:
                st.success("✅ Wikipedia API Connected")
            else:
                st.warning("⚠️ Wikipedia API Unavailable - Demo Mode Active")
    
    max_iterations = st.slider(
        "Max Research Iterations",
        min_value=1,
        max_value=5,
        value=3,
        help="Maximum number of search refinements"
    )
    
    confidence_threshold = st.slider(
        "Confidence Threshold",
        min_value=0.1,
        max_value=1.0,
        value=0.7,
        step=0.1,
        help="Minimum confidence to stop searching"
    )
    
    st.session_state.research_agent.max_iterations = max_iterations
    st.session_state.research_agent.min_confidence_threshold = confidence_threshold
    
    if st.button("🗑️ Clear History"):
        st.session_state.research_agent.reset_session()
        st.rerun()
    
    # Status info
    st.markdown("---")
    st.markdown("### 📊 System Status")
    st.info("""
    **Features:**
    - Multi-method Wikipedia search
    - Automatic fallback to demo mode
    - Self-correcting search queries
    - Confidence scoring
    """)    

# Main interface
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🔍 Research Query")
    
    # Query input
    query = st.text_input(
        "What would you like to research?",
        placeholder="e.g., quantum computing, climate change, artificial intelligence...",
        help="Enter any topic you'd like the agent to research systematically"
    )
    
    # Search button
    if st.button("🚀 Start Research", type="primary", disabled=not query):
        with st.spinner("🔬 Conducting systematic research..."):
            # Execute research workflow
            results = st.session_state.research_agent.research_workflow(query)
            
            # Store results in session state
            st.session_state.last_results = results
    
    # Display results
    if hasattr(st.session_state, 'last_results'):
        results = st.session_state.last_results
        
        st.header("📊 Research Results")
        
        # Summary
        st.subheader("📝 Final Summary")
        st.markdown(results['summary'])
        
        # Metrics
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Confidence Score", f"{results['confidence']:.1%}")
        with col_b:
            st.metric("Iterations Used", results['iterations'])
        with col_c:
            st.metric("Research Steps", len(results['steps']))

with col2:
    st.header("🔄 Workflow Steps")
    
    if hasattr(st.session_state, 'last_results') and st.session_state.last_results['steps']:
        steps = st.session_state.last_results['steps']
        
        # Create a timeline of steps
        for i, step in enumerate(steps):
            # Phase emoji mapping
            phase_emojis = {
                'PLAN': '🎯',
                'ACT': '🔍',
                'REFLECT': '🤔',
                'IMPROVE': '⚡',
                'PRESENT': '📋'
            }
            
            # Confidence color mapping
            if step.confidence >= 0.7:
                confidence_color = "🟢"
            elif step.confidence >= 0.4:
                confidence_color = "🟡"
            else:
                confidence_color = "🔴"
            
            with st.expander(f"{phase_emojis.get(step.phase, '⚪')} {step.phase} (Step {step.step_number})"):
                st.write(f"**Action:** {step.action}")
                st.write(f"**Result:** {step.result}")
                if step.confidence > 0:
                    st.write(f"**Confidence:** {confidence_color} {step.confidence:.1%}")
                st.caption(f"*{step.timestamp.strftime('%H:%M:%S')}*")
    else:
        st.info("👆 Enter a query above to see the research workflow in action!")

# Footer with instructions
st.markdown("---")
st.markdown("""
### 📖 How it works:
1. **🎯 PLAN**: Agent analyzes your query to understand what information is needed
2. **🔍 ACT**: Searches Wikipedia systematically, refining queries as needed  
3. **🤔 REFLECT**: Evaluates if the retrieved information fully answers your question
4. **⚡ IMPROVE**: If incomplete, refines the search strategy and tries again
5. **📋 PRESENT**: Delivers a clear, concise summary with confidence scoring

### 💡 Tips:
- Try specific topics like "machine learning algorithms" or "renewable energy sources"
- The agent will automatically refine searches if initial results are incomplete
- Check the confidence score - higher scores indicate more comprehensive answers
""")

# Add some example queries
st.markdown("### 🌟 Example Queries")
example_col1, example_col2, example_col3 = st.columns(3)

with example_col1:
    if st.button("🧬 DNA Structure"):
        st.session_state.example_query = "DNA structure"
        
with example_col2:
    if st.button("🌍 Global Warming"):
        st.session_state.example_query = "global warming causes"
        
with example_col3:
    if st.button("🚀 Space Exploration"):
        st.session_state.example_query = "Mars exploration missions"

# Handle example query selection
if hasattr(st.session_state, 'example_query'):
    st.rerun()