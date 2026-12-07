import pandas as pd

print("=========================================================")
print("SCANNER OBD2: LEITOR DE PARQUET (INJEÇÃO DIRETA)")
print("=========================================================\n")

# A morada do ficheiro está soldada aqui. Não precisas de digitar no terminal.
ficheiro = "/home/vianasc/BotForex/Candles M5/AUDCAD_M5_Absoluto.parquet"

try:
    print(f"A abrir o cilindro: {ficheiro} ...\n")
    df = pd.read_parquet(ficheiro)
    
    print("[COMPONENTES DA MISTURA (COLUNAS)]")
    print(df.columns.tolist())
    
    print(f"\n[VOLUME TOTAL]: {len(df)} velas extraídas.")
    
    print("\n[ARRANQUE (Primeiras 5 velas)]")
    print(df.head())
    
    print("\n[CORTE DO MOTOR (Últimas 5 velas)]")
    print(df.tail())
    
except Exception as e:
    print(f"\n[FALHA DE LEITURA] Não foi possível ler o ficheiro: {e}")