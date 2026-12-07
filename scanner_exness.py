import sys # Importação do gestor de processos nativo do sistema operacional
import os # Importação do gestor de caminhos do sistema
import csv # Importação do módulo nativo para escrita de ficheiros de dados tabulares
import requests # Importação do módulo para requisições HTTP REST
import urllib3 # Importação da biblioteca de controlo de rede de baixo nível
import concurrent.futures # Importação da biblioteca de paralelismo e processamento multithread
from datetime import datetime, timedelta # Importação de classes temporais para cálculo de janelas históricas
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView, QTextEdit, QProgressBar, QFileDialog # Importação das classes de interface visual QT, incluindo gestor de ficheiros
from PyQt5.QtCore import Qt, QThread, pyqtSignal # Importação de controlo assíncrono e troca de mensagens inter-processos
from PyQt5.QtGui import QFont, QColor # Importação de renderização tipográfica e paleta de cores

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning) # Desativação de alertas de certificados SSL não validados

# Chaves de autenticação da MetaApi (Hardcoded)
META_TOKEN = "eyJhbGciOiJSUzUxMiIsInR5cCI6IkpXVCJ9.eyJfaWQiOiI1ZWZjNGZiNmQ4NDI2YTZiYmUzNmMwNjlmY2M0YTQ0MSIsImFjY2Vzc1J1bGVzIjpbeyJpZCI6InRyYWRpbmctYWNjb3VudC1tYW5hZ2VtZW50LWFwaSIsIm1ldGhvZHMiOlsidHJhZGluZy1hY2NvdW50LW1hbmFnZW1lbnQtYXBpOnJlc3Q6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiXSwicmVzb3VyY2VzIjpbImFjY291bnQ6JFVTRVJfSUQkOjgyZTYzZWQ2LWUwMTAtNDU2Yy1iZjhjLWQ3ZTg1MGRhNDU5ZCJdfSx7ImlkIjoibWV0YWFwaS1yZXN0LWFwaSIsIm1ldGhvZHMiOlsibWV0YWFwaS1hcGk6cmVzdDpwdWJsaWM6KjoqIl0sInJvbGVzIjpbInJlYWRlciIsIndyaXRlciJdLCJyZXNvdXJjZXMiOlsiYWNjb3VudDokVVNFUl9JRCQ6ODJlNjNlZDYtZTAxMC00NTZjLWJmOGMtZDdlODUwZGE0NTlkIl19LHsiaWQiOiJtZXRhYXBpLXJwYy1hcGkiLCJtZXRob2RzIjpbIm1ldGFhcGktYXBpOndzOnB1YmxpYzoqOioiXSwicm9sZXMiOlsicmVhZGVyIiwid3JpdGVyIl0sInJlc291cmNlcyI6WyJhY2NvdW50OiRVU0VSX0lEJDo4MmU2M2VkNi1lMDEwLTQ1NmMtYmY4Yy1kN2U4NTBkYTQ1OWQiXX0seyJpZCI6Im1ldGFhcGktcmVhbC10aW1lLXN0cmVhbWluZy1hcGkiLCJtZXRob2RzIjpbIm1ldGFhcGktYXBpOndzOnB1YmxpYzoqOioiXSwicm9sZXMiOlsicmVhZGVyIiwid3JpdGVyIl0sInJlc291cmNlcyI6WyJhY2NvdW50OiRVU0VSX0lEJDo4MmU2M2VkNi1lMDEwLTQ1NmMtYmY4Yy1kN2U4NTBkYTQ1OWQiXX0seyJpZCI6Im1ldGFzdGF0cy1hcGkiLCJtZXRob2RzIjpbIm1ldGFzdGF0cy1hcGk6cmVzdDpwdWJsaWM6KjoqIl0sInJvbGVzIjpbInJlYWRlciJdLCJyZXNvdXJjZXMiOlsiYWNjb3VudDokVVNFUl9JRCQ6ODJlNjNlZDYtZTAxMC00NTZjLWJmOGMtZDdlODUwZGE0NTlkIl19LHsiaWQiOiJyaXNrLW1hbmFnZW1lbnQtYXBpIiwibWV0aG9kcyI6WyJyaXNrLW1hbmFnZW1lbnQtYXBpOnJlc3Q6cHVibGljOio6KiJdLCJyb2xlcyI6WyJyZWFkZXIiXSwicmVzb3VyY2VzIjpbImFjY291bnQ6JFVTRVJfSUQkOjgyZTYzZWQ2LWUwMTAtNDU2Yy1iZjhjLWQ3ZTg1MGRhNDU5ZCJdfV0sImlnbm9yZVJhdGVMaW1pdHMiOmZhbHNlLCJ0b2tlbklkIjoiMjAyMTAyMTMiLCJpbXBlcnNvbmF0ZWQiOmZhbHNlLCJyZWFsVXNlcklkIjoiNWVmYzRmYjZkODQyNmE2YmJlMzZjMDY5ZmNjNGE0NDEiLCJpYXQiOjE3NzUxMzg4MzN9.QPR1WfUgGFraQnngiJH13ng4Cr_Vc0eBb32mBxjCtFckWp7gV3kHDUYvkjuoNEdxXyjKf8FHvC5vbpglmLpIlI2yxgXbDW8tBYPcrzfRMFVakwy0sEyAVAB-c7DADFUdA_vk8p4k1UxYXsWyyRRPWyBAwG-6yXo3r9DT3ou4p1Daz6ytF1vWUsJ64X2wbW3C3PnMxrXHtFXZ41VtCKKlM9nP6rYv0vZbIIAUTNqOUWwwkctj3AgSuQKCh11u4vKc40sG1DLORyGXkE5brc8Orl7cDhZe1eQ62MIxGsdu29ZiANYM_LkJpWg_qFAL0WPGn5__sFcnjbxhtDBEnAPybgn-QNqmiNlCYWJBsuWx5PS9joZnsPq_fxQpEN6xIY1xY-a1yh26DAD_5Vo9rIOacxMD7txhnsQGy_ysBqeofNLprUPKiazucwyEqwRL23S0UolnxBLroRUcjT1AGCr0PC4_0JGOhngPTWc8Pi5l8IhHJmnaylrJSyCoXC4ReiqPsAkUji43KPAZixWEFc-rnxqRJO38vWUo0L4_qOskG3Zwd0bmm50PjBne_zW7JGEaVt09zSmfSgJJQFCsfCajsP8IldPTvdVRFLx1q-eG2cLGLYBLZeWl31UdL4gRU1QXwWz0ArixWzyLdjduXNiLTkdpYbUmfYUMG9aaBs6qx2Y"
ACCOUNT_ID = "82e63ed6-e010-456c-bf8c-d7e850da459d"

class TitleBar(QWidget): # Subclasse responsável pela renderização da barra de título sem bordas OS
    def __init__(self, parent): # Construtor principal
        super().__init__(parent) # Inicialização da superclasse QWidget
        self.parent = parent # Armazenamento de ponteiro para a janela mestre
        self.layout = QHBoxLayout() # Definição de layout em eixo horizontal
        self.layout.setContentsMargins(10, 0, 0, 0) # Supressão de padding interno
        
        self.title = QLabel("MILION Scanner") # Label textual de identificação
        self.title.setFont(QFont("Times New Roman", 13, QFont.Bold)) # Fonte parametrizada rigorosa
        
        self.btn_close = QPushButton("X") # Objeto QPushButton para interrupção de ciclo UI
        self.btn_close.setFixedSize(30, 30) # Definição estrita de Bounding Box
        self.btn_close.setStyleSheet("QPushButton { background-color: white; border: 1px solid gray; border-radius: 4px; } QPushButton:hover { background-color: red; color: white; }") # Definição CSS responsiva
        self.btn_close.clicked.connect(self.parent.close) # Mapping de sinal de clique
        
        self.layout.addWidget(self.title) # Anexação à árvore de renderização
        self.layout.addStretch() # Inserção de espaçador expansível
        self.layout.addWidget(self.btn_close) # Fixação de botão no limite direito
        self.setLayout(self.layout) # Commit do layout

class ThreadScanner(QThread): # Thread alocada para execução de processos I/O bound
    log_signal = pyqtSignal(str) # Tipagem de sinal inter-processo (String)
    dados_signal = pyqtSignal(list) # Tipagem de sinal inter-processo (List)
    progresso_signal = pyqtSignal(int, int) # Tipagem de sinal inter-processo bidimensional (Int, Int)
    finalizado_signal = pyqtSignal() # Sinal sem carga para notificação de encerramento
    
    def __init__(self): # Instanciador da classe assíncrona
        super().__init__() # Chamada de init da superclasse
        self.rodando = True # Flag atómica global de controlo de execução

    def calcular_periodo_m5(self): # Função geradora de timestamps exatos
        hoje = datetime.utcnow() # Obtenção de relógio UTC padrão
        dias_desde_segunda = hoje.weekday() # Extração do offset (Segunda=0, Terça=1, Quarta=2...)
        
        # Quarta-feira da semana passada às 04:00:00 UTC (Início da janela)
        quarta_passada = (hoje + timedelta(days=2 - dias_desde_segunda - 7)).replace(hour=4, minute=0, second=0, microsecond=0)
        
        # Quinta-feira da semana passada às 04:00:00 UTC (Base retroativa do limite de velas)
        quinta_passada = (hoje + timedelta(days=3 - dias_desde_segunda - 7)).replace(hour=4, minute=0, second=0, microsecond=0)
        
        # Parsing de objeto datetime para String padronizada ISO 8601 (Exigência REST API)
        start_iso = quinta_passada.strftime('%Y-%m-%dT%H:%M:%S.000Z')
        
        return start_iso, quarta_passada, quinta_passada # Retorno em Tuple contendo a string de injeção e datas para Log

    def agregar_volatilidade(self, velas, agrupamento): # Função matemática de downsampling de séries temporais
        if not velas or agrupamento <= 0: return 0 # Filtro de segurança anti-divisão por zero
        volatilidades = [] # Instanciação de buffer de memória
        for i in range(0, len(velas), agrupamento): # Loop iterativo fracionado pelo tamanho do bloco
            bloco = velas[i:i+agrupamento] # Extração do slice de matriz
            if len(bloco) == agrupamento: # Validação estrita de bloco completo
                high_max = max(v['high'] for v in bloco) # Leitura do valor máximo do bloco O(N)
                low_min = min(v['low'] for v in bloco) # Leitura do valor mínimo do bloco O(N)
                volatilidades.append(high_max - low_min) # Gravação da amplitude no buffer
        if not volatilidades: return 0 # Verificação de buffer vazio
        return sum(volatilidades) / len(volatilidades) # Cálculo da média aritmética simples

    def buscar_urls_api(self): # Rotina de resolução de DNS para Datacenters
        regioes = ['new-york', 'london', 'singapore', 'vint-hill'] # Lista estática de Clusters
        for r in regioes: # Iterador de descoberta
            if not self.rodando: break # Verificação de kill switch
            url = f"https://mt-client-api-v1.{r}.agiliumtrade.ai/users/current/accounts/{ACCOUNT_ID}/account-information" # Endpoint de Handshake
            try: # Proteção de I/O Network Exception
                res = requests.get(url, headers={"auth-token": META_TOKEN}, timeout=5, verify=False) # GET com Tolerância de 5s
                if res.status_code == 200: # Validação HTTP OK
                    self.log_signal.emit(f"Servidor estabelecido: {r.upper()}") # Emissão de log assíncrono
                    return f"https://mt-client-api-v1.{r}.agiliumtrade.ai", f"https://mt-market-data-client-api-v1.{r}.agiliumtrade.ai" # Retorno de FQDNs
            except: pass # Pass-through de erros de rota local
        return None, None # Retorno explícito nulo

    def extrair_dados_ativo(self, ativo, url_client, url_market, start_iso): # Worker atómico isolado
        try: # Bloco master do worker local
            res_price = requests.get(f"{url_client}/users/current/accounts/{ACCOUNT_ID}/symbols/{ativo}/current-price", headers={"auth-token": META_TOKEN}, timeout=10, verify=False) # Pedido REST Cotação
            if res_price.status_code != 200: return {'erro': f"Preço falhou HTTP {res_price.status_code}"} # Retorna código de erro para debug
            preco_dados = res_price.json() # Serialização JSON
            
            bid = preco_dados.get('bid') # GET bid
            ask = preco_dados.get('ask') # GET ask
            if not bid or not ask: return {'erro': "Bid/Ask nulos"} # Null safety
            
            mult = 100 if "JPY" in ativo else 10000 # Escala fracionária
            if ativo in ["BTCUSD", "US30", "USTEC"]: mult = 1 # Escala unitária
            spread = (ask - bid) * mult # Computação atrito
            
            endpoint_velas = f"{url_market}/users/current/accounts/{ACCOUNT_ID}/historical-market-data/symbols/{ativo}/timeframes/5m/candles" # Endpoint base
            
            # Submissão estrita com startTime e limit de 288 velas (janela de 24 horas exata em M5)
            parametros_velas = { 'startTime': start_iso, 'limit': 288 } # Parametrização URL Encoded
            
            res_velas = requests.get(endpoint_velas, headers={"auth-token": META_TOKEN}, params=parametros_velas, timeout=20, verify=False) # Pedido REST Velas Históricas
            if res_velas.status_code != 200: return {'erro': f"Velas falhou HTTP {res_velas.status_code}: {res_velas.text[:30]}"} # Retorna a string do erro da corretora
            velas = res_velas.json() # Serialização JSON
            if not velas: return {'erro': "Matriz de velas vazia"} # Empty safety
            
            liquidez_abs = sum(v.get('tickVolume', 0) for v in velas) / len(velas) # Computação paramétrica de TickVolume
            
            vol_m5_abs = self.agregar_volatilidade(velas, 1) # Downsampling Volatilidade M5
            vol_m15_abs = self.agregar_volatilidade(velas, 3) # Downsampling Volatilidade M15
            vol_m30_abs = self.agregar_volatilidade(velas, 6) # Downsampling Volatilidade M30
            vol_h1_abs = self.agregar_volatilidade(velas, 12) # Downsampling Volatilidade H1
            
            vol_m5_pct = (vol_m5_abs / ask) * 100 # Conversão Base 100 M5
            vol_m15_pct = (vol_m15_abs / ask) * 100 # Conversão Base 100 M15
            vol_m30_pct = (vol_m30_abs / ask) * 100 # Conversão Base 100 M30
            vol_h1_pct = (vol_h1_abs / ask) * 100 # Conversão Base 100 H1
            
            return { # Devolução válida encapsulada num dicionário
                'ativo': ativo, 'spread': spread, 'liq_abs': liquidez_abs, 
                'vol_m5': vol_m5_pct, 'vol_m15': vol_m15_pct, 'vol_m30': vol_m30_pct, 'vol_h1': vol_h1_pct
            }
        except requests.exceptions.Timeout: # Catch explícito de Timeout de Rede HTTP
            return {'erro': "Timeout de Rede"} # Reporta timeout
        except Exception as e: # Catch genérico do Python
            return {'erro': f"Falha interna: {str(e)}"} # Reporta falha estrutural do script

    def run(self): # Entrypoint de PThread principal
        self.log_signal.emit("Iniciando MILION Scanner (Processamento Paralelo)...") # Feedback Console
        url_client, url_market = self.buscar_urls_api() # Invocação de rotinas de DNS
        
        if not url_client or not self.rodando: # Validação estrita
            self.log_signal.emit("Falha Crítica: Conexão bloqueada.") # Emissão erro
            self.finalizado_signal.emit() # Kill View Status
            return # Stack pop
            
        start_iso, quarta_passada, quinta_passada = self.calcular_periodo_m5() # Instanciação temporal exata
        self.log_signal.emit(f"Analisando período (288 velas/24h): {quarta_passada.strftime('%d/%m %H:%M')} até {quinta_passada.strftime('%d/%m %H:%M')}") # Log do alvo
        
        try: # Bloco de isolamento de rede global
            res_sym = requests.get(f"{url_client}/users/current/accounts/{ACCOUNT_ID}/symbols", headers={"auth-token": META_TOKEN}, timeout=15, verify=False) # Get catálogo de instrumentos
            if res_sym.status_code != 200: # Validação Catalog HTTP
                self.log_signal.emit("Erro HTTP 500 no carregamento do catálogo.") # Emissão
                self.finalizado_signal.emit() # Release state
                return # Pop
                
            todos_simbolos = res_sym.json() # Conversão de binário para JSON Python List
            ativos_alvo = todos_simbolos[:1000] # Cap Máximo estrito de iteração
            total_ativos = len(ativos_alvo) # Armazenamento de dimensão da matriz
            
            self.log_signal.emit(f"Despachando {total_ativos} ativos (Max 5 conexões paralelas seguras)...") # Log Console
            
            dados_brutos = [] # Matriz estática agregadora de resultados limpos
            max_liquidez = 1 # Constante para normalização estatística em base 100
            processados = 0 # Contador iterativo local para barra de progresso
            erros_totais = 0 # Tracker local quantitativo de falhas
            ultimo_erro = "Nenhum" # String tracker do payload do último erro
            
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor: # Submissão de tarefas em Pool Assíncrona Limitada a 5
                futuros = {executor.submit(self.extrair_dados_ativo, ativo, url_client, url_market, start_iso): ativo for ativo in ativos_alvo} # Map comprehension de execução
                
                for futuro in concurrent.futures.as_completed(futuros): # Consumer loop assíncrono
                    if not self.rodando: # Kill switch check state
                        executor.shutdown(wait=False, cancel_futures=True) # Destroi workers do pool
                        self.log_signal.emit("Processo cancelado via painel de operador.") # Log console
                        break # Break out do loop
                        
                    resultado = futuro.result() # Leitura bloqueante de retorno do Futuro Python
                    processados += 1 # Incrementa integridade do batch
                    self.progresso_signal.emit(processados, total_ativos) # Despacha atualização matemática UI ProgressBar
                    
                    if resultado: # Validação Not Null
                        if 'erro' in resultado: # Condicional baseada na existência da chave de erro HTTP
                            erros_totais += 1 # Incrementa tracker
                            ultimo_erro = resultado['erro'] # Sobrescreve para debugar na tela
                            continue # Continua sem falhar aplicação
                            
                        if resultado['liq_abs'] > max_liquidez: # Algoritmo de deteção de máximo global 
                            max_liquidez = resultado['liq_abs'] # Override
                            
                        dados_brutos.append(resultado) # Ingestão Thread-Safe na matriz base
            
            if not dados_brutos: # Guard clause de falha absoluta do batch
                self.log_signal.emit(f"ERRO CRÍTICO: 0 ativos lidos. Falharam {erros_totais}. Último erro: {ultimo_erro}") # Log exato do payload da corretora
                self.finalizado_signal.emit() # Unlock Panel
                return # Halt Process

            self.log_signal.emit(f"Matriz concluída com {len(dados_brutos)} ativos. Aplicando Algoritmos...") # Process Log Step
            
            resultados = [] # Matriz estática formatada
            for d in dados_brutos: # Laço formatador e instanciador
                liq_pct = (d['liq_abs'] / max_liquidez) * 100 # Distribuição base 100
                spread_calc = d['spread'] if d['spread'] > 0 else 0.1 # Proteção Divisões ZDE
                
                score = (d['vol_h1'] * liq_pct) / spread_calc # Fórmula de Score Absoluto MILION
                
                resultados.append({ # Data Ingest Transform List Dict
                    'ativo': d['ativo'], 
                    'spread': d['spread'], 
                    'liq_pct': liq_pct, 
                    'vol_m5': d['vol_m5'], 
                    'vol_m15': d['vol_m15'], 
                    'vol_m30': d['vol_m30'], 
                    'vol_h1': d['vol_h1'], 
                    'score': score
                })
                
            resultados.sort(key=lambda x: x['score'], reverse=True) # Sort algorithm nativo O(N log N)
            self.dados_signal.emit(resultados) # Despacho Payload Frontend Render
            
        except Exception as e: # Proteção de topo de Try Catch
            self.log_signal.emit(f"Falha algorítmica fatal: {str(e)}") # Log de stack trace
            
        self.log_signal.emit("Scanner Encerrado.") # Log Terminante
        self.finalizado_signal.emit() # Destrava GUI via Signal

class AppScannerMetaApi(QMainWindow): # Definição Base de Main App GUI
    def __init__(self): # Constructor Local
        super().__init__() # Sys Alloc Call
        self.setWindowFlags(Qt.FramelessWindowHint) # Strict Frameless Override Parameter System
        self.setStyleSheet("background-color: #EAE6DF; color: black; font-family: 'Times New Roman'; font-size: 13px;") # Inject CSS Body Rule

        self.central = QWidget() # GUI Mount Node
        self.setCentralWidget(self.central) # Bind Root Node Central Frame
        self.layout_base = QVBoxLayout() # VBox Struct Build 
        self.central.setLayout(self.layout_base) # Setup VBox Constraint Flow X Y

        self.title_bar = TitleBar(self) # Inject Component Instance Memory Reference 
        self.layout_base.addWidget(self.title_bar) # Layout Target

        self.grupo_dados = QGroupBox("MILION Scanner Controlos") # Box Line Wrap Semantic Object Construct
        self.grupo_dados.setStyleSheet("QGroupBox { border: 1px solid gray; margin-top: 10px; } QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px; }") # Group Parameter Setup Margin Borders
        self.layout_dados = QHBoxLayout() # Layout Node HBox Level 2
        self.grupo_dados.setLayout(self.layout_dados) # Setup Struct

        estilo_botao = "QPushButton { background-color: white; border: 1px solid gray; border-radius: 4px; padding: 0 15px; } QPushButton:hover { background-color: #d0f0c0; } QPushButton:disabled { background-color: #e0e0e0; }" # Const String Rule Primary
        estilo_botao_parar = "QPushButton { background-color: white; border: 1px solid gray; border-radius: 4px; padding: 0 15px; } QPushButton:hover { background-color: #ffcccc; } QPushButton:disabled { background-color: #e0e0e0; }" # Const String Rule Secondary Kill 

        self.layout_dados.addStretch() # Spacer Box Empty Div Alignment

        self.btn_varrer = QPushButton("Iniciar Scanner") # UI Render Setup Label Run Wait Click 
        self.btn_varrer.setFixedHeight(30) # Height Strict
        self.btn_varrer.setStyleSheet(estilo_botao) # Load String Const Styling Formatter Target 
        self.btn_varrer.clicked.connect(self.iniciar_scanner) # Listener Dispatch Hook Setup System Run Func Callback
        self.layout_dados.addWidget(self.btn_varrer) # Node Element Pushed 

        self.btn_parar = QPushButton("Parar Processo") # UI Comp Cancel
        self.btn_parar.setFixedHeight(30) # Set Fix Bound Size
        self.btn_parar.setStyleSheet(estilo_botao_parar) # Attach Style Rule
        self.btn_parar.setEnabled(False) # Modify Boolean Flag Rendering Disabled Output Locked
        self.btn_parar.clicked.connect(self.parar_scanner) # Action Map Connect Hook 
        self.layout_dados.addWidget(self.btn_parar) # Commit Comp
        
        self.btn_exportar = QPushButton("Exportar Calc (.csv)") # Instancia botão de exportação nativo para LibreOffice
        self.btn_exportar.setFixedHeight(30) # Restrição de Altura Y
        self.btn_exportar.setStyleSheet(estilo_botao) # Aplicação de CSS paramétrico
        self.btn_exportar.setEnabled(False) # Inicia inativo (Sem dados para salvar)
        self.btn_exportar.clicked.connect(self.exportar_csv) # Link de event listener de I/O Discal
        self.layout_dados.addWidget(self.btn_exportar) # Inserção na ToolBar Superior

        self.layout_base.addWidget(self.grupo_dados) # Main Node Push End

        self.tabela = QTableWidget(0, 9) # Init 2D Visual Grid Dimension Pre-allocated
        self.tabela.setHorizontalHeaderLabels(["Ativo", "Spread", "Vol M5 (%)", "Vol M15 (%)", "Vol M30 (%)", "Vol H1 (%)", "Liquidez (%)", "Score", "Classificação"]) # Insert Map Index Target Labels Array
        self.tabela.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch) # Configuration Resize Event Viewport Window Bind Relative
        self.tabela.setStyleSheet("background-color: white; border: 1px solid gray;") # Force Bg Color 
        self.layout_base.addWidget(self.tabela) # Layout Setup Appended

        self.console_log = QTextEdit() # Init Visual TextArea Monitor Activity Watchdog Output
        self.console_log.setReadOnly(True) # Interaction Layer Lock Constraint Enforced
        self.console_log.setFixedHeight(120) # Bounding Limit Constraint True Height Limit Enforced
        self.console_log.setStyleSheet("background-color: white; border: 1px solid gray; font-family: 'Courier New'; font-size: 12px;") # Custom System CSS Properties Embedded 
        self.layout_base.addWidget(self.console_log) # Add Layout Struct Level Index Target 

        self.layout_rodape = QHBoxLayout() # Initialize Footer Flexbox
        
        self.lbl_status = QLabel("Status: Aguardando intervenção.") # Sub Label Feedback Visual
        self.lbl_status.setStyleSheet("font-size: 11px;") # Prop Scale Font
        self.layout_rodape.addWidget(self.lbl_status) # Insert Left Sub Flex 
        
        self.layout_rodape.addStretch() # Space Gap Center 

        self.barra_progresso = QProgressBar() # Prog Bar Component Native Init Memory Object
        self.barra_progresso.setFixedSize(190, 20) # Bounding Box Exata Fixa Dimensão
        self.barra_progresso.setStyleSheet("QProgressBar { border: 1px solid gray; background-color: white; text-align: center; font-size: 11px; } QProgressBar::chunk { background-color: #005A9E; }") # Force Override Style Progress Paint Rule Blue Active
        self.barra_progresso.setValue(0) # Logic Index Target Reset
        self.layout_rodape.addWidget(self.barra_progresso) # Right Sub Flex Layout Target Commit 
        
        self.layout_base.addLayout(self.layout_rodape) # View Frame Commit Paint Run Load 

        self.scanner_thread = None # Thread Handle Empty Safe Init

    def exportar_csv(self): # Método de I/O para geração de arquivo compatível com LibreOffice Calc
        caminho, _ = QFileDialog.getSaveFileName(self, "Salvar Ranking MILION", "ranking_milion.csv", "Arquivo CSV (*.csv)") # Invoca a janela nativa do SO (Ubuntu) para salvar o arquivo
        if caminho: # Verifica se o operador selecionou um caminho válido no File Explorer
            try: # Bloco de proteção de I/O de sistema de arquivos
                with open(caminho, mode='w', newline='', encoding='utf-8') as arquivo: # Abertura de stream de ficheiro em modo de escrita absoluta UTF-8
                    writer = csv.writer(arquivo, delimiter=';') # Instancia o escritor CSV forçando delimitador ponto-e-vírgula (Padrão nativo do LibreOffice Pt-BR)
                    
                    headers = [self.tabela.horizontalHeaderItem(i).text() for i in range(self.tabela.columnCount())] # Extrai dinamicamente os cabeçalhos da interface carregada em RAM
                    writer.writerow(headers) # Injeta a primeira linha no ficheiro (Header String)
                    
                    for linha in range(self.tabela.rowCount()): # Laço iterativo sobre as linhas da matriz visual Renderizada
                        row_data = [] # Buffer local de linha de dados iterativa
                        for coluna in range(self.tabela.columnCount()): # Laço iterativo sobre as colunas da grelha
                            item = self.tabela.item(linha, coluna) # Extrai o objeto lógico da célula QTableWidgetItem
                            row_data.append(item.text() if item else "") # Valida nulidade e extrai a string, adicionando ao array de buffer
                        writer.writerow(row_data) # Realiza o Commit do buffer de linha no ficheiro de disco em escrita sequencial
                        
                self.escrever_log(f"Ranking exportado com sucesso e formatado para Calc: {caminho}") # Feedback de sucesso IO no log do painel
            except Exception as e: # Captura ampla de erros de permissão CHMOD ou Disco Full
                self.escrever_log(f"Falha de I/O na exportação para disco local: {str(e)}") # Feedback Traceback de erro no log

    def atualizar_progresso(self, atual, total): # Callback de Atualização Interthread Async
        if total > 0: # ZDE Guard 
            pct = int((atual / total) * 100) # Fast Float Div Int Cast Floor Round Percentual Math 
            self.barra_progresso.setValue(pct) # Write Prop State Model View Updater Native Call C++

    def escrever_log(self, msg): # Call Writer Log Formatter String IO View Stream Out UI Sync 
        agora = datetime.now().strftime("%H:%M:%S") # Timestamp Extractor Syscall
        linha = f"[{agora}] {msg}" # Interpolate String Type
        self.console_log.append(linha) # Append Memory Block Text Node Graph DOM
        self.lbl_status.setText(f"Status: {msg}") # Label Setter Overwrite Current Set Target
        self.console_log.verticalScrollBar().setValue(self.console_log.verticalScrollBar().maximum()) # Scroll Anchor Lock Update Repaint Trigger 

    def desenhar_tabela(self, dados): # Payload Parser Matrix 2D To GUI List Node Array Append Builder
        if not dados: return # Guard block contra arrays vazios Null Reference Prevention Loop Check Safety
        
        self.tabela.setRowCount(len(dados)) # Size Adapt Array Target Rows Dimension Y 
        max_score = dados[0]['score'] if dados else 1 # Extraction Top Score Normalizer Peak Divisor Reference Target 
        
        for linha, item in enumerate(dados): # Loop List Runtime Execute Fetch Cycle Array Build Map Render Flow
            # Parse Formatador String Duplo Flutuante 2D Exigência Absoluta Regra
            str_ativo = item['ativo'] 
            str_spread = f"{item['spread']:.2f}" 
            str_vol_m5 = f"{item['vol_m5']:.2f}%" 
            str_vol_m15 = f"{item['vol_m15']:.2f}%" 
            str_vol_m30 = f"{item['vol_m30']:.2f}%" 
            str_vol_h1 = f"{item['vol_h1']:.2f}%" 
            str_liq = f"{item['liq_pct']:.2f}%" 
            str_score = f"{item['score']:.2f}" 
            
            pct_relativa = (item['score'] / max_score) * 100 # Compute Relative Power Output Scaler Metrics Base 100 Alg Math System Routine Target
            
            if pct_relativa >= 75: # Top Quarter Condition Evaluator If Branch Logic Tree System Code Block Sequence
                texto_classe = "Ótimo" 
                cor_fundo = QColor("#4A90E2") 
                cor_fonte = Qt.white 
            elif pct_relativa >= 45: # Mid High Evaluator
                texto_classe = "Bom" 
                cor_fundo = QColor("#90EE90") 
                cor_fonte = Qt.black 
            elif pct_relativa >= 20: # Mid Low Evaluator
                texto_classe = "Regular" 
                cor_fundo = QColor("#FFD700") 
                cor_fonte = Qt.black 
            else: # Bottom Quarter Evaluator
                texto_classe = "Ruim" 
                cor_fundo = QColor("#FF6B6B") 
                cor_fonte = Qt.white 

            self.tabela.setItem(linha, 0, QTableWidgetItem(str_ativo)) # Insert Column Target Node Row Item Object Builder
            self.tabela.setItem(linha, 1, QTableWidgetItem(str_spread)) # Insert Cell
            self.tabela.setItem(linha, 2, QTableWidgetItem(str_vol_m5)) # Insert Cell
            self.tabela.setItem(linha, 3, QTableWidgetItem(str_vol_m15)) # Insert Cell
            self.tabela.setItem(linha, 4, QTableWidgetItem(str_vol_m30)) # Insert Cell
            self.tabela.setItem(linha, 5, QTableWidgetItem(str_vol_h1)) # Insert Cell
            self.tabela.setItem(linha, 6, QTableWidgetItem(str_liq)) # Insert Cell
            self.tabela.setItem(linha, 7, QTableWidgetItem(str_score)) # Insert Cell
            
            celula_classe = QTableWidgetItem(texto_classe) # Object Allocation Node Item Struct Data View Custom Cell Paint Target
            celula_classe.setBackground(cor_fundo) # Prop Config Color Bg Target Set Memory Reference Paint Overwrite 
            celula_classe.setForeground(cor_fonte) # Prop Config Color Fg Target Text Paint Loop Flow Context Method Object Element Complete
            celula_classe.setTextAlignment(Qt.AlignCenter) # Aesthetic Property Alignment Format CSS Protocol Rule Set True Center Render Engine Call Valid Exec
            self.tabela.setItem(linha, 8, celula_classe) # Complete Injection Final Output Table Array 

    def iniciar_scanner(self): # Handler System Initializer Event View Connect Protocol Execution Control Logic Target Start Thread Async Exec Pool Setup
        if self.scanner_thread and self.scanner_thread.isRunning(): return # Mutex State Check Is Active Block User Action Event Check True Output Null Done
        
        self.btn_varrer.setEnabled(False) # Modify View State Lock False Flag Parameter Override OK Target UI Setup Constraint Apply Rule Active Yes 
        self.btn_parar.setEnabled(True) # Modify View Set Switch Action True Enable Flag Change Event State Rule Flow Accept Request Prop Call Exec
        self.btn_exportar.setEnabled(False) # Bloqueia tentativa de exportação de UI de tabela vazia Lock State Change Property Value Parameter Flag Override Safe Validation Control
        self.tabela.setRowCount(0) # Flush Clear Buffer Virtual Grid Memory Reset View Sync Update DOM Table Empty Rule Call Clean Array List Structure OK
        self.barra_progresso.setValue(0) # Reset Prop Component Visual
        
        self.scanner_thread = ThreadScanner() # Factory Class Construct Setup Class Address Thread Controller Object Build Call Init Execute
        self.scanner_thread.log_signal.connect(self.escrever_log) # Binding Process Connect Signal Emmit Routine Link Address Target Execution Thread Logic Flow IO System
        self.scanner_thread.dados_signal.connect(self.desenhar_tabela) # Binding Signal Memory Allocation Buffer Delivery Dispatch Struct Object Payload Link Reference
        self.scanner_thread.progresso_signal.connect(self.atualizar_progresso) # Binding Event Integer Sync Status Protocol Control UI Signal Native Setup Bridge Execute End 
        self.scanner_thread.finalizado_signal.connect(self.libertar_interface) # Binding Null Status View Release State Unlock System Controller Call Thread Exit Stop Clean Action Finish
        self.scanner_thread.start() # Dispatch Thread Start Hardware System Request Routine Async Queue Target Context Allocation Wait Flow Setup Engine Done 

    def parar_scanner(self): # Func System OS Level Abort Request Call Halt Execution Control Soft Thread Kill Hook Override Internal Sequence Break Logic Evaluator Parameter Check Loop Validate Protocol Shutdown Execute Action 
        if self.scanner_thread and self.scanner_thread.isRunning(): # Valid Type And State Check Evaluator True Branch Execute Condition Eval Check Address Type Native Function Alive Validation 
            self.scanner_thread.rodando = False # State Flip True to False Trigger Break Routine Break Execution While Conditional Break Override Action Call Evaluated Value Modified Check Thread Exit Path OK Target Parameter Met Stop Safe 
            self.btn_parar.setEnabled(False) # Prevent Double Click Spam Override System Property Valid Action Protocol Constraint Limit Enforced True Result Output Process Control UI Validation Finish Update Action Exec Done
            self.escrever_log("Interrupção solicitada. Aguarde o final do ciclo local e terminação das conexões ativas...") # UI Text Feedback String IO Out Stream Writer Target Append Node Process Flow End OK Wait Done  

    def libertar_interface(self): # End Hook Cleanup GUI Lock Swap State Release Action 
        self.btn_varrer.setEnabled(True) # Free Parameter Constraint
        self.btn_parar.setEnabled(False) # Lock Sequence Kill Button Target
        
        if self.tabela.rowCount() > 0: # Valida se existem dados mapeados nativos no DOM renderizado para exportar 
            self.btn_exportar.setEnabled(True) # Liberta e Ativa a Trigger Sequence Action do Export Engine CSV IO Local System OS Filesystem Interaction Permit Granted Flag Access Allow File Writing Target Logic Exec Condition Evaluation Routine Verify Property Content Condition OK Valid Data Extracted Table Memory Read True Exec Action Modify

if __name__ == "__main__": # Root Scope Initialization Execution Context Validator Guard Call Method Interpreter Init Startup Routine Boilerplate Check Native Code
    app = QApplication(sys.argv) # Boot Setup Graphic Context Thread Engine Application Run Main Event System Init System Context Args Parsing Execution Base Start App Framework Loop Wait Task Stack Push Engine Initialization Protocol
    janela = AppScannerMetaApi() # Boot View Target Render Initialization App Frame Construction Protocol Memory Assembly Map UI Node Graph Instance Build
    janela.showMaximized() # Manipulate View Display Flag Hint Window Engine Frame Override Command Param Output Request OK Action Draw Max Scale Viewport
    sys.exit(app.exec_()) # Transition Execution Main Event Thread Native Engine Wait State Action Loop System Callback Cleanup Protocol Destroy Objects Free Ram Code Exit Clean OK Stop