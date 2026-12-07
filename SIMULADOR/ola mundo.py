import os

arquivo1 = open("dados.txt", 'w', encoding = 'utf-8')
print (os.path.abspath(arquivo1.name))
# arquivo2 = open("/home/vianasc/BotForex/SIMULADOR/dados.txt")
arquivo1.write("Olá Mundo!!!")
               

print(os.path.relpath(arquivo1.name))
print(arquivo1)
               

arquivo1.close()
