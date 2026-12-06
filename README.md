# Trabalho 2 - Testes Funcionais (Engenharia de Software III)

**Equipe:** Eli Ruan dos Santos Carvalho / Carlos Eduardo Coutinho Barbosa
**Ambiente:** Windows 11 | Python 3.12.10 | Selenium | pytest 9.1.1 | pytest-html 4.2.0 | Chrome

## Estrutura do Repositorio
- pacote-A/: Exemplo resolvido (Sabor Express) e Desafio A (Matricula Academica com Page Objects)
- pacote-B/: Exemplo resolvido (Login) e Desafio B (Inscricoes em Minicursos)
- projeto-anterior/: Sistema de Pizzaria (pizzaria.py) e suite automatizada (test_pizzaria_integration.py)
- matriz_casos_de_teste.csv: Especificacao dos casos de teste
- resultados/: Relatorios HTML das 3 execucoes de cada suite
- relatorio.pdf e slides.pdf: Documentacao e apresentacao (Pacote B)

## Como executar
1. Instale as dependencias: python -m pip install flask selenium pytest pytest-html
2. Suba o Sistema A (porta 5000) e/ou Sistema B (porta 8000) com python app.py.
3. Execute pytest -v --html=relatorio.html dentro da pasta do desafio desejado.


**Vídeo da Apresentação (Pacote B):** [Assistir no YouTube: [https://youtu.be/rdB63XycNt0]
