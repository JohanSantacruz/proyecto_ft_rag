from openai import OpenAI, APIConnectionError, AuthenticationError, RateLimitError, APIStatusError
try:
    client = OpenAI()
    r = client.responses.create(
    model="gpt-4.1-mini",
    input="Responde únicamente: OK"
    )
    print("CONEXION OK")
    print(r.output_text)
except AuthenticationError as e:
    print("ERROR DE AUTENTICACION: la API key no sirve, expiró, o pertenece a otro proyecto.")
    print(e)
except APIConnectionError as e:
    print("ERROR DE CONEXION: no estás llegando bien a OpenAI.")
    print("Muy probablemente es SSL, proxy corporativo, antivirus o firewall.")
    print(e)
except RateLimitError as e:
    print("ERROR DE RATE LIMIT O CUOTA.")
    print(e)
except APIStatusError as e:
    print(f"ERROR HTTP {e.status_code}")
    print(e)
except Exception as e:
    print("ERROR GENERAL")
    print(type(e).__name__, e)