"""
Voile & Style - Hijab E-commerce Demo
--------------------------------------
A Flask web app: product catalog, shopping cart, checkout flow, and a
built-in FAQ chatbot widget (rule-based by default; optional Ollama hookup
included and commented, see chat_with_ollama()).

Run:
    pip install flask
    python3 app.py

Then open: http://127.0.0.1:5000
"""

import json
import os
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_PATH = os.path.join(BASE_DIR, "data", "products.json")

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-this-in-production"


def load_products():
    with open(PRODUCTS_PATH, encoding="utf-8") as f:
        return json.load(f)


def get_cart():
    return session.setdefault("cart", {})  # { "1": qty, "2": qty, ... }


def cart_item_count():
    return sum(get_cart().values())


@app.context_processor
def inject_globals():
    return {"cart_count": cart_item_count(), "store_name": "Voile & Style"}


# ---------------------------------------------------------------------------
# Storefront routes
# ---------------------------------------------------------------------------
@app.route("/")
def home():
    products = load_products()
    category = request.args.get("category")
    if category and category != "All":
        products = [p for p in products if p["category"] == category]
    categories = ["All"] + sorted({p["category"] for p in load_products()})
    return render_template("index.html", products=products, categories=categories,
                            active_category=category or "All")


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    products = load_products()
    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        return redirect(url_for("home"))
    return render_template("product.html", product=product)


# ---------------------------------------------------------------------------
# Cart routes
# ---------------------------------------------------------------------------
@app.route("/cart/add/<int:product_id>", methods=["POST"])
def cart_add(product_id):
    cart = get_cart()
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1
    session.modified = True
    return redirect(request.referrer or url_for("home"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def cart_remove(product_id):
    cart = get_cart()
    key = str(product_id)
    if key in cart:
        del cart[key]
        session.modified = True
    return redirect(url_for("cart_view"))


@app.route("/cart/update/<int:product_id>", methods=["POST"])
def cart_update(product_id):
    cart = get_cart()
    key = str(product_id)
    qty = int(request.form.get("qty", 1))
    if qty <= 0:
        cart.pop(key, None)
    else:
        cart[key] = qty
    session.modified = True
    return redirect(url_for("cart_view"))


@app.route("/cart")
def cart_view():
    products = {p["id"]: p for p in load_products()}
    cart = get_cart()
    items = []
    subtotal = 0
    for pid_str, qty in cart.items():
        pid = int(pid_str)
        p = products.get(pid)
        if not p:
            continue
        line_total = p["price"] * qty
        subtotal += line_total
        items.append({**p, "qty": qty, "line_total": line_total})
    shipping = 0 if subtotal == 0 or subtotal >= 300 else 30
    total = subtotal + shipping
    return render_template("cart.html", items=items, subtotal=subtotal,
                            shipping=shipping, total=total)


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    products = {p["id"]: p for p in load_products()}
    cart = get_cart()
    if request.method == "POST":
        # In a real store you'd validate + charge payment here.
        session["cart"] = {}
        return render_template("checkout.html", confirmed=True,
                                order_name=request.form.get("name", "there"))

    items = []
    subtotal = 0
    for pid_str, qty in cart.items():
        p = products.get(int(pid_str))
        if not p:
            continue
        line_total = p["price"] * qty
        subtotal += line_total
        items.append({**p, "qty": qty, "line_total": line_total})
    shipping = 0 if subtotal == 0 or subtotal >= 300 else 30
    total = subtotal + shipping
    return render_template("checkout.html", confirmed=False, items=items,
                            subtotal=subtotal, shipping=shipping, total=total)


# ---------------------------------------------------------------------------
# Chatbot
# ---------------------------------------------------------------------------
FAQ_RULES = [
    (["shipping", "delivery", "livraison"],
     "We ship across Morocco in 2-4 business days. Orders over 300 MAD get free shipping!"),
    (["return", "refund", "exchange", "retour"],
     "You can return unworn items with tags within 14 days for a full refund or exchange."),
    (["size", "taille", "measurement"],
     "Our hijabs are one-size (roughly 180x70cm) and work for most head sizes. Kids sizing is smaller — see the product page for details."),
    (["material", "fabric", "tissu"],
     "We offer chiffon (lightweight/breathable), jersey (stretchy, no-slip), silk-feel (satin sheen), and modal (soft, matte) fabrics — check each product page for details."),
    (["price", "cost", "prix", "combien"],
     "Prices range from 30 MAD for accessories up to 145 MAD for our premium silk-feel hijabs."),
    (["payment", "pay", "paiement"],
     "We accept cash on delivery and card payment at checkout."),
    (["hello", "hi", "salut", "bonjour", "hey"],
     "Hi! Welcome to Voile & Style 👋 Ask me about sizing, fabrics, shipping, or returns — I'm happy to help!"),
    (["thank", "merci"],
     "You're very welcome! Let me know if there's anything else I can help with."),
]

FALLBACK_REPLY = ("I'm not totally sure about that one — but our team can help! "
                   "Try asking about shipping, sizes, materials, or returns, "
                   "or contact us directly for anything else.")


def rule_based_reply(message: str) -> str:
    text = message.lower()
    for keywords, reply in FAQ_RULES:
        if any(k in text for k in keywords):
            return reply
    return FALLBACK_REPLY


def chat_with_ollama(message: str):
    """
    Optional: if you have Ollama running locally (https://ollama.com), you can
    swap the rule-based bot for a real local LLM. Uncomment and adjust below.
    Requires: pip install requests, and `ollama pull llama3` (or similar) first.
    """
    # import requests
    # try:
    #     resp = requests.post(
    #         "http://localhost:11434/api/generate",
    #         json={
    #             "model": "llama3",
    #             "prompt": (
    #                 "You are a friendly customer service assistant for an online "
    #                 "hijab store called Voile & Style. Answer briefly and helpfully.\n"
    #                 f"Customer: {message}\nAssistant:"
    #             ),
    #             "stream": False,
    #         },
    #         timeout=10,
    #     )
    #     resp.raise_for_status()
    #     return resp.json().get("response", "").strip()
    # except Exception:
    #     return None
    return None


@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"reply": "Could you type a message first? 🙂"})

    # Try a real LLM first if you've enabled chat_with_ollama(); otherwise
    # fall back to the built-in FAQ rules.
    reply = chat_with_ollama(message) or rule_based_reply(message)
    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True)
