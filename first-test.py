from decimal import Decimal
from datetime import datetime
from sqlalchemy import String, DateTime, func, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class base(DeclarativeBase):
    pass

class order(base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    tracking_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    notes: Mapped[str | None] = mapped_column(String(255))
    create_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True, server_default=func.now())
    )
class wallet(base):
    __tablename__ = "wallet"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(unique=True)
    balance: Mapped[Decimal] = mapped_column(Numeric(18, 2),default=0.00)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    updated_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True), server_default=func.now())