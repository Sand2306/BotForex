import pandas as pd # Importa o motor matricial
import pandas_ta as ta # Importa a biblioteca de sensores matemáticos
import numpy as np # Importa precisão vetorial
import os # Integração de diretórios
import joblib # Módulo para carregar a ECU .pkl forjada no Google

PASTA_ATIVOS = "/home/vianasc/BotForex/TOP 304" # Garagem dos ativos
CAPITAL_INICIAL = 1000.00 # Banca de teste (Dólares)
RISCO_POR_TRADE = 10.00 # Gerenciamento de Risco: Arrisca apenas $10 por entrada

def ler_csv_mt5(caminho_arquivo): # Motor rápido de admissão
    try: df = pd.read_csv(caminho_arquivo, sep=None, engine='python', encoding='utf-16') 
    except: df = pd.read_csv(caminho_arquivo, sep=None, engine='python', encoding='utf-8') 
    if df.empty or len(df.columns) < 7: return None 
    
    datas_limpas = df.iloc[:, 0].astype(str).str.replace('.', '-')
    if df.iloc[:, 1].astype(str).str.contains(':').any(): datas_limpas += ' ' + df.iloc[:, 1].astype(str) 
    df['Date'] = pd.to_datetime(datas_limpas, errors='coerce') 
    
    df['Open'] = pd.to_numeric(df.iloc[:, 2], errors='coerce') 
    df['High'] = pd.to_numeric(df.iloc[:, 3], errors='coerce') 
    df['Low'] = pd.to_numeric(df.iloc[:, 4], errors='coerce') 
    df['Close'] = pd.to_numeric(df.iloc[:, 5], errors='coerce') 
    df['Volume'] = pd.to_numeric(df.iloc[:, 6], errors='coerce').fillna(1).replace(0, 1) 
    
    df.dropna(subset=['Date', 'Close'], inplace=True) 
    df.set_index('Date', inplace=True) 
    df.sort_index(ascending=True, inplace=True) 
    df = df[~df.index.duplicated(keep='first')] 
    return df

def simular_pista_backtest(): # O Dinamômetro Financeiro
    print("--- LIGANDO O SIMULADOR DE PISTA FINANCEIRO (BACKTEST) ---")
    
    caminho_ecu = os.path.join(PASTA_ATIVOS, "milion.pkl")
    if not os.path.exists(caminho_ecu): # Trava se a peça não estiver na bancada
        print("❌ FALHA: ECU não encontrada. Você baixou o 'milion.pkl' do Google Colab para a pasta TOP 304?")
        return
        
    print("🧠 Carregando a Inteligência Artificial na RAM...")
    modelo_ia = joblib.load(caminho_ecu) # Solda o cérebro da IA no script
    
    arquivos_csv = [f for f in os.listdir(PASTA_ATIVOS) if f.lower().endswith('.csv') and f not in ['dados_treino.csv', 'ranking_real_5anos.csv']]
    
    # Ordem exata dos sensores usados no Colab para evitar rejeição
    colunas_sensores = [ 
        'Distancia_EMA20', 'Inclinacao_EMA20', 'Corpo_Pct', 'Pavio_Sup_Pct', 'Pavio_Inf_Pct', 
        'Compressao', 'Anomalia_Volume', 'PA_Exaustao', 'PA_Rompimento', 'PA_Compressao', 'PA_Esticado_EMA' 
    ]

    saldo_total = CAPITAL_INICIAL
    total_wins = 0
    total_losses = 0
    
    print(f"💰 Capital Inicial da Banca Virtual: ${CAPITAL_INICIAL:.2f}")
    print("🚦 Abrindo os portões. Iniciando trades no histórico...\n")
    
    # LIMITADOR: Roda apenas os 10 primeiros ativos para o teste ser ágil. Para testar tudo, remova o "[:10]"
    for arquivo in arquivos_csv[:10]:
        caminho_completo = os.path.join(PASTA_ATIVOS, arquivo)
        df = ler_csv_mt5(caminho_completo)
        if df is None: continue
        
        # Injeta matemática a frio (sem alvo futuro) apenas para a IA ler o cenário
        df.ta.ema(length=20, append=True) 
        df.ta.atr(length=14, append=True) 
        df['Tamanho_Vela'] = df['High'] - df['Low'] 
        df['Tamanho_Vela'] = df['Tamanho_Vela'].replace(0, 0.00001) 
        df['Distancia_EMA20'] = (df['Close'] - df['EMA_20']) / df['ATRr_14'] 
        df['Inclinacao_EMA20'] = df['EMA_20'].diff(3) 
        df['Corpo_Pct'] = abs(df['Close'] - df['Open']) / df['Tamanho_Vela'] 
        df['Pavio_Sup_Pct'] = (df['High'] - df[['Open', 'Close']].max(axis=1)) / df['Tamanho_Vela'] 
        df['Pavio_Inf_Pct'] = (df[['Open', 'Close']].min(axis=1) - df['Low']) / df['Tamanho_Vela'] 
        df['Compressao'] = df['Tamanho_Vela'] / df['ATRr_14'] 
        df['Media_Vol'] = df['Volume'].rolling(20).mean().replace(0, 1) 
        df['Anomalia_Volume'] = df['Volume'] / df['Media_Vol'] 
        
        # Sensores Milion Pro
        df['PA_Exaustao'] = np.where((df[['Pavio_Sup_Pct', 'Pavio_Inf_Pct']].max(axis=1) > 0.6) & (df['Anomalia_Volume'] > 1.2), 1, 0)
        df['PA_Rompimento'] = np.where((df['Corpo_Pct'] > 0.7) & (df['Anomalia_Volume'] > 1.0), 1, 0)
        df['PA_Compressao'] = np.where(df['Compressao'] < 0.5, 1, 0)
        df['PA_Esticado_EMA'] = np.where(abs(df['Distancia_EMA20']) > 2.0, 1, 0)
        
        df.dropna(inplace=True)
        X = df[colunas_sensores]
        
        # A IA escaneia o gráfico e cospe as ordens de trade (0, 1 ou 2)
        df['Sinal_IA'] = modelo_ia.predict(X)
        
        entradas = df[df['Sinal_IA'] != 2.0].copy() # Filtra apenas as velas onde a IA mandou atirar
        wins_ativo, loss_ativo = 0, 0
        
        # Dinamômetro Financeiro: Calcula o resultado de cada tiro
        for i, row in entradas.iterrows():
            idx_entrada = df.index.get_loc(i)
            if idx_entrada + 10 >= len(df): break # Ignora o limite do futuro
            
            max_futura = df['High'].iloc[idx_entrada+1 : idx_entrada+11].max()
            min_futura = df['Low'].iloc[idx_entrada+1 : idx_entrada+11].min()
            
            if row['Sinal_IA'] == 1.0: # Regra se a IA mandar Comprar
                alvo = row['Close'] + (row['ATRr_14'] * 1.5)
                stop = row['Close'] - (row['ATRr_14'] * 1.0)
                if max_futura >= alvo and min_futura > stop:
                    saldo_total += (RISCO_POR_TRADE * 1.5); wins_ativo += 1 # Gain
                else:
                    saldo_total -= RISCO_POR_TRADE; loss_ativo += 1 # Loss
                    
            elif row['Sinal_IA'] == 0.0: # Regra se a IA mandar Vender
                alvo = row['Close'] - (row['ATRr_14'] * 1.5)
                stop = row['Close'] + (row['ATRr_14'] * 1.0)
                if min_futura <= alvo and max_futura < stop:
                    saldo_total += (RISCO_POR_TRADE * 1.5); wins_ativo += 1 # Gain
                else:
                    saldo_total -= RISCO_POR_TRADE; loss_ativo += 1 # Loss

        total_wins += wins_ativo
        total_losses += loss_ativo
        print(f"  ↳ {arquivo} -> Tiros: {wins_ativo+loss_ativo} | Acertos: {wins_ativo} | Erros: {loss_ativo}")

    print("\n📊 --- LAUDO FINAL DA PISTA (FINANCEIRO) ---")
    print(f"Total de Operações Executadas: {total_wins + total_losses}")
    print(f"Vitórias (Take Profit bateu): {total_wins}")
    print(f"Derrotas (Stop Loss bateu): {total_losses}")
    
    if (total_wins + total_losses) > 0:
        win_rate = (total_wins / (total_wins + total_losses)) * 100
        print(f"WinRate Financeiro Real: {win_rate:.2f}%")
    
    print(f"💰 Saldo Final da Banca: ${saldo_total:.2f}")
    
    lucro = saldo_total - CAPITAL_INICIAL
    if lucro > 0: print(f"🟢 RESULTADO: MOTOR LUCRATIVO (+${lucro:.2f})")
    else: print(f"🔴 RESULTADO: MOTOR FUNDIU A BANCA (${lucro:.2f})")

if __name__ == "__main__":
    simular_pista_backtest()