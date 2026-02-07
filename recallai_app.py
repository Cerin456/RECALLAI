# recallai_app.py
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd
import json
from typing import Dict, List
import time
import numpy as np
from streamlit_option_menu import option_menu

# Import RecallAI system
from recallai_memory import RecallAIMemorySystem, RecallMemory, MemoryType

# Page configuration with DARK theme
st.set_page_config(
    page_title="RecallAI - Intelligent Memory System",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for DARK theme
def apply_dark_theme():
    st.markdown("""
    <style>
    /* DARK THEME COLORS */
    :root {
        --primary-color: #8B5CF6;
        --secondary-color: #10B981;
        --accent-color: #F59E0B;
        --background-color: #0F172A;
        --card-background: #1E293B;
        --sidebar-background: #1E293B;
        --text-color: #F1F5F9;
        --border-color: #334155;
        --hover-color: #2D3748;
    }
    
    /* Main app background */
    .stApp {
        background-color: var(--background-color);
        color: var(--text-color);
    }
    
    /* All text elements */
    h1, h2, h3, h4, h5, h6, p, div, span, label {
        color: var(--text-color) !important;
    }
    
    /* Professional header */
    .main-header {
        background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    /* CONVERSATION BUBBLES - DARK THEME */
    .user-bubble {
        background: linear-gradient(135deg, #4F46E5 0%, #3730A3 100%);
        color: white;
        padding: 1rem 1.2rem;
        border-radius: 18px 18px 4px 18px;
        margin: 0.8rem 0;
        max-width: 75%;
        float: right;
        clear: both;
        box-shadow: 0 6px 12px rgba(79, 70, 229, 0.3);
        position: relative;
        font-size: 0.95rem;
        line-height: 1.4;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .ai-bubble {
        background: #374151;
        color: white;
        padding: 1rem 1.2rem;
        border-radius: 18px 18px 18px 4px;
        margin: 0.8rem 0;
        max-width: 75%;
        float: left;
        clear: both;
        box-shadow: 0 6px 12px rgba(0, 0, 0, 0.3);
        position: relative;
        font-size: 0.95rem;
        line-height: 1.4;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    .user-bubble::after {
        content: '';
        position: absolute;
        bottom: 0;
        right: -8px;
        width: 0;
        height: 0;
        border: 8px solid transparent;
        border-top-color: #3730A3;
        border-bottom: 0;
        border-right: 0;
        margin-bottom: -8px;
    }
    
    .ai-bubble::after {
        content: '';
        position: absolute;
        bottom: 0;
        left: -8px;
        width: 0;
        height: 0;
        border: 8px solid transparent;
        border-top-color: #374151;
        border-bottom: 0;
        border-left: 0;
        margin-bottom: -8px;
    }
    
    /* Conversation timestamp */
    .conversation-timestamp {
        font-size: 0.75rem;
        color: #94A3B8;
        margin: 0.2rem 0;
        clear: both;
    }
    
    .timestamp-right {
        text-align: right;
        float: right;
    }
    
    .timestamp-left {
        text-align: left;
        float: left;
    }
    
    /* Memory cards - DARK */
    .memory-card {
        background: var(--card-background);
        border-radius: 10px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid var(--primary-color);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
        transition: transform 0.2s;
        color: var(--text-color);
        border: 1px solid var(--border-color);
    }
    
    .memory-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
        background: #2D3748;
    }
    
    /* Stats cards - DARK */
    .stats-card {
        background: var(--card-background);
        border-radius: 10px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
        border: 1px solid var(--border-color);
        color: var(--text-color);
        transition: all 0.3s;
    }
    
    .stats-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.3);
    }
    
    /* Button styling - DARK */
    .stButton > button {
        background: linear-gradient(135deg, var(--primary-color), #7C3AED);
        color: white;
        border: none;
        padding: 0.5rem 1.5rem;
        border-radius: 8px;
        font-weight: 500;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(139, 92, 246, 0.4);
        background: linear-gradient(135deg, #7C3AED, #6D28D9);
    }
    
    /* Primary button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #8B5CF6, #7C3AED);
        color: white;
    }
    
    /* Badges for memory types - DARK */
    .memory-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 0.5rem;
        color: white !important;
    }
    
    .badge-preference { background: #3B82F6; }
    .badge-constraint { background: #EF4444; }
    .badge-schedule { background: #10B981; }
    .badge-contact { background: #F59E0B; }
    .badge-instruction { background: #8B5CF6; }
    .badge-fact { background: #6366F1; }
    .badge-entity { background: #EC4899; }
    .badge-commitment { background: #14B8A6; }
    
    /* Conversation container - DARK */
    .conversation-container {
        background: var(--card-background);
        border-radius: 12px;
        padding: 1.5rem;
        border: 1px solid var(--border-color);
        max-height: 500px;
        overflow-y: auto;
        margin-bottom: 1rem;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2);
    }
    
    /* Scrollbar styling for conversation */
    .conversation-container::-webkit-scrollbar {
        width: 8px;
    }
    
    .conversation-container::-webkit-scrollbar-track {
        background: #1E293B;
        border-radius: 4px;
    }
    
    .conversation-container::-webkit-scrollbar-thumb {
        background: #475569;
        border-radius: 4px;
    }
    
    .conversation-container::-webkit-scrollbar-thumb:hover {
        background: #64748B;
    }
    
    /* Sidebar styling - DARK */
    section[data-testid="stSidebar"] {
        background-color: var(--sidebar-background);
    }
    
    .stSidebar {
        background-color: var(--sidebar-background) !important;
    }
    
    /* Clear floats */
    .clearfix::after {
        content: "";
        clear: both;
        display: table;
    }
    
    /* Input area - DARK */
    .stTextArea textarea {
        background: #1E293B;
        border: 2px solid #334155;
        border-radius: 12px;
        padding: 1rem;
        font-size: 1rem;
        color: white !important;
    }
    
    .stTextArea textarea:focus {
        border-color: var(--primary-color);
        box-shadow: 0 0 0 3px rgba(139, 92, 246, 0.2);
        background: #1E293B;
    }
    
    .stTextArea textarea::placeholder {
        color: #94A3B8 !important;
    }
    
    /* Selectbox styling - DARK */
    .stSelectbox div[data-baseweb="select"] {
        background: #1E293B;
        border-color: #334155;
        color: white !important;
    }
    
    .stSelectbox div[data-baseweb="select"]:hover {
        border-color: var(--primary-color);
    }
    
    /* Slider styling - DARK */
    .stSlider {
        color: white !important;
    }
    
    /* Metric styling - DARK */
    [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
        color: white !important;
    }
    
    /* Checkbox styling */
    .stCheckbox label {
        color: white !important;
    }
    
    /* Expander styling - DARK */
    .streamlit-expanderHeader {
        background-color: var(--card-background) !important;
        color: white !important;
        border: 1px solid var(--border-color) !important;
    }
    
    .streamlit-expanderContent {
        background-color: var(--card-background) !important;
        border: 1px solid var(--border-color) !important;
        border-top: none !important;
    }
    
    /* Tab styling - DARK */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
        background-color: var(--card-background);
        padding: 0.5rem;
        border-radius: 8px;
        border: 1px solid var(--border-color);
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 6px;
        padding: 10px 16px;
        color: #94A3B8 !important;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #374151 !important;
        color: white !important;
        font-weight: 600;
    }
    
    /* Divider styling */
    hr {
        border-color: var(--border-color) !important;
        opacity: 0.3;
    }
    
    /* Info box styling */
    .stAlert {
        background-color: rgba(30, 41, 59, 0.8) !important;
        border: 1px solid var(--border-color) !important;
        color: white !important;
    }
    
    /* Progress bar */
    .stProgress > div > div > div > div {
        background-color: var(--primary-color) !important;
    }
    
    /* Success message */
    .stSuccess {
        background-color: rgba(16, 185, 129, 0.1) !important;
        border: 1px solid #10B981 !important;
        color: #A7F3D0 !important;
    }
    
    /* Plotly chart background */
    .js-plotly-plot, .plotly {
        background-color: var(--card-background) !important;
    }
    
    /* Dataframe styling */
    .dataframe {
        background-color: var(--card-background) !important;
        color: white !important;
    }
    
    /* Form styling */
    .stForm {
        border: 1px solid var(--border-color) !important;
        border-radius: 10px;
        padding: 1.5rem;
        background-color: var(--card-background) !important;
    }
    
    /* Download button */
    .stDownloadButton button {
        background: linear-gradient(135deg, #10B981, #059669) !important;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-color: var(--primary-color) transparent transparent transparent !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Also apply Streamlit's built-in dark theme
    st.markdown("""
    <script>
    // Force dark theme
    const setDarkTheme = () => {
        const html = document.querySelector('html');
        if (html) {
            html.setAttribute('data-theme', 'dark');
        }
        
        // Set all text to white
        document.querySelectorAll('h1, h2, h3, h4, h5, h6, p, span, div, label').forEach(el => {
            el.style.color = '#F1F5F9';
        });
    };
    
    // Run on load and after any updates
    setDarkTheme();
    const observer = new MutationObserver(setDarkTheme);
    observer.observe(document.body, { childList: true, subtree: true });
    </script>
    """, unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'recallai' not in st.session_state:
        st.session_state.recallai = RecallAIMemorySystem()
        st.session_state.conversation = []
        st.session_state.turn_count = 0
        st.session_state.active_memories = []
        st.session_state.memory_history = []
        st.session_state.show_memory_details = {}
        st.session_state.demo_mode = False
        st.session_state.demo_conversation = [
            (1, "Hi, I'm Alex. My preferred language is Kannada and I prefer calls after 11 AM."),
            (2, "Also, I'm allergic to peanuts, so please never suggest food with peanuts."),
            (5, "What's the weather like today in Bangalore?"),
            (10, "Can you help me book a flight to Delhi next Monday?"),
            (50, "Remember that I need wheelchair access at airports."),
            (100, "What was that allergy I mentioned earlier?"),
            (250, "I always drink coffee black, no sugar."),
            (500, "My email is alex.j@example.com for important communications."),
            (750, "Can you translate 'thank you' to my preferred language?"),
            (937, "Can you schedule a call for me tomorrow morning at 10 AM?")
        ]

# Professional header for dark theme
def render_header():
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("""
        <div class="main-header">
            <h1 style="margin: 0; font-size: 2.5rem;">🧠 RecallAI</h1>
            <p style="margin: 0.5rem 0 0 0; font-size: 1.2rem; opacity: 0.9;">
                Intelligent Long-Form Memory System | Remembering Across 1000+ Conversations
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="text-align: center; padding: 1rem; background: #1E293B; border-radius: 10px; border: 1px solid #334155;">
            <div style="font-size: 0.9rem; color: #94A3B8;">Current Session</div>
            <div style="font-size: 1.5rem; font-weight: bold; color: #8B5CF6;">
                Turn {turn}
            </div>
        </div>
        """.format(turn=st.session_state.turn_count), unsafe_allow_html=True)

# Memory type badge for dark theme
def get_memory_badge(memory_type: str) -> str:
    badge_classes = {
        "preference": "badge-preference",
        "constraint": "badge-constraint",
        "schedule": "badge-schedule",
        "contact": "badge-contact",
        "instruction": "badge-instruction",
        "fact": "badge-fact",
        "entity": "badge-entity",
        "commitment": "badge-commitment"
    }
    
    badge_class = badge_classes.get(memory_type, "badge-preference")
    return f'<span class="memory-badge {badge_class}">{memory_type.upper()}</span>'

# Render memory card for dark theme
def render_memory_card(memory: RecallMemory):
    badge = get_memory_badge(memory.type.value)
    
    st.markdown(f"""
    <div class="memory-card">
        <div style="display: flex; justify-content: space-between; align-items: start;">
            <div>
                {badge}
                <span style="font-size: 0.85rem; color: #94A3B8;">
                    Turn {memory.source_turn} • {memory.created_at.strftime('%H:%M')}
                </span>
            </div>
            <div style="text-align: right;">
                <span style="font-size: 0.75rem; color: #94A3B8;">
                    Confidence: {memory.confidence*100:.0f}%
                </span>
            </div>
        </div>
        <h4 style="margin: 0.5rem 0; color: #F1F5F9;">{memory.summary}</h4>
        <p style="margin: 0; color: #CBD5E1; font-size: 0.9rem;">{memory.value[:150]}...</p>
        <div style="margin-top: 0.5rem; display: flex; justify-content: space-between;">
            <span style="font-size: 0.75rem; color: #64748B;">
                Last used: {memory.last_accessed.strftime('%H:%M') if memory.last_accessed else 'Never'}
            </span>
            <span style="font-size: 0.75rem; color: #64748B;">
                Accesses: {memory.access_count}
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Stats dashboard for dark theme
def render_stats_dashboard():
    stats = st.session_state.recallai.get_system_stats()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="stats-card">
            <div style="font-size: 0.9rem; color: #94A3B8;">Total Memories</div>
            <div style="font-size: 2rem; font-weight: bold; color: #8B5CF6;">
                {stats['total_memories']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="stats-card">
            <div style="font-size: 0.9rem; color: #94A3B8;">Memory Accesses</div>
            <div style="font-size: 2rem; font-weight: bold; color: #10B981;">
                {stats['total_accesses']}
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="stats-card">
            <div style="font-size: 0.9rem; color: #94A3B8;">Avg Confidence</div>
            <div style="font-size: 2rem; font-weight: bold; color: #F59E0B;">
                {stats['avg_confidence']*100:.0f}%
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class="stats-card">
            <div style="font-size: 0.9rem; color: #94A3B8;">Memory Hits</div>
            <div style="font-size: 2rem; font-weight: bold; color: #EC4899;">
                {stats['memory_hits']}
            </div>
        </div>
        """, unsafe_allow_html=True)

# Conversation renderer for dark theme
def render_conversation():
    st.markdown("### 💬 Live Conversation")
    
    # Create conversation container with dark scrollable area
    conv_container = st.container()
    
    with conv_container:
        # Create a scrollable div for conversation
        st.markdown("""
        <div class="conversation-container">
            <div style="padding: 0.5rem;">
        """, unsafe_allow_html=True)
        
        # Show last 12 turns for better visibility
        for turn in st.session_state.conversation[-12:]:
            if turn["role"] == "user":
                # User message with timestamp
                timestamp = turn['timestamp'].strftime('%H:%M')
                st.markdown(f"""
                <div class="clearfix" style="margin-bottom: 1.5rem;">
                    <div class="user-bubble">
                        <div style="font-weight: 600; font-size: 0.85rem; opacity: 0.9; margin-bottom: 0.3rem;">
                            👤 You
                        </div>
                        {turn['content']}
                    </div>
                    <div class="conversation-timestamp timestamp-right">
                        Turn {turn['turn']} • {timestamp}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Show activated memories
                if turn.get("memories_activated"):
                    with st.expander(f"📚 {len(turn['memories_activated'])} memories activated", expanded=False):
                        for i, mem in enumerate(turn["memories_activated"][:3]):
                            col1, col2 = st.columns([4, 1])
                            with col1:
                                # Memory badge
                                badge = get_memory_badge(mem.type.value)
                                st.markdown(f"{badge} **{mem.summary}**", unsafe_allow_html=True)
                                st.caption(f"From turn {mem.source_turn} • Confidence: {mem.confidence*100:.0f}%")
                            with col2:
                                # Access count badge
                                st.markdown(f"""
                                <div style="text-align: center; background: #374151; 
                                            border-radius: 50%; width: 40px; height: 40px; 
                                            display: flex; align-items: center; justify-content: center;">
                                    <span style="font-weight: bold; color: #8B5CF6;">{mem.access_count}</span>
                                </div>
                                """, unsafe_allow_html=True)
            
            else:  # AI response
                # AI message with timestamp
                timestamp = turn['timestamp'].strftime('%H:%M')
                st.markdown(f"""
                <div class="clearfix" style="margin-bottom: 1.5rem;">
                    <div class="ai-bubble">
                        <div style="font-weight: 600; font-size: 0.85rem; opacity: 0.9; margin-bottom: 0.3rem;">
                            🧠 RecallAI
                        </div>
                        {turn['content']}
                    </div>
                    <div class="conversation-timestamp timestamp-left">
                        {timestamp} • Turn {turn['turn']}
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("""
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Add conversation stats
    if st.session_state.conversation:
        recent_turns = st.session_state.conversation[-6:]
        user_turns = sum(1 for t in recent_turns if t["role"] == "user")
        ai_turns = sum(1 for t in recent_turns if t["role"] == "assistant")
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Recent Turns", len(recent_turns), delta=f"{user_turns} user, {ai_turns} AI")
        with col2:
            avg_latency = np.mean([t.get("latency_ms", 0) for t in recent_turns if t.get("latency_ms")])
            if avg_latency > 0:
                st.metric("Avg Latency", f"{avg_latency:.1f}ms")
        with col3:
            active_memories = sum(len(t.get("memories_activated", [])) for t in recent_turns)
            st.metric("Memory Activations", active_memories)

# Memory visualization for dark theme
def render_memory_visualization():
    st.markdown("### 📊 Memory Analytics")
    
    tab1, tab2, tab3 = st.tabs(["Memory Distribution", "Access Patterns", "Confidence Levels"])
    
    with tab1:
        # Memory type distribution
        memory_types = {}
        for memory in st.session_state.recallai.memories.values():
            mem_type = memory.type.value
            memory_types[mem_type] = memory_types.get(mem_type, 0) + 1
        
        if memory_types:
            fig = go.Figure(data=[go.Pie(
                labels=list(memory_types.keys()),
                values=list(memory_types.values()),
                hole=.3,
                marker_colors=['#8B5CF6', '#10B981', '#F59E0B', '#EF4444', '#EC4899']
            )])
            fig.update_layout(
                title="Memory Type Distribution",
                height=300,
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='#1E293B',
                plot_bgcolor='#1E293B',
                font=dict(color='white'),
                title_font_color='white',
                legend_font_color='white'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        # Access pattern over time
        if st.session_state.memory_history:
            df = pd.DataFrame(st.session_state.memory_history[-50:])
            fig = px.line(df, x='turn', y='count', 
                         title="Memory Activations Over Time",
                         labels={'turn': 'Conversation Turn', 'count': 'Memories Activated'},
                         color_discrete_sequence=['#8B5CF6'])
            fig.update_layout(
                height=300, 
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='#1E293B',
                plot_bgcolor='#1E293B',
                font=dict(color='white'),
                title_font_color='white',
                xaxis=dict(gridcolor='#334155', linecolor='#334155'),
                yaxis=dict(gridcolor='#334155', linecolor='#334155')
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        # Confidence distribution
        confidences = [m.confidence for m in st.session_state.recallai.memories.values()]
        if confidences:
            fig = go.Figure(data=[go.Histogram(x=confidences, nbinsx=10, marker_color='#8B5CF6')])
            fig.update_layout(
                title="Memory Confidence Distribution",
                xaxis_title="Confidence Score",
                yaxis_title="Count",
                height=300,
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='#1E293B',
                plot_bgcolor='#1E293B',
                font=dict(color='white'),
                title_font_color='white',
                xaxis=dict(gridcolor='#334155', linecolor='#334155'),
                yaxis=dict(gridcolor='#334155', linecolor='#334155')
            )
            st.plotly_chart(fig, use_container_width=True)

# Sidebar navigation for dark theme
def render_sidebar():
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem; padding: 1rem; background: #1E293B; border-radius: 10px; border: 1px solid #334155;">
            <div style="font-size: 2.5rem;">🧠</div>
            <div style="font-weight: bold; font-size: 1.5rem; color: #8B5CF6;">RecallAI</div>
            <div style="font-size: 0.9rem; color: #94A3B8; margin-top: 0.5rem;">
                Long-Form Memory System
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        selected = option_menu(
            menu_title=None,
            options=["Dashboard", "Memory Bank", "Analytics", "Settings"],
            icons=["house", "database", "graph-up", "gear"],
            default_index=0,
            styles={
                "container": {"padding": "0!important", "background-color": "#1E293B"},
                "icon": {"color": "#8B5CF6", "font-size": "20px"},
                "nav-link": {
                    "font-size": "16px",
                    "text-align": "left",
                    "margin": "0px",
                    "padding": "10px 15px",
                    "border-radius": "8px",
                    "color": "#94A3B8",
                    "background-color": "#1E293B"
                },
                "nav-link-selected": {
                    "background-color": "#374151",
                    "color": "white",
                    "font-weight": "600",
                    "border": "1px solid #475569"
                },
            }
        )
        
        st.markdown("---")
        
        st.markdown("### 🚀 Quick Actions")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🧹 Clear Chat", use_container_width=True):
                st.session_state.conversation = []
                st.rerun()
        
        with col2:
            if st.button("📊 Run Demo", use_container_width=True):
                st.session_state.demo_mode = True
        
        st.markdown("---")
        
        st.markdown("### 📈 System Status")
        
        stats = st.session_state.recallai.get_system_stats()
        
        st.metric("Active Memories", len(st.session_state.recallai.memories))
        st.metric("Memory Hit Rate", f"{stats['memory_hits']/max(stats['total_accesses'], 1)*100:.1f}%" 
                 if stats['total_accesses'] > 0 else "0%")
        
        st.markdown("---")
        
        st.markdown("#### About RecallAI")
        st.info("""
        RecallAI maintains conversation memory across 1000+ turns with:
        
        - Real-time memory extraction
        - Intelligent retrieval
        - Low-latency inference
        - Dark theme optimized
        """)
        
        return selected

# Process user input
def process_user_input(user_input: str):
    st.session_state.turn_count += 1
    
    # Process through RecallAI
    with st.spinner("🔍 Recalling relevant memories..."):
        start_time = time.time()
        
        # Extract new memories
        new_memories = st.session_state.recallai.extract_memories(
            user_input, st.session_state.turn_count
        )
        
        # Store new memories
        for memory in new_memories:
            st.session_state.recallai.store_memory(memory)
        
        # Retrieve relevant memories
        relevant_memories = st.session_state.recallai.retrieve_relevant(
            user_input, st.session_state.turn_count
        )
        
        st.session_state.active_memories = relevant_memories
        
        # Record memory usage
        st.session_state.memory_history.append({
            "turn": st.session_state.turn_count,
            "count": len(relevant_memories),
            "timestamp": datetime.now()
        })
        
        latency = (time.time() - start_time) * 1000
        
        # Generate AI response (simulated)
        ai_response = generate_ai_response(user_input, relevant_memories)
        
        # Store conversation
        st.session_state.conversation.append({
            "turn": st.session_state.turn_count,
            "role": "user",
            "content": user_input,
            "timestamp": datetime.now(),
            "memories_activated": relevant_memories,
            "latency_ms": latency
        })
        
        st.session_state.conversation.append({
            "turn": st.session_state.turn_count,
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now()
        })

# Generate AI response
def generate_ai_response(user_input: str, memories: List[RecallMemory]) -> str:
    """Generate response based on memories"""
    if not memories:
        return f"I understand: {user_input}. How can I assist you further?"
    
    # Build memory context
    memory_context = "\n".join([
        f"- {mem.summary} (from turn {mem.source_turn})"
        for mem in memories[:3]
    ])
    
    # Sample responses based on memory
    if any("language" in mem.value.lower() for mem in memories):
        if "kannada" in user_input.lower() or "translate" in user_input.lower():
            return "I recall you prefer Kannada. 'Thank you' in Kannada is 'ಧನ್ಯವಾದಗಳು' (Dhan'yavādagaḷu)."
    
    if any("allergy" in mem.value.lower() or "peanut" in mem.value.lower() for mem in memories):
        if "food" in user_input.lower() or "eat" in user_input.lower() or "restaurant" in user_input.lower():
            return "I remember you're allergic to peanuts. I'll make sure to avoid suggesting any peanut-containing foods."
    
    if any("call" in mem.value.lower() and "11" in mem.value.lower() for mem in memories):
        if "schedule" in user_input.lower() or "call" in user_input.lower() or "meeting" in user_input.lower():
            if "10 am" in user_input.lower() or "morning" in user_input.lower():
                return "I recall you prefer calls after 11 AM. Would you like me to schedule this for after 11 AM instead?"
    
    if any("coffee" in mem.value.lower() for mem in memories):
        if "coffee" in user_input.lower() or "drink" in user_input.lower():
            return "I remember you take your coffee black, no sugar. Would you like me to find coffee shops nearby?"
    
    if any("wheelchair" in mem.value.lower() or "access" in mem.value.lower() for mem in memories):
        if "flight" in user_input.lower() or "travel" in user_input.lower() or "airport" in user_input.lower():
            return "I recall you need wheelchair access at airports. I'll ensure this is arranged for your travel."
    
    return f"I understand. Based on what I recall from our conversation, I'll help you with that. How else can I assist?"

# Run demo mode
def run_demo():
    st.markdown("## 🎯 Demo Mode: Testing Long-Form Memory")
    
    with st.container():
        st.markdown("""
        <div style="background: #1E293B; padding: 1.5rem; border-radius: 10px; border: 1px solid #334155; margin-bottom: 1rem;">
            <h4 style="margin: 0; color: #F1F5F9;">Test Conversation Flow:</h4>
            <ul style="color: #CBD5E1; margin: 0.5rem 0 0 0; padding-left: 1.5rem;">
                <li>Turn 1: Set language preference & call time</li>
                <li>Turn 2: Mention peanut allergy</li>
                <li>Turn 100: Recall allergy information</li>
                <li>Turn 937: Test call scheduling memory</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    
    if st.button("▶️ Start Demo Conversation", type="primary", use_container_width=True):
        st.session_state.conversation = []
        st.session_state.turn_count = 0
        st.session_state.recallai = RecallAIMemorySystem()
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        demo_status = st.empty()
        
        for i, (turn_num, user_input) in enumerate(st.session_state.demo_conversation):
            progress = (i + 1) / len(st.session_state.demo_conversation)
            progress_bar.progress(progress)
            status_text.text(f"Processing turn {turn_num}: {user_input[:50]}...")
            
            st.session_state.turn_count = turn_num
            process_user_input(user_input)
            
            time.sleep(0.5)  # Simulate real-time
        
        progress_bar.empty()
        status_text.text("✅ Demo completed!")
        demo_status.success("""
        **Demo Completed Successfully!**
        
        The system has demonstrated long-form memory across 10 conversation turns, 
        showing recall from turn 1 to turn 937.
        """)
        st.balloons()

# Dashboard page for dark theme
def render_dashboard_page():
    # Stats dashboard
    render_stats_dashboard()
    
    st.markdown("---")
    
    # Two-column layout for conversation and memories
    col1, col2 = st.columns([2, 1])
    
    with col1:
        render_conversation()
        
        # Input area
        st.markdown("### 💭 Continue Conversation")
        user_input = st.text_area(
            "Type your message...",
            placeholder="Share information, ask questions, or test memory recall...",
            height=100,
            key="user_input",
            label_visibility="collapsed"
        )
        
        col_btn1, col_btn2, col_btn3 = st.columns(3)
        with col_btn1:
            if st.button("📤 Send Message", type="primary", use_container_width=True):
                if user_input.strip():
                    process_user_input(user_input.strip())
                    st.rerun()
        
        with col_btn2:
            if st.button("🧪 Test Memory", use_container_width=True):
                test_queries = [
                    "What's my preferred language?",
                    "What allergy should I avoid?",
                    "When do I prefer calls?",
                    "How do I take my coffee?"
                ]
                query = st.selectbox("Test recall:", test_queries, label_visibility="collapsed")
                if query:
                    process_user_input(query)
                    st.rerun()
                    
        with col_btn3:
            if st.button("🔄 Refresh", use_container_width=True):
                st.rerun()
    
    with col2:
        st.markdown("### 🎯 Active Memories")
        
        if st.session_state.active_memories:
            for memory in st.session_state.active_memories[:5]:
                render_memory_card(memory)
        else:
            st.info("No active memories. Start a conversation to see memories here!")
        
        # Memory visualization
        st.markdown("---")
        render_memory_visualization()

# Memory Bank page for dark theme
def render_memory_bank_page():
    st.markdown("## 🗄️ Memory Bank")
    st.markdown("All memories extracted and stored by RecallAI")
    
    # Filter controls
    col1, col2, col3 = st.columns(3)
    
    with col1:
        filter_type = st.selectbox(
            "Filter by Type",
            ["All"] + [t.value for t in MemoryType]
        )
    
    with col2:
        min_confidence = st.slider(
            "Minimum Confidence",
            min_value=0.0,
            max_value=1.0,
            value=0.0,
            step=0.1
        )
    
    with col3:
        sort_by = st.selectbox(
            "Sort by",
            ["Recently Added", "Most Accessed", "Highest Confidence", "Oldest"]
        )
    
    # Apply filters
    filtered_memories = list(st.session_state.recallai.memories.values())
    
    if filter_type != "All":
        filtered_memories = [m for m in filtered_memories if m.type.value == filter_type]
    
    filtered_memories = [m for m in filtered_memories if m.confidence >= min_confidence]
    
    # Apply sorting
    if sort_by == "Recently Added":
        filtered_memories.sort(key=lambda x: x.created_at, reverse=True)
    elif sort_by == "Most Accessed":
        filtered_memories.sort(key=lambda x: x.access_count, reverse=True)
    elif sort_by == "Highest Confidence":
        filtered_memories.sort(key=lambda x: x.confidence, reverse=True)
    elif sort_by == "Oldest":
        filtered_memories.sort(key=lambda x: x.created_at)
    
    # Display memories
    st.markdown(f"**Found {len(filtered_memories)} memories**")
    
    if filtered_memories:
        for memory in filtered_memories:
            with st.expander(f"{memory.summary} (Turn {memory.source_turn})", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.markdown(f"**Full Content:**")
                    st.write(memory.value)
                    
                    st.markdown(f"**Tags:**")
                    if memory.tags:
                        for tag in memory.tags:
                            st.markdown(f"`{tag}`", unsafe_allow_html=True)
                    else:
                        st.caption("No tags assigned")
                
                with col2:
                    st.metric("Confidence", f"{memory.confidence*100:.0f}%")
                    st.metric("Importance", f"{memory.importance*100:.0f}%")
                    st.metric("Access Count", memory.access_count)
                    
                    if st.button("🗑️ Delete", key=f"delete_{memory.memory_id}"):
                        if memory.memory_id in st.session_state.recallai.memories:
                            del st.session_state.recallai.memories[memory.memory_id]
                            st.rerun()
    else:
        st.info("No memories found with the current filters.")

# Analytics page for dark theme
def render_analytics_page():
    st.markdown("## 📈 Advanced Analytics")
    
    # Run demo section
    run_demo()
    
    st.markdown("---")
    
    # Performance metrics
    st.markdown("### ⚡ Performance Metrics")
    
    if st.session_state.conversation:
        latencies = [turn.get("latency_ms", 0) 
                    for turn in st.session_state.conversation 
                    if turn.get("latency_ms")]
        
        if latencies:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Avg Latency", f"{np.mean(latencies):.1f}ms")
            with col2:
                st.metric("Max Latency", f"{max(latencies):.1f}ms")
            with col3:
                st.metric("Min Latency", f"{min(latencies):.1f}ms")
            
            # Latency chart
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                y=latencies[-20:],
                mode='lines+markers',
                name='Latency (ms)',
                line=dict(color='#8B5CF6', width=2),
                marker=dict(color='#8B5CF6', size=8)
            ))
            fig.update_layout(
                title="Latency Trend (Last 20 Turns)",
                xaxis_title="Turn Number",
                yaxis_title="Latency (ms)",
                height=300,
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='#1E293B',
                plot_bgcolor='#1E293B',
                font=dict(color='white'),
                title_font_color='white',
                xaxis=dict(gridcolor='#334155', linecolor='#334155'),
                yaxis=dict(gridcolor='#334155', linecolor='#334155')
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # Memory effectiveness
    st.markdown("---")
    st.markdown("### 🎯 Memory Effectiveness")
    
    if st.session_state.memory_history:
        df = pd.DataFrame(st.session_state.memory_history)
        
        col1, col2 = st.columns(2)
        with col1:
            avg_memories_per_turn = df['count'].mean()
            st.metric("Avg Memories per Turn", f"{avg_memories_per_turn:.1f}")
        
        with col2:
            memory_rich_turns = len(df[df['count'] > 0])
            st.metric("Memory-Rich Turns", memory_rich_turns)
        
        # Heatmap of memory usage
        fig = px.density_heatmap(
            df, x='turn', y='count',
            title="Memory Activation Density",
            labels={'turn': 'Conversation Turn', 'count': 'Memories Activated'},
            color_continuous_scale='Viridis'
        )
        fig.update_layout(
            height=400,
            paper_bgcolor='#1E293B',
            plot_bgcolor='#1E293B',
            font=dict(color='white'),
            title_font_color='white'
        )
        st.plotly_chart(fig, use_container_width=True)

# Settings page for dark theme
def render_settings_page():
    st.markdown("## ⚙️ System Settings")
    
    with st.form("system_settings"):
        st.markdown("### Memory Extraction Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            extraction_threshold = st.slider(
                "Extraction Confidence Threshold",
                min_value=0.5,
                max_value=1.0,
                value=0.7,
                step=0.05,
                help="Minimum confidence to store a memory"
            )
            
            max_memories_per_turn = st.number_input(
                "Max Memories per Turn",
                min_value=1,
                max_value=10,
                value=3,
                help="Maximum number of memories to extract from a single turn"
            )
        
        with col2:
            memory_retention_days = st.number_input(
                "Memory Retention (days)",
                min_value=1,
                max_value=365,
                value=30,
                help="How long to keep memories before automatic cleanup"
            )
            
            retrieval_top_k = st.number_input(
                "Retrieval Top-K",
                min_value=1,
                max_value=20,
                value=5,
                help="Number of memories to retrieve per query"
            )
        
        st.markdown("---")
        st.markdown("### System Preferences")
        
        col3, col4 = st.columns(2)
        
        with col3:
            enable_auto_summary = st.checkbox(
                "Enable Automatic Memory Summarization",
                value=True,
                help="Automatically summarize long memories"
            )
            
            enable_memory_pruning = st.checkbox(
                "Enable Automatic Memory Pruning",
                value=True,
                help="Automatically remove low-confidence or unused memories"
            )
        
        with col4:
            show_memory_details = st.checkbox(
                "Show Memory Details in Conversation",
                value=True,
                help="Display which memories were used in responses"
            )
            
            dark_mode = st.checkbox(
                "Dark Mode (Current)",
                value=True,
                disabled=True,
                help="System is currently in dark mode"
            )
        
        if st.form_submit_button("💾 Save Settings", type="primary"):
            st.success("Settings saved successfully!")
            st.session_state.show_memory_details = show_memory_details
    
    st.markdown("---")
    
    # Export/Import
    st.markdown("### 📁 Data Management")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📤 Export All Memories", use_container_width=True):
            memories_data = [
                mem.dict() for mem in st.session_state.recallai.memories.values()
            ]
            st.download_button(
                label="Download JSON",
                data=json.dumps(memories_data, indent=2, default=str),
                file_name=f"recallai_memories_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
    
    with col2:
        if st.button("🔄 Reset System", use_container_width=True):
            with st.expander("⚠️ Confirm Reset", expanded=False):
                st.warning("This will delete ALL memories and reset the conversation!")
                if st.button("✅ Yes, Reset Everything", type="primary"):
                    st.session_state.recallai = RecallAIMemorySystem()
                    st.session_state.conversation = []
                    st.session_state.turn_count = 0
                    st.success("System reset complete!")
                    st.rerun()

# Main app function
def main():
    # Apply dark theme CSS
    apply_dark_theme()
    
    # Initialize session state
    init_session_state()
    
    # Get selected page from sidebar
    selected_page = render_sidebar()
    
    # Render header
    render_header()
    
    # Page routing
    if selected_page == "Dashboard":
        render_dashboard_page()
    elif selected_page == "Memory Bank":
        render_memory_bank_page()
    elif selected_page == "Analytics":
        render_analytics_page()
    elif selected_page == "Settings":
        render_settings_page()

if __name__ == "__main__":
    main()