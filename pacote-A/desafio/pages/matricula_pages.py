"""Page Objects do portal de Matrícula Acadêmica - DESAFIO A (complete).

Telas: /matricula/login, /matricula/disciplinas e o comprovante.
Localizadores disponíveis (inspecione com F12 para confirmar):
  login:        #matricula, #senha, #btn-entrar, #mensagem-erro
  disciplinas:  #tabela-disciplinas, #chk-<CODIGO> (ex.: #chk-ES3), #btn-confirmar,
                #mensagem-erro, [data-testid='disc-<CODIGO>'] .vagas
  comprovante:  #mensagem-sucesso, #comprovante, #disciplinas-matriculadas
Modelo: ../../../solucao-professor/python/pages/
"""


from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class LoginMatriculaPage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 5)

    def abrir(self):
        self.driver.get(f"{self.base_url}/matricula/login")
        self.wait.until(EC.visibility_of_element_located((By.ID, "matricula")))
        return self

    def entrar(self, matricula, senha):
        campo_mat = self.wait.until(EC.visibility_of_element_located((By.ID, "matricula")))
        campo_mat.clear()
        campo_mat.send_keys(matricula)

        campo_senha = self.driver.find_element(By.ID, "senha")
        campo_senha.clear()
        campo_senha.send_keys(senha)

        self.driver.find_element(By.ID, "btn-entrar").click()

    def mensagem_erro(self):
        elem = self.wait.until(EC.visibility_of_element_located((By.ID, "mensagem-erro")))
        return elem.text.strip()


class DisciplinasPage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, 5)

    def abrir_direto(self):
        self.driver.get(f"{self.base_url}/matricula/disciplinas")
        return self

    def aguardar_carregar(self):
        self.wait.until(EC.visibility_of_element_located((By.ID, "tabela-disciplinas")))
        return self

    def selecionar(self, codigos):
        self.aguardar_carregar()
        for codigo in codigos:
            chk = self.wait.until(EC.element_to_be_clickable((By.ID, f"chk-{codigo}")))
            if not chk.is_selected():
                chk.click()

    def confirmar(self):
        btn = self.wait.until(EC.element_to_be_clickable((By.ID, "btn-confirmar")))
        btn.click()

    def vagas(self, codigo):
        elem = self.wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, f"[data-testid='disc-{codigo}'] .vagas"))
        )
        return int(elem.text.strip())

    def mensagem_erro(self):
        elem = self.wait.until(EC.visibility_of_element_located((By.ID, "mensagem-erro")))
        return elem.text.strip()


class ComprovantePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)

    def mensagem_sucesso(self):
        elem = self.wait.until(EC.visibility_of_element_located((By.ID, "mensagem-sucesso")))
        return elem.text.strip()

    def codigo_comprovante(self):
        elem = self.wait.until(EC.visibility_of_element_located((By.ID, "comprovante")))
        return elem.text.strip()

    def disciplinas_texto(self):
        elem = self.wait.until(EC.visibility_of_element_located((By.ID, "disciplinas-matriculadas")))
        return elem.text.strip()