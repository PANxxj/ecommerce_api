from beanie import Document, Indexed
from pydantic import Field, validator
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum


class FeedbackType(str, Enum):
    DELIVERY = "delivery"
    PRODUCT_QUALITY = "product_quality"
    CUSTOMER_SERVICE = "customer_service"
    PACKAGING = "packaging"
    OVERALL = "overall"


class FeedbackStatus(str, Enum):
    PENDING = "pending"
    REVIEWED = "reviewed"
    RESPONDED = "responded"
    RESOLVED = "resolved"


class OrderFeedback(Document):
    """Order feedback and rating model for collecting customer feedback on orders"""
    
    feedback_id: str = Field(..., description="Unique identifier for feedback")
    order_id: Indexed(str) = Field(..., description="Reference to the order")
    user_id: Indexed(str) = Field(..., description="Customer who provided feedback")
    
    # Rating and feedback details
    overall_rating: int = Field(..., ge=1, le=5, description="Overall rating (1-5)")
    delivery_rating: Optional[int] = Field(None, ge=1, le=5, description="Delivery rating")
    product_quality_rating: Optional[int] = Field(None, ge=1, le=5, description="Product quality rating")
    customer_service_rating: Optional[int] = Field(None, ge=1, le=5, description="Customer service rating")
    packaging_rating: Optional[int] = Field(None, ge=1, le=5, description="Packaging rating")
    
    # Feedback content
    feedback_text: Optional[str] = Field(None, max_length=2000, description="Detailed feedback text")
    feedback_type: List[FeedbackType] = Field(default_factory=list, description="Types of feedback")
    
    # Feedback metadata
    is_anonymous: bool = Field(default=False, description="Whether feedback is anonymous")
    is_verified_purchase: bool = Field(default=True, description="Whether purchase is verified")
    helpful_votes: int = Field(default=0, description="Number of helpful votes")
    
    # Status and workflow
    status: FeedbackStatus = Field(default=FeedbackStatus.PENDING, description="Feedback status")
    is_public: bool = Field(default=True, description="Whether feedback is publicly visible")
    is_featured: bool = Field(default=False, description="Whether feedback is featured")
    
    # Response and resolution
    admin_response: Optional[str] = Field(None, max_length=1000, description="Admin response to feedback")
    admin_response_by: Optional[str] = Field(None, description="Admin who responded")
    admin_response_at: Optional[datetime] = Field(None, description="Admin response timestamp")
    
    # Improvement tracking
    suggested_improvements: List[str] = Field(default_factory=list, description="Suggested improvements")
    action_taken: Optional[str] = Field(None, description="Action taken based on feedback")
    resolution_notes: Optional[str] = Field(None, description="Resolution notes")
    
    # Analytics and insights
    sentiment_score: Optional[float] = Field(None, ge=-1, le=1, description="Sentiment analysis score")
    keywords: List[str] = Field(default_factory=list, description="Extracted keywords")
    categories: List[str] = Field(default_factory=list, description="Auto-categorized topics")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    responded_at: Optional[datetime] = Field(None, description="When feedback was responded to")
    
    # Additional metadata
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    @validator('overall_rating', 'delivery_rating', 'product_quality_rating', 
              'customer_service_rating', 'packaging_rating')
    def validate_ratings(cls, v):
        if v is not None and (v < 1 or v > 5):
            raise ValueError('Rating must be between 1 and 5')
        return v
    
    class Settings:
        name = "order_feedback"
        indexes = [
            "order_id",
            "user_id",
            "overall_rating",
            "created_at",
            "status",
            [("order_id", 1), ("user_id", 1)],
            [("created_at", -1), ("overall_rating", -1)],
        ]


class FeedbackAnalytics(Document):
    """Analytics and insights for order feedback"""
    
    analytics_id: str = Field(..., description="Unique identifier for analytics")
    period: str = Field(..., description="Analytics period (daily, weekly, monthly)")
    date_range: Dict[str, datetime] = Field(..., description="Date range for analytics")
    
    # Rating statistics
    total_feedback_count: int = Field(default=0)
    average_overall_rating: float = Field(default=0.0)
    average_delivery_rating: float = Field(default=0.0)
    average_product_quality_rating: float = Field(default=0.0)
    average_customer_service_rating: float = Field(default=0.0)
    average_packaging_rating: float = Field(default=0.0)
    
    # Distribution
    rating_distribution: Dict[str, int] = Field(default_factory=dict, description="Rating distribution")
    feedback_type_distribution: Dict[str, int] = Field(default_factory=dict)
    sentiment_distribution: Dict[str, int] = Field(default_factory=dict)
    
    # Trends
    rating_trends: Dict[str, List[float]] = Field(default_factory=dict)
    volume_trends: List[int] = Field(default_factory=list)
    
    # Insights
    top_complaints: List[Dict[str, Any]] = Field(default_factory=list)
    top_compliments: List[Dict[str, Any]] = Field(default_factory=list)
    common_keywords: List[Dict[str, Any]] = Field(default_factory=list)
    improvement_areas: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Response metrics
    response_rate: float = Field(default=0.0)
    average_response_time_hours: float = Field(default=0.0)
    resolution_rate: float = Field(default=0.0)
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "feedback_analytics"
        indexes = [
            "period",
            "date_range.start",
            "created_at",
        ]


class FeedbackTemplate(Document):
    """Templates for feedback responses and communications"""
    
    template_id: str = Field(..., description="Unique identifier for template")
    name: str = Field(..., max_length=100, description="Template name")
    category: str = Field(..., description="Template category")
    
    # Template content
    subject: Optional[str] = Field(None, max_length=200, description="Email subject template")
    content: str = Field(..., max_length=2000, description="Template content")
    
    # Template metadata
    is_active: bool = Field(default=True)
    usage_count: int = Field(default=0)
    created_by: str = Field(..., description="User who created template")
    
    # Personalization
    variables: List[str] = Field(default_factory=list, description="Template variables")
    tags: List[str] = Field(default_factory=list, description="Template tags")
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "feedback_templates"
        indexes = [
            "category",
            "is_active",
            "created_at",
        ]