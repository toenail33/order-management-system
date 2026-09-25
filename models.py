"""Модели данных: Product, Customer, Order."""

from __future__ import annotations

import re
from datetime import date
from typing import List, Optional

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^(\+7|8)[\s\-]?(\(\d{3}\)|\d{3})[\s\-]?\d{3}[\s\-]?\d{2}[\s\-]?\d{2}$")


class ValidatedField:
    def validate(self, value: str) -> str:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Значение не должно быть пустым")
        return value.strip()


class EmailField(ValidatedField):
    def validate(self, value: str) -> str:
        value = super().validate(value)
        if not EMAIL_RE.match(value):
            raise ValueError(f"Некорректный email: {value}")
        return value


class PhoneField(ValidatedField):
    def validate(self, value: str) -> str:
        value = super().validate(value)
        if not PHONE_RE.match(value):
            raise ValueError(f"Некорректный номер телефона: {value}")
        return value


class Product:
    def __init__(self, name: str, price: float, category: str, product_id: Optional[int] = None) -> None:
        self._product_id = product_id
        self._name = name
        self._price = price
        self._category = category

    @property
    def product_id(self) -> Optional[int]:
        return self._product_id

    @product_id.setter
    def product_id(self, value: int) -> None:
        self._product_id = value

    @property
    def name(self) -> str:
        return self._name

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value: float) -> None:
        if value < 0:
            raise ValueError("Цена не может быть отрицательной")
        self._price = value

    @property
    def category(self) -> str:
        return self._category

    def __str__(self) -> str:
        return f"Product({self.name}, {self.price} руб., {self.category})"

    def __repr__(self) -> str:
        return self.__str__()

    def to_dict(self) -> dict:
        return {
            "product_id": self._product_id,
            "name": self._name,
            "price": self._price,
            "category": self._category,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Product":
        return cls(
            name=data["name"],
            price=float(data["price"]),
            category=data["category"],
            product_id=data.get("product_id"),
        )


class Customer:
    def __init__(
        self,
        name: str,
        email: str,
        phone: str,
        city: str,
        customer_id: Optional[int] = None,
    ) -> None:
        self._customer_id = customer_id
        self._name = name
        self._email = EmailField().validate(email)
        self._phone = PhoneField().validate(phone)
        self._city = city

    @property
    def customer_id(self) -> Optional[int]:
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value: int) -> None:
        self._customer_id = value

    @property
    def name(self) -> str:
        return self._name

    @property
    def email(self) -> str:
        return self._email

    @property
    def phone(self) -> str:
        return self._phone

    @property
    def city(self) -> str:
        return self._city

    def __str__(self) -> str:
        return f"Customer({self.name}, {self.city}, {self.email})"

    def __repr__(self) -> str:
        return self.__str__()

    def to_dict(self) -> dict:
        return {
            "customer_id": self._customer_id,
            "name": self._name,
            "email": self._email,
            "phone": self._phone,
            "city": self._city,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Customer":
        return cls(
            name=data["name"],
            email=data["email"],
            phone=data["phone"],
            city=data["city"],
            customer_id=data.get("customer_id"),
        )


class OrderItem:
    def __init__(self, product: Product, quantity: int) -> None:
        self._product = product
        self._quantity = quantity

    @property
    def product(self) -> Product:
        return self._product

    @property
    def quantity(self) -> int:
        return self._quantity

    @quantity.setter
    def quantity(self, value: int) -> None:
        if value <= 0:
            raise ValueError("Количество должно быть положительным")
        self._quantity = value

    def subtotal(self) -> float:
        return self._product.price * self._quantity

    def __str__(self) -> str:
        return f"OrderItem({self.product.name} x {self.quantity})"

    def __repr__(self) -> str:
        return self.__str__()


class Order:
    def __init__(
        self,
        customer: Customer,
        order_date: Optional[str] = None,
        items: Optional[List[OrderItem]] = None,
        order_id: Optional[int] = None,
        status: str = "новый",
    ) -> None:
        self._order_id = order_id
        self._customer = customer
        self._order_date = order_date or date.today().isoformat()
        self._items: List[OrderItem] = items if items is not None else []
        self._status = status

    @property
    def order_id(self) -> Optional[int]:
        return self._order_id

    @order_id.setter
    def order_id(self, value: int) -> None:
        self._order_id = value

    @property
    def customer(self) -> Customer:
        return self._customer

    @property
    def order_date(self) -> str:
        return self._order_date

    @property
    def items(self) -> List[OrderItem]:
        return self._items

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = value

    def add_item(self, product: Product, quantity: int) -> None:
        self._items.append(OrderItem(product, quantity))

    def total(self) -> float:
        return sum(item.subtotal() for item in self._items)

    def items_count(self) -> int:
        return sum(item.quantity for item in self._items)

    def __str__(self) -> str:
        return (
            f"Order(id={self.order_id}, {self.customer.name}, "
            f"{self.order_date}, {self.total():.2f} руб., {self.status})"
        )

    def __repr__(self) -> str:
        return self.__str__()

    def to_dict(self) -> dict:
        return {
            "order_id": self._order_id,
            "customer_id": self._customer.customer_id,
            "customer_name": self._customer.name,
            "order_date": self._order_date,
            "status": self._status,
            "total": self.total(),
            "items": [
                {
                    "product": item.product.to_dict(),
                    "quantity": item.quantity,
                    "subtotal": item.subtotal(),
                }
                for item in self._items
            ],
        }

    @classmethod
    def from_dict(cls, data: dict, customer: Customer, products: List[Product]) -> "Order":
        order = cls(
            customer=customer,
            order_date=data.get("order_date"),
            status=data.get("status", "новый"),
            order_id=data.get("order_id"),
        )
        product_map = {p.product_id: p for p in products}
        for item in data.get("items", []):
            product = product_map.get(item["product"]["product_id"])
            if product is not None:
                order.add_item(product, item["quantity"])
        return order