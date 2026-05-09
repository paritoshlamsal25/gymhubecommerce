from django.test import TestCase
from django.core.exceptions import ValidationError

from category.models import Category
from .models import Product

# Yaha tests lekhne thau ho.


class ProductValidationTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(
            category_name="Supplements",
            slug="supplements",
        )

    def _build_product(self, **kwargs):
        data = {
            "product_name": "Whey Protein",
            "slug": "whey-protein",
            "description": "Test product",
            "price": 100,
            "stock": 10,
            "category": self.category,
        }
        data.update(kwargs)
        return Product(**data)

    def test_negative_price_is_invalid(self):
        product = self._build_product(price=-1)

        with self.assertRaises(ValidationError):
            product.full_clean()

    def test_negative_stock_is_invalid(self):
        product = self._build_product(stock=-5)

        with self.assertRaises(ValidationError):
            product.full_clean()

    def test_zero_price_and_stock_are_valid(self):
        product = self._build_product(
            product_name="Creatine",
            slug="creatine",
            price=0,
            stock=0,
        )

        product.full_clean()
