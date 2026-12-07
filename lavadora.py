# =========================================================================================
# IMPORTAÇÃO DAS CAIXAS DE FERRAMENTAS (MÓDULOS)
# =========================================================================================
import os # Importa a alavanca do sistema operacional para varrer a pasta do Ubuntu e gravar no HD.
import pandas as pd # Importa a fresadora de matrizes pesadas para ler e alterar as tabelas.
import warnings # Importa o silenciador do painel do motor Python.

# =========================================================================================
# CONFIGURAÇÕES DO CHASSI E ROTAS
# =========================================================================================
warnings.filterwarnings("ignore") # Corta os alertas amarelos do Pandas pra manter o terminal da VPS limpo.
PASTA_ALVO = "/home/vianasc/BotForex/TOP 304" # O tanque chumbado com os arquivos brutos do MT4/MT5.

def banho_quimico_csv_v3(): # O motor de ignição da lavadora V3.
    print(f"🚿 LIGANDO A LAVADORA DE PEÇAS (RETÍFICA V3) NA PASTA: {PASTA_ALVO}") # Bate o painel luminoso indicando a versão 3.
    
    if not os.path.exists(PASTA_ALVO): # Sonda o disco para ver se a pasta existe fisicamente.
        print("🛑 PANE LETAL: A pasta não existe. Abortando a injeção.") # Corta o giro avisando a falta do reservatório.
        return # Trava a engrenagem.

    arquivos = os.listdir(PASTA_ALVO) # Varre a prateleira da pasta do Linux puxando os nomes.
    arquivos_csv = [arq for arq in arquivos if arq.lower().endswith('.csv')] # Passa a peneira isolando apenas as planilhas .csv.
    total = len(arquivos_csv) # Pesa a carga total da esteira para mostrar no placar.
    
    if total == 0: # Tranca o motor se o tanque estiver seco.
        print("🛑 PANE: Zero peças CSV detectadas para lavagem química.") # Sinaliza o erro visual.
        return # Trava o laço do motor.

    sucessos = 0 # Conta giros de vitória (peças recuperadas).
    falhas = 0 # Conta giros de lixo (peças rachadas).

    for index, arquivo in enumerate(arquivos_csv): # Liga a esteira rolante puxando peça por peça do estoque.
        caminho_completo = os.path.join(PASTA_ALVO, arquivo) # Solda a rota do Ubuntu com o nome do arquivo exato.
        print(f"[{index+1:03d}/{total:03d}] Retificando chassi: {arquivo}...", end=" ") # Mostra a peça atual na serra sem quebrar a linha.
        
        try: # Tenta botar o bloco de dados na prensa de esmagamento.
            df = pd.read_csv(caminho_completo, sep=None, engine='python', header=None) # Abre às cegas, ignorando qualquer cabeçalho sujo e adivinhando o separador.
            
            primeira_linha = str(df.iloc[0, 0]) # Tira uma amostra crua da primeira célula da tabela.
            
            if any(c.isalpha() for c in primeira_linha) or '<' in primeira_linha: # Se achar letra ou a maldita seta < do MT4...
                df = df.iloc[1:].reset_index(drop=True) # A guilhotina desce rasgando a linha 0 fora e rebaixando tudo pro eixo novo.
                
            num_colunas = len(df.columns) # Bate a trena contando quantos furos a peça da corretora realmente tem.
            
            # O GABARITO DE OURO V3: A régua exata de 7 pinos cravada pelo mecânico chefe.
            titulos_oficiais = ['DATE/TIME', 'OPEN', 'HIGH', 'LOW', 'CLOSE', 'PIPS', 'VOLUME'] # Array com a sequência unificada de data e hora no mesmo pino.
            
            titulos_aplicados = titulos_oficiais[:num_colunas] # Corta a régua de 7 pinos pra bater com o tamanho real da peça (caso ela venha mais curta).
            
            if num_colunas > len(titulos_oficiais): # Se a corretora vomitou colunas a mais que o previsto (lixo de exportação).
                for i in range(num_colunas - len(titulos_oficiais)): # Faz um laço contando a sobra de furos.
                    titulos_aplicados.append(f"EXTRA_{i}") # Solda um tampão com nome genérico nos furos extras para não travar a tabela.
                    
            df.columns = titulos_aplicados # Bate a marreta afundando os títulos oficias cravados em maiúsculo na chapa superior da tabela.
            
            df.to_csv(caminho_completo, index=False, sep=',') # Regrava o arquivo no HD, limpo, sem numeração de index, engessado por vírgulas.
            
            print("✅ LIMPO E CRAVADO") # Dá a luz verde no painel daquele arquivo isolado.
            sucessos += 1 # Gira contador positivo da esteira.
            
        except Exception as e: # Se a chapa trincar e o sistema operacional negar a leitura.
            print(f"💥 ERRO NA FRESADORA: {e}") # Bate o erro da quebra pro mecânico ler.
            falhas += 1 # Gira contador de lixeira.

    print("\n=======================================================") # Linha de corte do laudo final do banho.
    print("🏁 RETÍFICA QUÍMICA V3 FINALIZADA!") # Aviso de término brilhoso no terminal.
    print(f"📈 Peças Recuperadas: {sucessos} arquivos cravados com DATE/TIME unificado.") # Resultado das peças montadas com sucesso.
    print(f"📉 Peças Danificadas: {falhas} arquivos rejeitados pela prensa.") # Resultado das sucatas.
    print("=======================================================\n") # Fecha o bloco visual no terminal.

# =========================================================================================
# CHAVE MESTRE DO SISTEMA (IGNIÇÃO DA PLACA-MÃE)
# =========================================================================================
if __name__ == "__main__": # Pino de segurança que impede a injeção caso o arquivo seja importado por acidente.
    banho_quimico_csv_v3() # Solta a embreagem girando a máquina lavadora em todos os arquivos de uma vez.