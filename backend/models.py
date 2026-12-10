from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4
from sqlmodel import Field, JSON, SQLModel


class TestSession(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    test_id: str = Field(default="test1")
    selected_section: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.now)
    current_section: str = Field(default="reading")

    # Adaptive routing paths ('hard' | 'easy' | None)
    reading_path: Optional[str] = Field(default=None)
    listening_path: Optional[str] = Field(default=None)

    # Full attempt payload stored cleanly in SQLite JSON columns
    answers_json: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)
    sentence_orders_json: Dict[str, List[str]] = Field(default_factory=dict, sa_type=JSON)
    writing_content_json: Dict[str, str] = Field(default_factory=dict, sa_type=JSON)
    recordings_json: Dict[str, Dict[str, Any]] = Field(default_factory=dict, sa_type=JSON)
    self_ratings_json: Dict[str, float] = Field(default_factory=dict, sa_type=JSON)
    completed_sections_json: List[str] = Field(default_factory=list, sa_type=JSON)

    overall_score: Optional[float] = Field(default=None)
    is_completed: bool = Field(default=False)


class QuestionItem(SQLModel, table=True):
    """Flat catalog of seeded items for inspection and reporting."""
    id: str = Field(primary_key=True)
    test_id: str = Field(default="test1")
    section: str
    module: str
    task_type: str
    content_meta: Dict[str, Any] = Field(default_factory=dict, sa_type=JSON)


class StartSessionRequest(SQLModel):
    test_id: str = "test1"
    selected_section: Optional[str] = None


class SaveAnswersRequest(SQLModel):
    answers: Optional[Dict[str, Any]] = None
    sentence_orders: Optional[Dict[str, List[str]]] = None
    writing_content: Optional[Dict[str, str]] = None
    current_section: Optional[str] = None


class CompleteSectionRequest(SQLModel):
    section: str


class SelfRatingRequest(SQLModel):
    ratings: Dict[str, float]
