"""Escreva os testes do novo desafio.
Renomeie este arquivo para test_inscricoes.py quando iniciar a implementação.
Use a fixture driver de conftest.py. Para preparar estado, pode usar
urllib.request com POST /api/reset e POST /api/inscricoes.
As ações e verificações do fluxo avaliado devem usar a interface.
Execute sequencialmente: o reset restaura todo o estado de inscrições.
"""



import urllib.request
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

BASE_URL = "http://127.0.0.1:8000"


class InscricoesPage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 5)

    def abrir(self):
        self.driver.get(f"{BASE_URL}/inscricoes")
        self.wait.until(EC.visibility_of_element_located((By.ID, "nome")))
        return self

    def preencher_e_confirmar(self, nome, email, curso_valor=""):
        campo_nome = self.driver.find_element(By.ID, "nome")
        campo_nome.clear()
        campo_nome.send_keys(nome)

        campo_email = self.driver.find_element(By.ID, "email")
        campo_email.clear()
        campo_email.send_keys(email)

        select_curso = Select(self.driver.find_element(By.ID, "curso"))
        select_curso.select_by_value(str(curso_valor))

        self.driver.find_element(By.ID, "confirmar").click()

    def mensagem_sucesso(self):
        elem = self.wait.until(EC.visibility_of_element_located((By.ID, "sucesso")))
        self.wait.until(lambda d: elem.text.strip() != "")
        return elem.text.strip()

    def mensagem_erro(self):
        elem = self.wait.until(EC.visibility_of_element_located((By.ID, "erro")))
        self.wait.until(lambda d: elem.text.strip() != "")
        return elem.text.strip()

    def texto_lista(self):
        elem = self.wait.until(EC.presence_of_element_located((By.ID, "lista")))
        return elem.text

    def cancelar_primeira_inscricao(self):
        btn = self.wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "[data-testid^='cancelar-']"))
        )
        btn.click()


@pytest.fixture(autouse=True)
def resetar_sistema():
    req = urllib.request.Request(f"{BASE_URL}/api/reset", data=b"", method="POST")
    with urllib.request.urlopen(req):
        pass


# --- FAMÍLIA 1: FLUXOS VÁLIDOS (2 casos) ---

def test_ct01_inscricao_valida(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Maria Silva", "maria@ads.local", "1")
    assert page.mensagem_sucesso() != ""
    assert "Maria Silva" in page.texto_lista()


def test_ct02_mesmo_email_em_outro_curso(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Maria Silva", "maria@ads.local", "1")
    assert page.mensagem_sucesso() != ""

    page.preencher_e_confirmar("Maria Silva", "maria@ads.local", "2")
    assert page.mensagem_sucesso() != ""
    assert "curso 2" in page.texto_lista()


# --- FAMÍLIA 2: OBRIGATÓRIOS E FORMATO (3 casos) ---

def test_ct03_nome_vazio(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("   ", "maria@ads.local", "1")
    assert "Nome deve ter de 3 a 60 caracteres" in page.mensagem_erro()
    assert "maria@ads.local" not in page.texto_lista()


def test_ct04_email_invalido(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Maria Silva", "email_sem_arroba", "1")
    assert "E-mail inválido" in page.mensagem_erro()
    assert "Maria Silva" not in page.texto_lista()


def test_ct05_curso_ausente(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Maria Silva", "maria@ads.local", "")
    assert "Curso obrigatório" in page.mensagem_erro()
    assert "Maria Silva" not in page.texto_lista()


# --- FAMÍLIA 3: VALORES-LIMITE DE NOME (4 casos: 2, 3, 60, 61) ---

def test_ct06_nome_2_caracteres_invalido(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Ab", "ab@ads.local", "1")
    assert "Nome deve ter de 3 a 60 caracteres" in page.mensagem_erro()
    assert "ab@ads.local" not in page.texto_lista()


def test_ct07_nome_3_caracteres_valido(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Ana", "ana@ads.local", "1")
    assert page.mensagem_sucesso() != ""
    assert "Ana" in page.texto_lista()


def test_ct08_nome_60_caracteres_valido(driver):
    nome_60 = "A" * 60
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar(nome_60, "a60@ads.local", "1")
    assert page.mensagem_sucesso() != ""
    assert nome_60 in page.texto_lista()


def test_ct09_nome_61_caracteres_invalido(driver):
    nome_61 = "A" * 61
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar(nome_61, "a61@ads.local", "1")
    assert "Nome deve ter de 3 a 60 caracteres" in page.mensagem_erro()
    assert "a61@ads.local" not in page.texto_lista()


# --- FAMÍLIA 4: REGRAS COM ESTADO (3 casos) ---

def test_ct10_duplicidade_maiusculas_e_espacos(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Joao Pedro", "joao@ads.local", "1")
    assert page.mensagem_sucesso() != ""

    page.preencher_e_confirmar("Joao Pedro", "  JOAO@ADS.LOCAL  ", "1")
    assert "Inscrição já existente" in page.mensagem_erro()


def test_ct11_lotacao_terceira_inscricao(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Aluno Um", "u1@ads.local", "1")
    assert page.mensagem_sucesso() != ""
    page.preencher_e_confirmar("Aluno Dois", "u2@ads.local", "1")
    assert page.mensagem_sucesso() != ""

    page.preencher_e_confirmar("Aluno Tres", "u3@ads.local", "1")
    assert "Curso sem vagas" in page.mensagem_erro()
    assert "Aluno Tres" not in page.texto_lista()


def test_ct12_cancelamento_libera_vaga(driver):
    page = InscricoesPage(driver).abrir()
    page.preencher_e_confirmar("Aluno Um", "u1@ads.local", "1")
    assert page.mensagem_sucesso() != ""
    page.preencher_e_confirmar("Aluno Dois", "u2@ads.local", "1")
    assert page.mensagem_sucesso() != ""

    page.cancelar_primeira_inscricao()
    assert "Inscrição cancelada" in page.mensagem_sucesso()

    page.preencher_e_confirmar("Aluno Tres", "u3@ads.local", "1")
    assert page.mensagem_sucesso() != ""
    assert "Aluno Tres" in page.texto_lista()