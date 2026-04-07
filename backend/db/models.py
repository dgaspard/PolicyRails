from sqlalchemy import Column, Integer, String, Text
from .database import Base

class Guardrail(Base):
    __tablename__ = "guardrails"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    intent = Column(String)
    originating_policy_document = Column(String, index=True, default="Unknown")
    definition = Column(Text)
    business_rules = Column(Text)
    category = Column(String, index=True, default="General")
    enforcement_level = Column(String, index=True, default="Audit")
    scope = Column(String, default="Global")
