import requests
import time

# ==========================
# CONFIGURAÇÃO
# ==========================

TOKEN = "8908334276:AAHWRlGjfWpMrCrxuaYkDmu01MG-ynshPAc"
CHAT_ID = "8494605532"

INTERVALO = 30  # segundos

# ==========================
# TELEGRAM
# ==========================

def enviar_telegram(mensagem):
    try:
        requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendMessage",
            data={
                "chat_id": CHAT_ID,
                "text": mensagem
            },
            timeout=20
        )
    except Exception as e:
        print("Erro Telegram:", e)

# ==========================
# API NWS
# ==========================

URL = "https://api.weather.gov/alerts/active"

HEADERS = {
    "User-Agent": "TornadoMonitor/1.0",
    "Accept": "application/geo+json"
}

# ==========================
# INÍCIO
# ==========================

vistos = set()

print("MONITOR DE TORNADOS INICIADO")

enviar_telegram(
    "🌪️ Bot iniciado.\nMonitorando Tornado Warnings nos EUA."
)

# ==========================
# LOOP PRINCIPAL
# ==========================

while True:
    try:
        resposta = requests.get(URL, headers=HEADERS, timeout=20)
        resposta.raise_for_status()

        dados = resposta.json()

        for alerta in dados.get("features", []):

            props = alerta.get("properties", {})
            alert_id = props.get("id")

            if not alert_id:
                continue

            if alert_id in vistos:
                continue

            evento = props.get("event", "")
            if evento != "Tornado Warning":
                continue

            vistos.add(alert_id)

            descricao = props.get("description", "")

            emergency = "TORNADO EMERGENCY" in descricao.upper()

            headline = props.get("headline", "")
            area = props.get("areaDesc", "")
            expires = props.get("expires", "")

            if emergency:
                mensagem = (
                    "🚨 TORNADO EMERGENCY 🚨\n\n"
                    f"{headline}\n\n"
                    f"📍 Área:\n{area}\n\n"
                    f"⏰ Expira: {expires}"
                )
            else:
                mensagem = (
                    "⚠️ TORNADO WARNING ⚠️\n\n"
                    f"{headline}\n\n"
                    f"📍 Área:\n{area}\n\n"
                    f"⏰ Expira: {expires}"
                )

            print("NOVO ALERTA:", headline)
            enviar_telegram(mensagem)

        print("Verificado:", time.strftime("%H:%M:%S"))
        time.sleep(INTERVALO)

    except Exception as erro:
        print("Erro:", erro)
        time.sleep(15)
