# ==============================================================================
# SISTEMA DE TREINAMENTO LSTM (SMART MONEY / LIQUIDITY SWEEP) - KICAR OS
# ==============================================================================
import os # Comunicação com o sistema de arquivos da máquina
import glob # Sensor automático para buscar os arquivos CSV na pasta
import pandas as pd # Processador principal do bloco de dados
import numpy as np # Injeção de cálculo vetorial acelerado
import warnings # Silenciador de alertas do painel
from sklearn.preprocessing import MinMaxScaler # Ferramenta de compressão de dados (0 a 1)
from tensorflow.keras.models import Sequential # Chassi estrutural da Inteligência Artificial
from tensorflow.keras.layers import LSTM, Dense, Dropout # Componentes da Rede Neural

warnings.filterwarnings("ignore") # Mantém a telemetria limpa e sem ruídos

# --- 1. VARREDURA AUTOMÁTICA DOS CILINDROS ---
# O sistema procura sozinho por qualquer arquivo que termine em 'zH1.csv'.
# Isso garante que todos os seus 12 ativos sejam sugados sem faltar nenhum.
ARQUIVOS_CSV = glob.glob('*zH1.csv')
ARQUIVOS_CSV.sort() # Organiza a lista para o log ficar limpo

def obter_config_tecnica(nome_arquivo):
    """
    Roteiro de Diagnóstico de Escala:
    Lê o nome do arquivo que foi pego e ajusta a escala de pips de forma dinâmica.
    """
    nome = nome_arquivo.upper()
    if "JPY" in nome or "XAU" in nome:
        return 0.01 # Escala para Ienes e Ouro (2 casas decimais)
    elif "US30" in nome or "NAS100" in nome or "BTC" in nome:
        return 1.0 # Escala para Índices e Criptos (Pontos cheios)
    else:
        return 0.0001 # Escala Padrão Forex (4 ou 5 casas decimais)

def preparar_dados_para_lstm(janela_horas=24):
    """
    Função mecânica que processa os arquivos e monta a matriz 3D de treinamento.
    """
    dados_x = [] # Sensores de entrada (Passado)
    dados_y = [] # Alvo de saída (Futuro que a IA precisa prever)
    escalonador = MinMaxScaler(feature_range=(0, 1)) # Compressão obrigatória
    
    print(f"⚙️ Sensor de Bancada ativado: {len(ARQUIVOS_CSV)} arquivos encontrados.")
    if len(ARQUIVOS_CSV) == 0:
        print("🛑 Motor seco. Nenhum arquivo *zH1.csv detectado na pasta atual.")
        return np.array([]), np.array([])
        
    for arquivo in ARQUIVOS_CSV:
        print(f"📥 Drenando histórico de {arquivo}...")
        try:
            # Retífica de Leitura: Tenta CSV padrão e padrão MetaTrader (utf-16)
            try:
                df = pd.read_csv(arquivo, names=['Date', 'Open', 'High', 'Low', 'Close', 'TickVol', 'Vol'])
            except:
                df = pd.read_csv(arquivo, names=['Date', 'Open', 'High', 'Low', 'Close', 'TickVol', 'Vol'], encoding='utf-16')
                
            # Limpeza do cabeçalho e sincronização do tempo
            df = df[df['Date'] != '<DATE>']
            df['Date'] = pd.to_datetime(df['Date'], format='%Y.%m.%d %H:%M', errors='coerce')
            df.set_index('Date', inplace=True)
            
            # Força tipagem matemática nas cotações para evitar erros de string
            for col in ['Open', 'High', 'Low', 'Close']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            df.dropna(inplace=True)
            df.sort_index(ascending=True, inplace=True)
            
            # --- CONSTRUÇÃO DOS SENSORES FÍSICOS (PRICE ACTION) ---
            df['Body'] = df['Close'] - df['Open'] # Força direcional da vela
            df['Range'] = df['High'] - df['Low'] # Volatilidade e amplitude
            df['Pavio_Sup'] = df['High'] - df[['Open', 'Close']].max(axis=1) # Rejeição vendedora
            df['Pavio_Inf'] = df[['Open', 'Close']].min(axis=1) - df['Low'] # Rejeição compradora
            
            # Alvo Lógico: A próxima vela vai fechar em Alta (1) ou Baixa (0)?
            df['Target'] = (df['Close'].shift(-1) > df['Close']).astype(int)
            df.dropna(inplace=True) # Remove a última linha pois o futuro é desconhecido
            
            # Extrai apenas as colunas que a IA vai processar
            features = ['Body', 'Range', 'Pavio_Sup', 'Pavio_Inf', 'Close']
            dados_brutos = df[features].values
            
            # Normaliza e comprime os dados
            dados_normalizados = escalonador.fit_transform(dados_brutos)
            alvos = df['Target'].values
            
            # Empacotamento em janelas deslizantes (Time-Steps de 24 horas)
            for i in range(janela_horas, len(dados_normalizados)):
                dados_x.append(dados_normalizados[i-janela_horas:i])
                dados_y.append(alvos[i])
                
        except Exception as e:
            print(f"❌ Falha crítica ao processar a peça {arquivo}: {e}")

    # Converte listas para Matrizes de Tensores injetáveis
    X = np.array(dados_x)
    y = np.array(dados_y)
    
    print(f"📊 Volume do Tanque: {len(X)} janelas de mercado prontas para queima.")
    return X, y

def construir_motor_lstm(formato_entrada):
    """
    Forja o cérebro neural camada por camada.
    """
    print("🧠 Forjando a Centralina Neural (LSTM)...")
    modelo = Sequential()
    
    # Camada de Memória 1 + Filtro Anti-Vício
    modelo.add(LSTM(units=64, return_sequences=True, input_shape=formato_entrada))
    modelo.add(Dropout(0.2)) 
    
    # Camada de Memória 2 + Filtro Anti-Vício
    modelo.add(LSTM(units=32, return_sequences=False))
    modelo.add(Dropout(0.2)) 
    
    # Camada de Decisão Lógica
    modelo.add(Dense(units=16, activation='relu'))
    
    # Válvula de Saída (0 a 100% de probabilidade)
    modelo.add(Dense(units=1, activation='sigmoid'))
    
    # Compila a placa mãe
    modelo.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
    
    return modelo

def acionar_ignicao():
    """
    Módulo principal que orquestra a leitura, treinamento e salvamento do modelo.
    """
    JANELA = 24 # Quantidade de horas no retrovisor
    
    # 1. Puxa os dados dos 12 ativos
    X, y = preparar_dados_para_lstm(janela_horas=JANELA)
    
    if len(X) == 0:
        return
        
    # 2. Corta 80% para treino e 20% para a pista de testes (Validação)
    corte = int(len(X) * 0.8)
    X_treino, X_teste = X[:corte], X[corte:]
    y_treino, y_teste = y[:corte], y[corte:]
    
    # 3. Monta a carcaça da Inteligência Artificial
    modelo = construir_motor_lstm((X_treino.shape[1], X_treino.shape[2]))
    
    print("🔥 Dando a partida... A CPU vai assumir a carga total.")
    
    # 4. Inicia a combustão de dados (O processador vai trabalhar pesado)
    modelo.fit(
        X_treino, y_treino,
        epochs=10, # Dá 10 voltas completas no histórico inteiro
        batch_size=64, # Processa de 64 em 64 horas
        validation_data=(X_teste, y_teste), # Testa a precisão em tempo real
        verbose=1 # Exibe o painel de telemetria no terminal
    )
    
    # 5. Salva a peça forjada
    nome_cerebro = "cerebro_v12_lstm.h5"
    modelo.save(nome_cerebro)
    print(f"\n✅ Treinamento 100% Finalizado. Ativos engolidos: {len(ARQUIVOS_CSV)}")
    print(f"✅ O cérebro foi forjado e salvo na pasta como '{nome_cerebro}'.")

# Botão de partida direto
if __name__ == "__main__":
    acionar_ignicao()