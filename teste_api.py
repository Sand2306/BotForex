import requests
import warnings
import re

warnings.filterwarnings("ignore")

# Puxa o token que você salvou no sentinela.py
try:
    with open('/home/vianasc/BotForex/sentinela.py', 'r') as f:
        conteudo = f.read()
        token = re.search(r'META_TOKEN = "(.*?)"', conteudo).group(1)
except:
    print("❌ Erro ao ler a chave do sentinela.py.")
    exit()

ACCOUNT_ID = "82e63ed6-e010-456c-bf8c-d7e850da459d"
regioes = ['new-york', 'london', 'singapore', 'vint-hill']

print("📡 Iniciando varredura global de servidores...\n")

for r in regioes:
    url = f"https://mt-client-api-v1.{r}.agiliumtrade.ai/users/current/accounts/{ACCOUNT_ID}/account-information"
    try:
        res = requests.get(url, headers={"auth-token": token}, timeout=5, verify=False)
        if res.status_code == 200:
            print(f"✅ ALVO LOCALIZADO! Servidor: [{r.upper()}]")
            print(f"💰 Saldo Atual: ${res.json().get('equity')}")
            print(f"\n🎯 COMANDO PARA CONSERTAR O ROBÔ:")
            print(f"sed -i 's/cloud-g2.agiliumtrade.ai/{r}.agiliumtrade.ai/g' /home/vianasc/BotForex/sentinela.py")
            exit()
        else:
            print(f"❌ {r.upper()} recusou: {res.status_code}")
    except:
        print(f"❌ {r.upper()}: Sem resposta (DNS)")

print("\n🔴 Nenhuma região respondeu. Verifique se o Token no sentinela.py está correto.")
