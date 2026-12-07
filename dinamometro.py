import sys
import os
import glob
import warnings
import pandas as pd
import pandas_ta as ta
import numpy as np
from numba import njit
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QTextEdit, QGroupBox
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QObject
from PyQt5.QtGui import QCursor

warnings.filterwarnings("ignore")

# =========================================================================================
# CONSTANTES DE CONFIGURAÇÃO DO MOTOR
# =========================================================================================
BANCA_INICIAL = 100.00
RISCO_POR_TRADE_PCT = 2.0
PASTA_BASE = "/home/vianasc/BotForex"
ARQUIVO_SENTINELA = f"{PASTA_BASE}/config_M5_M15.csv"
ARQUIVO_SPREADS = f"{PASTA_BASE}/Spreads_Oficiais_Exness.csv"
PASTAS_TIMEFRAMES = [(f"{PASTA_BASE}/Candles M5", "M5"), (f"{PASTA_BASE}/Candles M15", "M15")]

FIBO_RETRACOES = np.array([0.382, 0.500, 0.618, 0.786], dtype=np.float64)
SL_TESTES = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.5], dtype=np.float64)
TP_TESTES = np.array([1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 7.0, 10.0], dtype=np.float64)

# =========================================================================================
# MOTOR MATEMÁTICO COMPILADO (NUMBA) - AGORA COM BLINDAGEM DE SPREAD
# =========================================================================================
@njit
def motor_cacador_graal(highs, lows, atrs, s_highs, s_lows, impulsos, f_ins, sls, tps, spread_chart):
    tamanho = len(highs)
    num_ins = len(f_ins)
    num_sls = len(sls)
    num_tps = len(tps)
    res = np.zeros((num_sls, num_tps, num_ins, 3), dtype=np.float64)
    
    for i in range(21, tamanho - 1):
        impulso = impulsos[i]
        if impulso < 0.0001: continue
        atr = atrs[i] if atrs[i] > 0.0001 else 1.0
        
        limite_busca = i + 2000
        if limite_busca > tamanho: limite_busca = tamanho
            
        for idx_sl in range(num_sls):
            # A MÁGICA ACONTECE AQUI: O SL absorve o tamanho do ATR + a gordura do Spread da Corretora
            dist_sl = (atr * sls[idx_sl]) + spread_chart 
            
            for idx_tp in range(num_tps):
                dist_tp = atr * tps[idx_tp]
                payoff_trade = tps[idx_tp] / sls[idx_sl]
                
                for idx_in in range(num_ins):
                    # --- Lógica CALL ---
                    n_ent_c = s_highs[i] - (impulso * f_ins[idx_in])
                    p_sl_c = n_ent_c - dist_sl # Stop Loss realocado e protegido pelo spread
                    p_tp_c = n_ent_c + dist_tp
                    
                    if lows[i] <= n_ent_c and highs[i] >= n_ent_c and lows[i] > p_sl_c:
                        for j in range(i+1, limite_busca):
                            if lows[j] <= p_sl_c:
                                res[idx_sl, idx_tp, idx_in, 1] += 1
                                res[idx_sl, idx_tp, idx_in, 2] -= 1.0
                                break
                            if highs[j] >= p_tp_c:
                                res[idx_sl, idx_tp, idx_in, 0] += 1
                                res[idx_sl, idx_tp, idx_in, 2] += payoff_trade
                                break

                    # --- Lógica PUT ---
                    n_ent_v = s_lows[i] + (impulso * f_ins[idx_in])
                    p_sl_v = n_ent_v + dist_sl # Stop Loss realocado e protegido pelo spread
                    p_tp_v = n_ent_v - dist_tp
                    
                    if highs[i] >= n_ent_v and lows[i] <= n_ent_v and highs[i] < p_sl_v:
                        for j in range(i+1, limite_busca):
                            if highs[j] >= p_sl_v:
                                res[idx_sl, idx_tp, idx_in, 1] += 1
                                res[idx_sl, idx_tp, idx_in, 2] -= 1.0
                                break
                            if lows[j] <= p_tp_v:
                                res[idx_sl, idx_tp, idx_in, 0] += 1
                                res[idx_sl, idx_tp, idx_in, 2] += payoff_trade
                                break
    return res

# =========================================================================================
# CLASSES DE INFRAESTRUTURA DA INTERFACE
# =========================================================================================
class RedirecionadorSaida(QObject):
    texto_escrito = pyqtSignal(str)
    def write(self, texto):
        self.texto_escrito.emit(str(texto))
    def flush(self):
        pass

class DinamometroThread(QThread):
    log_signal = pyqtSignal(str)
    finalizado_signal = pyqtSignal()

    def run(self):
        self.iniciar_varredura()
        self.finalizado_signal.emit()
        
    def log(self, mensagem, quebra_linha=True):
        if quebra_linha:
            self.log_signal.emit(mensagem + "\n")
        else:
            self.log_signal.emit(mensagem)

    def carregar_spreads(self):
        # Módulo de pré-ignição para carregar o arquivo CSV de Spreads da Exness
        if not os.path.exists(ARQUIVO_SPREADS):
            self.log("⚠️ ALERTA: Arquivo Spreads_Oficiais_Exness.csv não encontrado. Rodando com spread ZERO.")
            return {}
            
        try:
            df_spreads = pd.read_csv(ARQUIVO_SPREADS, sep=',')
            df_spreads.columns = [c.upper().strip() for c in df_spreads.columns]
            
            # Limpa o 'z' minúsculo do final do nome (ex: AUDCADz vira AUDCAD)
            df_spreads['ATIVO'] = df_spreads['ATIVO'].str.replace(r'Z$', '', regex=True, flags=re.IGNORECASE) if 'ATIVO' in df_spreads.columns else df_spreads.iloc[:, 0].str.replace(r'Z$', '', regex=True, flags=re.IGNORECASE)
            
            # Define as colunas corretas caso o nome fuja um pouco do padrão
            col_ativo = 'ATIVO' if 'ATIVO' in df_spreads.columns else df_spreads.columns[0]
            col_spread = 'SPREAD_PIPS' if 'SPREAD_PIPS' in df_spreads.columns else df_spreads.columns[-1]
            
            dicionario = dict(zip(df_spreads[col_ativo], df_spreads[col_spread]))
            self.log(f"📊 Câmbio de Spreads calibrado! {len(dicionario)} ativos mapeados da Exness.")
            return dicionario
        except Exception as e:
            self.log(f"❌ PANE NA LEITURA DE SPREADS: {e}")
            return {}

    def processar_ativo(self, arquivo, timeframe_nome, dicionario_spreads):
        ativo = os.path.basename(arquivo).replace('.csv', '')
        try:
            df = pd.read_csv(arquivo)
            df.columns = [c.upper().strip() for c in df.columns]
            
            colunas_tempo = [c for c in df.columns if 'DATE' in c or 'TIME' in c]
            if not colunas_tempo: return None
                
            col_tempo = colunas_tempo[0]
            df['Datetime'] = pd.to_datetime(df[col_tempo], errors='coerce')
            df = df.dropna(subset=['Datetime']).sort_values('Datetime').reset_index(drop=True)
            
            if len(df) < 500: return None
            
            df.rename(columns={'OPEN': 'Open', 'HIGH': 'High', 'LOW': 'Low', 'CLOSE': 'Close'}, inplace=True)
            df.ta.atr(length=14, append=True)
            df = df.dropna().reset_index(drop=True)
            
            highs, lows = df['High'].values, df['Low'].values
            colunas_atr = [c for c in df.columns if 'ATR' in c.upper()]
            if not colunas_atr: return None
            atrs = df[colunas_atr[0]].values
            
            s_highs = pd.Series(highs).shift(1).rolling(21).max().values
            s_lows = pd.Series(lows).shift(1).rolling(21).min().values
            impulsos = np.nan_to_num(s_highs - s_lows, nan=0.0)

            # ==============================================================
            # CÁLCULO DINÂMICO DE SPREAD PARA O GRÁFICO (A MECÂNICA FINA)
            # ==============================================================
            spread_pips = float(dicionario_spreads.get(ativo, 0.0))
            
            # Detecta qual o multiplicador correto baseado na nomenclatura do ativo
            if 'JPY' in ativo or 'XAG' in ativo or 'NOK' in ativo or 'SEK' in ativo or 'ZAR' in ativo:
                multiplicador_pip = 0.01
            elif 'XAU' in ativo:
                multiplicador_pip = 0.1 # Padrão Exness para Gold
            elif 'BTC' in ativo or 'US30' in ativo or 'US500' in ativo or 'UK100' in ativo or 'FR40' in ativo:
                multiplicador_pip = 1.0 # Índices e Criptos correm pontos inteiros
            else:
                multiplicador_pip = 0.0001 # Padrão Forex (EURUSD, GBPUSD, etc)
                
            spread_chart = spread_pips * multiplicador_pip
            # ==============================================================
            
            # Envia a matriz e o Spread convertido para o Motor em C
            res_matriz = motor_cacador_graal(highs, lows, atrs, s_highs, s_lows, impulsos, FIBO_RETRACOES, SL_TESTES, TP_TESTES, spread_chart)
            
            best_cfg = None
            melhor_lucro_usd = -9999.0
            risco_usd = BANCA_INICIAL * (RISCO_POR_TRADE_PCT / 100.0)
            
            for idx_sl, sl_val in enumerate(SL_TESTES):
                for idx_tp, tp_val in enumerate(TP_TESTES):
                    for idx_in, f_in in enumerate(FIBO_RETRACOES):
                        wins = res_matriz[idx_sl, idx_tp, idx_in, 0]
                        losses = res_matriz[idx_sl, idx_tp, idx_in, 1]
                        saldo_r = res_matriz[idx_sl, idx_tp, idx_in, 2]
                        total = wins + losses
                        
                        if total > 20:
                            wr = wins / total
                            if wr >= 0.25:
                                lucro_liquido_usd = saldo_r * risco_usd
                                if lucro_liquido_usd > melhor_lucro_usd:
                                    melhor_lucro_usd = lucro_liquido_usd
                                    best_cfg = {
                                        'Ativo': ativo,
                                        'Timeframe': timeframe_nome,
                                        'Fibo': f_in,
                                        'SL_ATR': sl_val,
                                        'TP_ATR': tp_val,
                                        'Payoff': f"{tp_val/sl_val:.1f}:1",
                                        'Winrate_%': round(wr * 100, 2),
                                        'Sinais': int(total),
                                        'Spread_Pips': spread_pips, # Guardado no log para auditoria
                                        'Lucro_USD': f"${lucro_liquido_usd:.2f}"
                                    }
            return best_cfg
        except Exception as e:
            self.log(f"\n⚠️ PANE CRÍTICA NO ATIVO {ativo}: {e}")
            return None

    def iniciar_varredura(self):
        self.log("🚀 MODO TORQUE ATIVADO (V17.7) | PROTEÇÃO DE SPREAD ATIVADA")
        import re # Necessário para a limpeza de regex no carregamento de spreads
        dicionario_spreads = self.carregar_spreads()
        
        lista_laudos_globais = []
        
        for pasta, timeframe in PASTAS_TIMEFRAMES:
            if not os.path.exists(pasta):
                self.log(f"⚠️ DIRETÓRIO INACESSÍVEL: {pasta}")
                continue
                
            arquivos = glob.glob(f"{pasta}/*.csv")
            if not arquivos:
                self.log(f"⚠️ PÁTIO VAZIO: {pasta}")
                continue

            self.log(f"=======================================================")
            self.log(f"⚙️ INICIANDO TIMEFRAME: {timeframe} | {len(arquivos)} ATIVOS NA MESA")
            self.log(f"=======================================================")
            
            resultados = []
            contador = 1
            total = len(arquivos)
            
            for arquivo in arquivos:
                ativo_nome = os.path.basename(arquivo).replace('.csv', '')
                self.log(f"[{contador}/{total}] Processando {ativo_nome}...", quebra_linha=False)
                
                # Injeta os spreads na rotina do ativo
                resultado = self.processar_ativo(arquivo, timeframe, dicionario_spreads)
                
                if resultado is not None:
                    resultados.append(resultado)
                    self.log(f" ✅ LIDO! (Spread Refletido: {resultado['Spread_Pips']} pips)")
                else:
                    self.log(" ❌ REJEITADO (Sem dados ou reprovado)")
                    
                contador += 1
            
            df_final = pd.DataFrame(resultados)
            
            if not df_final.empty:
                df_final['Valor'] = df_final['Lucro_USD'].replace(r'[\$,]', '', regex=True).astype(float)
                df_final = df_final.sort_values(by='Valor', ascending=False).drop(columns=['Valor'])
                
                arquivo_final = f"{pasta}/laudo_graal_{timeframe}.csv"
                df_final.to_csv(arquivo_final, index=False)
                lista_laudos_globais.append(df_final)
            else:
                self.log(f"\n⚠️ ALERTA: Nenhum ativo no {timeframe} passou nos testes.\n")

        self.log("\n=======================================================")
        self.log("🧠 INICIANDO A COMPILAÇÃO DO MAPA MESTRE DA SENTINELA...")
        
        if not lista_laudos_globais:
            self.log("❌ FALHA GERAL: Nenhum ativo rendeu lucro.")
            return
            
        df_total = pd.concat(lista_laudos_globais, ignore_index=True)
        df_total['Lucro_Num'] = df_total['Lucro_USD'].replace(r'[\$,]', '', regex=True).astype(float)
        
        df_total = df_total.sort_values(by='Lucro_Num', ascending=False)
        df_mestre = df_total.drop_duplicates(subset=['Ativo'], keep='first').copy()
        
        colunas_finais = ['Ativo', 'Timeframe', 'Fibo', 'SL_ATR', 'TP_ATR', 'Payoff', 'Winrate_%', 'Sinais', 'Spread_Pips', 'Lucro_USD']
        df_mestre = df_mestre[colunas_finais]
        df_mestre = df_mestre.sort_values(by='Ativo')
        
        df_mestre.to_csv(ARQUIVO_SENTINELA, index=False)
        
        self.log(f"🏆 MAPA MESTRE GERADO: {ARQUIVO_SENTINELA}")
        self.log(f"🔥 Total de Ativos blindados com Spread real: {len(df_mestre)}")
        self.log("=======================================================\n")

# =========================================================================================
# COMPONENTES VISUAIS DA INTERFACE GRÁFICA (LATARIA WINDOWS 11 STYLE)
# =========================================================================================
class BarraTitulo(QWidget):
    fechar_janela = pyqtSignal()
    
    def __init__(self, titulo):
        super().__init__()
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 0, 10, 0)
        
        self.lbl_titulo = QLabel(titulo)
        self.lbl_titulo.setStyleSheet("font-weight: bold; color: black;")
        
        self.btn_fechar = QPushButton("X")
        self.btn_fechar.setFixedSize(30, 30)
        self.btn_fechar.setCursor(QCursor(Qt.PointingHandCursor))
        self.btn_fechar.clicked.connect(self.fechar_janela.emit)
        self.btn_fechar.setStyleSheet("""
            QPushButton { background-color: transparent; border: none; font-weight: bold; font-size: 14px; }
            QPushButton:hover { background-color: #d32f2f; color: white; border-radius: 4px; }
        """)
        
        layout.addWidget(self.lbl_titulo)
        layout.addStretch()
        layout.addWidget(self.btn_fechar)

class InterfaceDinamometro(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.showMaximized()
        
        self.thread_motor = None
        
        self.configurar_estilos_qss()
        self.construir_lataria()
        self.redirecionar_terminal()

    def configurar_estilos_qss(self):
        estilo_global = """
        QWidget { background-color: #EAE6DF; font-family: 'Times New Roman'; font-size: 13px; color: black; }
        QLabel#legenda_pequena { font-size: 11px; }
        QPushButton { background-color: white; border: 1px solid gray; border-radius: 4px; height: 30px; }
        QPushButton:hover { background-color: #f5f5f5; }
        QTextEdit, QLineEdit { background-color: white; border: 1px solid gray; padding: 5px; }
        QTextEdit:focus, QLineEdit:focus { border: 1px solid #005A9E; }
        QGroupBox { border: 1px solid gray; margin-top: 15px; border-radius: 2px; }
        QGroupBox::title { subcontrol-origin: margin; subcontrol-position: top center; padding: 0 5px; }
        """
        self.setStyleSheet(estilo_global)

    def construir_lataria(self):
        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        
        layout_principal = QVBoxLayout(widget_central)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        self.barra_superior = BarraTitulo("🔬 DINAMÔMETRO V17.7 - PROTEÇÃO DE SPREAD")
        self.barra_superior.fechar_janela.connect(self.close)
        layout_principal.addWidget(self.barra_superior)

        layout_conteudo = QVBoxLayout()
        layout_conteudo.setContentsMargins(20, 20, 20, 20)

        grupo_controles = QGroupBox("PAINEL DE CONTROLE DA SENTINELA")
        layout_controles = QVBoxLayout(grupo_controles)
        
        self.btn_iniciar = QPushButton("ACIONAR DINAMÔMETRO (START)")
        self.btn_iniciar.clicked.connect(self.rodar_motor)
        self.btn_iniciar.setCursor(QCursor(Qt.PointingHandCursor))
        
        legenda = QLabel("Analisa M5 e M15. Agora injetando spreads diretamente no Stop Loss (Blindagem Exness).")
        legenda.setObjectName("legenda_pequena")
        legenda.setAlignment(Qt.AlignCenter)

        layout_controles.addWidget(self.btn_iniciar)
        layout_controles.addWidget(legenda)
        layout_conteudo.addWidget(grupo_controles)

        grupo_log = QGroupBox("TERMINAL DO MOTOR")
        layout_log = QVBoxLayout(grupo_log)
        
        self.console_saida = QTextEdit()
        self.console_saida.setReadOnly(True)
        layout_log.addWidget(self.console_saida)
        layout_conteudo.addWidget(grupo_log)

        layout_principal.addLayout(layout_conteudo)

    def redirecionar_terminal(self):
        self.redirecionador = RedirecionadorSaida()
        sys.stdout = self.redirecionador
        self.redirecionador.texto_escrito.connect(self.atualizar_console)

    def atualizar_console(self, texto):
        cursor = self.console_saida.textCursor()
        cursor.movePosition(cursor.End)
        cursor.insertText(texto)
        self.console_saida.setTextCursor(cursor)
        self.console_saida.ensureCursorVisible()
        
    def rodar_motor(self):
        self.btn_iniciar.setEnabled(False)
        self.btn_iniciar.setText("PROCESSANDO...")
        self.console_saida.clear()
        
        self.thread_motor = DinamometroThread()
        self.thread_motor.log_signal.connect(self.atualizar_console)
        self.thread_motor.finalizado_signal.connect(self.motor_parou)
        self.thread_motor.start()

    def motor_parou(self):
        self.btn_iniciar.setEnabled(True)
        self.btn_iniciar.setText("ACIONAR DINAMÔMETRO (START)")

if __name__ == '__main__':
    import re
    app = QApplication(sys.argv)
    janela = InterfaceDinamometro()
    janela.show()
    sys.exit(app.exec_())