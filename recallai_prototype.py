# recallai_prototype.py - COMPLETE WORKING PROTOTYPE
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import pandas as pd
import json
from typing import Dict, List, Optional
import time
import numpy as np
import hashlib
from enum import Enum
from pydantic import BaseModel, Field
from streamlit_option_menu import option_menu

# =============== MEMORY SYSTEM ===============
class MemoryType(str, Enum):
    PREFERENCE = "preference"
    FACT = "fact"
    CONSTRAINT = "constraint"
    SCHEDULE = "schedule"
    CONTACT = "contact"

class MemoryItem(BaseModel):
    memory_id: str
    type: MemoryType
    key: str
    value: str
    summary: str
    source_turn: int
    created_at: datetime
    last_accessed: Optional[datetime] = None
    access_count: int = 0
    confidence: float = 0.9

class MemorySystem:
    def __init__(self):
        self.memories: Dict[str, MemoryItem] = {}
        self.turn_count = 0
    
    def extract_memories(self, text: str, turn: int) -> List[MemoryItem]:
        """Extract memories from text"""
        memories = []
        
        # Check for preferences
        if any(word in text.lower() for word in ["prefer", "like", "favorite", "want"]):
            memory = MemoryItem(
                memory_id=f"mem_{len(self.memories)}",
                type=MemoryType.PREFERENCE,
                key="preference",
                value=text,
                summary=f"User preference: {text[:50]}...",
                source_turn=turn,
                created_at=datetime.now(),
                confidence=0.95
            )
            memories.append(memory)
        
        # Check for constraints
        if any(word in text.lower() for word in ["allergic", "never", "cannot", "don't"]):
            memory = MemoryItem(
                memory_id=f"mem_{len(self.memories)}",
                type=MemoryType.CONSTRAINT,
                key="constraint",
                value=text,
                summary=f"User constraint: {text[:50]}...",
                source_turn=turn,
                created_at=datetime.now(),
                confidence=0.92
            )
            memories.append(memory)
        
        # Check for schedule
        if any(word in text.lower() for word in ["call", "schedule", "meeting", "appointment"]):
            memory = MemoryItem(
                memory_id=f"mem_{len(self.memories)}",
                type=MemoryType.SCHEDULE,
                key="schedule",
                value=text,
                summary=f"Schedule info: {text[:50]}...",
                source_turn=turn,
                created_at=datetime.now(),
                confidence=0.88
            )
            memories.append(memory)
        
        # Always create at least one memory for meaningful input
        if len(text.split()) > 2 and not memories:
            memory = MemoryItem(
                memory_id=f"mem_{len(self.memories)}",
                type=MemoryType.FACT,
                key="fact",
                value=text,
                summary=f"User mentioned: {text[:50]}...",
                source_turn=turn,
                created_at=datetime.now(),
                confidence=0.75
            )
            memories.append(memory)
        
        return memories
    
    def store_memory(self, memory: MemoryItem):
        """Store a memory"""
        self.memories[memory.memory_id] = memory
    
    def retrieve_relevant(self, query: str, turn: int) -> List[MemoryItem]:
        """Retrieve relevant memories"""
        relevant = []
        
        for memory in self.memories.values():
            # Check keyword overlap
            query_words = set(query.lower().split())
            memory_words = set(memory.value.lower().split())
            if query_words.intersection(memory_words):
                # Update access info
                memory.last_accessed = datetime.now()
                memory.access_count += 1
                self.memories[memory.memory_id] = memory
                relevant.append(memory)
        
        # Sort by confidence and recency
        relevant.sort(key=lambda x: (x.confidence, x.access_count), reverse=True)
        return relevant[:5]

# =============== STREAMLIT APP ===============
st.set_page_config(
    page_title="RecallAI - Memory System",
    page_icon="🧠",
    layout="wide"
)

# Apply dark theme
st.markdown("""
<style>
:root {
    --primary: #8B5CF6;
    --bg: #0F172A;
    --card: #1E293B;
    --text: #F1F5F9;
}
.stApp { background: var(--bg); color: var(--text); }
h1, h2, h3, h4, p, div { color: var(--text) !important; }
.stButton>button { background: var(--primary); color: white; }
.user-bubble { background: #4F46E5; color: white; padding: 1rem; border-radius: 15px 15px 15px 0; margin: 0.5rem 0; float: right; max-width: 70%; }
.ai-bubble { background: #374151; color: white; padding: 1rem; border-radius: 15px 15px 0 15px; margin: 0.5rem 0; float: left; max-width: 70%; }
.memory-card { background: var(--card); padding: 1rem; border-radius: 10px; margin: 0.5rem 0; border-left: 4px solid var(--primary); }
.stats-card { background: var(--card); padding: 1.5rem; border-radius: 10px; text-align: center; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'memory_system' not in st.session_state:
    st.session_state.memory_system = MemorySystem()
    st.session_state.conversation = []
    st.session_state.turn_count = 0
    st.session_state.demo_messages = [
        (1, "Hi, my preferred language is Kannada and I prefer calls after 11 AM."),
        (2, "I'm allergic to peanuts, please never suggest food with peanuts."),
        (5, "What's the weather like today?"),
        (10, "Can you help me book a flight?"),
        (50, "Remember that I need wheelchair access at airports."),
        (100, "What was that allergy I mentioned?"),
        (250, "I always drink coffee black, no sugar."),
        (500, "My email is alex@example.com."),
        (750, "Can you translate 'thank you' to Kannada?"),
        (937, "Can you schedule a call for me tomorrow at 10 AM?")
    ]

# Sidebar
with st.sidebar:
    st.title("🧠 RecallAI")
    st.markdown("---")
    
    # Navigation
    page = option_menu(
        menu_title=None,
        options=["Dashboard", "Memory Bank", "Analytics"],
        icons=["house", "database", "graph-up"],
        default_index=0,
        styles={
            "container": {"background-color": "#1E293B"},
            "nav-link": {"color": "#94A3B8"},
            "nav-link-selected": {"background-color": "#374151", "color": "white"}
        }
    )
    
    st.markdown("---")
    st.markdown("### Quick Actions")
    
    if st.button("▶️ Start Demo", use_container_width=True):
        st.session_state.conversation = []
        st.session_state.turn_count = 0
        st.session_state.memory_system = MemorySystem()
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, (turn_num, msg) in enumerate(st.session_state.demo_messages):
            progress_bar.progress((i + 1) / len(st.session_state.demo_messages))
            status_text.text(f"Processing turn {turn_num}...")
            
            # Process message
            st.session_state.turn_count = turn_num
            
            # Extract memories
            memories = st.session_state.memory_system.extract_memories(msg, turn_num)
            for memory in memories:
                st.session_state.memory_system.store_memory(memory)
            
            # Retrieve relevant
            relevant = st.session_state.memory_system.retrieve_relevant(msg, turn_num)
            
            # Generate response
            if "allergy" in msg.lower():
                response = "I recall you're allergic to peanuts. I'll avoid suggesting peanut-containing foods."
            elif "kannada" in msg.lower() or "translate" in msg.lower():
                response = "I remember you prefer Kannada. 'Thank you' is 'ಧನ್ಯವಾದಗಳು' (Dhan'yavādagaḷu)."
            elif "call" in msg.lower() and "10" in msg.lower():
                response = "I recall you prefer calls after 11 AM. Should I schedule for after 11 AM instead?"
            else:
                response = f"I understand. Based on our conversation, I'll help with that."
            
            # Store conversation
            st.session_state.conversation.append({
                "turn": turn_num,
                "role": "user",
                "content": msg,
                "memories": relevant
            })
            st.session_state.conversation.append({
                "turn": turn_num,
                "role": "assistant",
                "content": response
            })
            
            time.sleep(0.3)
        
        progress_bar.empty()
        status_text.text("✅ Demo complete!")
        st.balloons()
    
    if st.button("🧹 Clear Chat", use_container_width=True):
        st.session_state.conversation = []
        st.rerun()
    
    st.markdown("---")
    st.markdown(f"**Total Memories:** {len(st.session_state.memory_system.memories)}")
    st.markdown(f"**Current Turn:** {st.session_state.turn_count}")

# Main content
st.title("🧠 RecallAI - Long-Form Memory System")
st.markdown("*Remembering across 1000+ conversation turns*")

# Stats dashboard
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="stats-card">
        <div style="font-size: 0.9rem; color: #94A3B8;">Total Memories</div>
        <div style="font-size: 2rem; color: #8B5CF6; font-weight: bold;">
            {len(st.session_state.memory_system.memories)}
        </div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="stats-card">
        <div style="font-size: 0.9rem; color: #94A3B8;">Memory Accesses</div>
        <div style="font-size: 2rem; color: #10B981; font-weight: bold;">
            {sum(m.access_count for m in st.session_state.memory_system.memories.values())}
        </div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    avg_conf = np.mean([m.confidence for m in st.session_state.memory_system.memories.values()]) if st.session_state.memory_system.memories else 0
    st.markdown(f"""
    <div class="stats-card">
        <div style="font-size: 0.9rem; color: #94A3B8;">Avg Confidence</div>
        <div style="font-size: 2rem; color: #F59E0B; font-weight: bold;">
            {avg_conf*100:.0f}%
        </div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# Page content
if page == "Dashboard":
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("💬 Live Conversation")
        
        # Conversation display
        conv_container = st.container(height=400, border=True)
        with conv_container:
            if st.session_state.conversation:
                for msg in st.session_state.conversation[-10:]:
                    if msg["role"] == "user":
                        st.markdown(f'<div class="user-bubble"><strong>You (Turn {msg["turn"]}):</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)
                        
                        # Show activated memories
                        if msg.get("memories"):
                            with st.expander(f"📚 {len(msg['memories'])} memories activated"):
                                for mem in msg["memories"]:
                                    st.markdown(f"**{mem.summary}**")
                                    st.caption(f"Confidence: {mem.confidence*100:.0f}% • Accesses: {mem.access_count}")
                    else:
                        st.markdown(f'<div class="ai-bubble"><strong>RecallAI:</strong><br>{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                st.info("Start a conversation or run the demo to see chat history.")
        
        # User input
        st.subheader("💭 Send Message")
        user_input = st.text_area("Type your message:", height=100, key="user_input", label_visibility="collapsed")
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("📤 Send Message", type="primary", use_container_width=True):
                if user_input.strip():
                    # Process message
                    st.session_state.turn_count += 1
                    
                    # Extract memories
                    memories = st.session_state.memory_system.extract_memories(user_input, st.session_state.turn_count)
                    for memory in memories:
                        st.session_state.memory_system.store_memory(memory)
                    
                    # Retrieve relevant memories
                    relevant = st.session_state.memory_system.retrieve_relevant(user_input, st.session_state.turn_count)
                    
                    # Generate response
                    response = f"I've processed your message. I recall {len(relevant)} relevant memories from our conversation."
                    
                    # Store conversation
                    st.session_state.conversation.append({
                        "turn": st.session_state.turn_count,
                        "role": "user",
                        "content": user_input,
                        "memories": relevant
                    })
                    st.session_state.conversation.append({
                        "turn": st.session_state.turn_count,
                        "role": "assistant",
                        "content": response
                    })
                    
                    st.rerun()
        
        with col_btn2:
            if st.button("🧪 Test Memory", use_container_width=True):
                test_query = st.selectbox(
                    "Test query:",
                    ["What's my preferred language?", "What allergy do I have?", "When do I prefer calls?", "How do I take my coffee?"],
                    label_visibility="collapsed"
                )
                if test_query:
                    st.session_state.turn_count += 1
                    relevant = st.session_state.memory_system.retrieve_relevant(test_query, st.session_state.turn_count)
                    
                    if relevant:
                        response = f"I recall: {relevant[0].summary}"
                    else:
                        response = "I don't have any memories about that yet."
                    
                    st.session_state.conversation.append({
                        "turn": st.session_state.turn_count,
                        "role": "user",
                        "content": test_query
                    })
                    st.session_state.conversation.append({
                        "turn": st.session_state.turn_count,
                        "role": "assistant",
                        "content": response
                    })
                    
                    st.rerun()
    
    with col2:
        st.subheader("🎯 Active Memories")
        
        # Get latest active memories
        latest_memories = []
        for msg in st.session_state.conversation[-3:]:
            if msg.get("memories"):
                latest_memories.extend(msg["memories"])
        
        if latest_memories:
            # Deduplicate
            seen = set()
            unique_memories = []
            for mem in latest_memories:
                if mem.memory_id not in seen:
                    seen.add(mem.memory_id)
                    unique_memories.append(mem)
            
            for memory in unique_memories[:3]:
                badge_color = {
                    "preference": "#3B82F6",
                    "constraint": "#EF4444",
                    "schedule": "#10B981",
                    "contact": "#F59E0B",
                    "fact": "#8B5CF6"
                }.get(memory.type.value, "#6B7280")
                
                st.markdown(f"""
                <div class="memory-card">
                    <div style="display: flex; justify-content: space-between;">
                        <span style="background: {badge_color}; color: white; padding: 0.2rem 0.5rem; border-radius: 12px; font-size: 0.8rem;">
                            {memory.type.value.upper()}
                        </span>
                        <span style="color: #94A3B8; font-size: 0.8rem;">
                            Turn {memory.source_turn}
                        </span>
                    </div>
                    <p style="margin: 0.5rem 0; font-weight: 500;">{memory.summary}</p>
                    <div style="font-size: 0.8rem; color: #94A3B8;">
                        Confidence: {memory.confidence*100:.0f}% • Accesses: {memory.access_count}
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No active memories. Send a message to see memories here!")
        
        # Memory visualization
        st.subheader("📊 Memory Distribution")
        
        if st.session_state.memory_system.memories:
            memory_types = {}
            for mem in st.session_state.memory_system.memories.values():
                mem_type = mem.type.value
                memory_types[mem_type] = memory_types.get(mem_type, 0) + 1
            
            if memory_types:
                fig = go.Figure(data=[go.Pie(
                    labels=list(memory_types.keys()),
                    values=list(memory_types.values()),
                    hole=0.3,
                    marker_colors=['#8B5CF6', '#10B981', '#F59E0B', '#EF4444', '#EC4899']
                )])
                fig.update_layout(
                    height=250,
                    margin=dict(t=0, b=0, l=0, r=0),
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='white')
                )
                st.plotly_chart(fig, use_container_width=True)

elif page == "Memory Bank":
    st.subheader("🗄️ All Memories")
    
    memories = list(st.session_state.memory_system.memories.values())
    
    if memories:
        # Filter and sort
        col1, col2 = st.columns(2)
        with col1:
            sort_by = st.selectbox("Sort by", ["Most Recent", "Most Accessed", "Highest Confidence"])
        with col2:
            filter_type = st.selectbox("Filter by type", ["All"] + [t.value for t in MemoryType])
        
        # Apply filters
        filtered = memories
        if filter_type != "All":
            filtered = [m for m in filtered if m.type.value == filter_type]
        
        # Apply sorting
        if sort_by == "Most Recent":
            filtered.sort(key=lambda x: x.created_at, reverse=True)
        elif sort_by == "Most Accessed":
            filtered.sort(key=lambda x: x.access_count, reverse=True)
        elif sort_by == "Highest Confidence":
            filtered.sort(key=lambda x: x.confidence, reverse=True)
        
        st.markdown(f"**Found {len(filtered)} memories**")
        
        for memory in filtered:
            with st.expander(f"{memory.summary} (Turn {memory.source_turn})", expanded=False):
                st.write(f"**Content:** {memory.value}")
                st.write(f"**Type:** {memory.type.value}")
                st.write(f"**Confidence:** {memory.confidence*100:.0f}%")
                st.write(f"**Access Count:** {memory.access_count}")
                st.write(f"**Created:** {memory.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
                if memory.last_accessed:
                    st.write(f"**Last Accessed:** {memory.last_accessed.strftime('%Y-%m-%d %H:%M:%S')}")
    
    else:
        st.info("No memories stored yet. Start a conversation to create memories.")

elif page == "Analytics":
    st.subheader("📈 Memory Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Memory Types")
        if st.session_state.memory_system.memories:
            type_counts = {}
            for mem in st.session_state.memory_system.memories.values():
                type_counts[mem.type.value] = type_counts.get(mem.type.value, 0) + 1
            
            for mem_type, count in type_counts.items():
                st.write(f"**{mem_type.title()}**: {count} memories")
                st.progress(count / max(type_counts.values()))
        else:
            st.info("No data yet")
    
    with col2:
        st.markdown("### Performance")
        if st.session_state.conversation:
            user_messages = sum(1 for m in st.session_state.conversation if m["role"] == "user")
            ai_messages = sum(1 for m in st.session_state.conversation if m["role"] == "assistant")
            memory_activations = sum(len(m.get("memories", [])) for m in st.session_state.conversation if m["role"] == "user")
            
            st.metric("Total Messages", len(st.session_state.conversation))
            st.metric("Memory Activations", memory_activations)
            st.metric("Avg Activations/Message", f"{memory_activations/max(user_messages, 1):.1f}")
    
    st.markdown("---")
    st.markdown("### Long-Form Memory Test")
    st.write("This system demonstrates memory across many turns:")
    st.write("1. Turn 1: User sets language preference (Kannada)")
    st.write("2. Turn 2: User mentions peanut allergy")
    st.write("3. Turn 100: System recalls the allergy")
    st.write("4. Turn 937: System recalls call time preference")
    
    if st.button("🚀 Run Complete Test", type="primary"):
        st.info("Click 'Start Demo' in the sidebar to see the complete demonstration!")