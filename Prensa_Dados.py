import pandas as pd # Importa a biblioteca para manipulação de matrizes de dados em memória.
import pandas_ta as ta # Importa a biblioteca para o cálculo matricial dos indicadores técnicos.
import numpy as np # Importa o núcleo de processamento numérico de alta velocidade.
import os # Importa o módulo para a interação com o sistema de ficheiros do Ubuntu.
import glob # Importa o módulo para localizar múltiplos ficheiros simultaneamente na diretoria.
import multiprocessing # Importa o módulo para mapear e utilizar todos os núcleos do processador.
import concurrent.futures # Importa a framework para a execução paralela e assíncrona.
from tqdm import tqdm # Importa o módulo para a geração do painel de telemetria visual (barra de progresso).
from numba import njit # Importa o compilador JIT (Just-In-Time) para traduzir Python para linguagem de máquina C++.

# =========================================================================================
# 🏭 PRENSA ABSOLUTA V6.0 TURBO - DUMP TOTAL ACELERADO A C++
# =========================================================================================
PASTA_TOP = "/home/vianasc/BotForex/TOP 123" # Define a diretoria raiz onde os gráficos brutos estão guardados.
ARQUIVO_TREINO = f"{PASTA_TOP}/dados_treino_massa_bruta.csv" # Define o caminho de saída para o ficheiro colossal.

def pegar_coluna(df, prefixo):
    cols = [c for c in df.columns if c.startswith(prefixo)] # Varre o cabeçalho do dataframe em busca de colunas geradas pela pandas_ta.
    return cols[0] if cols else None # Retorna o nome exato da coluna encontrada, ou nulo se o sensor falhar.

@njit # Aciona o compilador JIT: tudo abaixo desta linha será executado em linguagem de máquina nativa, ignorando o interpretador Python.
def motor_c_plus_plus(closes, highs, lows, emas, atrs_validos, rsis, adxs, squeezes, horas, s_highs, s_lows, impulsos):
    tamanho = len(closes) # Armazena o comprimento total do vetor numérico para definir o limite do loop de ignição.
    max_linhas = (tamanho - 48) * 2 # Calcula o espaço máximo necessário na memória (2 entradas por vela: compra e venda).
    resultados = np.zeros((max_linhas, 9), dtype=np.float64) # Pré-aloca uma matriz gigante na RAM para evitar atrasos de redimensionamento dinâmico.
    contador = 0 # Inicializa o ponteiro de gravação na linha zero da matriz.

    for i in range(21, tamanho - 48): # Inicia a varredura linear, ignorando as primeiras 21 velas (aquecimento) e as últimas 48 (margem de simulação).
        preco_atual = closes[i] # Isola o preço de fecho no instante atual.
        impulso_atual = impulsos[i] # Isola a amplitude do movimento (Fibo) no instante atual.

        if impulso_atual < 0.0001: # Trava de segurança: impede falhas matemáticas (divisão por zero) se o mercado estiver paralisado.
            continue # Pula para a próxima vela, abortando o ciclo atual.

        # --- MECÂNICA DA COMPRA ---
        pos_fibo_c = (s_highs[i] - preco_atual) / impulso_atual # Calcula milimetricamente a posição do preço na régua de Fibonacci.
        stop_c = s_lows[i] - (atrs_validos[i] * 0.3) # Define a linha de corte de prejuízo (Stop Loss) com margem técnica de volatilidade.
        alvo_c = s_lows[i] + (impulso_atual * 2.0) # Projeta o alvo principal de Fibonacci (Take Profit) multiplicando a base por dois.
        win_c = 0.0 # Inicializa a resposta da rede neural como derrota padrão (0.0).

        for j in range(i+1, min(i+49, tamanho)): # Simula o futuro a partir do instante exato de entrada para verificar o resultado da operação.
            if lows[j] <= stop_c: # Verifica se a sombra ou corpo da vela futura tocou na trava de Stop Loss.
                break # Aborta a simulação de compra, consolidando a derrota.
            if highs[j] >= alvo_c: # Verifica se a força do movimento futuro tocou na projeção exata de lucro.
                win_c = 1.0 # Altera o rótulo da operação para vitória pura (Trade de Ouro).
                break # Interrompe a simulação, pois o lucro já foi assegurado.

        forca_c = impulso_atual / atrs_validos[i] # Calcula a relação de força bruta da tendência atual versus a volatilidade neutra.
        dist_ema_c = (preco_atual - emas[i]) / preco_atual # Calcula a distância percentual de exaustão em relação à média móvel principal.

        resultados[contador, 0] = 1.0 # Regista a direção do sinal como Compra (Long).
        resultados[contador, 1] = pos_fibo_c # Regista o nível exato da retração de Fibonacci.
        resultados[contador, 2] = rsis[i] # Regista o nível de saturação (RSI).
        resultados[contador, 3] = adxs[i] # Regista a inclinação direcional (ADX).
        resultados[contador, 4] = squeezes[i] # Regista o rácio de compressão das bandas (Squeeze).
        resultados[contador, 5] = dist_ema_c # Regista a distensão da média elástica.
        resultados[contador, 6] = forca_c # Regista a potência do impulso detetado.
        resultados[contador, 7] = horas[i] # Regista a hora do dia para mapeamento de liquidez institucional.
        resultados[contador, 8] = win_c # Regista a prova final: 1 para lucro atingido, 0 para stop disparado.
        contador += 1 # Avança o ponteiro de gravação para a linha seguinte da matriz alocada.

        # --- MECÂNICA DA VENDA ---
        pos_fibo_v = (preco_atual - s_lows[i]) / impulso_atual # Inverte o cálculo da régua de Fibonacci para mapear pernas de baixa.
        stop_v = s_highs[i] + (atrs_validos[i] * 0.3) # Define a trava de segurança superior para proteger o capital.
        alvo_v = s_highs[i] - (impulso_atual * 2.0) # Calcula o mergulho matemático do alvo projetado.
        win_v = 0.0 # Assenta a resposta da rede neural inicialmente em estado de derrota.

        for j in range(i+1, min(i+49, tamanho)): # Reabre a janela temporal futura para testar a operação de Venda a Descoberto.
            if highs[j] >= stop_v: # Se o preço repicar acima do ponto seguro, deteta falha na estratégia.
                break # Trava a simulação.
            if lows[j] <= alvo_v: # Confirma se o preço desceu até cumprir o alvo projetado para baixo.
                win_v = 1.0 # Valida o trade como extremamente lucrativo.
                break # Encerra o ciclo, consolidando o lucro.

        dist_ema_v = (emas[i] - preco_atual) / preco_atual # Normaliza o afastamento da média no sentido decrescente.
        
        resultados[contador, 0] = -1.0 # Regista a operação como Venda a Descoberto (Short).
        resultados[contador, 1] = pos_fibo_v # Anexa o nível da retração invertida.
        resultados[contador, 2] = rsis[i] # Anexa a saturação.
        resultados[contador, 3] = adxs[i] # Anexa a força direcional global.
        resultados[contador, 4] = squeezes[i] # Anexa o estado de compressão explosiva.
        resultados[contador, 5] = dist_ema_v # Anexa a exaustão normalizada.
        resultados[contador, 6] = forca_c # Anexa o peso da inércia vigente.
        resultados[contador, 7] = horas[i] # Anexa o carimbo horário do fuso operativo.
        resultados[contador, 8] = win_v # Anexa a resposta validada da simulação.
        contador += 1 # Empurra o ponteiro matriz abaixo.

    return resultados[:contador] # Poda a matriz alocada devolvendo apenas as linhas efetivamente escritas e cortando os espaços vazios (zeros).

def usinagem_veloz(arquivo):
    try:
        df = pd.read_csv(arquivo) # Puxa o gráfico inteiro do disco rígido para a RAM de uma só vez.
        df.columns = [c.capitalize() for c in df.columns] # Uniformiza o formato de cabeçalhos herdados de corretoras distintas.
        
        col_data = [c for c in df.columns if 'date' in c.lower() or 'time' in c.lower()] # Descobre o nome da coluna temporal via inferência heurística.
        if not col_data: return None # Protege o motor cortando o ciclo se não houver eixo de tempo, o que inviabilizaria a matriz.
        
        df['Datetime'] = pd.to_datetime(df[col_data[0]]) # Compila a String alfanumérica num objeto de data manipulável.
        df = df.sort_values('Datetime').reset_index(drop=True) # Ordena cronologicamente os eventos para evitar contaminações matemáticas de tempo.
        
        df.ta.atr(length=14, append=True) # Executa o cálculo da volatilidade absoluta (ATR) a nível global no ficheiro.
        df.ta.ema(length=200, append=True) # Executa o cálculo da inércia principal macroeconómica.
        df.ta.rsi(length=14, append=True) # Executa o cálculo da tração estocástica do preço.
        df.ta.adx(length=14, append=True) # Executa o cálculo do ímpeto independente de direção.
        df.ta.bbands(length=20, std=2.0, append=True) # Executa o cálculo da fronteira de desvio padrão (Bollinger).
        
        df_limpo = df.dropna().copy().reset_index(drop=True) # Expulsa as primeiras linhas do histórico que contraíram falhas ao iniciar os cálculos das médias.
        if len(df_limpo) < 200: return None # Garante que o ficheiro tem massa crítica mínima antes de submeter ao processador.

        closes = df_limpo['Close'].values # Extrai as veias numéricas do fecho das velas.
        highs = df_limpo['High'].values # Extrai as veias de alta das velas.
        lows = df_limpo['Low'].values # Extrai as veias de fundos das velas.
        emas = df_limpo[pegar_coluna(df_limpo, 'EMA_200')].values # Passa as médias de tendência estrutural.
        atrs = df_limpo[pegar_coluna(df_limpo, 'ATRr_')].values # Passa os patamares de expansão do preço.
        rsis = df_limpo[pegar_coluna(df_limpo, 'RSI_')].values # Passa as amplitudes de sobrecompra e sobrevenda.
        adxs = df_limpo[pegar_coluna(df_limpo, 'ADX_')].values # Passa os regimes de inércia do mercado.
        
        bbu = df_limpo[pegar_coluna(df_limpo, 'BBU_')].values # Descarrega os limites superiores de expansão explosiva.
        bbl = df_limpo[pegar_coluna(df_limpo, 'BBL_')].values # Descarrega os limites inferiores contraídos.
        squeezes = (bbu - bbl) / closes # Sintetiza o Rácio de Pressão Absoluta no momento.
        
        horas = df_limpo['Datetime'].dt.hour.values # Despeja os carimbos de horas operativas da máquina de estados.
        
        s_highs = pd.Series(highs).shift(1).rolling(21).max().values # Regista topologias de alta no passado com técnica de janela deslizante.
        s_lows = pd.Series(lows).shift(1).rolling(21).min().values # Regista os vales históricos imediatos à tomada de decisão.
        
        impulsos = np.nan_to_num(s_highs - s_lows, nan=0.0) # Garante integridade removendo os not-a-number indesejados.
        atrs_validos = np.nan_to_num(atrs, nan=1.0) # Cria proteção matemática forçando 1.0 onde houver ausência de volatilidade técnica.
        
        # INJEÇÃO DIRETA C++: Chama a função pré-compilada, que processará todas as variáveis instantaneamente
        resultados_numpy = motor_c_plus_plus(closes, highs, lows, emas, atrs_validos, rsis, adxs, squeezes, horas, s_highs, s_lows, impulsos)
        
        colunas_finais = ['Direcao_Sinal', 'Nivel_Fibo', 'RSI', 'ADX', 'Squeeze_BB', 'Dist_EMA', 'Forca_Impulso', 'Hora_Dia', 'Target'] # Define a anatomia nominal do ficheiro de saída para o XGBoost digerir.
        
        return pd.DataFrame(resultados_numpy, columns=colunas_finais) # Solda os dados numéricos brutos à estrutura rotulada e retorna.
    except Exception as e: # Cria cinturão de segurança para blindar o loop contra ficheiros CSV corrompidos na base.
        return None # Reporta nulidade caso a peça seja estilhaçada no processamento.

def iniciar_dump_absoluto():
    nucleos = multiprocessing.cpu_count() # Mapeia via Kernel o limite de fios lógicos (threads) possíveis do processador físico.
    print(f"\n🚀 LIGANDO MOTOR C++ (NUMBA) | UTILIZANDO {nucleos} NÚCLEOS DE ALTA PERFORMANCE...") # Confirma na interface a carga aplicada ao Hardware.
    
    arquivos = glob.glob(f"{PASTA_TOP}/*.csv") # Compila uma matriz com o traçado exato de todo e qualquer ativo detetado.
    lista_dfs = [] # Limpa a bancada de dados para acomodar a enxurrada volumosa a ser depositada.
    
    with concurrent.futures.ProcessPoolExecutor(max_workers=nucleos) as executor: # Suborna os limites padrão do Python e distribui núcleos físicos simultâneos por toda a carga de trabalho.
        futuros = {executor.submit(usinagem_veloz, arq): arq for arq in arquivos} # Atira os ficheiros contra a grelha de tarefas escalonada.
        for futuro in tqdm(concurrent.futures.as_completed(futuros), total=len(arquivos), desc="🧠 Drenagem Extrema C++", unit="ativo", dynamic_ncols=True): # Instala um medidor de fluxo real enquanto extrai as informações blindadas do executor.
            df_res = futuro.result() # Recolhe integralmente os milhões de linhas de cada sub-processo na RAM.
            if df_res is not None and not df_res.empty: # Condiciona a anexação apenas para resultados estruturalmente sadios.
                lista_dfs.append(df_res) # Apilha os dados num tanque provisório da arquitetura final.
                
    if lista_dfs: # Certifica-se que a gaveta não estourou ou finalizou ociosa sem utilidade prática.
        df_mestre = pd.concat(lista_dfs, ignore_index=True) # Une centenas de sub-bancos de dados num monobloco coeso.
        df_mestre.replace([np.inf, -np.inf], np.nan, inplace=True) # Executa esterilização forçada em resíduos matemáticos infinitos oriundos das divisões.
        df_mestre.dropna(inplace=True) # Destila impurezas anulando qualquer bloco faltante ou corrompido em nanossegundos.
        
        df_mestre.to_csv(ARQUIVO_TREINO, index=False) # Fura a chapa do disco rígido gravando integralmente e ininterruptamente os 900+ MB forjados.
        print(f"\n✅ DUMP COMPLETO COMPILADO COM SUCESSO EXTREMO!") # Acende o painel frontal avisando da conclusão física.
        print(f"Volume forjado: {len(df_mestre)} linhas matemáticas cruas geradas.") # Confirma na leitura bruta a extensão longitudinal dos dados recolhidos.
        print(f"Bateria salva em: {ARQUIVO_TREINO}") # Exibe a rota completa finalizada para pronta-entrega ao Google Colab.
    else: # Acionado apenas mediante quebra central do repositório ou corrupção fatal.
        print("\n⚠️ Falha grave de injeção: Nenhum dado processado.") # Ativa o erro no ecran alertando defeito mecânico na operação.

if __name__ == '__main__': # Mecanismo de defesa interno evitando repetição parasitária das chamadas múltiplas (threads-zombie).
    iniciar_dump_absoluto() # Dispara sem interrupções a função de força matriz.