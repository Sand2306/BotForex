import joblib
import xgboost

print("=========================================================")
print("ABRINDO O CÉREBRO DO MILION.PKL")
print("=========================================================\n")

try:
    modelo = joblib.load("/home/vianasc/BotForex/SIMULADOR/milion.pkl")
    
    print("-> CLASSES QUE ELE SABE LER:")
    print(modelo.classes_)
    print("\n-> SENSORES (COLUNAS) QUE ELE EXIGE RECEBER DO ROBÔ:")
    
    # Busca o nome das colunas exigidas pelo modelo
    if hasattr(modelo, 'feature_names_in_'):
        print(modelo.feature_names_in_)
    elif hasattr(modelo, 'get_booster'):
        print(modelo.get_booster().feature_names)
    else:
        print("Não foi possível extrair os nomes. O modelo pode estar corrompido.")

except Exception as e:
    print(f"ERRO FATAL AO ABRIR O ARQUIVO: {e}")

print("\n=========================================================")