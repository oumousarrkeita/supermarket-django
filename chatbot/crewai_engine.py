from crewai import Agent, Task, Crew
from crewai.tools import tool
from core.models import Product




@tool
def get_stock(product_name: str) -> str:
    """
    Retourne le stock disponible pour un produit donné.
    """
    product = Product.objects.filter(
        name__icontains=product_name,
        is_active=True
    ).first()

    if not product:
        return "Produit non trouvé."

    return f"{product.name} ({product.sku}) → stock: {product.stock_qty}"


@tool
def get_price(product_name: str) -> str:
    """
    Retourne le prix d’un produit donné.
    """
    product = Product.objects.filter(
        name__icontains=product_name,
        is_active=True
    ).first()

    if not product:
        return "Produit non trouvé."

    return f"{product.name} ({product.sku}) → prix: {product.price} FCFA"




def crewai_answer(message: str) -> str:
    """
    Chatbot CrewAI sans LLM externe.
    L’agent et les outils sont utilisés,
    la logique est déterministe pour la stabilité.
    """

    agent = Agent(
        role="Assistant de supermarché",
        goal="Aider avec les produits, le stock et les prix",
        backstory="Assistant interne du système",
        tools=[get_stock, get_price],
        verbose=False,
    )

    task = Task(
        description=f"Répondre à la question : {message}",
        expected_output="Réponse claire et courte.",
        agent=agent,
    )

    crew = Crew(
        agents=[agent],
        tasks=[task],
        verbose=False,
    )

    msg = message.lower()

    if any(k in msg for k in ["stock", "reste", "quantité", "quantite", "combien"]):
        return get_stock(message)

    if any(k in msg for k in ["prix", "price", "coût", "cout"]):
        return get_price(message)

    return (
        "Je peux t’aider avec :\n"
        "• le stock d’un produit\n"
        "• le prix d’un produit\n\n"
        "Exemples :\n"
        "stock RIZ25\n"
        "prix COCA33"
    )