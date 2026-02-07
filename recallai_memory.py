# recallai_memory.py
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from enum import Enum
import numpy as np
import hashlib

class MemoryType(str, Enum):
    PREFERENCE = "preference"
    FACT = "fact"
    ENTITY = "entity"
    CONSTRAINT = "constraint"
    COMMITMENT = "commitment"
    INSTRUCTION = "instruction"
    CONTACT = "contact"
    SCHEDULE = "schedule"

class RecallMemory(BaseModel):
    """Memory item for RecallAI system"""
    memory_id: str
    type: MemoryType
    key: str
    value: str
    summary: str
    source_turn: int
    created_at: datetime
    last_accessed: Optional[datetime] = None
    access_count: int = 0
    confidence: float = Field(ge=0.0, le=1.0, default=0.9)
    importance: float = Field(ge=0.0, le=1.0, default=0.5)
    tags: List[str] = []
    related_memories: List[str] = []
    embedding: Optional[List[float]] = None
    
    class Config:
        arbitrary_types_allowed = True

class RecallAIMemorySystem:
    """Main memory system for RecallAI"""
    
    def __init__(self):
        self.memories: Dict[str, RecallMemory] = {}
        self.memory_index: Dict[str, List[str]] = {}
        self.turn_counter = 0
        self.stats = {
            "total_memories": 0,
            "total_accesses": 0,
            "memory_hits": 0,
            "memory_misses": 0
        }
    
    def create_memory_id(self, turn_text: str, turn_number: int) -> str:
        """Create unique memory ID"""
        hash_input = f"{turn_text[:50]}_{turn_number}_{datetime.now().timestamp()}"
        return f"recall_{hashlib.md5(hash_input.encode()).hexdigest()[:8]}"
    
    def extract_memories(self, turn_text: str, turn_number: int) -> List[RecallMemory]:
        """Enhanced memory extraction with patterns"""
        memories = []
        
        # Enhanced extraction patterns for RecallAI
        extraction_patterns = [
            {
                "type": MemoryType.PREFERENCE,
                "patterns": ["prefer", "like to", "favorite", "usually", "typically", "want", "would like"],
                "confidence": 0.95
            },
            {
                "type": MemoryType.CONSTRAINT,
                "patterns": ["don't", "never", "always", "must not", "cannot", "avoid", "allergic", "allergy"],
                "confidence": 0.92
            },
            {
                "type": MemoryType.SCHEDULE,
                "patterns": ["call me", "meeting at", "schedule", "appointment", "remind me", "tomorrow", "next week"],
                "confidence": 0.88
            },
            {
                "type": MemoryType.CONTACT,
                "patterns": ["my name is", "I am", "email is", "phone is", "contact me", "call me"],
                "confidence": 0.94
            },
            {
                "type": MemoryType.INSTRUCTION,
                "patterns": ["remember that", "note that", "keep in mind", "important", "need", "require"],
                "confidence": 0.90
            }
        ]
        
        # Extract based on patterns
        for pattern in extraction_patterns:
            for keyword in pattern["patterns"]:
                if keyword in turn_text.lower():
                    memory = self._create_memory_from_text(
                        turn_text, turn_number, pattern["type"], pattern["confidence"]
                    )
                    if memory:
                        memories.append(memory)
        
        # Always extract something from meaningful turns
        if len(turn_text.split()) > 3 and not memories:
            # Create a general fact memory
            memory = RecallMemory(
                memory_id=self.create_memory_id(turn_text, turn_number),
                type=MemoryType.FACT,
                key="general_info",
                value=turn_text,
                summary=f"User mentioned: {turn_text[:50]}...",
                source_turn=turn_number,
                created_at=datetime.now(),
                confidence=0.75
            )
            memories.append(memory)
        
        return memories
    
    def _create_memory_from_text(self, text: str, turn_number: int, 
                                mem_type: MemoryType, confidence: float) -> Optional[RecallMemory]:
        """Create structured memory from text"""
        try:
            # Extract key-value pairs
            key = self._extract_key(text)
            summary = self._create_summary(text, mem_type)
            
            memory = RecallMemory(
                memory_id=self.create_memory_id(text, turn_number),
                type=mem_type,
                key=key,
                value=text,
                summary=summary,
                source_turn=turn_number,
                created_at=datetime.now(),
                confidence=confidence,
                importance=self._calculate_importance(text, mem_type)
            )
            return memory
        except Exception as e:
            return None
    
    def _extract_key(self, text: str) -> str:
        """Extract key from text"""
        # Remove common words and extract key phrase
        stop_words = {"i", "you", "we", "they", "me", "my", "your", "the", "a", "an", "is", "are", "am"}
        words = [w.lower() for w in text.split() if w.lower() not in stop_words]
        key = "_".join(words[:3]) if words else "general"
        return key[:50]
    
    def _create_summary(self, text: str, mem_type: MemoryType) -> str:
        """Create concise summary of memory"""
        if mem_type == MemoryType.PREFERENCE:
            return f"User preference: {text[:50]}..."
        elif mem_type == MemoryType.SCHEDULE:
            return f"Scheduled: {text[:50]}..."
        elif mem_type == MemoryType.CONSTRAINT:
            return f"Constraint: {text[:50]}..."
        elif mem_type == MemoryType.CONTACT:
            return f"Contact info: {text[:50]}..."
        else:
            return f"Remember: {text[:50]}..."
    
    def _calculate_importance(self, text: str, mem_type: MemoryType) -> float:
        """Calculate importance score for memory"""
        base_scores = {
            MemoryType.PREFERENCE: 0.8,
            MemoryType.CONSTRAINT: 0.9,
            MemoryType.SCHEDULE: 0.7,
            MemoryType.CONTACT: 0.85,
            MemoryType.INSTRUCTION: 0.75,
            MemoryType.FACT: 0.6
        }
        
        importance = base_scores.get(mem_type, 0.5)
        
        # Adjust based on text features
        if "important" in text.lower():
            importance += 0.1
        if "always" in text.lower() or "never" in text.lower():
            importance += 0.15
        if "prefer" in text.lower() or "like" in text.lower():
            importance += 0.1
        
        return min(importance, 1.0)
    
    def store_memory(self, memory: RecallMemory):
        """Store memory with indexing"""
        self.memories[memory.memory_id] = memory
        
        # Update index
        if memory.key not in self.memory_index:
            self.memory_index[memory.key] = []
        self.memory_index[memory.key].append(memory.memory_id)
        
        self.stats["total_memories"] += 1
    
    def retrieve_relevant(self, query: str, turn_number: int, 
                         top_k: int = 5) -> List[RecallMemory]:
        """Retrieve relevant memories using multiple strategies"""
        relevant_memories = []
        
        # Strategy 1: Keyword matching
        keyword_matches = self._keyword_retrieval(query)
        relevant_memories.extend(keyword_matches)
        
        # Strategy 2: Semantic similarity
        semantic_matches = self._semantic_retrieval(query, top_k=3)
        relevant_memories.extend(semantic_matches)
        
        # Strategy 3: Temporal relevance
        temporal_matches = self._temporal_retrieval(turn_number, top_k=2)
        relevant_memories.extend(temporal_matches)
        
        # Deduplicate and sort by relevance score
        unique_memories = {}
        for memory in relevant_memories:
            if memory.memory_id not in unique_memories:
                relevance_score = self._calculate_relevance_score(memory, query, turn_number)
                unique_memories[memory.memory_id] = (relevance_score, memory)
        
        # Sort by relevance and update access info
        sorted_memories = sorted(unique_memories.values(), key=lambda x: x[0], reverse=True)
        result_memories = []
        
        for score, memory in sorted_memories[:top_k]:
            memory.last_accessed = datetime.now()
            memory.access_count += 1
            self.memories[memory.memory_id] = memory
            result_memories.append(memory)
            self.stats["total_accesses"] += 1
        
        return result_memories
    
    def _keyword_retrieval(self, query: str) -> List[RecallMemory]:
        """Retrieve memories based on keyword matching"""
        matches = []
        query_words = set(query.lower().split())
        
        for memory in self.memories.values():
            memory_words = set(memory.value.lower().split())
            memory_summary_words = set(memory.summary.lower().split())
            common_words = query_words.intersection(memory_words.union(memory_summary_words))
            if len(common_words) > 0:
                matches.append(memory)
        
        return matches
    
    def _semantic_retrieval(self, query: str, top_k: int) -> List[RecallMemory]:
        """Semantic retrieval"""
        # Simple implementation - return recent memories
        all_memories = list(self.memories.values())
        if len(all_memories) <= top_k:
            return all_memories
        
        # Sort by confidence and return top_k
        return sorted(all_memories, key=lambda x: x.confidence, reverse=True)[:top_k]
    
    def _temporal_retrieval(self, current_turn: int, top_k: int) -> List[RecallMemory]:
        """Retrieve memories based on temporal patterns"""
        # Prioritize recently accessed memories
        memories_with_access = [(m.last_accessed or m.created_at, m) 
                               for m in self.memories.values()]
        
        # Sort by last access (most recent first)
        memories_with_access.sort(key=lambda x: x[0], reverse=True)
        return [m for _, m in memories_with_access[:top_k]]
    
    def _calculate_relevance_score(self, memory: RecallMemory, 
                                  query: str, current_turn: int) -> float:
        """Calculate comprehensive relevance score"""
        score = memory.confidence * memory.importance
        
        # Temporal decay (memories decay over time)
        turn_gap = current_turn - memory.source_turn
        temporal_decay = 1.0 / (1.0 + 0.05 * turn_gap)
        score *= temporal_decay
        
        # Recency boost (recently accessed memories are more relevant)
        if memory.last_accessed:
            hours_since_access = (datetime.now() - memory.last_accessed).total_seconds() / 3600
            recency_boost = 1.0 / (1.0 + 0.1 * hours_since_access)
            score *= (1.0 + 0.2 * recency_boost)
        
        # Access frequency boost
        if memory.access_count > 0:
            access_boost = min(0.3, memory.access_count * 0.05)
            score *= (1.0 + access_boost)
        
        # Keyword match boost
        query_words = set(query.lower().split())
        memory_words = set(memory.value.lower().split())
        keyword_overlap = len(query_words.intersection(memory_words)) / len(query_words) if query_words else 0
        score *= (1.0 + 0.5 * keyword_overlap)
        
        return min(score, 1.0)
    
    def get_system_stats(self) -> Dict:
        """Get system statistics"""
        memories_list = list(self.memories.values())
        return {
            **self.stats,
            "unique_memory_keys": len(self.memory_index),
            "avg_confidence": np.mean([m.confidence for m in memories_list]) 
                           if memories_list else 0,
            "avg_importance": np.mean([m.importance for m in memories_list]) 
                            if memories_list else 0
        }