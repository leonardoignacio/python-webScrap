#pip install pandas xlsxwriter
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import logging
import time

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

class MercadoLivreBot:
    def __init__(self, produto):
        self.produto = produto
        self.data_atual = datetime.now().strftime("%d-%m-%Y")
        self.nome_arquivo = f"Relatorio_ML_{self.produto.replace(' ', '_')}.xlsx"
        self.aba_nome = f"ML_{self.produto[:10]}_{self.data_atual}"
        self.dados = []

        # Configurações Headless
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        self.driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
        self.wait = WebDriverWait(self.driver, 10)

    def executar_busca(self):
        logging.info(f"🔎 Buscando por {self.produto}...")
        self.driver.get("https://www.mercadolivre.com.br")
        
        busca = self.wait.until(EC.element_to_be_clickable((By.ID, "cb1-edit")))
        busca.send_keys(self.produto + Keys.ENTER)
        
        # Filtro opcional de Frete Grátis
        try:
            filtro = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//span[contains(text(), 'Frete grátis')]")))
            filtro.click()
            time.sleep(2)
        except:
            logging.warning("Filtro de frete não aplicado.")

        self.driver.execute_script("window.scrollTo(0, 1000);")
        time.sleep(2)

    def extrair_dados(self):
        logging.info("📊 Extraindo e tratando dados...")
        itens = self.driver.find_elements(By.CLASS_NAME, "ui-search-layout__item")
        
        for item in itens[:30]: # Pegamos os top 30
            try:
                titulo = item.find_element(By.CSS_SELECTOR, "h2, h3").text
                
                # Limpeza de Preço: "2.500" -> 2500.0 (Float para o Excel)
                preco_raw = item.find_element(By.CLASS_NAME, "andes-money-amount__fraction").text
                preco_limpo = float(preco_raw.replace('.', '').replace(',', '.'))
                
                link = item.find_element(By.TAG_NAME, "a").get_attribute("href")
                
                try:
                    vendedor = item.find_element(By.CSS_SELECTOR, ".ui-search-official-store-label, .ui-search-item__group__element--official-store").text
                except:
                    vendedor = "Particular"

                self.dados.append({
                    'Produto': titulo,
                    'Preço (R$)': preco_limpo,
                    'Vendedor': vendedor,
                    'Link': link
                })
            except:
                continue
        self.driver.quit()

    def gerar_excel_formatado(self):
        if not self.dados:
            logging.error("Nenhum dado capturado.")
            return

        df = pd.DataFrame(self.dados)
        
        # Criando o arquivo Excel com formatação
        with pd.ExcelWriter(self.nome_arquivo, engine='xlsxwriter') as writer:
            df.to_excel(writer, sheet_name=self.aba_nome, index=False)
            
            workbook  = writer.book
            worksheet = writer.sheets[self.aba_nome]

            # --- DEFINIÇÃO DE ESTILOS ---
            header_format = workbook.add_format({
                'bold': True, 'text_wrap': True,
                'valign': 'top', 'fg_color': '#FFE600', # Amarelo Mercado Livre
                'border': 1
            })
            
            money_format = workbook.add_format({'num_format': 'R$ #,##0.00', 'font_color': '#008000'})

            # Aplicar cabeçalho colorido
            for col_num, value in enumerate(df.columns.values):
                worksheet.write(0, col_num, value, header_format)

            # Ajustar largura das colunas e formatar preços
            worksheet.set_column('A:A', 50) # Produto
            worksheet.set_column('B:B', 15, money_format) # Preço
            worksheet.set_column('C:C', 25) # Vendedor
            worksheet.set_column('D:D', 40) # Link

        logging.info(f"✅ Relatório Profissional Gerado: {self.nome_arquivo}")

if __name__ == "__main__":
    p = input("Produto para o Relatório Sênior: ")
    bot = MercadoLivreBot(p)
    bot.executar_busca()
    bot.extrair_dados()
    bot.gerar_excel_formatado()