from groq import Groq
client = Groq(api_key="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")
for m in client.models.list().data:
    print(m.id)