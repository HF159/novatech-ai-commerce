"""
Advanced Business Memory Management Service

Implements the comprehensive memory management system with:
- Dual variables (business_settings + owner_personality)
- Notes system with careful handling
- 6+ messages + 20min inactive summarization
- Context passing for all variables
- Manual memory optimization for token reduction
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from openai import AsyncOpenAI

from app.config.database import get_mongodb
from app.config.settings import get_settings
from app.models.advanced_memory import (
    BusinessMemoryDocument, ConversationMessage, MessageRole, MessageType,
    ShortMemory, LongMemorySummary, BusinessSettings, OwnerPersonality,
    Notes, BusinessHours, MemoryContext, MemoryUpdateResult, OptimizationResult
)

logger = logging.getLogger(__name__)
settings = get_settings()


class AdvancedBusinessMemoryManager:
    """Advanced memory management for business AI conversations"""
    
    def __init__(self):
        self.mongodb: Optional[AsyncIOMotorDatabase] = None
        self.ai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.summarization_threshold = 6  # Messages threshold
        self.inactivity_threshold = 1200  # 20 minutes in seconds
        
    async def get_db(self) -> AsyncIOMotorDatabase:
        """Get MongoDB database instance"""
        if self.mongodb is None:
            self.mongodb = await get_mongodb()
        return self.mongodb
    
    # ========================================
    # Core Message Handling
    # ========================================
    
    async def handle_message_interaction(self, user_id: str, message_data: Dict[str, Any]):
        """Handle every message interaction and manage memory"""
        try:
            # Create message object
            message = ConversationMessage(
                timestamp=datetime.now(),
                role=MessageRole(message_data.get("role", "user")),
                content=message_data.get("content", ""),
                message_type=MessageType(message_data.get("message_type", "text")),
                intent=message_data.get("intent"),
                data_accessed=message_data.get("data_accessed", []),
                laravel_endpoints_used=message_data.get("laravel_endpoints_used", []),
                voice_call=message_data.get("voice_call", False),
                processing_time=message_data.get("processing_time"),
                tokens_used=message_data.get("tokens_used")
            )
            
            # Add to short memory
            await self.add_to_short_memory(user_id, message)
            
            # Check if summarization is needed
            if await self.should_summarize_memory(user_id):
                await self.summarize_and_update_memory(user_id)
                
        except Exception as e:
            logger.error(f"Failed to handle message interaction for {user_id}: {str(e)}")
    
    async def add_to_short_memory(self, user_id: str, message: ConversationMessage):
        """Add message to short memory"""
        try:
            db = await self.get_db()
            
            await db.business_memories.update_one(
                {"user_id": user_id},
                {
                    "$push": {"short_memory.current_conversation": message.dict()},
                    "$set": {
                        "short_memory.last_activity": datetime.now(),
                        "updated_at": datetime.now()
                    },
                    "$inc": {"short_memory.message_count": 1}
                },
                upsert=True
            )
            
        except Exception as e:
            logger.error(f"Failed to add message to short memory for {user_id}: {str(e)}")
    
    async def should_summarize_memory(self, user_id: str) -> bool:
        """Check if memory should be summarized (6+ messages + 20min inactive)"""
        try:
            db = await self.get_db()
            memory_doc = await db.business_memories.find_one({"user_id": user_id})
            
            if not memory_doc:
                return False
            
            short_memory = memory_doc.get("short_memory", {})
            message_count = short_memory.get("message_count", 0)
            last_activity = short_memory.get("last_activity")
            
            if message_count < self.summarization_threshold:
                return False
            
            if last_activity:
                if isinstance(last_activity, str):
                    last_activity = datetime.fromisoformat(last_activity)
                time_since_last = (datetime.now() - last_activity).total_seconds()
                return time_since_last >= self.inactivity_threshold
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to check summarization condition for {user_id}: {str(e)}")
            return False
    
    # ========================================
    # Memory Summarization
    # ========================================
    
    async def summarize_and_update_memory(self, user_id: str):
        """Summarize short memory and update all memory variables"""
        try:
            db = await self.get_db()
            
            # Get current memory state
            memory_doc = await db.business_memories.find_one({"user_id": user_id})
            if not memory_doc:
                logger.warning(f"No memory document found for {user_id}")
                return
            
            short_memory = memory_doc.get("short_memory", {})
            current_conversation = short_memory.get("current_conversation", [])
            
            if len(current_conversation) < self.summarization_threshold:
                return
            
            # Generate updates for all memory variables
            updates = await self.generate_memory_updates(current_conversation, memory_doc)
            
            # Keep only last 3 messages in short memory
            last_3_messages = current_conversation[-3:] if len(current_conversation) > 3 else current_conversation
            
            # Update all memory variables
            await db.business_memories.update_one(
                {"user_id": user_id},
                {
                    "$set": {
                        "short_memory.current_conversation": last_3_messages,
                        "short_memory.message_count": len(last_3_messages),
                        "short_memory.requires_summarization": False,
                        "long_memory": updates["long_memory"],
                        "business_settings": updates["business_settings"],
                        "owner_personality": updates["owner_personality"],
                        "notes": updates["notes"],
                        "updated_at": datetime.now()
                    }
                }
            )
            
            logger.info(f"Memory summarization completed for {user_id}")
            
        except Exception as e:
            logger.error(f"Failed to summarize memory for {user_id}: {str(e)}")
    
    async def generate_memory_updates(self, conversation: List[Dict], current_memory: Dict) -> Dict[str, Any]:
        """Generate updates for all memory variables using specialized AI prompts"""
        try:
            # Generate all updates in parallel for efficiency
            long_memory_update = await self.generate_long_memory_summary(conversation)
            business_settings_update = await self.generate_business_settings_update(conversation, current_memory)
            owner_personality_update = await self.generate_owner_personality_update(conversation, current_memory)
            notes_update = await self.generate_notes_update(conversation, current_memory)
            
            return {
                "long_memory": current_memory.get("long_memory", []) + long_memory_update,
                "business_settings": business_settings_update,
                "owner_personality": owner_personality_update,
                "notes": notes_update
            }
            
        except Exception as e:
            logger.error(f"Failed to generate memory updates: {str(e)}")
            return {
                "long_memory": current_memory.get("long_memory", []),
                "business_settings": current_memory.get("business_settings", {}),
                "owner_personality": current_memory.get("owner_personality", {}),
                "notes": current_memory.get("notes", {})
            }
    
    async def generate_long_memory_summary(self, conversation: List[Dict]) -> List[Dict]:
        """Generate long memory summary from conversation"""
        try:
            if not conversation:
                return []
            
            start_time = conversation[0].get("timestamp", datetime.now().isoformat())
            end_time = conversation[-1].get("timestamp", datetime.now().isoformat())
            
            # Format timestamps for period
            if isinstance(start_time, str):
                start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
            if isinstance(end_time, str):
                end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
            
            period = f"{start_time.strftime('%Y-%m-%d')}_to_{end_time.strftime('%Y-%m-%d')}"
            
            prompt = f"""
            Analyze this business conversation and create a concise summary for long-term memory:
            
            Conversation: {json.dumps(conversation, indent=2, default=str)}
            
            Create a summary that captures:
            1. Main topics discussed
            2. Key decisions made
            3. Business insights discovered
            4. Important patterns observed
            
            Return as JSON:
            {{
                "period": "{period}",
                "summary": "Concise summary of the conversation...",
                "key_decisions": ["decision1", "decision2"],
                "topics_covered": ["topic1", "topic2"],
                "created_at": "{datetime.now().isoformat()}"
            }}
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=600,
                temperature=0.3
            )
            
            new_summary = json.loads(response.choices[0].message.content)
            return [new_summary]
            
        except Exception as e:
            logger.error(f"Failed to generate long memory summary: {str(e)}")
            return []
    
    async def generate_business_settings_update(self, conversation: List[Dict], current_memory: Dict) -> Dict[str, Any]:
        """Generate business settings update"""
        try:
            current_settings = current_memory.get("business_settings", {})
            
            prompt = f"""
            Analyze this conversation and update business settings:
            
            Conversation: {json.dumps(conversation, indent=2, default=str)}
            Current Business Settings: {json.dumps(current_settings, indent=2, default=str)}
            
            Update the business settings based on the conversation, focusing on:
            1. Key metrics the owner focuses on
            2. Business priorities mentioned
            3. Decision-making patterns observed
            4. Laravel endpoints used and preferences
            5. Urgent matters tracking
            
            Return the COMPLETE updated business_settings object as JSON.
            Preserve existing data and only add/update what's relevant from the conversation.
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000,
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to generate business settings update: {str(e)}")
            return current_memory.get("business_settings", {})
    
    async def generate_owner_personality_update(self, conversation: List[Dict], current_memory: Dict) -> Dict[str, Any]:
        """Generate owner personality update"""
        try:
            current_personality = current_memory.get("owner_personality", {})
            
            prompt = f"""
            Analyze this conversation and update owner personality profile:
            
            Conversation: {json.dumps(conversation, indent=2, default=str)}
            Current Owner Personality: {json.dumps(current_personality, indent=2, default=str)}
            
            Update the owner personality based on the conversation, focusing on:
            1. Communication style and preferences
            2. Response preferences (length, tone, detail level)
            3. Interaction patterns observed
            4. Learning indicators (confusion/satisfaction responses)
            
            Return the COMPLETE updated owner_personality object as JSON.
            Preserve existing data and only add/update what's relevant from the conversation.
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=800,
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to generate owner personality update: {str(e)}")
            return current_memory.get("owner_personality", {})
    
    async def generate_notes_update(self, conversation: List[Dict], current_memory: Dict) -> Dict[str, Any]:
        """Generate notes update with careful handling"""
        try:
            current_notes = current_memory.get("notes", {})
            
            prompt = f"""
            Analyze this conversation and update the notes carefully:
            
            Conversation: {json.dumps(conversation, indent=2, default=str)}
            Current Notes: {json.dumps(current_notes, indent=2, default=str)}
            
            IMPORTANT INSTRUCTIONS FOR NOTES:
            1. You can add new insights to existing note categories
            2. You can update existing notes if they're contradicted by new information
            3. You can delete notes ONLY if owner explicitly says to ignore something
            4. BE CAREFUL not to damage existing saved notes when adding new ones
            5. Notes are persistent memory that survives memory reductions
            6. Preserve the existing structure and content, only add/modify what's necessary
            
            Update notes focusing on:
            1. API preferences and learned patterns
            2. Confusion patterns to avoid
            3. Learned preferences for better responses
            4. Business insights and owner behaviors
            5. Notification preferences
            
            Return the COMPLETE updated notes object as JSON.
            Preserve all existing notes unless explicitly contradicted.
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1000,
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to generate notes update: {str(e)}")
            return current_memory.get("notes", {})
    
    # ========================================
    # Context Management
    # ========================================
    
    async def get_context_for_ai(self, user_id: str) -> MemoryContext:
        """Get all context variables for AI message processing"""
        try:
            db = await self.get_db()
            memory_doc = await db.business_memories.find_one({"user_id": user_id})
            
            if not memory_doc:
                # Create default memory document
                default_doc = BusinessMemoryDocument(user_id=user_id)
                await db.business_memories.insert_one(default_doc.dict())
                memory_doc = default_doc.dict()
            
            # Convert to MemoryContext
            context = MemoryContext(
                short_memory=ShortMemory(**memory_doc.get("short_memory", {})),
                long_memory=[LongMemorySummary(**summary) for summary in memory_doc.get("long_memory", [])],
                business_settings=BusinessSettings(**memory_doc.get("business_settings", {})),
                owner_personality=OwnerPersonality(**memory_doc.get("owner_personality", {})),
                notes=Notes(**memory_doc.get("notes", {})),
                business_hours=BusinessHours(**memory_doc.get("business_hours", {}))
            )
            
            return context
            
        except Exception as e:
            logger.error(f"Failed to get context for AI for {user_id}: {str(e)}")
            # Return default context
            default_doc = BusinessMemoryDocument(user_id=user_id)
            return MemoryContext(
                short_memory=default_doc.short_memory,
                long_memory=default_doc.long_memory,
                business_settings=default_doc.business_settings,
                owner_personality=default_doc.owner_personality,
                notes=default_doc.notes,
                business_hours=default_doc.business_hours
            )
    
    # ========================================
    # Manual Memory Optimization
    # ========================================
    
    async def manual_memory_optimization(self, user_id: str) -> OptimizationResult:
        """Manual memory optimization for token reduction"""
        try:
            db = await self.get_db()
            memory_doc = await db.business_memories.find_one({"user_id": user_id})
            
            if not memory_doc:
                return OptimizationResult(
                    status="no_memory_found",
                    variables_optimized=[]
                )
            
            # Calculate original size
            original_size = len(json.dumps(memory_doc, default=str))
            
            # Compress all variables using AI
            optimized_memory = await self.compress_memory_variables(memory_doc)
            
            # Calculate compression ratio
            optimized_size = len(json.dumps(optimized_memory, default=str))
            compression_ratio = (original_size - optimized_size) / original_size if original_size > 0 else 0
            
            # Update with optimized memory
            await db.business_memories.update_one(
                {"user_id": user_id},
                {
                    "$set": {
                        "long_memory": optimized_memory["long_memory"],
                        "business_settings": optimized_memory["business_settings"],
                        "owner_personality": optimized_memory["owner_personality"],
                        "notes": optimized_memory["notes"],
                        "updated_at": datetime.now(),
                        "last_optimization": datetime.now()
                    },
                    "$inc": {"optimization_count": 1}
                }
            )
            
            return OptimizationResult(
                status="optimization_complete",
                token_reduction=original_size - optimized_size,
                compression_ratio=compression_ratio,
                variables_optimized=["long_memory", "business_settings", "owner_personality", "notes"]
            )
            
        except Exception as e:
            logger.error(f"Failed to optimize memory for {user_id}: {str(e)}")
            return OptimizationResult(
                status="optimization_failed",
                variables_optimized=[]
            )
    
    async def compress_memory_variables(self, memory_doc: Dict[str, Any]) -> Dict[str, Any]:
        """Compress memory variables while maintaining functionality"""
        try:
            prompt = f"""
            Compress these memory variables to reduce token usage while maintaining all functionality:
            
            Current Memory: {json.dumps(memory_doc, indent=2, default=str)}
            
            COMPRESSION GUIDELINES:
            1. Maintain all essential information
            2. Remove redundant or outdated information
            3. Consolidate similar patterns
            4. Keep all critical business insights
            5. Preserve owner personality patterns
            6. Maintain notes structure and content
            7. Combine similar entries where possible
            8. Remove very old long_memory entries (keep only recent relevant ones)
            
            Return compressed memory as JSON with these keys:
            - long_memory: Array of compressed summaries
            - business_settings: Compressed business settings
            - owner_personality: Compressed personality profile
            - notes: Compressed but complete notes
            """
            
            response = await self.ai_client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500,
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"Failed to compress memory variables: {str(e)}")
            # Return original data if compression fails
            return {
                "long_memory": memory_doc.get("long_memory", []),
                "business_settings": memory_doc.get("business_settings", {}),
                "owner_personality": memory_doc.get("owner_personality", {}),
                "notes": memory_doc.get("notes", {})
            }
    
    # ========================================
    # Utility Methods
    # ========================================
    
    async def create_default_memory_document(self, user_id: str) -> BusinessMemoryDocument:
        """Create default memory document for new user"""
        try:
            db = await self.get_db()
            
            default_doc = BusinessMemoryDocument(user_id=user_id)
            await db.business_memories.insert_one(default_doc.dict())
            
            logger.info(f"Created default memory document for {user_id}")
            return default_doc
            
        except Exception as e:
            logger.error(f"Failed to create default memory document for {user_id}: {str(e)}")
            return BusinessMemoryDocument(user_id=user_id)
    
    async def get_memory_stats(self, user_id: str) -> Dict[str, Any]:
        """Get memory statistics for user"""
        try:
            db = await self.get_db()
            memory_doc = await db.business_memories.find_one({"user_id": user_id})
            
            if not memory_doc:
                return {"exists": False}
            
            short_memory = memory_doc.get("short_memory", {})
            long_memory = memory_doc.get("long_memory", [])
            
            return {
                "exists": True,
                "short_memory_messages": short_memory.get("message_count", 0),
                "long_memory_summaries": len(long_memory),
                "last_activity": short_memory.get("last_activity"),
                "last_optimization": memory_doc.get("last_optimization"),
                "optimization_count": memory_doc.get("optimization_count", 0),
                "created_at": memory_doc.get("created_at"),
                "updated_at": memory_doc.get("updated_at")
            }
            
        except Exception as e:
            logger.error(f"Failed to get memory stats for {user_id}: {str(e)}")
            return {"exists": False, "error": str(e)}