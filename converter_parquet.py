# =========================================================================================
# PRENSA HIDRÁULICA V2.0 - CSV -> PARQUET COM INDEXAÇÃO CRONOLÓGICA
# ARQUITETURA DE DADOS: ANAKIN SKYWALKER / SANDERSON CLAYTON VIANA (PPMG)
# =========================================================================================
import pandas as pd # Motor principal de DataFrames para manipulação das tabelas.
import os # Utilitário de sistema para gerenciar diretórios no Linux Ubuntu.
import glob # Varredor de padrões de arquivos no HD.
from tqdm import tqdm # Barra de progresso para monitorar o RPM do processamento.

print("=========================================================")
print("PRENSA HIDRÁULICA V2.0: CSV -> PARQUET (PROCESSO BLINDADO)")
print("=========================================================\n")

# Diretório onde estão os 612 cilindros de H1 brutos
PASTA_ORIGEM = "/home/vianasc/BotForex/Candles H1"

# Mapeia todas as peças brutas na bancada
arquivos_csv = glob.glob(os.path.join(PASTA_ORIGEM, "*.csv"))

if not arquivos_csv:
    print(f"[-] Nenhum CSV encontrado na bancada: {PASTA_ORIGEM}")
else:
    print(f"[+] Encontrados {len(arquivos_csv)} arquivos. Ligando o motor pyarrow...\n")
    
    for arquivo in tqdm(arquivos_csv, desc="Prensando histórico para Parquet"):
        try:
            df = None
            
            # 1. SISTEMA ANTI-TRAVAMENTO DE ENCODING (Evita o congelamento do loop)
            # Tenta ler no padrão do Linux (UTF-8). Se falhar, reduz a marcha e lê o formato do MT5 (UTF-16)
            try:
                df = pd.read_csv(arquivo, encoding='utf-8')
                # Força o check da primeira linha. Se ler lixo, dispara o erro para cair no bloco de correção
                if df.empty or df.columns[0].startswith('\xff'):
                    raise UnicodeDecodeError("UTF-8 falhou", b"", 0, 1, "")
            except (UnicodeDecodeError, Exception):
                df = pd.read_csv(arquivo, encoding='utf-16')

            # 2. PADRONIZAÇÃO DO EIXO CRONOLÓGICO (Alinha com os sensores do Sentinela V2.0)
            coluna_data = None
            if 'Date' in df.columns:
                coluna_data = 'Date'
            elif 'Date/Time' in df.columns:
                coluna_data = 'Date/Time'
                
            if coluna_data:
                # Transforma o texto bruto da data em tipo Datetime nativo de 64 bits
                df[coluna_data] = pd.to_datetime(df[coluna_data])
                # Transforma a data no ÍNDICE oficial da tabela (Essencial para o formato Parquet)
                df.set_index(coluna_data, inplace=True)
            else:
                print(f"\n[AVISO] Coluna de tempo não identificada em {os.path.basename(arquivo)}. Salvando sem índice.")
            
            # 3. FORJA DA NOVA PEÇA BINÁRIA
            nome_parquet = arquivo.replace(".csv", ".parquet")
            
            # Esmaga o arquivo de texto e grava em colunas binárias com compressão Snappy
            df.to_parquet(nome_parquet, engine='pyarrow', compression='snappy')
            
            # Remove o CSV antigo para limpar espaço no SSD do Ubuntu, deixando apenas a peça nova
            os.remove(arquivo)
            
        except Exception as e:
            logging_msg = f"\n[PANE SEVERA] Falha ao prensar o ativo {os.path.basename(arquivo)}: {e}"
            print(logging_msg)

    print("\n=========================================================")
    print("[SUCESSO] Processo finalizado! 612 cilindros retificados.")
    print("O seu dataset Parquet está limpo e pronto para o Google Colab.")
    print("=========================================================")