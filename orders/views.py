import hmac
import hashlib
import base64
import uuid
import datetime
import json
from django.shortcuts import render, redirect
from carts.models import CartItem
from .forms import OrderForm
from .models import Order, OrderProduct, Payment
from django.core.mail import EmailMessage
from django.template.loader import render_to_string


def payments(request):
    return render(request, "orders/payments.html")


def place_order(request, total=0, quantity=0, tax=0, grand_total=0):
    current_user = request.user

    cart_items = CartItem.objects.filter(user=current_user)
    cart_count = cart_items.count()
    if cart_count <= 0:
        return redirect("store")

    for cart_item in cart_items:
        total += cart_item.product.price * cart_item.quantity
        quantity += cart_item.quantity

    # Standard rounding for Database storage
    tax = round((13 * total) / 100, 2)
    grand_total = round(total + tax, 2)

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            # Store billing information
            data = Order()
            data.user = current_user
            data.first_name = form.cleaned_data["first_name"]
            data.last_name = form.cleaned_data["last_name"]
            data.phone = form.cleaned_data["phone"]
            data.email = form.cleaned_data["email"]
            data.address_line_1 = form.cleaned_data["address_line_1"]
            data.address_line_2 = form.cleaned_data["address_line_2"]
            data.country = form.cleaned_data["country"]
            data.state = form.cleaned_data["state"]
            data.city = form.cleaned_data["city"]
            data.order_note = form.cleaned_data["order_note"]
            data.order_total = grand_total
            data.tax = tax
            data.ip = request.META.get("REMOTE_ADDR")
            data.save()

            # Generate order number
            yr = int(datetime.date.today().strftime("%Y"))
            dt = int(datetime.date.today().strftime("%d"))
            mt = int(datetime.date.today().strftime("%m"))
            order_number = f"{yr}{mt}{dt}{data.id}"
            data.order_number = order_number
            data.save()

            order = Order.objects.get(
                user=current_user, is_ordered=False, order_number=order_number
            )

            # --- ESEWA SIGNATURE LOGIC (STRICT V2) ---
            secret_key = "8gBm/:&EnhH.1/q"
            product_code = "EPAYTEST"

            # THE FIX: Force 1 decimal place to ensure Python and HTML match exactly
            # e.g., 100.0 instead of 100
            str_total = "{:.1f}".format(total)
            str_tax = "{:.1f}".format(tax)
            str_grand_total = "{:.1f}".format(grand_total)

            # Unique UUID for this specific attempt
            transaction_uuid = f"{order.order_number}-{uuid.uuid4().hex[:5]}"

            # Construct message string: total_amount,transaction_uuid,product_code
            data_to_sign = f"total_amount={str_grand_total},transaction_uuid={transaction_uuid},product_code={product_code}"

            # Create HMAC-SHA256 signature
            secret = bytes(secret_key, "utf-8")
            message = bytes(data_to_sign, "utf-8")
            hash_val = hmac.new(secret, message, hashlib.sha256).digest()
            signature = base64.b64encode(hash_val).decode("utf-8")

            context = {
                "order": order,
                "cart_items": cart_items,
                "total": str_total,  # Pass string format
                "tax": str_tax,  # Pass string format
                "grand_total": str_grand_total,  # Pass string format
                "signature": signature,
                "transaction_uuid": transaction_uuid,
                "product_code": product_code,
            }
            return render(request, "orders/payments.html", context)
        context = {
            "form": form,
            "cart_items": cart_items,
            "total": total,
            "tax": tax,
            "grand_total": grand_total,
            "quantity": quantity,
        }
        return render(request, "store/checkout.html", context)
    else:
        return redirect("checkout")


def payment_success(request):
    # eSewa returns results in a base64 encoded 'data' parameter
    encoded_data = request.GET.get("data")
    if not encoded_data:
        return redirect("store")

    decoded_data = base64.b64decode(encoded_data).decode("utf-8")
    map_data = json.loads(decoded_data)

    if map_data.get("status") == "COMPLETE":
        transaction_id = map_data.get("transaction_code")

        # We split the UUID to get our original order number (before the dash)
        # e.g., "202412311-abcde" -> "202412311"
        raw_uuid = map_data.get("transaction_uuid")
        order_number = raw_uuid.split("-")[0]

        try:
            # 1. Update Order status
            order = Order.objects.get(order_number=order_number, is_ordered=False)

            # 2. Create and Save Payment details
            payment = Payment(
                user=order.user,
                payment_id=transaction_id,
                payment_method="eSewa",
                amount_paid=str(order.order_total),
                status="Completed",
            )
            payment.save()

            order.payment = payment
            order.is_ordered = True
            order.save()

            # --- SEND EMAIL TO CUSTOMER ---
            try:
                mail_subject = "Thank you for your order!"
                message = render_to_string(
                    "orders/order_received_email.html",
                    {
                        "user": order.user,
                        "order": order,
                    },
                )
                to_email = order.email
                send_email = EmailMessage(mail_subject, message, to=[to_email])
                send_email.send()
            except Exception as e:
                # If email fails, we don't want to crash the whole success page
                # You can log this error if you have logging set up
                print(f"Email failed to send: {e}")
            # --- EMAIL END ---

            # 3. Move CartItems to OrderProduct table
            cart_items = CartItem.objects.filter(user=order.user)
            for item in cart_items:
                order_product = OrderProduct()
                order_product.order_id = order.id
                order_product.payment = payment
                order_product.user_id = order.user.id
                order_product.product_id = item.product_id
                order_product.quantity = item.quantity
                order_product.product_price = item.product.price
                order_product.ordered = True
                order_product.save()

            # 4. Clear the Cart
            CartItem.objects.filter(user=order.user).delete()

            # 5. Send order number and transaction id back to user
            context = {
                "order": order,
                "transID": transaction_id,
            }
            return render(request, "orders/order_complete.html", context)

        except Order.DoesNotExist:
            return redirect("store")
    else:
        return redirect("store")


def payment_failed(request):
    return render(request, "orders/payment_failed.html")
