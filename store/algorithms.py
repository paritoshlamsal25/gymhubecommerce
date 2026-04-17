from collections import Counter
from datetime import datetime, timezone
import re
from typing import Callable, Dict, Iterable, List, Optional, Sequence, Set, TypeVar

from orders.models import OrderProduct

from .models import Product

T = TypeVar("T")


def _parse_price_value(value) -> Optional[int]:
    if value is None:
        return None

    raw = str(value).strip()
    if raw.isdigit():
        return int(raw)
    return None


def filter_products_by_price(
    products: Iterable[Product], min_price=None, max_price=None
) -> List[Product]:
    """Filter products with a user-defined min/max price algorithm."""
    items = list(products)
    min_value = _parse_price_value(min_price)
    max_value = _parse_price_value(max_price)

    filtered: List[Product] = []
    for product in items:
        if min_value is not None and product.price < min_value:
            continue
        if max_value is not None and product.price > max_value:
            continue
        filtered.append(product)

    return filtered


def rating_visuals(rating: float) -> tuple[float, int]:
    percent = max(0, min(100, rating * 20))
    bucket = int(round(percent / 10.0) * 10)
    return round(percent, 1), bucket


def polynomial_rolling_hash(
    text: str, base: int = 257, mod: int = 1_000_000_007
) -> int:
    """Return a deterministic hash using a user-defined polynomial rolling method."""
    hash_value = 0
    for char in text:
        hash_value = (hash_value * base + ord(char)) % mod
    return hash_value


def merge_sort_items(
    items: Sequence[T], key: Callable[[T], float], reverse: bool = False
) -> List[T]:
    """Sort items with a user-defined merge sort implementation."""
    values = list(items)
    if len(values) <= 1:
        return values

    mid = len(values) // 2
    left = merge_sort_items(values[:mid], key=key, reverse=reverse)
    right = merge_sort_items(values[mid:], key=key, reverse=reverse)
    return _merge(left, right, key=key, reverse=reverse)


def _merge(
    left: Sequence[T], right: Sequence[T], key: Callable[[T], float], reverse: bool
) -> List[T]:
    merged: List[T] = []
    left_index = 0
    right_index = 0

    while left_index < len(left) and right_index < len(right):
        left_value = key(left[left_index])
        right_value = key(right[right_index])

        if reverse:
            choose_left = left_value >= right_value
        else:
            choose_left = left_value <= right_value

        if choose_left:
            merged.append(left[left_index])
            left_index += 1
        else:
            merged.append(right[right_index])
            right_index += 1

    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged


def _tokenize_product_text(product: Product) -> Set[str]:
    text = f"{product.product_name} {product.description}".lower()
    return set(re.findall(r"[a-z0-9]+", text))


def build_product_ratings(
    products: Iterable[Product], order_items: Iterable[OrderProduct]
) -> Dict[int, float]:
    """
    Build a 1.0 to 5.0 rating score per product using purchase popularity and freshness.
    """
    purchase_counter: Counter[int] = Counter()

    for item in order_items:
        purchase_counter[item.product_id] += max(item.quantity, 1)

    max_purchase = max(purchase_counter.values(), default=1)
    now = datetime.now(timezone.utc)

    ratings: Dict[int, float] = {}
    for product in products:
        popularity_score = purchase_counter.get(product.id, 0) / max_purchase

        created_at = product.created_at
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)

        age_days = max((now - created_at).days, 0)
        freshness_score = 1 / (1 + (age_days / 120))

        final_score = (0.75 * popularity_score) + (0.25 * freshness_score)
        ratings[product.id] = round(1 + (4 * final_score), 1)

    return ratings


def recommend_products_with_ratings(
    products: Iterable[Product],
    order_items: Iterable[OrderProduct],
    user=None,
    limit: int = 6,
    exclude_product_ids: Optional[Set[int]] = None,
) -> List[dict]:
    """
    Recommend products using content similarity + purchase behavior and attach rating.
    """
    catalog = list(products)
    orders = list(order_items)
    excluded_ids = set(exclude_product_ids or set())

    user_keyword_profile: Counter[str] = Counter()
    user_category_profile: Counter[int] = Counter()
    global_purchase_counter: Counter[int] = Counter()

    for item in orders:
        global_purchase_counter[item.product_id] += max(item.quantity, 1)

        if user is not None and item.user_id == user.id and item.product is not None:
            excluded_ids.add(item.product_id)
            user_keyword_profile.update(_tokenize_product_text(item.product))
            user_category_profile[item.product.category_id] += max(item.quantity, 1)

    max_global_purchase = max(global_purchase_counter.values(), default=1)
    max_user_category = max(user_category_profile.values(), default=1)
    total_keyword_weight = sum(user_keyword_profile.values())

    product_ratings = build_product_ratings(catalog, orders)
    ranked: List[dict] = []

    for product in catalog:
        if product.id in excluded_ids:
            continue

        keywords = _tokenize_product_text(product)

        if total_keyword_weight > 0 and keywords:
            keyword_score = (
                sum(user_keyword_profile.get(word, 0) for word in keywords)
                / total_keyword_weight
            )
        else:
            keyword_score = 0.0

        if user_category_profile:
            category_score = (
                user_category_profile.get(product.category_id, 0) / max_user_category
            )
        else:
            category_score = 0.0

        popularity_score = (
            global_purchase_counter.get(product.id, 0) / max_global_purchase
        )
        rating_score = (product_ratings.get(product.id, 3.0) - 1) / 4

        recommendation_score = (
            (0.40 * keyword_score)
            + (0.30 * category_score)
            + (0.20 * popularity_score)
            + (0.10 * rating_score)
        )

        if user is not None:
            identity = getattr(user, "email", "") or str(getattr(user, "id", ""))
            tie_breaker = polynomial_rolling_hash(f"{identity}:{product.id}") % 17
            recommendation_score += tie_breaker / 10000

        ranked.append(
            {
                "product": product,
                "score": round(recommendation_score, 4),
                "rating": product_ratings.get(product.id, 3.0),
            }
        )

    sorted_ranked = merge_sort_items(
        ranked, key=lambda item: item["score"], reverse=True
    )
    return sorted_ranked[:limit]
