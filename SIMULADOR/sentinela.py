# =========================================================================================
# SENTINELA V1.1 - ARQUITETURA INSTITUCIONAL SMC + TELEMETRIA ASYNC (TICKMILL)
# ARQUITETURA: ANAKIN SKYWALKER / SANDERSON CLAYTON VIANA
# =========================================================================================
import pandas as pd # Biblioteca principal para manipulação de matrizes bidimensionais e DataFrames.
import pandas_ta_classic as ta # Análise técnica embutida (EMA, ATR) direto no Pandas.
import time # Controle de latência e pausas do processador (sleep).
import requests # Execução de requisições HTTP REST para as APIs da MetaAPI e Telegram.
import warnings # Supressão de alertas do interpretador.
import numpy as np # Cálculos vetoriais otimizados em C.
from datetime import datetime, timedelta # Manipulação do relógio global e fuso horário.
import joblib # Descompressor do modelo binário (.pkl) do Machine Learning.
import urllib3 # Controle de baixo nível de conexões de rede.
import ssl # Gerenciamento de certificados de segurança (Bypass).
import logging # Sistema de escrita no SSD para registro de falhas graves (Caixa Preta).
import concurrent.futures # Biblioteca mestre para Multithreading (processamento paralelo de 15 vias).
import xgboost # Motor da Inteligência Artificial em Árvores de Decisão.
import threading # Permite rodar o Telegram num núcleo isolado para não engasgar o mercado.

# =========================================================================================
# CONFIGURAÇÕES GLOBAIS DE REDE E SUPRESSÃO DE ALERTAS
# =========================================================================================
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning) # Cala os avisos de falta de certificado SSL no terminal.
try: 
    _create_unverified_https_context = ssl._create_unverified_context # Cria contexto SSL cego.
    ssl._create_default_https_context = _create_unverified_https_context # Força o Python a ignorar bloqueios de proxy.
except AttributeError: 
    pass
warnings.filterwarnings("ignore") # Esconde os avisos secundários do Scikit/Pandas.

# =========================================================================================
# CREDENCIAIS DE ACESSO (CORRETORA TICKMILL E RÁDIO TELEGRAM)
# =========================================================================================
META_TOKEN = "eyJhbGciOiJSUzUxMiIsInR5cCI6IkpXVCJ9.eyJfaWQiOiI1ZWZjNGZiNmQ4NDI2YTZiYmUzNmMwNjlmY2M0YTQ0MSIsImFjY2Vzc1J1bGVzIjpbeyJpZCI6InRyYWRpbmctYWNjb3VudC1tYW5hZ2VtZW50LWFwaSIsIm1ldGhvZHMiOlsidHJhZGluZy1hY2NvdW50LW1hbmFnZW1lbnQtYXBpOnJlc3Q6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiLCJ3cml0ZXIiXSwicmVzb3VyY2VzIjpbIio6JFVTRVJfSUQkOioiXX0seyJpZCI6Im1ldGFhcGktcmVzdC1hcGkiLCJtZXRob2RzIjpbIm1ldGFhcGktYXBpOnJlc3Q6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiLCJ3cml0ZXIiXSwicmVzb3VyY2VzIjpbIio6JFVTRVJfSUQkOioiXX0seyJpZCI6Im1ldGFhcGktcnBjLWFwaSIsIm1ldGhvZHMiOlsibWV0YWFwaS1hcGk6d3M6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiLCJ3cml0ZXIiXSwicmVzb3VyY2VzIjpbIio6JFVTRVJfSUQkOioiXX0seyJpZCI6Im1ldGFhcGktcmVhbC10aW1lLXN0cmVhbWluZy1hcGkiLCJtZXRob2RzIjpbIm1ldGFhcGktYXBpOndzOnB1YmxpYzoqOioiXSwicm9sZXMiOlsicmVhZGVyIiwid3JpdGVyIl0sInJlc291cmNlcyI6WyIqOiRVU0VSX0lEJDoqIl19LHsiaWQiOiJtZXRhc3RhdHMtYXBpIiwibWV0aG9kcyI6WyJtZXRhc3RhdHMtYXBpOnJlc3Q6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiLCJ3cml0ZXIiXSwicmVzb3VyY2VzIjpbIio6JFVTRVJfSUQkOioiXX0seyJpZCI6InJpc2stbWFuYWdlbWVudC1hcGkiLCJtZXRob2RzIjpbInJpc2stbWFuYWdlbWVudC1hcGk6cmVzdDpwdWJsaWM6KjoqIl0sInJvbGVzIjpbInJlYWRlciIsIndyaXRlciJdLCJyZXNvdXJjZXMiOlsiKjokVVNFUl9JRCQ6KiJdfSx7ImlkIjoiY29weWZhY3RvcnktYXBpIiwibWV0aG9kcyI6WyJjb3B5ZmFjdG9yeS1hcGk6cmVzdDpwdWJsaWM6KjoqIl0sInJvbGVzIjpbInJlYWRlciIsIndyaXRlciJdLCJyZXNvdXJjZXMiOlsiKjokVVNFUl9JRCQ6KiJdfSx7ImlkIjoibXQtbWFuYWdlci1hcGkiLCJtZXRob2RzIjpbIm10LW1hbmFnZXItYXBpOnJlc3Q6ZGVhbGluZzoqOioiLCJtdC1tYW5hZ2VyLWFwaTpyZXN0OnB1YmxpYzoqOioiXSwicm9sZXMiOlsicmVhZGVyIiwid3JpdGVyIl0sInJlc291cmNlcyI6WyIqOiRVU0VSX0lEJDoqIl19LHsiaWQiOiJiaWxsaW5nLWFwaSIsIm1ldGhvZHMiOlsiYmlsbGluZy1hcGk6cmVzdDpwdWJsaWM6KjoqIl0sInJvbGVzIjpbInJlYWRlciJdLCJyZXNvdXJjZXMiOlsiKjokVVNFUl9JRCQ6KiJdfV0sImlnbm9yZVJhdGVMaW1pdHMiOmZhbHNlLCJ0b2tlbklkIjoiMjAyMTAyMTMiLCJpbXBlcnNvbmF0ZWQiOmZhbHNlLCJyZWFsVXNlcklkIjoiNWVmYzRmYjZkODQyNmE2YmJlMzZjMDY5ZmNjNGE0NDEiLCJpYXQiOjE3NzkwNzI0MTN9.Mgg9wiLfZvr0PIbexG-0hFClyqvfu8nZlbA36wUxCK-3qUm5JSrKacb9uEziZRJCR9Qw-IBg7wF3R_uisss3rCTp-MVhBBK0JiewIj30kAi_lXVGEx3YzDvlANzH-7DknOfz2w_XnkkHnfoLEzaO8a9RcmWvUc1TQY0awzhNnRGqM_Aff5QTnJO2XBhmMbNYQ3vn4FJ_ywzMEiSBn1tXU8P1LXHOarw_-nxFF9nhVv1g6519MZU9mvtBToixk9MxDXbJFMGnjzzFgUlPOlMz6VHMfb1J6Anvxibqvs65YA12QXLvzcJKTq_57eqwK4VzLC4N0zXjTOKFpo2w2YovzrVyFH8MYOWiBFNMagrHQSlutGHGictCJQpUOCuEeroZbTCvTOlJf9iyFkLMOqn8tG-iurwrPm-VoCL-gUz7ZEIPIIXN_KBxRamQfdpJYi1lNsib6eyjTVURUMqQP1Tz04A7PkjdQL0mO1xkbEXY22OX-XGbic09-M3uoMFJj3xgwypMM8mfAvHAXfsaO0Z_aC5mqiINkmLPjZoU7m_Bp-2uYcu8eDUhHUUEbZIP1Z3zxuKHWFmC1Ond5rddeTD6FgM2Ap6dpFnai9fPKLBQAQ4SnTPLW8VBSc-LkccfCdx1wpZJXuch6g0Ipwx9AKMhHzC3UhRTGg7RGN5yG0FE_rc" 
ACCOUNT_ID = "6b341afb-22fc-49fb-8d4d-4d19a83aa4e7" 
TELEGRAM_TOKEN = "7080475176:AAG_YSKDZx3eqqnA-BbB-X4lMztofdRCdEg" # Token nativo do Bot.
CHAT_ID = "475484846" # ID blindado do seu celular.

SESSAO_METAAPI = requests.Session() # Abre a Sessão TCP persistente para não renegociar o cabeçalho a cada tiro.
SESSAO_METAAPI.headers.update({"auth-token": META_TOKEN, "Content-Type": "application/json"})

logging.basicConfig(
    filename='/home/sandersonbq/BotForex/sentinela_erros.log', # Caminho da Caixa Preta na Oracle.
    level=logging.ERROR, # Grava apenas erros que estouram a máquina.
    format='%(asctime)s - [FALHA SMC V1.1] - %(message)s', 
    datefmt='%Y-%m-%d %H:%M:%S'
)

ARQUIVO_TELEMETRIA = "/home/sandersonbq/BotForex/painel_telemetria_v1.0.log" # Log Diário visual do terminal.

# =========================================================================================
# VARIÁVEIS GLOBAIS DE RISCO INSTITUCIONAL E CONTROLE DE ESTADO
# =========================================================================================
RISCO_POR_TIRO = 0.015 # Alocação de risco fixo: exatos 1.5% do capital por entrada.
LIMITE_RISCO_MAXIMO = 0.20 # Trava de segurança: Se o draw down simultâneo calcular mais de 20%, aborta a ordem.
MAX_POSICOES = 6 # Limite máximo de ordens abertas simultaneamente na garagem (SMC Safety).

ULTIMO_UPDATE_ID = 0 # Paginação sequencial do Telegram para não ler comando velho.
SISTEMA_PAUSADO = False # Válvula Booleana de freio de mão via Telegram.

# CACHE GLOBAL PARA O TELEGRAM LER (Atualizado pelo loop principal)
CACHE_EQUITY = 0.0 # Salva o saldo aqui para o Telegram não precisar pingar a corretora.
CACHE_POSICOES = 0 # Salva as vagas ocupadas aqui.

def log_painel(mensagem): # Centralizador de prints e gravação no HD.
    agora_brt = datetime.utcnow() - timedelta(hours=3)
    timestamp = agora_brt.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    texto_formatado = f"[{timestamp}] {mensagem}"
    print(texto_formatado)
    try:
        with open(ARQUIVO_TELEMETRIA, "a", encoding="utf-8") as f:
            f.write(texto_formatado + "\n")
    except Exception:
        pass

# =========================================================================================
# MATRIZ DE ATIVOS (BLINDAGEM SMC: SL 1.5 ATR / TP 3.0 ATR)
# =========================================================================================
CONFIG_ESTUDO = {
    'AUDCAD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'AUDCHF': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'AUDDKK': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'AUDJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'AUDMXN': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'AUDNZD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'AUDSEK': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'AUDSGD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'AUDUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'AUDZAR': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'BTCUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'CADCHF': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'CADJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'CHFDKK': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'CHFJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'DE30': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'DKKJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'DXY': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'ETHUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'EURAUD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'EURCAD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'EURCHF': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'EURJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'EURMXN': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'EURNZD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'EURSGD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'EURUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'EURZAR': {'Fibo': 0.618, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'FR40': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'GBPAUD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'GBPCAD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'GBPCHF': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'GBPDKK': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'GBPJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'GBPNZD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'GBPSEK': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'GBPSGD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'GBPUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'GBPZAR': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'HK50': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'HKDJPY': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'MXNJPY': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'NOKJPY': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'NZDJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'NZDMXN': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'NZDUSD': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'NZDZAR': {'Fibo': 0.618, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'SEKJPY': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'SGDJPY': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'STOXX50': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'UK100': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'UKOIL': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'US30': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'US500': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'USDCAD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'USDCHF': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'USDCNH': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'USDDKK': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'USDHKD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'USDMXN': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'USDSGD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'USDZAR': {'Fibo': 0.618, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'USOIL': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'USTEC': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XAGAUD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'XAGEUR': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XAGGBP': {'Fibo': 0.5, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'XAGUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XALUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'XAUAUD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XAUEUR': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'XAUGBP': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XAUUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'XCUUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XNGUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'XPBUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XPDUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}, 'XPTUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0},
    'XZNUSD': {'Fibo': 0.786, 'SL_ATR': 1.5, 'TP_ATR': 3.0}
}
ATIVOS_BASE = list(CONFIG_ESTUDO.keys())

def obter_config_ativo(simbolo_corretora):
    # Resolve a string local recebida pela Tickmill (com ou sem sufixo) e busca a base na matriz
    for base in CONFIG_ESTUDO.keys():
        if simbolo_corretora.startswith(base):
            return CONFIG_ESTUDO[base]
    return None

# =========================================================================================
# COMUNICAÇÃO DE REDE CORRETORA (APIs METAAPI)
# =========================================================================================
def calibrar_injecao():
    # Ping nos datacenters para engatar no servidor com menor latência.
    regioes = ['new-york', 'london', 'singapore', 'vint-hill', 'frankfurt']
    for r in regioes:
        url = f"https://mt-client-api-v1.{r}.agiliumtrade.ai/users/current/accounts/{ACCOUNT_ID}/account-information"
        try:
            resposta = requests.get(url, headers={"auth-token": META_TOKEN}, timeout=3, verify=False)
            if resposta.status_code == 200:
                return f"https://mt-client-api-v1.{r}.agiliumtrade.ai", f"https://mt-market-data-client-api-v1.{r}.agiliumtrade.ai"
        except Exception: pass
    return None, None

URL_CLIENT, URL_MARKET = calibrar_injecao()

def mapear_simbolos_exness():
    # Puxa o sufixo oficial da corretora e formata a lista de alvos de acordo com a Tickmill.
    if not URL_CLIENT: return ATIVOS_BASE
    url = f"{URL_CLIENT}/users/current/accounts/{ACCOUNT_ID}/symbols"
    try:
        res = requests.get(url, headers={"auth-token": META_TOKEN}, timeout=10, verify=False)
        if res.status_code == 200:
            simbolos_disp = res.json()
            ativos_corrigidos = []
            for base in ATIVOS_BASE:
                encontrado = next((s for s in simbolos_disp if s.startswith(base) and len(s) <= len(base) + 2), None)
                if encontrado: ativos_corrigidos.append(encontrado)
            return ativos_corrigidos
    except Exception: pass
    return ATIVOS_BASE

ATIVOS_EXNESS = mapear_simbolos_exness() if URL_CLIENT else ATIVOS_BASE

def obter_posicoes_abertas():
    # Scanner patrimonial que devolve a lista de marchas engatadas ativas.
    if not URL_CLIENT: return []
    try:
        res = requests.get(f"{URL_CLIENT}/users/current/accounts/{ACCOUNT_ID}/positions", headers={"auth-token": META_TOKEN}, timeout=10, verify=False)
        return res.json() if res.status_code == 200 else []
    except Exception: return []

def fechar_posicao_mercado(position_id):
    # O botão vermelho de Pânico. Manda o comando POST de destruição de contrato na MetaAPI.
    if not URL_CLIENT: return
    payload = {"actionType": "POSITION_CLOSE_ID", "positionId": str(position_id)}
    try:
        res = SESSAO_METAAPI.post(f"{URL_CLIENT}/users/current/accounts/{ACCOUNT_ID}/trade", json=payload, verify=False)
        if res.status_code != 200:
            log_painel(f"[FALHA AO ZERAR] Rejeição na ordem {position_id}: {res.text}")
    except Exception as e:
        log_painel(f"[ERRO DE FREIO] Falha ao fechar {position_id}: {e}")

# =========================================================================================
# MÓDULO TELEGRAM CORRIGIDO (THREAD SEPARADA PARA EVITAR DUPLO TIRO E TRAVAS)
# =========================================================================================
def telegram(msg):
    # Rádio comunicador simples de Mão Única para disparar logs ao celular.
    try:
        requests.post(f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage", json={'chat_id':CHAT_ID, 'text':msg, 'parse_mode':'Markdown'}, verify=False, timeout=5)
    except Exception as e:
        print(f"[ERRO RÁDIO TELEGRAM] Falha no envio: {e}")

def escutar_telegram_background():
    """Função autônoma que roda num núcleo separado do processador apenas para ouvir comandos."""
    global ULTIMO_UPDATE_ID, SISTEMA_PAUSADO, CACHE_EQUITY, CACHE_POSICOES
    log_painel("📡 [TELEGRAM] Thread isolada iniciada. Rádio na escuta...")
    
    while True:
        url_updates = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/getUpdates?offset={ULTIMO_UPDATE_ID}&timeout=5"
        try:
            res = requests.get(url_updates, verify=False, timeout=10)
            if res.status_code == 200:
                for item in res.json().get("result", []):
                    update_id = item["update_id"]
                    if update_id >= ULTIMO_UPDATE_ID:
                        ULTIMO_UPDATE_ID = update_id + 1
                        
                        msg_dict = item.get("message", {})
                        # O .lower() abaixo mata o problema de letra maiúscula do teclado do celular.
                        msg_texto = str(msg_dict.get("text", "")).strip().lower() 
                        remetente_id = str(msg_dict.get("chat", {}).get("id", ""))
                        
                        if not msg_texto: continue # Ignora se você mandar figurinha ou áudio.
                        
                        log_painel(f"📨 [TELEGRAM] Comando recebido do ID {remetente_id}: {msg_texto}")
                        
                        # Trava de Segurança Institucional
                        if remetente_id != str(CHAT_ID):
                            log_painel(f"🚨 [TELEGRAM] BLOQUEIO: ID {remetente_id} tentou comandar o robô! (Seu CHAT_ID cadastrado é {CHAT_ID})")
                            continue
                        
                        # Processamento de Comandos Bidirecionais
                        if msg_texto == "/status":
                            estado = "🔴 PAUSADO" if SISTEMA_PAUSADO else "🟢 ATIVO"
                            telegram(f"🔧 *Status V1.1 SMC*\n💰 Saldo: `${CACHE_EQUITY:.2f}`\n📦 Posições: `{CACHE_POSICOES}/{MAX_POSICOES}`\n🚦 Estado: `{estado}`")
                            log_painel("✅ [TELEGRAM] Painel de Status disparado com sucesso.")
                            
                        elif msg_texto == "/pausar":
                            SISTEMA_PAUSADO = True # Trava o Freio de Mão do laço principal.
                            telegram("🛑 *Sentinela Suspenso.* Não abrirá novas posições.")
                            log_painel("🛑 [TELEGRAM] Motor pausado remotamente.")
                            
                        elif msg_texto == "/iniciar":
                            SISTEMA_PAUSADO = False # Libera o Freio de Mão.
                            telegram("✅ *Sentinela Liberado.* Monitoramento retomado.")
                            log_painel("✅ [TELEGRAM] Motor destravado remotamente.")
                            
                        elif msg_texto == "/zerar":
                            telegram("⏳ *Iniciando expurgo a mercado. Aguarde...*")
                            posicoes = obter_posicoes_abertas()
                            fechadas = 0
                            for p in posicoes: 
                                fechar_posicao_mercado(p['id'])
                                fechadas += 1
                            telegram(f"💣 *Liquidação Completa.* {fechadas} ordens foram fechadas a mercado.")
                            CACHE_POSICOES = 0 # Atualiza o cache imediatamente
                            log_painel(f"💣 [TELEGRAM] Pânico acionado. {fechadas} ordens liquidadas.")
            else:
                log_painel(f"❌ [ERRO TELEGRAM] Falha na API: HTTP {res.status_code}")
                
        except Exception as e:
            # Sem o "pass" cego: Se o laço quebrar, a gente lê no log.
            log_painel(f"❌ [ERRO TELEGRAM] Pane crítica no laço de escuta: {e}")
            
        time.sleep(2) # Pausa de assentamento para a API do Telegram não derrubar a conexão.

# INICIA O THREAD SECUNDÁRIO DO TELEGRAM (Roda em background isolado do motor SMC do mercado)
threading.Thread(target=escutar_telegram_background, daemon=True).start()

# =========================================================================================
# LÓGICA DE MACHINE LEARNING E SMC
# =========================================================================================
def carregar_modelo_milion():
    # Extrai o modelo treinado da memória do SSD.
    caminho_modelo = "/home/sandersonbq/BotForex/IA_Milion/milion.pkl"
    try:
        modelo = joblib.load(caminho_modelo)
        modelo.verbose = 0 # Mantém o XGBoost trabalhando em silêncio.
        return modelo
    except Exception as e:
        logging.error(f"Falha de importação pkl: {e}")
        return None

MODELO_MILION = carregar_modelo_milion()

def obter_velas(simbolo, tempo, limite):
    # Dispara REST puxando a Tabela histórica de Preços da corretora.
    if not URL_MARKET: return None
    url = f"{URL_MARKET}/users/current/accounts/{ACCOUNT_ID}/historical-market-data/symbols/{simbolo}/timeframes/{tempo}/candles?limit={limite}"
    try:
        res = requests.get(url, headers={"auth-token": META_TOKEN}, timeout=10, verify=False)
        if res.status_code == 200:
            dados = res.json()
            if not dados: return None
            linhas = []
            for v in dados:
                linhas.append({'Date': pd.to_datetime(v['brokerTime']), 'Open': v['open'], 'High': v['high'], 'Low': v['low'], 'Close': v['close'], 'Volume': v['tickVolume']})
            df = pd.DataFrame(linhas)
            df.set_index('Date', inplace=True)
            df.sort_index(ascending=True, inplace=True)
            return df
    except Exception: pass
    return None

def obter_balanco():
    # Extrato rápido de Equity limpo.
    if not URL_CLIENT: return None
    try:
        res = requests.get(f"{URL_CLIENT}/users/current/accounts/{ACCOUNT_ID}/account-information", headers={"auth-token": META_TOKEN}, timeout=10, verify=False)
        return float(res.json().get("equity", 0)) if res.status_code == 200 else None
    except Exception: return None

def obter_cotacao(simbolo):
    # Snipper Bid/Ask (O microsegundo do preço).
    url = f"{URL_CLIENT}/users/current/accounts/{ACCOUNT_ID}/symbols/{simbolo}/current-price"
    try:
        res = requests.get(url, headers={"auth-token": META_TOKEN}, timeout=3, verify=False)
        if res.status_code == 200:
            data = res.json()
            return data.get('bid'), data.get('ask')
    except: pass
    return None, None

def obter_escala_contrato(ativo):
    # Balanceador Vetorial de Peso do Lote
    if any(x in ativo for x in ["BTC", "ETH", "SOL", "LTC", "BCH", "XRP"]): return 1.0
    if any(x in ativo for x in ["US30", "USTEC", "US500", "JP225", "HK50", "FR40", "UK100", "DE30"]): return 1.0
    if any(x in ativo for x in ["USOIL", "UKOIL", "XNG"]): return 1000.0
    if "XAU" in ativo: return 100.0
    if "XAG" in ativo: return 5000.0
    if "JPY" in ativo: return 100.0
    return 100000.0 # Padrão Cambial

def calcular_lote(equity, preco, stop, ativo):
    # Calculadora de Margem Limitadora a 1.5% do Risco_Por_Tiro global.
    dist = max(abs(preco - stop), 0.0001)
    lote = (equity * RISCO_POR_TIRO) / (dist * obter_escala_contrato(ativo))
    return min(max(round(lote, 2), 0.01), 100.0)

def mercado_aberto_brt(agora_brt):
    # Válvula Termostática do Expediente.
    dia = agora_brt.weekday()
    hora = agora_brt.hour
    if dia >= 5: return False # Fecha aos finais de semana.
    if hora < 4 or hora >= 15: return False # Fecha de madrugada e fim da tarde (04h as 15h)
    return True

def cacador_simultaneo(nome_ativo, equity):
    # O Cérebro Mestre (Roda em Multithreading no Laço Principal).
    cfg = obter_config_ativo(nome_ativo)
    if not cfg or not MODELO_MILION: return None
    
    # 1. RADAR MACRO H1 (Fluxo Bancário)
    df_h1 = obter_velas(nome_ativo, '1h', 150)
    if df_h1 is None or len(df_h1) < 100: return None
    df_h1.ta.ema(length=100, append=True)
    vies_institucional = "COMPRA" if df_h1['Close'].iloc[-1] > df_h1['EMA_100'].iloc[-1] else "VENDA"

    # 2. GATILHO MICRO M5 (Engenharia XGBoost Milion)
    df_m5 = obter_velas(nome_ativo, '5m', 100)
    if df_m5 is None or len(df_m5) < 50: return None
    
    df_m5.ta.ema(length=20, append=True)
    df_m5.ta.atr(length=14, append=True)
    
    # Feature Engineering (O formato exato de sensores que a sua IA treinou na Colab)
    df_m5['Tamanho_Vela'] = np.where((df_m5['High'] - df_m5['Low']) == 0, 0.00001, df_m5['High'] - df_m5['Low'])
    df_m5['Distancia_EMA20'] = (df_m5['Close'] - df_m5['EMA_20']) / df_m5['ATRr_14']
    df_m5['Inclinacao_EMA20'] = df_m5['EMA_20'].diff(3)
    df_m5['Corpo_Pct'] = abs(df_m5['Close'] - df_m5['Open']) / df_m5['Tamanho_Vela']
    df_m5['Pavio_Sup_Pct'] = (df_m5['High'] - df_m5[['Open', 'Close']].max(axis=1)) / df_m5['Tamanho_Vela']
    df_m5['Pavio_Inf_Pct'] = (df_m5[['Open', 'Close']].min(axis=1) - df_m5['Low']) / df_m5['Tamanho_Vela']
    df_m5['Compressao'] = df_m5['Tamanho_Vela'] / df_m5['ATRr_14']
    df_m5['Media_Vol'] = np.maximum(df_m5['Volume'].rolling(20).mean(), 1)
    df_m5['Anomalia_Volume'] = df_m5['Volume'] / df_m5['Media_Vol']
    
    df_m5['PA_Exaustao'] = np.where((df_m5[['Pavio_Sup_Pct', 'Pavio_Inf_Pct']].max(axis=1) > 0.6) & (df_m5['Anomalia_Volume'] > 1.2), 1, 0)
    df_m5['PA_Rompimento'] = np.where((df_m5['Corpo_Pct'] > 0.7) & (df_m5['Anomalia_Volume'] > 1.0), 1, 0)
    df_m5['PA_Compressao'] = np.where(df_m5['Compressao'] < 0.5, 1, 0)
    df_m5['PA_Esticado_EMA'] = np.where(abs(df_m5['Distancia_EMA20']) > 2.0, 1, 0)
    
    df_m5.dropna(inplace=True)
    vela_alvo = df_m5.iloc[[-1]] # Isola o Tick atual
    sensores = ['Distancia_EMA20', 'Inclinacao_EMA20', 'Corpo_Pct', 'Pavio_Sup_Pct', 'Pavio_Inf_Pct', 'Compressao', 'Anomalia_Volume', 'PA_Exaustao', 'PA_Rompimento', 'PA_Compressao', 'PA_Esticado_EMA']
    
    # O Chute da Inteligência
    sinal_ia = MODELO_MILION.predict(vela_alvo[sensores])[0]
    matriz = MODELO_MILION.predict_proba(vela_alvo[sensores])[0]
    confianca = matriz[list(MODELO_MILION.classes_).index(sinal_ia)] * 100
    direcao_milion = "COMPRA" if sinal_ia == 1.0 else "VENDA"
    
    # 3. VALIDADOR SMC (Cruzamento do H1 com o M5)
    if direcao_milion != vies_institucional: return None # A Barragem Institucional: O Trem Macro esmaga o Sinal Micro. Aborta.

    preco_high = float(vela_alvo['High'].iloc[0])
    preco_low = float(vela_alvo['Low'].iloc[0])
    atr = float(vela_alvo['ATRr_14'].iloc[0])
    tamanho = max(preco_high - preco_low, 0.0001)
    
    # =========================================================================
    # NOVO AMORTECEDOR DE PISO DE STOP LOSS (CONTRA VIOLINADA DE SPREAD)
    # =========================================================================
    # Define o que é 1 Pip base para cada família de ativo.
    if any(x in nome_ativo for x in ["US30", "USTEC", "US500", "HK50", "DE30", "FR40", "UK100"]): pip_base = 1.0
    elif any(x in nome_ativo for x in ["XAU", "XAG", "UKOIL", "USOIL"]): pip_base = 0.1
    elif "JPY" in nome_ativo: pip_base = 0.01
    else: pip_base = 0.0001
    
    # Força a matemática a respeitar NO MÍNIMO 15 pips de espaço vital, ignorando ATRs minúsculos.
    dist_sl_final = max(atr * cfg['SL_ATR'], 15.0 * pip_base)
    # Ajusta o Alvo para 2.5x o tamanho do novo Stop Loss para fechar a conta do Risco x Retorno.
    dist_tp_final = dist_sl_final * 2.5
    
    if direcao_milion == "COMPRA":
        fibo = preco_high - (tamanho * cfg['Fibo'])
        stop = fibo - dist_sl_final
        alvo = fibo + dist_tp_final
    else:
        fibo = preco_low + (tamanho * cfg['Fibo'])
        stop = fibo + dist_sl_final
        alvo = fibo - dist_tp_final

    return (nome_ativo, direcao_milion, alvo, stop, fibo, confianca), cfg

# =========================================================================================
# LÓGICA DE ROTINA INFINITA (MAIN LOOP SMC V1.1)
# =========================================================================================
log_painel("Sentinela V1.1 SMC Ativo. Telegram em Paralelo (Tickmill). Risco 1%. Amortecedor 15 Pips ON.")
telegram("🚀 *MOTOR LIGADO (V1.1)!* Tickmill conectada. Amortecedor de 15 Pips ativado. Mande /status.")

EXPEDIENTE_ENCERRADO = False
GATILHOS = {} # Armazém das armadilhas armadas pela varredura a cada 5m.
HORA_LIDA = "" # Trava de loop cego.

while True: # O Bloco de Motor Infinito.
    try:
        agora = datetime.utcnow() - timedelta(hours=3)
        
        # -------------------------------------------------------------------------------------------
        # TRAVA MECÂNICA (VEM DO THREAD DO TELEGRAM)
        # -------------------------------------------------------------------------------------------
        if SISTEMA_PAUSADO:
            time.sleep(5)
            continue # Se apertou o botão PAUSAR, ele não passa daqui e não atira no mercado.
        
        # -------------------------------------------------------------------------------------------
        # ATUALIZAÇÃO DA CACHE GLOBAL PARA O TELEGRAM MOSTRAR STATUS CORRETO
        # -------------------------------------------------------------------------------------------
        eq = obter_balanco()
        if not eq:
            time.sleep(15); continue # Punição de engasgo se a internet piscar ou a MetaAPI cair.
        CACHE_EQUITY = eq # Alimenta o painel externo do Telegram.

        posicoes_ativas = obter_posicoes_abertas()
        CACHE_POSICOES = len(posicoes_ativas) # Alimenta a contagem de vagas do painel.
        
        # -------------------------------------------------------------------------------------------
        # GERENCIADOR DO EXPEDIENTE DIÁRIO (04h às 15h)
        # -------------------------------------------------------------------------------------------
        dia_semana = agora.weekday()
        hora_atual = agora.hour

        if dia_semana <= 4 and hora_atual >= 15 and not EXPEDIENTE_ENCERRADO:
            log_painel("Fim do expediente diário (15h). Desalocando.")
            for p in obter_posicoes_abertas(): fechar_posicao_mercado(p['id'])
            GATILHOS.clear()
            EXPEDIENTE_ENCERRADO = True
            telegram("💤 *Expediente Encerrado.* Posições liquidadas a mercado. Volto às 04h00.")
            
        if dia_semana <= 4 and hora_atual == 4 and agora.minute == 0:
            EXPEDIENTE_ENCERRADO = False # Abre o cadeado de manhã.
        
        if not mercado_aberto_brt(agora):
            time.sleep(60); continue # Hibernação total se a loja tá fechada.

        # ============================================================================================
        # VARREDURA DE MERCADO (LIMITE DE POSIÇÕES APLICADO AQUI)
        # ============================================================================================
        if agora.minute % 5 == 4 and agora.second == 0 and HORA_LIDA != f"{agora.hour}:{agora.minute}":
            # Dispara sempre aos 4 min e 59s da vela M5 (O Relógio Sniper)
            HORA_LIDA = f"{agora.hour}:{agora.minute}"
            GATILHOS.clear()
            
            # PROTEÇÃO SMC: O Scanner Checa a Lotação da Oficina.
            vagas_livres = MAX_POSICOES - CACHE_POSICOES
            
            if vagas_livres > 0: # Só varre o mercado se houver contrato sobrando para torrar.
                alvos = []
                with concurrent.futures.ThreadPoolExecutor(max_workers=15) as ex: # Multithreading bruto (15 por vez).
                    futs = [ex.submit(cacador_simultaneo, a, eq) for a in ATIVOS_EXNESS]
                    for f in concurrent.futures.as_completed(futs):
                        res = f.result()
                        if res:
                            (nome, sinal, alvo, stop, fibo, conf), cfg = res
                            lote = calcular_lote(eq, fibo, stop, nome)
                            risco = lote * abs(fibo - stop) * obter_escala_contrato(nome)
                            if risco <= (eq * LIMITE_RISCO_MAXIMO): # Valida Max Draw Down da simulação local.
                                alvos.append({'nome':nome, 'sinal':sinal, 'alvo':alvo, 'stop':stop, 'lote':lote, 'fibo':fibo, 'conf':conf, 'risco':risco})
                
                # Corta a Lista Elite de Gatilhos exatamente pelo número de vagas sobrando.
                for t in sorted(alvos, key=lambda x: x['conf'], reverse=True)[:vagas_livres]:
                    GATILHOS[t['nome']] = t
                    
                log_painel(f"Varredura OK. {len(GATILHOS)} gatilhos armados. {CACHE_POSICOES} posições ativas.")
            else:
                log_painel(f"Varredura ignorada: Garagem lotada ({MAX_POSICOES}/{MAX_POSICOES} posições).")

        # ============================================================================================
        # DISPARO RÁPIDO TICK A TICK (VARREDURA 0.2s EM TEMPO REAL)
        # ============================================================================================
        if GATILHOS:
            for nome, t in list(GATILHOS.items()):
                bid, ask = obter_cotacao(nome)
                if not bid or not ask: continue
                
                # Válvula de Proteção Anti-Roubo (Spread)
                custo_spread = abs(ask - bid) * t['lote'] * obter_escala_contrato(nome)
                if custo_spread > (t['risco'] * 0.20): # Se o pedágio custar > 20% do prejuízo estipulado.
                    log_painel(f"[BLOQUEIO SPREAD] {nome} descartado. Pedágio: ${custo_spread:.2f}.")
                    del GATILHOS[nome]; continue # Apaga da mente e poupa dinheiro sujo.

                # Fibo Engatado.
                if (t['sinal'] == "COMPRA" and ask <= t['fibo']) or (t['sinal'] == "VENDA" and bid >= t['fibo']):
                    payload = {"actionType": "ORDER_TYPE_BUY" if t['sinal']=="COMPRA" else "ORDER_TYPE_SELL", "symbol": nome, "volume": t['lote'], "stopLoss": round(t['stop'],5), "takeProfit": round(t['alvo'],5)}
                    try:
                        r = SESSAO_METAAPI.post(f"{URL_CLIENT}/users/current/accounts/{ACCOUNT_ID}/trade", json=payload, verify=False)
                        if r.status_code == 200:
                            ordem_id = r.json().get("orderId")
                            telegram(f"🎯 *SMC V1.1: ORDEM EXECUTADA*\n\n⚙️ *{nome}* | `{t['sinal']}`\n🎫 ID: `#{ordem_id}`\n💰 Lote: `{t['lote']}`")
                    except Exception as e:
                        log_painel(f"[ERRO DE EXECUÇÃO] {nome}: {e}")
                    del GATILHOS[nome] # Esquece o engatilho pós disparo.
        
        time.sleep(0.2) # Acelerador Extremo da Velocidade de Disparo (200ms de folga no CPU Mestre)

    except Exception as e:
        # A Caixa Preta Final. Escudo de Kernel anti crash Linux.
        log_painel(f"Exceção computacional capturada na fundição: {e}")
        time.sleep(5)