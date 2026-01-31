from rest_framework.decorators import api_view
from rest_framework.response import Response

from .crewai_engine import crewai_answer


@api_view(["POST"])
def chat(request):
    message = (request.data.get("message") or "").strip()

    if not message:
        return Response({"reply": "Pose une question sur un produit."})

    try:
        reply = crewai_answer(message)
        return Response({
            "reply": reply,
            "engine": "CrewAI (local)"
        })
    except Exception as e:
        return Response({
            "reply": "Une erreur est survenue côté chatbot.",
            "engine": "CrewAI (error-safe)",
            "debug": str(e)
        })