# =========================================================================================
# FORJA DO MOTOR PREDITIVO MILION (XGBOOST) - ARQUITETURA SMC 1:3
# ARQUITETURA: ANAKIN SKYWALKER
# =========================================================================================

!pip install pandas_ta xgboost pyarrow scikit-learn

import pandas as pd
import pandas_ta as ta
import numpy as np
import glob
from xgboost import XGBClassifier
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

print("Iniciando a montagem do motor Milion SMC...")

# 1. SUCÇÃO DO COMBUSTÍVEL (DADOS PARQUET)
arquivos = glob.glob("*.parquet")
if len(arquivos) == 0:
    print("ERRO: Nenhum ficheiro .parquet encontrado na bancada do Colab!")
else:
    lista_df = []
    for arq in arquivos:
        try:
            df = pd.read_parquet(arq)
            df.sort_index(ascending=True, inplace=True)
            lista_df.append(df)
        except Exception as e:
            print(f"Falha ao ler {arq}: {e}")
    
    df_mestre = pd.concat(lista_df)
    print(f"Tanque cheio: {len(df_mestre)} velas carregadas. Ligando sensores...")

    # 2. INJEÇÃO DOS SENSORES
    df_mestre.ta.ema(length=20, append=True)
    df_mestre.ta.atr(length=14, append=True)
    
    df_mestre['Tamanho_Vela'] = np.where((df_mestre['High'] - df_mestre['Low']) == 0, 0.00001, df_mestre['High'] - df_mestre['Low'])
    df_mestre['Distancia_EMA20'] = (df_mestre['Close'] - df_mestre['EMA_20']) / df_mestre['ATRr_14']
    df_mestre['Inclinacao_EMA20'] = df_mestre['EMA_20'].diff(3)
    df_mestre['Corpo_Pct'] = abs(df_mestre['Close'] - df_mestre['Open']) / df_mestre['Tamanho_Vela']
    df_mestre['Pavio_Sup_Pct'] = (df_mestre['High'] - df_mestre[['Open', 'Close']].max(axis=1)) / df_mestre['Tamanho_Vela']
    df_mestre['Pavio_Inf_Pct'] = (df_mestre[['Open', 'Close']].min(axis=1) - df_mestre['Low']) / df_mestre['Tamanho_Vela']
    df_mestre['Compressao'] = df_mestre['Tamanho_Vela'] / df_mestre['ATRr_14']
    
    df_mestre['Media_Vol'] = np.maximum(df_mestre['Volume'].rolling(20).mean(), 1)
    df_mestre['Anomalia_Volume'] = df_mestre['Volume'] / df_mestre['Media_Vol']
    
    df_mestre['PA_Exaustao'] = np.where((df_mestre[['Pavio_Sup_Pct', 'Pavio_Inf_Pct']].max(axis=1) > 0.6) & (df_mestre['Anomalia_Volume'] > 1.2), 1, 0)
    df_mestre['PA_Rompimento'] = np.where((df_mestre['Corpo_Pct'] > 0.7) & (df_mestre['Anomalia_Volume'] > 1.0), 1, 0)
    df_mestre['PA_Compressao'] = np.where(df_mestre['Compressao'] < 0.5, 1, 0)
    df_mestre['PA_Esticado_EMA'] = np.where(abs(df_mestre['Distancia_EMA20']) > 2.0, 1, 0)
    
    # 3. SIMULADOR DE RISCO SMC (1 ATR vs 3 ATR)
    print("Mapeando vitórias e derrotas com a Régua SMC 1:3...")
    
    df_mestre['Futuro_Maximo'] = df_mestre['High'].rolling(20).max().shift(-20)
    df_mestre['Futuro_Minimo'] = df_mestre['Low'].rolling(20).min().shift(-20)
    
    df_mestre['Alvo_Compra_SMC'] = df_mestre['Close'] + (df_mestre['ATRr_14'] * 3.0)
    df_mestre['Stop_Compra_SMC'] = df_mestre['Close'] - (df_mestre['ATRr_14'] * 1.0)
    
    df_mestre['Alvo_Venda_SMC'] = df_mestre['Close'] - (df_mestre['ATRr_14'] * 3.0)
    df_mestre['Stop_Venda_SMC'] = df_mestre['Close'] + (df_mestre['ATRr_14'] * 1.0)
    
    condicao_vitoria_compra = (df_mestre['Futuro_Maximo'] >= df_mestre['Alvo_Compra_SMC']) & (df_mestre['Futuro_Minimo'] > df_mestre['Stop_Compra_SMC'])
    condicao_vitoria_venda = (df_mestre['Futuro_Minimo'] <= df_mestre['Alvo_Venda_SMC']) & (df_mestre['Futuro_Maximo'] < df_mestre['Stop_Venda_SMC'])
    
    df_mestre['Alvo_IA'] = np.where(condicao_vitoria_compra, 1, np.where(condicao_vitoria_venda, 0, np.nan))
    
    df_mestre.dropna(subset=['Alvo_IA'], inplace=True)
    df_mestre.dropna(inplace=True)
    
    print(f"Base lapidada: {len(df_mestre)} cenários de vitória perfeita encontrados. Iniciando IA...")

    # 4. TREINAMENTO DA REDE NEURAL (XGBOOST)
    sensores = ['Distancia_EMA20', 'Inclinacao_EMA20', 'Corpo_Pct', 'Pavio_Sup_Pct', 'Pavio_Inf_Pct', 'Compressao', 'Anomalia_Volume', 'PA_Exaustao', 'PA_Rompimento', 'PA_Compressao', 'PA_Esticado_EMA']
    
    X = df_mestre[sensores]
    y = df_mestre['Alvo_IA']
    
    X_treino, X_teste, y_treino, y_teste = train_test_split(X, y, test_size=0.2, random_state=42)
    
    motor_xgb = XGBClassifier(
        n_estimators=300,
        learning_rate=0.05,
        max_depth=6,
        random_state=42,
        n_jobs=-1
    )
    
    motor_xgb.fit(X_treino, y_treino)
    
    # 5. TESTE NO DINAMÓMETRO E EXPORTAÇÃO
    previsoes = motor_xgb.predict(X_teste)
    precisao = accuracy_score(y_teste, previsoes)
    
    print("\n=============================================")
    print(f"TREINAMENTO CONCLUÍDO! Precisão base: {precisao * 100:.2f}%")
    print("=============================================\n")
    
    joblib.dump(motor_xgb, "milion.pkl")
    print("Ficheiro 'milion.pkl' gerado com sucesso!")