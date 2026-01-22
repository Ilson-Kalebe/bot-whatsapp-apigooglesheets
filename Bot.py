# TESTE FUNCIONAL 15-09-2024

import os.path
import random
import pandas as pd
import urllib
from urllib.parse import quote
import time
from datetime import datetime, date

from selenium import webdriver
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException

from selenium.webdriver.common.keys import Keys


from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# TEMPOS ALEATÓRIOS
ciclo_navegador = random.randint(30, 50)
ciclo_envio_mensagem = random.randint(30, 50)
reiniciar_ciclo = random.randint(30, 40)


# CHROME
servico = Service(ChromeDriverManager().install())


# INICIANDO NAVEGOR CHROME
navegador = webdriver.Chrome(service=servico)


# IDs DE CONEXÃO COM O GOOGLE SHEETS
ESCOPO = ['https://www.googleapis.com/auth/spreadsheets.readonly']
IDGOOGLESHEETS = '******ID-PLANILHA GOOGLE SHEETS'
IDTABELA = 'TESTE!A2:Z1000'

# CONEXÃO GOOGLE SHEETS
def GOOGLESHEETS():
    creds = None
    if os.path.exists('****ARQUIVO JSON COM TOKEN'):
        creds = Credentials.from_authorized_user_file('***ARQUIVO JSON COM TOKEN', ESCOPO)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', ESCOPO)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    try:
        service = build('sheets', 'v4', credentials=creds)
        sheet = service.spreadsheets()
        result = sheet.values().get(spreadsheetId=IDGOOGLESHEETS,
                                    range=IDTABELA).execute()
        return result.get('values', [])
    except HttpError as err:
        print(err)
        return []

# INICIO DA AUTOMOÇÃO DE ENVIO DE MENSAGEM
def enviar_mensagens():
    dados = GOOGLESHEETS()
    if not dados:
        print("ERRO01")
        return    ##### ERRO01 - VERRIFIQUE A CONEXAÇÃO COM O GOLLE SHEETS(IDGOOGLESHEETS, IDTABELA E ESCOPO) 
#                                CASO APRESENTE O ERRO NO TOKEN, APAGUE NA PASTA DE DESTINO DO SCRIPT, O SCRIPT
#                                GERA OUTRO AUTOMATICAMENTE.
    contador = 0
    # LOCALIZAÇÇÃO DA COLUNA NA TABELA
    for coluna in dados:
        nome = coluna[0]
        #link = coluna[11]
        telefone = coluna[1]
        data = coluna[2]

# CONFIGURAÇÃO DE DATA - NO CODIGO ATUAL A FUNÇÃO DE ENVIO DE MENSAGEM SÓ ACONTECE SE A DATA APRENSATADA NA BASE DE DADOS FOR IGUAL A DATA APRESENTADA NA SAIDA DOS DADOS.
        try:
            data = datetime.strptime(data, "%Y-%m-%d").date()
            print(f"DATA ATUAL: {date.today()}")
            print(f"DATA INDICADA NA TABELA: {data}  ")
        except ValueError:
            print(f"DATA INVALIDA {data}")
            continue


# CONFIGURAÇÃO DE ENVIO DE MENSAGEM
        if date.today() == data:
            mensagem = f"Olá *{nome}*,\n\nAgradecemos por escolher nossos serviços! Para garantir que estamos atendendo às suas expectativas, convidamos você a participar de nossa pesquisa de satisfação. Sua opinião é fundamental para avaliarmos a qualidade dos nossos produtos/serviços e possibilitar melhorias.\n\nLink da Pesquisa:\n\n\nAtenciosamente,\n*Equipe 299 Imports*"

            linkWpp = f"https://web.whatsapp.com/send?phone={telefone}&text={quote(mensagem)}"
            navegador.get(linkWpp)
        else:
            # print(f"Número inválido: {telefone}")
            continue
        try:
            #COMFIRMAR QUE TELA DO WHATSAPP CARREGOU POR COMPLETO
            wait = WebDriverWait(navegador, 60)
            wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="main"]/footer/div[1]/div/span[2]/div/div[2]/div[2]/button')))
        except TimeoutException:
            # IDENTIFICAR NUMERO INVALIDO E PROSSEGUIR PARA O PROXIMO
            print(f"Número inválido: {telefone}")
            continue
       


        
        # ENVIAR MENSAGEM 
        wait.until(EC.presence_of_element_located((By.XPATH, '//*[@id="main"]/footer/div[1]/div/span[2]/div/div[2]/div[2]/button')))
        navegador.find_element(By.XPATH, '//*[@id="main"]/footer/div[1]/div/span[2]/div/div[2]/div[2]/button/span').click()
        navegador.find_element(By.XPATH, '//*[@id="main"]/footer/div[1]/div/span/div/div/div/div[4]/div/span/button/div/div/div[1]/span').click()
        time.sleep(ciclo_envio_mensagem)
        
        
        # INICIAR CONTATOR DE ENVIO POR MENSAGEM ENVIADA
        contador += 1

        if contador == 5:
            # RENICIAR O CICLO DE ENVIO DE MENSAGEM APÓS ENVIAR 5 CONTATOS 
            time.sleep(reiniciar_ciclo)
            # REINICIAR CONTADOR 
            contador = 0

#PROSSEGUIR MESMO APÓS O CHORME IDENTIFICAR A AUTOMATIZAÇÃO 
def main():
    navegador.get("https://web.whatsapp.com/")
    if "WhatsApp" not in navegador.title:
        input("Por favor, faça o login no WhatsApp Web e pressione Enter para continuar...")

    wait = WebDriverWait(navegador, 60)
    wait.until(EC.presence_of_element_located((By.ID, 'side')))

    #ENVIAR MENSAGEM 
    enviar_mensagens()

    # FECHAR NAVEGADOR APOS EXECUTAR O CODIGO - CORRIGIR DEPOIS PARA DESCONECTAR O WHATSAPP 
    navegador.quit()

if __name__ == '__main__':
    main()