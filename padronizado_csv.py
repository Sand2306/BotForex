import os
import glob

# =========================================================================================
# 🔧 RETÍFICA DE CABEÇALHOS - PADRONIZAÇÃO EXATA (DATE/TIME,OPEN,HIGH,LOW,CLOSE,PIPS,VOLUME)
# =========================================================================================

PASTAS_TIMEFRAMES = [
    "/home/vianasc/BotForex/Candles M15",
    "/home/vianasc/BotForex/Candles H1",
    "/home/vianasc/BotForex/Candles H4"
]

# O chassi exato que o Dinamômetro espera ler
HEADER_CORRETO = "DATE/TIME,OPEN,HIGH,LOW,CLOSE,PIPS,VOLUME\n"
total_corrigidos = 0

print("🚀 LIGANDO RETÍFICA DE ARQUIVOS CSV...")

for pasta in PASTAS_TIMEFRAMES:
    if not os.path.exists(pasta):
        print(f"⚠️ PÁTIO NÃO ENCONTRADO: {pasta}")
        continue
        
    arquivos = glob.glob(f"{pasta}/*.csv")
    print(f"\n⚙️ Verificando {len(arquivos)} arquivos no pátio: {pasta}")
    
    for arquivo in arquivos:
        try:
            with open(arquivo, 'r', encoding='utf-8', errors='ignore') as f:
                linhas = f.readlines()
                
            if not linhas: continue
            
            primeira_linha = linhas[0].upper()
            
            # Se o cabeçalho já for exatamente o correto, pula para o próximo
            if primeira_linha.strip() == HEADER_CORRETO.strip():
                continue
                
            # Se a primeira linha tiver letras (Ex: 'Time,Open,High...'), substitui pelo correto
            if any(c.isalpha() for c in primeira_linha[:10]): 
                linhas[0] = HEADER_CORRETO
            else:
                # Se for número (dados da vela pura como '2026.04.20...'), empurra pra baixo e insere o header no topo
                linhas.insert(0, HEADER_CORRETO)
                
            with open(arquivo, 'w', encoding='utf-8') as f:
                f.writelines(linhas)
                
            total_corrigidos += 1
            
        except Exception as e:
            print(f"Erro ao processar {arquivo}: {e}")

print(f"\n✅ OPERAÇÃO CONCLUÍDA! {total_corrigidos} arquivos foram padronizados com sucesso.")