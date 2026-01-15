from sqlalchemy import Column, Integer, String, Float, Boolean, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("accounts.id"), nullable=False)
    plaid_transaction_id = Column(String, unique=True)
    amount = Column(Float, nullable=False)
    description = Column(String)
    category = Column(String)  # Plaid's category
    ml_category = Column(String)  # Our ML-predicted category
    date = Column(Date, nullable=False)
    is_pending = Column(Boolean, default=False)

    # Relationships
    account = relationship("Account", back_populates="transactions")
