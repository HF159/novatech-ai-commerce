"""
Real-time Conversation Models

Handles ChatGPT-style conversation flow with real-time status updates.
"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum
import uuid

class MessageRole(str, Enum):
    """Message roles in conversation"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    FUNCTION = "function"

class SentimentType(str, Enum):
    """Sentiment analysis types"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"
    EXCITED = "excited"
    FRUSTRATED = "frustrated"
    CURIOUS = "curious"
    SATISFIED = "satisfied"

class MessageType(str, Enum):
    """Message type enumeration"""
    CHAT = "chat"
    VOICE = "voice"
    BUSINESS_QUERY = "business_query"
    SYSTEM = "system"
    NOTIFICATION = "notification"

class ConversationStatus(str, Enum):
    """Real-time conversation status for UI feedback"""
    IDLE = "idle"                         # Waiting for user input
    LISTENING = "listening"               # Recording audio (voice button pressed)
    PROCESSING_AUDIO = "processing_audio" # Converting speech to text
    THINKING = "thinking"                 # AI analyzing and processing
    GENERATING = "generating"             # AI generating response
    SYNTHESIZING = "synthesizing"         # Converting response to speech
    READY = "ready"                       # Response ready to play/display
    PLAYING = "playing"                   # Playing voice response
    ERROR = "error"                       # Error occurred
    COMPLETE = "complete"                 # Conversation turn complete
    # Human handoff statuses
    HANDOFF_REQUESTED = "handoff_requested"     # User or AI requested human help
    WAITING_FOR_ADMIN = "waiting_for_admin"     # Waiting for admin to join
    ADMIN_JOINED = "admin_joined"               # Admin has joined the conversation
    ADMIN_TYPING = "admin_typing"               # Admin is typing a response
    ADMIN_ACTIVE = "admin_active"               # Admin is actively handling conversation

class HandoffReason(str, Enum):
    """Reasons for human handoff"""
    USER_REQUEST = "user_request"           # User explicitly asked for human help
    AI_LIMITATION = "ai_limitation"         # AI cannot handle the request
    COMPLEX_ISSUE = "complex_issue"         # Issue too complex for AI
    ESCALATION = "escalation"               # Escalated due to dissatisfaction
    TECHNICAL_ISSUE = "technical_issue"     # Technical problem needs human support
    BILLING_INQUIRY = "billing_inquiry"     # Billing or payment related
    COMPLAINT = "complaint"                 # Customer complaint
    REFUND_REQUEST = "refund_request"       # Refund or return request

class ConversationStep(BaseModel):
    """Individual step in conversation processing"""
    step_name: str
    status: ConversationStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    duration: Optional[float] = None
    progress_percentage: float = 0.0
    error_message: Optional[str] = None

class ConversationState(BaseModel):
    """Real-time conversation state for WebSocket updates"""
    conversation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    session_id: Optional[str] = None
    
    # Current status
    current_status: ConversationStatus = ConversationStatus.IDLE
    current_step: str = ""
    overall_progress: float = 0.0
    
    # Human handoff tracking
    handoff_requested: bool = False
    handoff_reason: Optional[HandoffReason] = None
    handoff_requested_at: Optional[datetime] = None
    admin_user_id: Optional[str] = None  # ID of admin handling the conversation
    admin_name: Optional[str] = None     # Name of admin for display
    admin_joined_at: Optional[datetime] = None
    is_admin_active: bool = False
    
    # Processing steps
    steps_completed: List[ConversationStep] = Field(default_factory=list)
    estimated_completion_time: Optional[datetime] = None
    total_processing_time: float = 0.0
    
    # Audio processing
    audio_duration: Optional[float] = None
    transcription_confidence: Optional[float] = None
    transcribed_text: Optional[str] = None
    
    # AI processing
    ai_functions_called: List[str] = Field(default_factory=list)
    data_sources_accessed: List[str] = Field(default_factory=list)
    thinking_duration: float = 0.0
    
    # Response generation
    response_text: Optional[str] = None
    response_audio_duration: Optional[float] = None
    voice_synthesis_quality: Optional[str] = None
    
    # Error handling
    error: Optional[str] = None
    retry_count: int = 0
    
    # Timestamps
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    last_updated: datetime = Field(default_factory=datetime.now)
    
    def update_status(self, status: ConversationStatus, step: str = "", progress: float = 0.0):
        """Update conversation status and progress"""
        self.current_status = status
        self.current_step = step
        self.overall_progress = progress
        self.last_updated = datetime.now()
        
        # Add step to history
        if step:
            step_obj = ConversationStep(
                step_name=step,
                status=status,
                started_at=datetime.now(),
                progress_percentage=progress
            )
            self.steps_completed.append(step_obj)
    
    def complete_step(self, step_name: str):
        """Mark a processing step as complete"""
        for step in self.steps_completed:
            if step.step_name == step_name and step.completed_at is None:
                step.completed_at = datetime.now()
                step.duration = (step.completed_at - step.started_at).total_seconds()
                step.progress_percentage = 100.0
                break
    
    def add_error(self, error_message: str):
        """Add error to conversation state"""
        self.error = error_message
        self.current_status = ConversationStatus.ERROR
        self.last_updated = datetime.now()
    
    def request_handoff(self, reason: HandoffReason):
        """Request human handoff"""
        self.handoff_requested = True
        self.handoff_reason = reason
        self.handoff_requested_at = datetime.now()
        self.current_status = ConversationStatus.HANDOFF_REQUESTED
        self.last_updated = datetime.now()
    
    def admin_join(self, admin_user_id: str, admin_name: str):
        """Admin joins the conversation"""
        self.admin_user_id = admin_user_id
        self.admin_name = admin_name
        self.admin_joined_at = datetime.now()
        self.is_admin_active = True
        self.current_status = ConversationStatus.ADMIN_JOINED
        self.last_updated = datetime.now()
    
    def admin_typing(self):
        """Admin is typing"""
        self.current_status = ConversationStatus.ADMIN_TYPING
        self.last_updated = datetime.now()
    
    def admin_active(self):
        """Admin is actively handling conversation"""
        self.current_status = ConversationStatus.ADMIN_ACTIVE
        self.last_updated = datetime.now()
    
    def admin_disconnect(self):
        """Admin disconnects from conversation"""
        self.is_admin_active = False
        self.current_status = ConversationStatus.IDLE
        self.last_updated = datetime.now()

class VoiceConversationRequest(BaseModel):
    """Request for voice conversation processing"""
    conversation_id: Optional[str] = None
    session_id: Optional[str] = None
    audio_data: Optional[str] = None  # Base64 encoded audio
    audio_format: str = "wav"
    
    # Voice preferences
    preferred_voice: str = "alloy"
    speech_speed: float = 1.0
    enable_voice_response: bool = True
    
    # AI preferences
    response_style: str = "professional"  # "casual", "professional", "technical"
    detail_level: str = "medium"         # "brief", "medium", "detailed"
    
    # Processing preferences
    enable_real_time_updates: bool = True
    priority: str = "normal"             # "low", "normal", "high"

class HandoffRequest(BaseModel):
    """Request for human handoff"""
    conversation_id: str
    user_id: str
    reason: HandoffReason
    message: Optional[str] = None
    priority: str = "normal"  # "low", "normal", "high", "urgent"
    
class AdminJoinRequest(BaseModel):
    """Admin joining a conversation"""
    conversation_id: str
    admin_user_id: str
    admin_name: str
    admin_email: Optional[str] = None
    
class AdminMessage(BaseModel):
    """Message sent by admin"""
    conversation_id: str
    admin_user_id: str
    content: str
    message_type: str = "text"  # "text", "image", "file"
    
class ConversationResponse(BaseModel):
    """Complete conversation response"""
    conversation_id: str
    session_id: str
    
    # Input processing
    transcribed_text: Optional[str] = None
    transcription_confidence: Optional[float] = None
    
    # AI response
    response_text: str
    response_type: str = "business_intelligence"  # "analytics", "general", "error"
    ai_confidence: Optional[float] = None
    
    # Voice response
    voice_response_audio: Optional[str] = None  # Base64 encoded
    voice_response_duration: Optional[float] = None
    voice_quality: Optional[str] = None
    
    # Processing metadata
    processing_steps: List[ConversationStep]
    total_processing_time: float
    functions_called: List[str] = Field(default_factory=list)
    data_accessed: List[str] = Field(default_factory=list)
    
    # Business intelligence data
    charts_data: Optional[Dict[str, Any]] = None
    recommendations: List[str] = Field(default_factory=list)
    action_items: List[str] = Field(default_factory=list)
    
    # Quota and limits
    quota_usage: Optional[Dict[str, Any]] = None
    
    # Timestamps
    processed_at: datetime = Field(default_factory=datetime.now)

class ChatMessage(BaseModel):
    """Individual chat message in a conversation"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    role: MessageRole
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    function_calls: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Optional[Dict[str, Any]] = None
    entities: List[Dict[str, Any]] = Field(default_factory=list)  # Add entities field
    intent: Optional[str] = None  # Add intent field
    sentiment: Optional[str] = None  # Add sentiment field
    message_type: MessageType = MessageType.CHAT  # Add message_type field

class SessionContext(BaseModel):
    """User session context for maintaining conversation state"""
    session_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    conversation_id: Optional[str] = None
    
    # Session tracking
    started_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)
    expires_at: datetime = Field(default_factory=lambda: datetime.now() + timedelta(hours=24))
    is_active: bool = True
    jwt_token: Optional[str] = None
    
    # Conversation context
    messages: List[ChatMessage] = Field(default_factory=list)
    current_interests: List[str] = Field(default_factory=list)
    cart_items: List[str] = Field(default_factory=list)
    purchase_intent: str = "browsing"  # "browsing", "considering", "buying"
    
    # User preferences
    preferred_response_style: str = "helpful"
    preferred_language: str = "en"
    
    # Session metadata
    platform: str = "web"  # "web", "mobile", "api"
    user_agent: Optional[str] = None
    ip_address: Optional[str] = None
    
    def add_message(self, role: MessageRole, content: str, function_calls: List[Dict[str, Any]] = None) -> ChatMessage:
        """Add a new message to the session"""
        message = ChatMessage(
            role=role,
            content=content,
            function_calls=function_calls or []
        )
        self.messages.append(message)
        self.last_activity = datetime.now()
        return message
    
    def get_recent_messages(self, limit: int = 10) -> List[ChatMessage]:
        """Get recent messages for context"""
        return self.messages[-limit:] if self.messages else []
    
    def is_expired(self) -> bool:
        """Check if session has expired"""
        return datetime.now() > self.expires_at
    
    def extend_session(self, hours: int = 24):
        """Extend session expiration"""
        self.expires_at = datetime.now() + timedelta(hours=hours)
        self.last_activity = datetime.now()

class FunctionCall(BaseModel):
    """Function call information for AI responses"""
    name: str
    arguments: Dict[str, Any]
    result: Optional[Any] = None
    execution_time: Optional[float] = None
    error: Optional[str] = None

class MessageCreate(BaseModel):
    """Create message request"""
    content: str
    message_type: MessageType = MessageType.CHAT
    conversation_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class Message(BaseModel):
    """Simple message model"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    role: MessageRole
    timestamp: datetime = Field(default_factory=datetime.now)
    message_type: MessageType = MessageType.CHAT

class MessageResponse(BaseModel):
    """AI message response"""
    message_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    content: str
    role: MessageRole = MessageRole.ASSISTANT
    timestamp: datetime = Field(default_factory=datetime.now)
    function_calls: List[FunctionCall] = Field(default_factory=list)
    processing_time: Optional[float] = None
    confidence: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None
    user_intent: Optional[str] = None
    tokens_used: Optional[int] = None
    conversation_id: Optional[str] = None
    recommendations: List[str] = Field(default_factory=list)  # Add recommendations field
    entities_found: List[Dict[str, Any]] = Field(default_factory=list)  # Add entities_found field

class Conversation(BaseModel):
    """Complete conversation model"""
    conversation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    session_id: Optional[str] = None
    title: Optional[str] = None
    messages: List[ChatMessage] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    status: str = "active"
    metadata: Optional[Dict[str, Any]] = None

class ConversationSummary(BaseModel):
    """Conversation summary for memory"""
    conversation_id: str
    user_id: str
    summary: str
    key_topics: List[str] = Field(default_factory=list)
    sentiment: SentimentType = SentimentType.NEUTRAL
    insights: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)

class ConversationHistory(BaseModel):
    """Conversation history container"""
    user_id: str
    conversations: List[Conversation] = Field(default_factory=list)
    total_conversations: int = 0
    date_range: Optional[Dict[str, datetime]] = None

class ConversationAnalytics(BaseModel):
    """Analytics data for conversations"""
    conversation_id: str
    user_id: str
    message_count: int = 0
    avg_response_time: Optional[float] = None
    sentiment_distribution: Dict[str, int] = Field(default_factory=dict)
    topics_discussed: List[str] = Field(default_factory=list)
    functions_used: List[str] = Field(default_factory=list)
    engagement_score: Optional[float] = None
    created_at: datetime = Field(default_factory=datetime.now)

class AIThinkingUpdate(BaseModel):
    """Real-time AI thinking status update"""
    conversation_id: str
    thinking_step: str
    progress_percentage: float = 0.0
    estimated_completion: Optional[datetime] = None
    current_action: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)