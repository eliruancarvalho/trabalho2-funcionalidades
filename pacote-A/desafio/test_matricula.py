"""
DESAFIO A - Trabalho 2: portal de Matrícula Acadêmica (Selenium + pytest)

Complete conforme o Guia do Aluno (Trabalho 2 > Desafio A): pelo menos 10 casos
especificados (R1 a R7) e pelo menos 8 automatizados aqui.

Sistema: python ../../../app/app.py   (http://localhost:5000/matricula/login)
Executar: pytest -v --html=relatorio.html     ($env:HEADLESS="1" para rodar sem janela)
"""


import json
import re
import urllib.request
import pytest

from pages.matricula_pages import ComprovantePage, DisciplinasPage, LoginMatriculaPage


def api_post(url, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else b""
    req = urllib.request.Request(
        url, data=data, method="POST", headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req) as resp:
        return resp.status, resp.read().decode("utf-8")


def obter_disciplinas(base_url):
    with urllib.request.urlopen(f"{base_url}/api/disciplinas") as resp:
        dados = json.loads(resp.read().decode("utf-8"))
    return dados if isinstance(dados, list) else dados.get("disciplinas", dados.get("itens", []))


def escolher_sem_choque(disciplinas, quantidade):
    escolhidas = []
    horarios = set()
    for d in disciplinas:
        h = d.get("horario")
        if h not in horarios:
            escolhidas.append(d["codigo"])
            horarios.add(h)
        if len(escolhidas) == quantidade:
            break
    return escolhidas


def escolher_com_choque(disciplinas):
    por_horario = {}
    for d in disciplinas:
        h = d.get("horario")
        por_horario.setdefault(h, []).append(d["codigo"])
        if len(por_horario[h]) >= 2:
            return por_horario[h][:2]
    return []


@pytest.fixture(autouse=True)
def sistema_zerado(base_url):
    api_post(f"{base_url}/api/admin/reset")


def fazer_login(driver, base_url, matricula="20260001", senha="senha123"):
    login = LoginMatriculaPage(driver, base_url).abrir()
    login.entrar(matricula, senha)
    return DisciplinasPage(driver, base_url)


# CT01 - R1: Login válido abre a oferta
def test_ct01_login_valido(driver, base_url):
    disc_page = fazer_login(driver, base_url)
    disc_page.aguardar_carregar()
    assert "/matricula/disciplinas" in driver.current_url


# CT02 e CT03 - R1: Login inválido (parametrizado)
@pytest.mark.parametrize("matricula,senha", [
    ("20260001", "senha_errada"),
    ("99999999", "senha123"),
])
def test_ct02_ct03_login_invalido(driver, base_url, matricula, senha):
    login = LoginMatriculaPage(driver, base_url).abrir()
    login.entrar(matricula, senha)
    assert "Matrícula ou senha inválidas." in login.mensagem_erro()


# CT04 - R2: Acesso direto sem login redireciona para login
def test_ct04_acesso_sem_login(driver, base_url):
    DisciplinasPage(driver, base_url).abrir_direto()
    assert "/matricula/login" in driver.current_url


# CT05 - R3: Nenhuma disciplina selecionada (limite 0)
def test_ct05_nenhuma_disciplina(driver, base_url):
    disc_page = fazer_login(driver, base_url)
    disc_page.aguardar_carregar()
    disc_page.confirmar()
    assert "Selecione ao menos uma disciplina." in disc_page.mensagem_erro()


# CT06 - R3 e R7: Matrícula com 1 disciplina (limite mínimo) e redução de vaga
def test_ct06_uma_disciplina_sucesso_e_vaga(driver, base_url):
    codigos = escolher_sem_choque(obter_disciplinas(base_url), 1)
    disc_page = fazer_login(driver, base_url)
    disc_page.aguardar_carregar()
    vagas_antes = disc_page.vagas(codigos[0])

    disc_page.selecionar(codigos)
    disc_page.confirmar()

    comp = ComprovantePage(driver)
    assert "Matrícula realizada com sucesso!" in comp.mensagem_sucesso()
    assert re.search(r"COMP-\d{6}", comp.codigo_comprovante())
    assert codigos[0] in comp.disciplinas_texto()

    # Confirma redução de 1 vaga via outro aluno
    disc_page2 = fazer_login(driver, base_url, matricula="20260002")
    assert disc_page2.vagas(codigos[0]) == vagas_antes - 1


# CT07 - R3 e R7: Matrícula com 5 disciplinas (limite máximo válido)
def test_ct07_cinco_disciplinas_sucesso(driver, base_url):
    codigos = escolher_sem_choque(obter_disciplinas(base_url), 5)
    disc_page = fazer_login(driver, base_url)
    disc_page.selecionar(codigos)
    disc_page.confirmar()

    comp = ComprovantePage(driver)
    assert "Matrícula realizada com sucesso!" in comp.mensagem_sucesso()
    texto = comp.disciplinas_texto()
    for c in codigos:
        assert c in texto


# CT08 - R3: Mais de 5 disciplinas (limite 6)
def test_ct08_seis_disciplinas_rejeitado(driver, base_url):
    todas = [d["codigo"] for d in obter_disciplinas(base_url)][:6]
    disc_page = fazer_login(driver, base_url)
    disc_page.selecionar(todas)
    disc_page.confirmar()
    assert "Máximo de 5 disciplinas por semestre." in disc_page.mensagem_erro()


# CT09 - R4: Choque de horário
def test_ct09_choque_de_horario(driver, base_url):
    par_choque = escolher_com_choque(obter_disciplinas(base_url))
    disc_page = fazer_login(driver, base_url)
    disc_page.selecionar(par_choque)
    disc_page.confirmar()
    assert "Choque de horário entre disciplinas selecionadas." in disc_page.mensagem_erro()


# CT10 - R5: Disciplina sem vagas
def test_ct10_vagas_esgotadas(driver, base_url):
    disciplinas = obter_disciplinas(base_url)
    # Pega a disciplina com menos vagas para esgotar rapidamente via API
    alvo = min(disciplinas, key=lambda d: d.get("vagas_restantes", d.get("vagas", 999)))
    codigo = alvo["codigo"]
    qtd_vagas = alvo.get("vagas_restantes", alvo.get("vagas", 0))

    for i in range(1, qtd_vagas + 1):
        api_post(f"{base_url}/api/matriculas", {"aluno": f"2026{i:04d}", "disciplinas": [codigo]})

    disc_page = fazer_login(driver, base_url, matricula="20260199")
    disc_page.selecionar([codigo])
    disc_page.confirmar()
    assert f"Vagas esgotadas: {codigo}." in disc_page.mensagem_erro()


# CT11 - R6: Matrícula única por semestre
def test_ct11_matricula_duplicada(driver, base_url):
    codigo = escolher_sem_choque(obter_disciplinas(base_url), 1)[0]
    api_post(f"{base_url}/api/matriculas", {"aluno": "20260001", "disciplinas": [codigo]})

    disc_page = fazer_login(driver, base_url, matricula="20260001")
    disc_page.selecionar([codigo])
    disc_page.confirmar()
    assert "Aluno já possui matrícula neste semestre." in disc_page.mensagem_erro()