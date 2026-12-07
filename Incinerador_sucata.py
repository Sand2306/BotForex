import pandas as pd # Importa a biblioteca de leitura de matrizes de dados (DataFrames)
import os # Importa a biblioteca nativa do sistema operacional para manipulação e exclusão de arquivos físicos
import sys # Importa o gestor de sistema para controle de fluxo de execução

def incinerador_de_sucata(): # Declara a rotina mecânica de varredura e exclusão física
    arquivo_ranking = "ranking_real_5anos.csv" # Mapeia o nome do ficheiro que contém a telemetria mestre
    
    if not os.path.exists(arquivo_ranking): # Trava de segurança: verifica se o diagnóstico está na mesma bancada
        print(f"FALHA MECÂNICA: O laudo {arquivo_ranking} não foi encontrado no diretório atual.") # Dispara alerta visual no terminal
        return # Corta a injeção e aborta a missão para evitar quebras
        
    try: # Inicia o bloco de compressão de dados protegido contra falhas
        df = pd.read_csv(arquivo_ranking, sep=';') # Perfura o arquivo de diagnóstico usando o separador ponto e vírgula
        
        # O Pandas entende a coluna de lucro como texto devido ao caractere '%'. Limpamos e forçamos para flutuante
        lucro_numerico = df['Lucro Real %'].astype(str).str.replace('%', '').astype(float) # Arranca o '%' e converte a string num valor matemático real
        
        # Soma a quantidade absoluta de vezes que a válvula de entrada abriu e fechou no período
        total_operacoes = df['Vitórias'].astype(int) + df['Derrotas'].astype(int) # Combina as colunas para obter o torque total de operações
        
        # FILTRO DE IDENTIFICAÇÃO DE SUCATA: Isola quem não tem pressão (menos de 300 trades) ou tem vazamento (lucro <= 0)
        mascara_lixo = (total_operacoes < 300) | (lucro_numerico <= 0) # Condição booleana OU (|) para marcar as linhas descartáveis
        df_lixo = df[mascara_lixo] # Cria uma sub-matriz contendo apenas o nome dos ativos que falharam nos testes
        
        contador_removidos = 0 # Inicializa o odômetro para contar quantas peças foram deletadas do SSD
        
        print("--- INCINERADOR MILION ATIVADO ---") # Cabeçalho de log do terminal
        print("Iniciando a desintegração física dos arquivos corrompidos e não rentáveis...\n") # Aviso de início de rotina agressiva
        
        for index, row in df_lixo.iterrows(): # Laço de repetição que vai ler linha a linha da lista de sucatas
            arquivo_alvo = row['Ativo'] # Isola a string com o nome do arquivo CSV físico exato (Ex: INTCzH1.csv)
            lucro_atual = row['Lucro Real %'] # Grava a string de lucro para exibir no relatório
            trades_atuais = total_operacoes[index] # Grava a quantidade de trades para o relatório
            
            if os.path.exists(arquivo_alvo): # Valida se o ficheiro físico ainda repousa no disco rígido
                os.remove(arquivo_alvo) # COMANDO ATÔMICO DE DELEÇÃO: Envia a instrução de apagamento permanente para o Kernel do Ubuntu
                print(f"[PULVERIZADO] {arquivo_alvo} | Motivo: Lucro {lucro_atual}, Operações {trades_atuais}") # Confirma a morte do ativo no terminal
                contador_removidos += 1 # Gira a engrenagem do odômetro de remoções
            else: # Caso o arquivo já não esteja no diretório (removido antes ou erro de nome)
                print(f"[PULADO] {arquivo_alvo} já não existe fisicamente na pasta.") # Emite alerta de bypass
                
        # Relatório de encerramento da limpeza
        print(f"\nOperação concluída com sucesso. {contador_removidos} motores defeituosos foram arrancados do seu Ubuntu.") # Imprime saldo final da rotina
        
    except Exception as e: # Captura de falha de válvula no meio do apagamento
        print(f"FALHA ESTRUTURAL DURANTE A INCINERAÇÃO: {str(e)}") # Exibe o rastro do erro para diagnóstico

if __name__ == "__main__": # Válvula de segurança de execução da máquina virtual Python
    incinerador_de_sucata() # Gira a chave de ignição da função mestre