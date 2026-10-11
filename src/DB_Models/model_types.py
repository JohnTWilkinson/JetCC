from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation

from sqlalchemy import BigInteger, DateTime, Enum, Numeric
from sqlalchemy.types import TypeDecorator
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.sql.expression import ColumnElement


def utc_now():
    return datetime.now(timezone.utc)


class UTCDateTime(TypeDecorator):
    impl = DateTime
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(DateTime(timezone=dialect.name != 'sqlite'))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if value.tzinfo is None:
            raise ValueError('Supply a timezone-aware datetime')
        value = value.astimezone(timezone.utc)
        return value.replace(tzinfo=None) if dialect.name == 'sqlite' else value

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


def money(value):
    if isinstance(value, (float, bool)):
        raise ValueError('Use Decimal, a decimal string, or an integer for money')
    try:
        result = Decimal(value)
        if not result.is_finite() or abs(result) > Decimal('99999999.99'):
            raise ValueError('Amount is outside the supported monetary range')
        rounded = result.quantize(Decimal('0.01'))
    except (InvalidOperation, TypeError) as exc:
        raise ValueError('Invalid monetary amount') from exc
    if rounded != result:
        raise ValueError('Amounts may have at most two decimal places')
    return rounded


class Money(TypeDecorator):
    """Decimal dollars in Python; exact integer cents in SQLite."""
    impl = Numeric(10, 2)
    cache_ok = True

    def load_dialect_impl(self, dialect):
        return dialect.type_descriptor(BigInteger() if dialect.name == 'sqlite' else Numeric(10, 2))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        value = money(value)
        return int(value * 100) if dialect.name == 'sqlite' else value

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        return (Decimal(value) / 100 if dialect.name == 'sqlite' else Decimal(value)).quantize(Decimal('0.01'))


def model_enum(enum_class, name):
    return Enum(
        enum_class,
        name=name,
        values_callable=lambda members: [member.value for member in members],
        validate_strings=True,
        create_constraint=True,
    )


class DiscountedTotal(ColumnElement):
    """Generated total, rounded half up to the nearest cent."""
    inherit_cache = True


@compiles(DiscountedTotal)
def compile_total(element, compiler, **kwargs):
    return 'round(subtotal * (10000 - discount_basis_points) / 10000, 2) - discount_amount'


@compiles(DiscountedTotal, 'sqlite')
def compile_sqlite_total(element, compiler, **kwargs):
    # Both operands are integers: cents and hundredths of a percentage point.
    return '((subtotal * (10000 - discount_basis_points) + 5000) / 10000) - discount_amount'
