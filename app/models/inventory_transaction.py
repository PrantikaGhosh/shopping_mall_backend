from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from app.core.database import Base


class Inventory(Base):
    __tablename__ = "inventory"

    product_id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(50), unique=True, nullable=False)
    available_quantity = Column(Integer, nullable=False)
    cost_price = Column(Integer, nullable=False)
    selling_price = Column(Integer, nullable=False)


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("inventory.product_id"), nullable=False)
    money_status = Column(String(5), nullable=False)
    quantity = Column(Integer, nullable=False)
    amount = Column(Integer, nullable=False)
    timestamp = Column(DateTime, nullable=False)
