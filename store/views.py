from django.shortcuts import render, get_object_or_404
from .models import Product
from category.models import Category
from carts.views import _cart_id
from carts.models import CartItem
from django.core.paginator import Paginator
from django.db.models import Q
from orders.models import OrderProduct

from .algorithms import (
    build_product_ratings,
    filter_products_by_price,
    merge_sort_items,
    rating_visuals,
    recommend_products_with_ratings,
)


# Yaha views banaune thau ho.
def store(request, category_slug=None):
    categories = None
    products = None

    if category_slug != None:
        categories = get_object_or_404(Category, slug=category_slug)
        products = Product.objects.filter(category=categories, is_available=True)
    else:
        products = Product.objects.all().filter(is_available=True)

    # Price ko adharma filter
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")

    # Data sort garne section
    sort_by = request.GET.get("sort", "")
    product_list = list(products.select_related("category"))
    product_list = filter_products_by_price(
        product_list, min_price=min_price, max_price=max_price
    )

    if sort_by == "price_low":
        product_list = merge_sort_items(product_list, key=lambda item: item.price)
    elif sort_by == "price_high":
        product_list = merge_sort_items(
            product_list, key=lambda item: item.price, reverse=True
        )
    elif sort_by == "newest":
        product_list = merge_sort_items(
            product_list, key=lambda item: item.created_at.timestamp(), reverse=True
        )
    elif sort_by == "oldest":
        product_list = merge_sort_items(
            product_list, key=lambda item: item.created_at.timestamp()
        )
    else:
        product_list = merge_sort_items(
            product_list, key=lambda item: item.created_at.timestamp(), reverse=True
        )

    product_count = len(product_list)

    # Page-page ma data dekhaune
    paginator = Paginator(product_list, 6)
    page = request.GET.get("page")
    paged_products = paginator.get_page(page)

    order_items = list(
        OrderProduct.objects.filter(ordered=True).select_related(
            "product", "product__category"
        )
    )
    product_rating_map = build_product_ratings(paged_products, order_items)
    product_cards = []
    for product in paged_products:
        rating = product_rating_map.get(product.id, 3.0)
        rating_percent, rating_bucket = rating_visuals(rating)
        product_cards.append(
            {
                "product": product,
                "rating": rating,
                "rating_percent": rating_percent,
                "rating_bucket": rating_bucket,
            }
        )

    recommended_products = recommend_products_with_ratings(
        products=Product.objects.filter(is_available=True).select_related("category"),
        order_items=order_items,
        user=request.user if request.user.is_authenticated else None,
        limit=4,
    )
    for rec in recommended_products:
        rating_percent, rating_bucket = rating_visuals(rec["rating"])
        rec["rating_percent"] = rating_percent
        rec["rating_bucket"] = rating_bucket

    context = {
        "products": paged_products,
        "product_count": product_count,
        "categories": categories,
        "min_price": min_price or "",
        "max_price": max_price or "",
        "sort_by": sort_by,
        "product_cards": product_cards,
        "product_rating_map": product_rating_map,
        "recommended_products": recommended_products,
    }
    return render(request, "store/store.html", context)


def product_detail(request, category_slug, product_slug):
    try:
        single_product = Product.objects.get(
            category__slug=category_slug, slug=product_slug
        )
        in_cart = CartItem.objects.filter(
            cart__cart_id=_cart_id(request), product=single_product
        ).exists()

    except Exception as e:
        raise e

    order_items = list(
        OrderProduct.objects.filter(ordered=True).select_related(
            "product", "product__category"
        )
    )
    product_rating_map = build_product_ratings([single_product], order_items)
    recommended_products = recommend_products_with_ratings(
        products=Product.objects.filter(is_available=True).select_related("category"),
        order_items=order_items,
        user=request.user if request.user.is_authenticated else None,
        limit=4,
        exclude_product_ids={single_product.id},
    )
    for rec in recommended_products:
        rating_percent, rating_bucket = rating_visuals(rec["rating"])
        rec["rating_percent"] = rating_percent
        rec["rating_bucket"] = rating_bucket

    product_rating = product_rating_map.get(single_product.id, 3.0)
    product_rating_percent, product_rating_bucket = rating_visuals(product_rating)

    context = {
        "single_product": single_product,
        "in_cart": in_cart,
        "product_rating": product_rating,
        "product_rating_percent": product_rating_percent,
        "product_rating_bucket": product_rating_bucket,
        "recommended_products": recommended_products,
    }
    return render(request, "store/product_detail.html", context)


def search(request):
    products = []
    product_count = 0

    if "keyword" in request.GET:
        keyword = request.GET["keyword"]
        if keyword:
            products_qs = Product.objects.filter(
                Q(description__icontains=keyword) | Q(product_name__icontains=keyword)
            )
            products = merge_sort_items(
                list(products_qs.select_related("category")),
                key=lambda item: item.created_at.timestamp(),
                reverse=True,
            )
            product_count = len(products)

    order_items = list(
        OrderProduct.objects.filter(ordered=True).select_related(
            "product", "product__category"
        )
    )
    product_rating_map = build_product_ratings(products, order_items)
    product_cards = []
    for product in products:
        rating = product_rating_map.get(product.id, 3.0)
        rating_percent, rating_bucket = rating_visuals(rating)
        product_cards.append(
            {
                "product": product,
                "rating": rating,
                "rating_percent": rating_percent,
                "rating_bucket": rating_bucket,
            }
        )

    recommended_products = recommend_products_with_ratings(
        products=Product.objects.filter(is_available=True).select_related("category"),
        order_items=order_items,
        user=request.user if request.user.is_authenticated else None,
        limit=4,
    )
    for rec in recommended_products:
        rating_percent, rating_bucket = rating_visuals(rec["rating"])
        rec["rating_percent"] = rating_percent
        rec["rating_bucket"] = rating_bucket

    context = {
        "products": products,
        "product_count": product_count,
        "product_cards": product_cards,
        "product_rating_map": product_rating_map,
        "recommended_products": recommended_products,
        "sort_by": "",
        "min_price": "",
        "max_price": "",
    }

    return render(request, "store/store.html", context)
