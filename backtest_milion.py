import pandas as pd # Importa o motor matricial para organizar os dados
import pandas_ta as ta # Importa a biblioteca de indicadores técnicos
import numpy as np # Importa o processador matemático de alta velocidade
import os # Importa a biblioteca de manipulação do sistema de arquivos local

PASTA_ATIVOS = "/home/vianasc/BotForex/" # Define o galpão local onde os arquivos físicos estão guardados

def ler_parquet_mt5(caminho_arquivo): # Motor de admissão retificado
    try: 
        # Parquet é binário, não usa sep ou encoding. Lê a matriz diretamente.
        df = pd.read_parquet(caminho_arquivo) 
    except Exception as e: 
        print(f"  ❌ Falha ao abrir a peça: {e}")
        return None

    if df.empty or len(df.columns) < 7: return None # Ejeta o arquivo se não tiver as colunas completas

    # CORREÇÃO DA INJEÇÃO: Funde a Coluna de Data com a Coluna de Hora para criar o cronômetro perfeito
    datas_limpas = df.iloc[:, 0].astype(str).str.replace('.', '-')
    if df.iloc[:, 1].astype(str).str.contains(':').any(): # Se a coluna 1 tiver formato de hora (ex: 01:00)
        datas_limpas = datas_limpas + ' ' + df.iloc[:, 1].astype(str) # Solda as duas colunas
        
    df['Date'] = pd.to_datetime(datas_limpas, errors='coerce') # Converte o texto soldado em tempo matemático

    df['Open'] = pd.to_numeric(df.iloc[:, 2], errors='coerce') 
    df['High'] = pd.to_numeric(df.iloc[:, 3], errors='coerce') 
    df['Low'] = pd.to_numeric(df.iloc[:, 4], errors='coerce') 
    df['Close'] = pd.to_numeric(df.iloc[:, 5], errors='coerce') 
    
    # Isola o volume e previne divisões por zero injetando o valor mínimo 1
    df['Volume'] = pd.to_numeric(df.iloc[:, 6], errors='coerce').fillna(1).replace(0, 1) 

    df.dropna(subset=['Date', 'Close'], inplace=True) # Corta qualquer linha corrompida
    df.set_index('Date', inplace=True) # Define o tempo cronológico como eixo principal
    df.sort_index(ascending=True, inplace=True) # Garante que flui do passado para o presente
    df = df[~df.index.duplicated(keep='first')] # Limpa apenas sobreposições literais exatas

    return df # Entrega a peça pronta e sem perda de compressão

def calcular_matematica_volman(df): # A ECU (Unidade de Controle) avançada
    df.ta.ema(length=20, append=True) 
    df.ta.atr(length=14, append=True) 
    
    df['Tamanho_Vela'] = df['High'] - df['Low'] 
    df['Tamanho_Vela'] = df['Tamanho_Vela'].replace(0, 0.00001) # Previne falha em Dojis nulos
    
    df['Distancia_EMA20'] = (df['Close'] - df['EMA_20']) / df['ATRr_14'] 
    df['Inclinacao_EMA20'] = df['EMA_20'].diff(3) 
    
    df['Corpo_Pct'] = abs(df['Close'] - df['Open']) / df['Tamanho_Vela'] 
    df['Pavio_Sup_Pct'] = (df['High'] - df[['Open', 'Close']].max(axis=1)) / df['Tamanho_Vela'] 
    df['Pavio_Inf_Pct'] = (df[['Open', 'Close']].min(axis=1) - df['Low']) / df['Tamanho_Vela'] 
    
    df['Compressao'] = df['Tamanho_Vela'] / df['ATRr_14'] 
    
    df['Media_Vol'] = df['Volume'].rolling(20).mean().replace(0, 1) 
    df['Anomalia_Volume'] = df['Volume'] / df['Media_Vol'] 
    
    df['Alvo_Compra'] = df['Close'] + (df['ATRr_14'] * 1.5) 
    df['Stop_Compra'] = df['Close'] - (df['ATRr_14'] * 1.0) 
    df['Alvo_Venda'] = df['Close'] - (df['ATRr_14'] * 1.5) 
    df['Stop_Venda'] = df['Close'] + (df['ATRr_14'] * 1.0) 
    
    # ALVO DA INTELIGÊNCIA ARTIFICIAL (Otimizado por Vetorização)
    df['Alvo_Atingido'] = 2 # Padrão: 2 = Lateral/Loss
    
    # Cria uma janela fixa de 10 períodos olhando para o futuro
    indexer = pd.api.indexers.FixedForwardWindowIndexer(window_size=10)
    
    # Extrai o máximo e mínimo das próximas 10 velas de uma só vez (sem for loop)
    df['Maxima_Futura'] = df['High'].rolling(window=indexer).max().shift(-1)
    df['Minima_Futura'] = df['Low'].rolling(window=indexer).min().shift(-1)
    
    # Máscaras booleanas de alta velocidade para validação de sucesso
    compra_sucesso = (df['Maxima_Futura'] >= df['Alvo_Compra']) & (df['Minima_Futura'] > df['Stop_Compra'])
    venda_sucesso = (df['Minima_Futura'] <= df['Alvo_Venda']) & (df['Maxima_Futura'] < df['Stop_Venda'])
    
    # Injeta 1 ou 0 baseado na validação matricial
    df.loc[compra_sucesso, 'Alvo_Atingido'] = 1
    df.loc[venda_sucesso, 'Alvo_Atingido'] = 0
    
    # Limpa as colunas auxiliares do motor para não pesar o dataset
    df.drop(columns=['Maxima_Futura', 'Minima_Futura'], inplace=True)
    df.dropna(inplace=True) # Apaga velas inválidas das bordas
    
    return df 

def processar_oficina_local(): # Rotina principal
    print(f"--- ATIVANDO ADMISSÃO DIRETA NA BANCADA: {PASTA_ATIVOS} ---") 
    
    if not os.path.exists(PASTA_ATIVOS): 
        print("❌ FALHA: A garagem não foi encontrada.") 
        return 
        
    arquivos_parquet = [f for f in os.listdir(PASTA_ATIVOS) if f.lower().endswith('.parquet') and f not in ('dados_treino.parquet', 'ranking_real_5anos.parquet')] 
    
    if not arquivos_parquet: 
        print("❌ FALHA: Nenhum motor .parquet bruto encontrado na bancada.") 
        return 
        
    dados_totais = [] 
    contador = 1 
    
    for arquivo in arquivos_parquet: 
        caminho_completo = os.path.join(PASTA_ATIVOS, arquivo) 
        print(f"[{contador}/{len(arquivos_parquet)}] 🔧 Retificando bloco: {arquivo}...") 
        
        df_cru = ler_parquet_mt5(caminho_completo) 
        if df_cru is None or df_cru.empty: 
            print(f"  ⚠️ {arquivo} descartado (Sem compressão ou corrompido).") 
            contador += 1 
            continue 
            
        try: 
            df_processado = calcular_matematica_volman(df_cru) 
            dados_totais.append(df_processado) 
            print(f"  ✅ Pronto! {len(df_processado)} velas forjadas com sucesso.") 
        except Exception as e: 
            print(f"  ❌ Falha matemática na ECU para {arquivo}: {e}") 
            
        contador += 1 

    if dados_totais: 
        df_final = pd.concat(dados_totais) 
        caminho_saida = os.path.join(PASTA_ATIVOS, "dados_treino.parquet") 
        
        df_final.to_parquet(caminho_saida, index=False) 
        print(f"\n🚀 FORJA CONCLUÍDA! Dataset unificado com {len(df_final)} velas salvo em:\n   {caminho_saida}") 
    else: 
        print("\n❌ Nenhuma matriz válida sobreviveu à retífica.") 

if __name__ == "__main__": 
    processar_oficina_local()