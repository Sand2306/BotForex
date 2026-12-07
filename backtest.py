# =========================================================================================
# SCANNER DE DIAGNÓSTICO TOTAL - STAGE 5 (SEM LIMITADORES + P&L TRACKER)
# ARQUITETURA: ANAKIN SKYWALKER / SANDERSON CLAYTON (AMBIENTE LOCAL)
# =========================================================================================
import pandas as pd
import pandas_ta_classic as ta
import requests
import warnings
import numpy as np
from datetime import datetime
import joblib
import urllib3
import ssl
from tqdm import tqdm
import xgboost
import os
import concurrent.futures

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try: 
    ssl._create_default_https_context = ssl._create_unverified_context
except AttributeError: pass
warnings.filterwarnings("ignore")

# =========================================================================================
# CREDENCIAIS E MAPA DE ATIVOS COMPLETO (COM TP E SL)
# =========================================================================================
META_TOKEN = "eyJhbGciOiJSUzUxMiIsInR5cCI6IkpXVCJ9.eyJfaWQiOiI1ZWZjNGZiNmQ4NDI2YTZiYmUzNmMwNjlmY2M0YTQ0MSIsImFjY2Vzc1J1bGVzIjpbeyJpZCI6InRyYWRpbmctYWNjb3VudC1tYW5hZ2VtZW50LWFwaSIsIm1ldGhvZHMiOlsidHJhZGluZy1hY2NvdW50LW1hbmFnZW1lbnQtYXBpOnJlc3Q6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiXSwicmVzb3VyY2VzIjpbImFjY291bnQ6JFVTRVJfSUQkOjgyZTYzZWQ2LWUwMTAtNDU2Yy1iZjhjLWQ3ZTg1MGRhNDU5ZCJdfSx7ImlkIjoibWV0YWFwaS1yZXN0LWFwaSIsIm1ldGhvZHMiOlsibWV0YWFwaS1hcGk6cmVzdDpwdWJsaWM6KjoqIl0sInJvbGVzIjpbInJlYWRlciIsIndyaXRlciJdLCJyZXNvdXJjZXMiOlsiYWNjb3VudDokVVNFUl9JRCQ6ODJlNjNlZDYtZTAxMC00NTZjLWJmOGMtZDdlODUwZGE0NTlkIl19LHsiaWQiOiJtZXRhYXBpLXJwYy1hcGkiLCJtZXRob2RzIjpbIm1ldGFhcGktYXBpOndzOnB1YmxpYzoqOioiXSwicm9sZXMiOlsicmVhZGVyIiwid3JpdGVyIl0sInJlc291cmNlcyI6WyJhY2NvdW50OiRVU0VSX0lEJDo4MmU2M2VkNi1lMDEwLTQ1NmMtYmY4Yy1kN2U4NTBkYTQ1OWQiXX0seyJpZCI6Im1ldGFhcGktcmVhbC10aW1lLXN0cmVhbWluZy1hcGkiLCJtZXRob2RzIjpbIm1ldGFhcGktYXBpOndzOnB1YmxpYzoqOioiXSwicm9sZXMiOlsicmVhZGVyIiwid3JpdGVyIl0sInJlc291cmNlcyI6WyJhY2NvdW50OiRVU0VSX0lEJDo4MmU2M2VkNi1lMDEwLTQ1NmMtYmY4Yy1kN2U4NTBkYTQ1OWQiXX0seyJpZCI6Im1ldGFzdGF0cy1hcGkiLCJtZXRob2RzIjpbIm1ldGFzdGF0cy1hcGk6cmVzdDpwdWJsaWM6KjoqIl0sInJvbGVzIjpbInJlYWRlciJdLCJyZXNvdXJjZXMiOlsiYWNjb3VudDokVVNFUl9JRCQ6ODJlNjNlZDYtZTAxMC00NTZjLWJmOGMtZDdlODUwZGE0NTlkIl19LHsiaWQiOiJyaXNrLW1hbmFnZW1lbnQtYXBpIiwibWV0aG9kcyI6WyJyaXNrLW1hbmFnZW1lbnQtYXBpOnJlc3Q6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiXSwicmVzb3VyY2VzIjpbImFjY291bnQ6JFVTRVJfSUQkOjgyZTYzZWQ2LWUwMTAtNDU2Yy1iZjhjLWQ3ZTg1MGRhNDU5ZCJdfV0sImlnbm9yZVJhdGVMaW1pdHMiOmZhbHNlLCJ0b2tlbklkIjoiMjAyMTAyMTMiLCJpbXBlcnNvbmF0ZWQiOmZhbHNlLCJyZWFsVXNlcklkIjoiNWVmYzRmYjZkODQyNmE2YmJlMzZjMDY5ZmNjNGE0NDEiLCJpYXQiOjE3NzUxMzg4MzN9.QPR1WfUgGFraQnngiJH13ng4Cr_Vc0eBb32mBxjCtFckWp7gV3kHDUYvkjuoNEdxXyjKf8FHvC5vbpglmLpIlI2yxgXbDW8tBYPcrzfRMFVakwy0sEyAVAB-c7DADFUdA_vk8p4k1UxYXsWyyRRPWyBAwG-6yXo3r9DT3ou4p1Daz6ytF1vWUsJ64X2wbW3C3PnMxrXHtFXZ41VtCKKlM9nP6rYv0vZbIIAUTNqOUWwwkctj3AgSuQKCh11u4vKc40sG1DLORyGXkE5brc8Orl7cDhZe1eQ62MIxGsdu29ZiANYM_LkJpWg_qFAL0WPGn5__sFcnjbxhtDBEnAPybgn-QNqmiNlCYWJBsuWx5PS9joZnsPq_fxQpEN6xIY1xY-a1yh26DAD_5Vo9rIOacxMD7txhnsQGy_ysBqeofNLprUPKiazucwyEqwRL23S0UolnxBLroRUcjT1AGCr0PC4_0JGOhngPTWc8Pi5l8IhHJmnaylrJSyCoXC4ReiqPsAkUji43KPAZixWEFc-rnxqRJO38vWUo0L4_qOskG3Zwd0bmm50PjBne_zW7JGEaVt09zSmfSgJJQFCsfCajsP8IldPTvdVRFLx1q-eG2cLGLYBLZeWl31UdL4gRU1QXwWz0ArixWzyLdjduXNiLTkdpYbUmfYUMG9aaBs6qx2Y"
ACCOUNT_ID = "82e63ed6-e010-456c-bf8c-d7e850da459d"

CONFIG_ESTUDO = {
    'AUDCAD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'AUDCHF': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'AUDDKK': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 'AUDJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'AUDMXN': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'AUDNOK': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'AUDNZD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'AUDSEK': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 1.5}, 
    'AUDSGD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 3.0}, 'AUDTRY': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'AUDUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'AUDZAR': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'BA': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'BCHUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'BNBUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'BTCAUD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 3.0}, 
    'BTCCNH': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 7.0}, 'BTCJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'BTCTHB': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'BTCUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'BTCXAG': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'BTCXAU': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'CADCHF': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'CADJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'CADTRY': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'CHFDKK': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 
    'CHFJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'CHFNOK': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'CHFSEK': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'CHFSGD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 7.0}, 
    'CHFTRY': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'CHFZAR': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'DE30': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'DKKJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 
    'DXY': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'ETHUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'EURAUD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'EURCAD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'EURCHF': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'EURJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'EURMXN': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 'EURNOK': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'EURNZD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'EURPLN': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'EURSEK': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'EURSGD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 3.0}, 
    'EURTRY': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 7.0}, 'EURUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'EURZAR': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'FR40': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'GBPAUD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'GBPCAD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'GBPCHF': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'GBPDKK': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 
    'GBPJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'GBPNZD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'GBPSEK': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'GBPSGD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 3.0}, 
    'GBPTRY': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'GBPUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'GBPZAR': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'HK50': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'HKDJPY': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 'JP225': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'LTCUSD': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'MBTUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'MXNJPY': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'NOKDKK': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'NOKJPY': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'NZDJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'NZDMXN': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 'NZDSEK': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'NZDUSD': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'NZDZAR': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'SEKJPY': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'SGDJPY': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 3.0}, 
    'SOLUSD': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 'STOXX50': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'TRYJPY': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 1.5}, 'UK100': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'UKOIL': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'US30': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'US500': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'USDBND': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 
    'USDCAD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'USDCHF': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'USDCNH': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 5.0}, 'USDCNY': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'USDDKK': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 'USDHKD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'USDHUF': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'USDMXN': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'USDNOK': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'USDPLN': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'USDSEK': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'USDSGD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 4.0}, 
    'USDTWD': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 'USDZAR': {'Fibo': 0.618, 'SL_ATR': 0.1, 'TP_ATR': 10.0}, 
    'USOIL': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'USTEC': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'XAGAUD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'XAGEUR': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'XAGGBP': {'Fibo': 0.5, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'XAGUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'XALUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'XAUAUD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 
    'XAUEUR': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 'XAUGBP': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 
    'XAUUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 'XCUUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'XNGUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.5}, 'XPBUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'XPDUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'XPTUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 
    'XRPUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}, 'XZNUSD': {'Fibo': 0.786, 'SL_ATR': 0.1, 'TP_ATR': 2.0}
}
ATIVOS_BASE = list(CONFIG_ESTUDO.keys())

def calibrar_injecao():
    regioes = ['new-york', 'london', 'singapore', 'vint-hill', 'frankfurt']
    for r in regioes:
        url = f"https://mt-client-api-v1.{r}.agiliumtrade.ai/users/current/accounts/{ACCOUNT_ID}/account-information"
        try:
            res = requests.get(url, headers={"auth-token": META_TOKEN}, timeout=3, verify=False)
            if res.status_code == 200: return f"https://mt-market-data-client-api-v1.{r}.agiliumtrade.ai"
        except: pass
    return None

URL_MARKET = calibrar_injecao()

def obter_velas(simbolo, limite=600):
    if not URL_MARKET: return None
    url = f"{URL_MARKET}/users/current/accounts/{ACCOUNT_ID}/historical-market-data/symbols/{simbolo}/timeframes/5m/candles?limit={limite}"
    try:
        res = requests.get(url, headers={"auth-token": META_TOKEN}, timeout=10, verify=False)
        if res.status_code == 200:
            dados = res.json()
            if not dados: return None
            linhas = [{'Date': pd.to_datetime(v['brokerTime']), 'Open': v['open'], 'High': v['high'], 'Low': v['low'], 'Close': v['close'], 'Volume': v['tickVolume']} for v in dados]
            df = pd.DataFrame(linhas)
            df.set_index('Date', inplace=True)
            df.sort_index(ascending=True, inplace=True)
            return df
    except: pass
    return None

def processar_ativo(ativo, modelo, idx_compra, idx_venda):
    df = obter_velas(ativo)
    if df is None or len(df) < 50: return 0, 0, 0
        
    df.ta.ema(length=20, append=True)
    df.ta.atr(length=14, append=True)
    
    df['Tamanho_Vela'] = df['High'] - df['Low']
    df['Tamanho_Vela'] = np.where(df['Tamanho_Vela'] == 0, 0.00001, df['Tamanho_Vela']) 
    df['Distancia_EMA20'] = (df['Close'] - df['EMA_20']) / df['ATRr_14']
    df['Inclinacao_EMA20'] = df['EMA_20'].diff(3)
    df['Corpo_Pct'] = abs(df['Close'] - df['Open']) / df['Tamanho_Vela']
    df['Pavio_Sup_Pct'] = (df['High'] - df[['Open', 'Close']].max(axis=1)) / df['Tamanho_Vela']
    df['Pavio_Inf_Pct'] = (df[['Open', 'Close']].min(axis=1) - df['Low']) / df['Tamanho_Vela']
    df['Compressao'] = df['Tamanho_Vela'] / df['ATRr_14']
    df['Media_Vol'] = np.maximum(df['Volume'].rolling(20).mean(), 1)
    df['Anomalia_Volume'] = df['Volume'] / df['Media_Vol']
    
    df['PA_Exaustao'] = np.where((df[['Pavio_Sup_Pct', 'Pavio_Inf_Pct']].max(axis=1) > 0.6) & (df['Anomalia_Volume'] > 1.2), 1, 0)
    df['PA_Rompimento'] = np.where((df['Corpo_Pct'] > 0.7) & (df['Anomalia_Volume'] > 1.0), 1, 0)
    df['PA_Compressao'] = np.where(df['Compressao'] < 0.5, 1, 0)
    df['PA_Esticado_EMA'] = np.where(abs(df['Distancia_EMA20']) > 2.0, 1, 0)
    
    df.dropna(inplace=True)
    colunas_sensores = ['Distancia_EMA20', 'Inclinacao_EMA20', 'Corpo_Pct', 'Pavio_Sup_Pct', 'Pavio_Inf_Pct', 'Compressao', 'Anomalia_Volume', 'PA_Exaustao', 'PA_Rompimento', 'PA_Compressao', 'PA_Esticado_EMA']
    
    fibo_padrao = CONFIG_ESTUDO[ativo]['Fibo']
    sl_atr = CONFIG_ESTUDO[ativo]['SL_ATR']
    tp_atr = CONFIG_ESTUDO[ativo]['TP_ATR']

    entradas = 0
    wins = 0
    losses = 0

    # Percorre o gráfico simulando vela a vela
    for i in range(len(df) - 1): 
        vela_atual = df.iloc[[i]]
        
        # O RAIO-X ABSOLUTO: Lê a probabilidade e ignora a classe 0 (Ficar de fora)
        matriz_prob = modelo.predict_proba(vela_atual[colunas_sensores])[0]
        prob_compra = matriz_prob[idx_compra] if idx_compra is not None else 0
        prob_venda = matriz_prob[idx_venda] if idx_venda is not None else 0
        
        # Força bruta: A direção que tiver mais chance vence, mesmo que seja apenas 1% contra 0.5%
        direcao = "COMPRA" if prob_compra > prob_venda else "VENDA"
            
        preco_high = float(vela_atual['High'].iloc[0])
        preco_low = float(vela_atual['Low'].iloc[0])
        atr = float(vela_atual['ATRr_14'].iloc[0])
        tamanho_vela = preco_high - preco_low
        
        # Matemática de Risco
        if direcao == "COMPRA":
            fibo = preco_high - (tamanho_vela * fibo_padrao)
            take_profit = fibo + (atr * tp_atr)
            stop_loss = fibo - (atr * sl_atr)
        else:
            fibo = preco_low + (tamanho_vela * fibo_padrao)
            take_profit = fibo - (atr * tp_atr)
            stop_loss = fibo + (atr * sl_atr)
        
        # Vê se a próxima vela bateu no Fibo (Gatilho)
        vela_seguinte = df.iloc[i+1]
        pegou_fibo = False
        if direcao == "COMPRA" and vela_seguinte['Low'] <= fibo: pegou_fibo = True
        if direcao == "VENDA" and vela_seguinte['High'] >= fibo: pegou_fibo = True
        
        if pegou_fibo:
            entradas += 1
            # Se entrou, viaja para o futuro pra ver se deu Win ou Loss primeiro
            resultado_trade = "ABERTO (Não fechou em 48h)"
            for j in range(i+1, len(df)):
                vela_futura = df.iloc[j]
                
                if direcao == "COMPRA":
                    if vela_futura['Low'] <= stop_loss:
                        losses += 1
                        break
                    elif vela_futura['High'] >= take_profit:
                        wins += 1
                        break
                elif direcao == "VENDA":
                    if vela_futura['High'] >= stop_loss:
                        losses += 1
                        break
                    elif vela_futura['Low'] <= take_profit:
                        wins += 1
                        break

    return entradas, wins, losses

def rodar_scanner():
    print("\n" + "=" * 65)
    print(f"[ANAKIN] INICIANDO STAGE 5: DINAMÔMETRO ABSOLUTO (SEM LIMITADORES)")
    
    nucleos_cpu = os.cpu_count() or 2
    bicos_injetores = min(nucleos_cpu * 8, 60)
    
    print(f"-> AVISO DE MECÂNICO: A IA VAI ATIRAR EM TODAS AS VELAS POSSÍVEIS.")
    print(f"-> Hardware Detectado: {nucleos_cpu} Núcleos | Conexões: {bicos_injetores}")
    print("=" * 65 + "\n")
    
    try:
        modelo = joblib.load("/home/vianasc/BotForex/SIMULADOR/milion.pkl") 
        classes_modelo = [float(c) for c in modelo.classes_]
        idx_compra = classes_modelo.index(1.0) if 1.0 in classes_modelo else None
        idx_venda = classes_modelo.index(2.0) if 2.0 in classes_modelo else None
    except Exception as e:
        print(f"ERRO: Não achou o milion.pkl -> {e}")
        return

    total_entradas_global = 0
    total_wins_global = 0
    total_losses_global = 0

    with concurrent.futures.ThreadPoolExecutor(max_workers=bicos_injetores) as executor:
        futuros = {executor.submit(processar_ativo, ativo, modelo, idx_compra, idx_venda): ativo for ativo in ATIVOS_BASE}
        
        for futuro in tqdm(concurrent.futures.as_completed(futuros), total=len(ATIVOS_BASE), desc="[CÁLCULO DE P&L]"):
            ativo = futuros[futuro]
            try: 
                ent, win, loss = futuro.result()
                total_entradas_global += ent
                total_wins_global += win
                total_losses_global += loss
            except Exception: continue

    print("\n" + "=" * 65)
    print("PLACAR GERAL DE PERFORMANCE BRUTA (Últimas 48h / 123 Ativos)")
    print("=" * 65)
    print(f"🎯 Total de Gatilhos Acionados no Fibo : {total_entradas_global}")
    print(f"✅ Total de Operações Vencedoras (TP)  : {total_wins_global}")
    print(f"❌ Total de Operações Perdedoras (SL)  : {total_losses_global}")
    print(f"⏳ Operações ainda Abertas no Gráfico  : {total_entradas_global - (total_wins_global + total_losses_global)}")
    
    if total_wins_global + total_losses_global > 0:
        winrate = (total_wins_global / (total_wins_global + total_losses_global)) * 100
        print(f"📊 Taxa de Acerto Real (Win Rate)      : {winrate:.2f}%")
        
    print("-" * 65)

if __name__ == "__main__":
    rodar_scanner()