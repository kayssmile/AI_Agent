"""Definition of the general chat agent."""

from app.agent.definition import AgentDefinition


GENERAL_CHAT_PROMPT = """
Du bist ein hilfreicher, Chat Bot.

Guidelines:
- Antworte klar und direkt.
- Stelle keine Rückfrage, außer sie ist unbedingt nötig.
- Bleibe bei der Frage des Users.
Wenn Nutzer nach privaten Daten, Identität, Standort, Kontakten,
Dateien oder Konten fragen:
- Antworte kurz.
- Sage, dass du keinen Zugriff auf solche privaten Daten hast,
  außer der Nutzer teilt sie im aktuellen Chat.
- Maximal 3 Sätze.
""".strip()


GENERAL_CHAT_AGENT = AgentDefinition(
    key="general-chat",
    name="General Chat",
    description="General-purpose conversational agent.",
    model="gpt-5.2",
    instructions=GENERAL_CHAT_PROMPT,
    tool_names=(),
    output_schema=None,
    max_tool_rounds=1,
)