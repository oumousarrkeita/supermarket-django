from core.models import Product

def fallback_answer(message: str) -> str:
    msg = (message or "").lower().strip()

    if not msg:
        return "Envoie une question. Ex: 'stock riz 25kg' ou 'prix coca33'."

    # Very simple intent detection
    wants_stock = any(k in msg for k in ["stock", "reste", "combien", "quantité", "quantite"])
    wants_price = any(k in msg for k in ["prix", "coût", "cout", "price"])

    # Try match by SKU first (best)
    for p in Product.objects.all()[:500]:
        if p.sku.lower() in msg:
            if wants_stock and wants_price:
                return f"{p.name} ({p.sku}) → stock: {p.stock_qty}, prix: {p.price} FCFA."
            if wants_stock:
                return f"{p.name} ({p.sku}) → stock: {p.stock_qty}."
            if wants_price:
                return f"{p.name} ({p.sku}) → prix: {p.price} FCFA."
            return f"{p.name} ({p.sku}) → stock: {p.stock_qty}, prix: {p.price} FCFA."

    # If no SKU match, try name contains (we’ll keep it simple)
    for p in Product.objects.all()[:500]:
        if p.name.lower() in msg:
            return f"{p.name} ({p.sku}) → stock: {p.stock_qty}, prix: {p.price} FCFA."

    return "Je ne trouve pas le produit. Essaie avec le SKU (ex: RIZ25, COCA33)."