# =========================================================================================
# FORJA NEURAL MILION V2.0 (TREINAMENTO M5 MULTI-ATIVOS)
# =========================================================================================
import pandas as pd
import pandas_ta as ta
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import joblib
import time
import warnings

# Suprime avisos de fragmentação do Pandas
warnings.filterwarnings("ignore") 

# Caminhos absolutos do teu Ubuntu
CAMINHO_BASE = "/home/vianasc/BotForex/base_milion_treino.parquet"
CAMINHO_EXPORTACAO = "/home/vianasc/BotForex/milion.pkl"

def engenharia_de_sensores(df_ativo):
    """
    Função isolada: Calcula os indicadores apenas DENTRO do mesmo ativo.
    Evita que o fechamento do XAUUSD suje o cálculo de Média Móvel do EURUSD.
    """
    # 1. Cálculos de Análise Técnica (Obrigatório ordenar por data para as médias funcionarem)
    df_ativo = df_ativo.sort_values(by="Date_Time")
    
    df_ativo.ta.ema(length=20, append=True)
    df_ativo.ta.atr(length=14, append=True)

    # 2. Geometria de Price Action (A exata matemática do Sentinela ao vivo)
    df_ativo['Tamanho_Vela'] = np.maximum(df_ativo['High'] - df_ativo['Low'], 0.00001)
    df_ativo['Distancia_EMA20'] = (df_ativo['Close'] - df_ativo['EMA_20']) / df_ativo['ATRr_14']
    df_ativo['Inclinacao_EMA20'] = df_ativo['EMA_20'].diff(3)
    
    df_ativo['Corpo_Pct'] = abs(df_ativo['Close'] - df_ativo['Open']) / df_ativo['Tamanho_Vela']
    max_open_close = df_ativo[['Open', 'Close']].max(axis=1)
    min_open_close = df_ativo[['Open', 'Close']].min(axis=1)
    
    df_ativo['Pavio_Sup_Pct'] = (df_ativo['High'] - max_open_close) / df_ativo['Tamanho_Vela']
    df_ativo['Pavio_Inf_Pct'] = (min_open_close - df_ativo['Low']) / df_ativo['Tamanho_Vela']
    df_ativo['Compressao'] = df_ativo['Tamanho_Vela'] / df_ativo['ATRr_14']

    # 3. Anomalias de Volume do Ativo
    df_ativo['Media_Vol'] = np.maximum(df_ativo['Volume'].rolling(20).mean(), 1)
    df_ativo['Anomalia_Volume'] = df_ativo['Volume'] / df_ativo['Media_Vol']

    # 4. Gatilhos Binários (Flags de IA)
    df_ativo['PA_Exaustao'] = np.where((df_ativo[['Pavio_Sup_Pct', 'Pavio_Inf_Pct']].max(axis=1) > 0.6) & (df_ativo['Anomalia_Volume'] > 1.2), 1, 0)
    df_ativo['PA_Rompimento'] = np.where((df_ativo['Corpo_Pct'] > 0.7) & (df_ativo['Anomalia_Volume'] > 1.0), 1, 0)
    df_ativo['PA_Compressao'] = np.where(df_ativo['Compressao'] < 0.5, 1, 0)
    df_ativo['PA_Esticado_EMA'] = np.where(abs(df_ativo['Distancia_EMA20']) > 2.0, 1, 0)

    # 5. Criação do "Futuro" (O Gabarito para a IA aprender)
    PERIODO_FUTURO = 3 # A IA vai olhar 3 velas de M5 para frente (15 minutos)
    df_ativo['Preco_Futuro'] = df_ativo['Close'].shift(-PERIODO_FUTURO)
    
    # Se o preço no futuro for MAIOR que a MÁXIMA de hoje = É Compra (1)
    # Se o preço no futuro for MENOR que a MÍNIMA de hoje = É Venda (0)
    # Lateralidade ou indefinição = Lixo (2)
    df_ativo['Sinal_Alvo'] = np.where(df_ativo['Preco_Futuro'] > df_ativo['High'], 1, 
                             np.where(df_ativo['Preco_Futuro'] < df_ativo['Low'], 0, 2))

    return df_ativo

def forjar_cerebro():
    print("[ANAKIN] Iniciando treinamento de Machine Learning. Lendo Base Mestre...")
    inicio = time.time()

    try:
        df = pd.read_parquet(CAMINHO_BASE)
        print(f"[OK] Base carregada na RAM: {len(df)} velas brutas.")
    except Exception as e:
        print(f"[ERRO FATAL] Falha ao ler a base Parquet: {e}")
        return

    print("[SISTEMA] Processando Geometria de Price Action (Isolando Ativos)...")
    # Aplica os cálculos sem misturar os ativos
    df = df.groupby('Ativo', group_keys=False).apply(engenharia_de_sensores)

    print("[SISTEMA] Limpando dados corrompidos (Nan)...")
    df.dropna(inplace=True)
    
    # Exclui a classe 2 (Lateralidade). Queremos que o bot seja Sniper Direcional.
    df = df[df['Sinal_Alvo'] != 2] 

    # As exatas 11 colunas matemáticas que o bot Sentinela usa no terminal
    colunas_sensores = [
        'Distancia_EMA20', 'Inclinacao_EMA20', 'Corpo_Pct', 'Pavio_Sup_Pct', 
        'Pavio_Inf_Pct', 'Compressao', 'Anomalia_Volume', 'PA_Exaustao', 
        'PA_Rompimento', 'PA_Compressao', 'PA_Esticado_EMA'
    ]

    X = df[colunas_sensores]
    y = df['Sinal_Alvo']

    print(f"[SISTEMA] Amostras finais prontas para a IA: {len(X)} padrões táticos encontrados.")
    print("[SISTEMA] Dividindo a base (80% Estudo / 20% Prova Final)...")
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)

    print("[SISTEMA] Ignição no motor Random Forest. Extraindo máximo de CPU...")
    # n_jobs=-1 puxa todas as threads do teu processador para treinar rápido
    modelo_milion = RandomForestClassifier(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1)
    
    # Treinamento bruto
    modelo_milion.fit(X_train, y_train)

    print("\n[SISTEMA] Aplicando Prova Final na IA...")
    predicoes = modelo_milion.predict(X_test)
    precisao = accuracy_score(y_test, predicoes)

    print("\n=======================================================")
    print(f"DIAGNÓSTICO DA IA (AMBIENTE M5 MULTI-ATIVOS)")
    print(f"TAXA DE ACERTO GLOBAL: {precisao * 100:.2f}%")
    print("=======================================================\n")
    print(classification_report(y_test, predicoes, target_names=['VENDA (0)', 'COMPRA (1)']))

    # Exporta o arquivo final
    print(f"\n[SISTEMA] Empacotando cérebro em formato binário PKL...")
    joblib.dump(modelo_milion, CAMINHO_EXPORTACAO)
    
    fim = time.time()
    print(f"[SUCESSO ABSOLUTO] Cérebro forjado: {CAMINHO_EXPORTACAO}")
    print(f"Tempo total de treinamento: {fim - inicio:.2f}s")

if __name__ == "__main__":
    forjar_cerebro()