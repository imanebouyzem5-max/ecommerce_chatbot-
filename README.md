# Voile & Style — Hijab E-commerce Demo

A small e-commerce web app for selling hijabs, built with **Flask (Python)**,
**HTML/CSS**, and **JavaScript**. Includes a product catalog, shopping cart,
checkout flow, and a built-in FAQ chatbot widget.

## Features
- Product grid with category filters (Chiffon, Jersey, Silk, Printed, Kids, Modal, Accessories)
- Product detail pages with colors, description, price
- Shopping cart (add / update quantity / remove) using Flask sessions
- Checkout flow (name, phone, address, payment method) with a confirmation screen
- Free shipping over 300 MAD, otherwise a flat 30 MAD shipping fee
- Chatbot widget (bottom-right bubble) that answers FAQs about sizing,
  fabrics, shipping, returns, and pricing

## Run it

```bash
pip install flask --break-system-packages   # or just `pip install flask`
python3 app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## Project structure

```
hijab_store/
├── app.py                       # Flask app: routes, cart logic, chatbot API
├── data/
│   └── products.json            # Product catalog (edit this to add/change products)
├── static/
│   ├── css/style.css            # All styling
│   ├── js/chatbot.js            # Chat widget behavior
│   └── images/products/*.svg    # Placeholder product graphics (see below)
├── templates/
│   ├── base.html                # Shared layout, nav, footer, chat widget
│   ├── index.html                # Home page / shop grid
│   ├── product.html              # Product detail page
│   ├── cart.html                  # Cart page
│   └── checkout.html              # Checkout + confirmation page
└── tools_generate_images.py      # Script that generated the placeholder SVGs
```

## Adding real product photos

The images are placeholder SVG graphics (I don't have internet access to
fetch real photos in this project). To use real photos:

1. Add your photo files to `static/images/products/` (jpg or png works fine).
2. In `data/products.json`, change the `"image"` field for each product to
   your new filename, e.g. `"image": "chiffon-real.jpg"`.

## Adding / editing products

Everything comes from `data/products.json` — no code changes needed. Each
product needs: `id`, `name`, `category`, `price`, `color` (hex, used for the
placeholder image), `colors_available`, `description`, `rating`, `image`.

## Connecting a real AI chatbot (Ollama)

Right now the chatbot uses simple rule-based keyword matching (see
`FAQ_RULES` in `app.py`) — no external service needed, works offline.

If you want to use a real local LLM via **Ollama** instead:

1. Install Ollama from https://ollama.com and run `ollama pull llama3`
   (or another model of your choice).
2. In `app.py`, open the `chat_with_ollama()` function and uncomment the
   code inside it.
3. `pip install requests`
4. Restart the app. The bot will now try Ollama first and only fall back
   to the rule-based FAQ if Ollama isn't running.

## Deploying it for real

This uses Flask's built-in development server, which is fine for testing
but not for production. For a real deployed store you'd want:
- A production server (e.g. `gunicorn`)
- A real database instead of `products.json` (e.g. SQLite or PostgreSQL)
- Real payment processing integration
- HTTPS and a proper domain

Happy to help with any of those next steps.
