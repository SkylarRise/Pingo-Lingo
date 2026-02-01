import uuid
from enum import Enum

from sqlalchemy import Column, String, Enum as SqlEnum
from sqlalchemy.dialects.postgresql import UUID

from app.db.database import Base


class CategoryEnum(str, Enum):
    """Категории слов (значения — человекочитаемые, по-русски)."""
    adjectives = "Прилагательные"
    nouns = "Существительные"
    verbs = "Глаголы"
    prepositions = "Предлоги"


class Dictionary(Base):
    """Таблица словаря: слово на EN, перевод на RU и категория."""
    __tablename__ = "dictionary"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    eng_word = Column(String(150), nullable=False)
    rus_word = Column(String(150), nullable=False)
    category = Column(SqlEnum(CategoryEnum, name="category_enum"), nullable=False)