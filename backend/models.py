from datetime import datetime
from typing import Optional, List
import uuid
import json

from sqlalchemy import String, Float, Boolean, DateTime, ForeignKey, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

def generate_uuid() -> str:
    return str(uuid.uuid4())

class Customer(Base):
    __tablename__ = "customers"
    
    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    name: Mapped[str] = mapped_column(String)
    plan: Mapped[str] = mapped_column(String)
    customer_type: Mapped[str] = mapped_column(String, default="B2C")
    contact_prefs: Mapped[str] = mapped_column(String) # e.g. 'sms', 'email', 'whatsapp'
    timezone: Mapped[str] = mapped_column(String)
    opted_out: Mapped[bool] = mapped_column(Boolean, default=False)

    subscriptions: Mapped[List["Subscription"]] = relationship(back_populates="customer")

class Subscription(Base):
    __tablename__ = "subscriptions"
    
    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"))
    mrr_value: Mapped[float] = mapped_column(Float)
    status: Mapped[str] = mapped_column(String) # 'active', 'past_due', 'canceled'
    next_billing_date: Mapped[datetime] = mapped_column(DateTime)

    customer: Mapped["Customer"] = relationship(back_populates="subscriptions")
    payment_attempts: Mapped[List["PaymentAttempt"]] = relationship(back_populates="subscription")
    recovery_actions: Mapped[List["RecoveryAction"]] = relationship(back_populates="subscription")
    audit_logs: Mapped[List["AuditLog"]] = relationship(back_populates="subscription")
    promises: Mapped[List["PromiseToPay"]] = relationship(back_populates="subscription")

class PaymentAttempt(Base):
    __tablename__ = "payment_attempts"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    subscription_id: Mapped[str] = mapped_column(ForeignKey("subscriptions.id"))
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    result: Mapped[str] = mapped_column(String) # 'success', 'failed'
    decline_code: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    gateway_reason: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    subscription: Mapped["Subscription"] = relationship(back_populates="payment_attempts")

class RecoveryAction(Base):
    __tablename__ = "recovery_actions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    subscription_id: Mapped[str] = mapped_column(ForeignKey("subscriptions.id"))
    action_type: Mapped[str] = mapped_column(String) # 'smart_retry', 'nudge', 'voice_call', 'escalate'
    reasoning: Mapped[str] = mapped_column(Text)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    outcome: Mapped[str] = mapped_column(String)
    cost_estimate: Mapped[float] = mapped_column(Float)
    discount_offered: Mapped[bool] = mapped_column(Boolean, default=False)

    subscription: Mapped["Subscription"] = relationship(back_populates="recovery_actions")

class PromiseToPay(Base):
    __tablename__ = "promises_to_pay"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    subscription_id: Mapped[str] = mapped_column(ForeignKey("subscriptions.id"))
    promised_date: Mapped[datetime] = mapped_column(DateTime)
    kept: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    subscription: Mapped["Subscription"] = relationship(back_populates="promises")

class AuditLog(Base):
    __tablename__ = "audit_log"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=generate_uuid)
    subscription_id: Mapped[str] = mapped_column(ForeignKey("subscriptions.id"))
    actor: Mapped[str] = mapped_column(String) # 'agent', 'human'
    action: Mapped[str] = mapped_column(String)
    inputs: Mapped[str] = mapped_column(Text) # Stored as JSON string
    decision_rationale: Mapped[str] = mapped_column(Text)
    decision_source: Mapped[str] = mapped_column(String, default="unknown")
    guardrail_checks_passed: Mapped[str] = mapped_column(Text) # JSON string
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    subscription: Mapped["Subscription"] = relationship(back_populates="audit_logs")

# Database setup helpers
engine = create_engine("sqlite:///./recoverai.db", echo=False)

def init_db():
    """Create missing tables without deleting existing application data."""
    Base.metadata.create_all(engine)
