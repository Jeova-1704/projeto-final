# -*- coding: utf-8 -*-
"""
Gera a apresentacao PSO+NB Chagas sobre o canvas visual do PPTX original.
Preserva todos os GROUP shapes (decoracoes) e atualiza apenas textboxes.
Resultados da execucao com remocao de leakage (DependNOVA + o2_ por prefixo):
  NB:     AUC=0.71, Acc=0.34, R+=0.91, F1+=0.40, F1-=0.23
  PSO+NB: AUC=0.69, Acc=0.79, R+=0.48, F1+=0.53, F1-=0.87
"""

from lxml import etree
from pptx import Presentation
from pptx.oxml.ns import qn

SRC  = r'C:\projetos\topicos-avancados-computacao-inteligente\projeto-final\Apresentação - 2506.pptx'
DEST = r'C:\projetos\topicos-avancados-computacao-inteligente\projeto-final\Apresentação - 2506.pptx'

# ─── Paleta ────────────────────────────────────────────────────────────────────
C_LABEL  = '6B7BC9'
C_NAVY   = '1E2761'
C_BODY   = '2A3052'
C_LIGHT  = 'E2E6F5'
C_MUTED  = '8FA0DB'
C_WHITE  = 'FFFFFF'
C_ACCENT = 'C7CFEC'
C_DARK   = '5A6285'

F_BODY  = 'Calibri (MS)'
F_TITLE = 'Arimo Bold'


# ─── XML helpers ───────────────────────────────────────────────────────────────
def _rpr(sz_pt, bold=False, color='2A3052', font='Calibri (MS)'):
    rPr = etree.Element(qn('a:rPr'), attrib={
        'lang': 'pt-BR', 'altLang': 'en-US',
        'b': '1' if bold else '0',
        'sz': str(int(sz_pt * 100)),
        'dirty': '0',
    })
    sf = etree.SubElement(rPr, qn('a:solidFill'))
    etree.SubElement(sf, qn('a:srgbClr'), attrib={'val': color})
    etree.SubElement(rPr, qn('a:latin'), attrib={'typeface': font})
    return rPr


def _make_para(text, bold=False, color=C_BODY, sz=21, font=F_BODY):
    p = etree.Element(qn('a:p'))
    r = etree.SubElement(p, qn('a:r'))
    r.append(_rpr(sz, bold, color, font))
    t = etree.SubElement(r, qn('a:t'))
    t.text = text
    return p


def _empty_para():
    p = etree.Element(qn('a:p'))
    etree.SubElement(p, qn('a:endParaRPr'), attrib={'lang': 'pt-BR', 'dirty': '0'})
    return p


def set_tf(slide, name, rows):
    sh = next((s for s in slide.shapes if s.name == name), None)
    if sh is None or not sh.has_text_frame:
        return
    txBody = sh.text_frame._txBody
    for p in txBody.findall(qn('a:p')):
        txBody.remove(p)
    for row in rows:
        if row == '':
            txBody.append(_empty_para())
        else:
            if isinstance(row, str):
                row = {'text': row}
            txBody.append(_make_para(
                text  = row.get('text', ''),
                bold  = row.get('bold', False),
                color = row.get('color', C_BODY),
                sz    = row.get('sz', 21),
                font  = row.get('font', F_BODY),
            ))


# ══════════════════════════════════════════════════════════════════════════════
prs    = Presentation(SRC)
slides = prs.slides

# ── SLIDE 1 — CAPA ────────────────────────────────────────────────────────────
s = slides[0]
set_tf(s, 'TextBox 9',  [{'text': 'TOPICOS AVANCADOS EM COMPUTACAO INTELIGENTE - UPE',
                           'bold': True, 'color': C_MUTED, 'sz': 18}])
set_tf(s, 'TextBox 10', [
    {'text': 'PSO + Naive Bayes:', 'bold': True, 'color': C_WHITE, 'sz': 46, 'font': F_TITLE},
    {'text': 'Predicao de Mortalidade', 'bold': True, 'color': C_WHITE, 'sz': 46, 'font': F_TITLE},
    {'text': 'na Doenca de Chagas', 'bold': True, 'color': C_WHITE, 'sz': 46, 'font': F_TITLE},
])
set_tf(s, 'TextBox 11', [{'text': 'PSO', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 12', [{'text': 'NB',  'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 13', [{'text': 'Chagas', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 8',  [{'text': 'Prof. Me. Elisson da Silva Rocha - Universidade de Pernambuco',
                           'bold': False, 'color': '9AA6D4', 'sz': 18}])
set_tf(s, 'TextBox 14', [{'text': 'Jeova Bezerra Leite - Marcos Pierre de Melo Monteiro - Joao Lucas Soares Cordeiro de Souza',
                           'bold': True, 'color': C_LIGHT, 'sz': 21}])

# ── SLIDE 2 — CONTEXTO ────────────────────────────────────────────────────────
s = slides[1]
set_tf(s, 'TextBox 6', [
    {'text': 'CONTEXTO DO TRABALHO', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'Da atividade ao artigo escolhido', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
])
set_tf(s, 'TextBox 4', [{'text': 'O QUE FOI PEDIDO', 'bold': True, 'color': C_MUTED, 'sz': 18}])
set_tf(s, 'TextBox 7', [
    {'text': 'Replicar um artigo cientifico, apresentando o codigo, a metodologia de extracao e uso dos dados, e comparar os resultados com os originais.',
     'bold': False, 'color': C_LIGHT, 'sz': 21},
])
set_tf(s, 'TextBox 8', [
    {'text': 'Escolhemos a Opcao 1: PSO + Naive Bayes para predicao de mortalidade em pacientes com Doenca de Chagas (Coimbra et al., SBMAC 2026).',
     'bold': False, 'color': C_ACCENT, 'sz': 21},
])
set_tf(s, 'TextBox 5', [
    {'text': 'O QUE FIZEMOS', 'bold': True, 'color': C_LABEL, 'sz': 18},
    '',
    '',
    {'text': 'Implementamos PSO + Naive Bayes conforme o artigo, com 50 particulas x 200 iteracoes em espaco de 542 dimensoes (101 features + 440 instancias + 1 var_smoothing).',
     'bold': False, 'color': C_BODY, 'sz': 22.5},
    {'text': 'Identificamos dois tipos de leakage: colunas o2_* (follow-up) e DependNOVA - coluna que codifica o desfecho como valor=1 para 100% dos 134 mortos.',
     'bold': False, 'color': C_BODY, 'sz': 22.5},
    {'text': 'Com dados limpos: NB AUC=0,71 (artigo: 0,59) e PSO ganho real de +0,45 em Acuracia e +0,64 em F1 dos sobreviventes.',
     'bold': True, 'color': C_NAVY, 'sz': 22.5},
])
set_tf(s, 'TextBox 9', [
    {'text': 'A abordagem combina PSO para selecao simultanea de variaveis, instancias e hiperparametros com o classificador probabilistico Naive Bayes Gaussiano, aplicada a Coorte SaMi-Trop (551 pacientes, 24,32% de mortalidade).',
     'bold': False, 'color': C_DARK, 'sz': 21},
])

# ── SLIDE 3 — O PROBLEMA (Dataset + Doenca de Chagas) ────────────────────────
s = slides[2]
set_tf(s, 'TextBox 23', [
    {'text': 'O PROBLEMA', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'Doenca de Chagas e dados desbalanceados', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
    {'text': 'A DC afeta ~5,7 milhoes na America Latina; 30% desenvolvem cardiopatia grave. A previsao de mortalidade nos proximos 2 anos e o alvo do estudo.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 24', [
    {'text': 'Prever morte de um paciente chagasico em 2 anos usando apenas dados do baseline clinico - sem variaveis de acompanhamento - com dados fortemente desbalanceados (24,32% de mortalidade) e o desafio central.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
# Cabecalho da tabela
set_tf(s, 'TextBox 25', [{'text': 'Dataset', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 28', [{'text': 'Pacientes', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 32', [{'text': 'Classe', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 35', [{'text': 'Alvo', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 41', [{'text': 'Split Treino/Teste', 'bold': True, 'color': C_WHITE, 'sz': 21}])
# Linhas da tabela
set_tf(s, 'TextBox 42', [{'text': 'Subconjunto', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 26', [{'text': 'SaMi-Trop', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 27', [{'text': 'PLOS NTD 2022', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 29', [{'text': '551', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 30', [{'text': '134 (24,32%)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 31', [{'text': '417 (75,68%)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 33', [{'text': 'Obito (cl. 1)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 34', [{'text': 'Vivo (cl. 0)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 36', [{'text': 'death_2', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 37', [{'text': '101 variaveis', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 38', [{'text': '440 (80%)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 39', [{'text': '111 (20%)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 40', [{'text': 'estratificado', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 43', [{'text': 'SaMi-Trop', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 44', [{'text': '80/20 estratif.', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])

# ── SLIDE 4 — OS ALGORITMOS ───────────────────────────────────────────────────
s = slides[3]
set_tf(s, 'TextBox 4', [
    {'text': 'OS ALGORITMOS', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'PSO e Naive Bayes - como funcionam', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
    '',
    {'text': 'PSO (Particle Swarm Optimization)', 'bold': True, 'color': C_NAVY, 'sz': 22.5},
    {'text': 'Metaheuristica inspirada em passaros em bando. Cada particula navega o espaco de solucoes usando a propria experiencia (pbest) e a experiencia coletiva do enxame (gbest).',
     'bold': False, 'color': C_BODY, 'sz': 21},
    {'text': 'v(t+1) = w*v(t) + c1*r1*(pbest - x) + c2*r2*(gbest - x)',
     'bold': True, 'color': C_DARK, 'sz': 19.5, 'font': 'Courier New'},
    '',
    {'text': 'Naive Bayes Gaussiano', 'bold': True, 'color': C_NAVY, 'sz': 22.5},
    {'text': 'Classificador probabilistico baseado no Teorema de Bayes com suposicao de independencia entre variaveis e distribuicao Gaussiana das features continuas.',
     'bold': False, 'color': C_BODY, 'sz': 21},
    {'text': 'P(C|x) proporcional P(C) * prod P(xj|C)   com   P(xj|C) ~ N(mu_Cj, sigma^2_Cj + eps)',
     'bold': True, 'color': C_DARK, 'sz': 19.5, 'font': 'Courier New'},
    '',
    {'text': 'Funcao Objetivo (Coimbra et al.)', 'bold': True, 'color': C_NAVY, 'sz': 22.5},
    {'text': 'F_obj = (F1_C0 x 0.5) + (F1_C1 x 0.5) - (1/128) x N^2',
     'bold': True, 'color': C_DARK, 'sz': 19.5, 'font': 'Courier New'},
    {'text': 'O termo N^2 penaliza quadraticamente o numero de variaveis selecionadas, forcando modelos esparsos e interpretaveis.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])

# ── SLIDE 5 — METODOLOGIA ─────────────────────────────────────────────────────
s = slides[4]
set_tf(s, 'TextBox 20', [{'text': '542', 'bold': True, 'color': C_NAVY, 'sz': 58.5, 'font': F_TITLE}])
set_tf(s, 'TextBox 15', [{'text': 'dimensoes por particula', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 16', [
    {'text': 'METODOLOGIA', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'Parametros PSO (replicacao do artigo)', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
])
set_tf(s, 'TextBox 17', [{'text': ' ', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 18', [
    {'text': 'Para replicar fielmente o artigo, usamos exatamente os mesmos parametros. Cada particula tem 542 dimensoes: 101 para features (baseline sem leakage), 440 para instancias de treino, 1 para var_smoothing do NB.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 19', [
    {'text': 'O threshold de 0,7 (features) e 0,5 (instancias) define a mascara binaria de selecao. PSO usa decaimento linear de w e c1, e a penalidade 1/128 x N^2 e quadratica.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 21', [{'text': 'Parametro', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 22', [{'text': 'Valor (igual ao artigo)', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 23', [{'text': 'N_particulas: 50  |  N_iter: 200  |  V_max: +/-0.5',
                           'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 24', [{'text': 'Inercia w: 0.9->0.4  |  Cognitivo c1: 1.6->2.0  |  Social c2: 2.0 (fixo)',
                           'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 25', [{'text': 'Feat_thresh: 0.7  |  Inst_thresh: 0.5  |  Penalidade P: 1/128',
                           'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 26', [{'text': 'Configuracao geral', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 27', [{'text': 'Dinamica adaptativa', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 28', [{'text': 'Selecao e penalizacao', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])

# ── SLIDE 6 — RESULTADOS NB BASELINE ─────────────────────────────────────────
s = slides[5]
set_tf(s, 'TextBox 15', [
    {'text': 'RESULTADOS - NB BASELINE', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'Naive Bayes sem otimizacao: 10 execucoes', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
])
set_tf(s, 'TextBox 16', [
    {'text': 'Com 101 variaveis de baseline (DependNOVA e colunas o2_ removidas), o NB obteve AUC-ROC medio de 0,71 - proximo do 0,59 do artigo. A remocao do leakage e a principal diferenca metodologica.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 17', [
    {'text': 'O NB tende a classificar a maioria como morto (R+=0,91 alto), mas com baixa precisao (P+=0,26). Este e o comportamento classico do NB sem selecao de features em dados desbalanceados.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 18', [{'text': 'Metrica', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 22', [{'text': 'Media (10 execucoes)', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 23', [{'text': 'Desvio padrao', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 19', [{'text': '0,708', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 20', [{'text': '0,336', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 21', [{'text': '0,914', 'bold': True,  'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 24', [{'text': '+/-0,059', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 25', [{'text': '+/-0,089', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 26', [{'text': '+/-0,111', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 27', [{'text': 'AUC-ROC', 'bold': True, 'color': C_NAVY, 'sz': 19.5, 'font': F_TITLE}])
set_tf(s, 'TextBox 28', [{'text': 'Acc',     'bold': True, 'color': C_NAVY, 'sz': 19.5, 'font': F_TITLE}])
set_tf(s, 'TextBox 29', [{'text': 'R+ (mortalidade)', 'bold': True, 'color': C_WHITE, 'sz': 19.5, 'font': F_TITLE}])

# ── SLIDE 7 — RESULTADOS PSO+NB ───────────────────────────────────────────────
s = slides[6]
set_tf(s, 'TextBox 20', [
    {'text': 'RESULTADOS - PSO+NB', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'Otimizacao por enxame + Naive Bayes: 10 execucoes', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
])
set_tf(s, 'TextBox 21', [
    {'text': 'O PSO reduziu de 101 para 2-7 variaveis (media 4,7) e de 440 para ~214 instancias. O principal ganho nao foi AUC mas correcao do vies de classe: Acc subiu de 0,34 para 0,79 (+0,45) e F1- de 0,23 para 0,87 (+0,64).',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 22', [
    {'text': 'A variabilidade entre execucoes (AUC: 0,49-0,78) e esperada: em espaco de 542 dimensoes o PSO pode convergir para otimos locais distintos. O artigo reporta medias mas omite desvios entre execucoes.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 23', [{'text': 'Metrica', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 24', [{'text': 'AUC-ROC', 'bold': True, 'color': C_NAVY, 'sz': 19.5, 'font': F_TITLE}])
set_tf(s, 'TextBox 25', [{'text': '0,688', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 26', [{'text': '0,528', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 27', [{'text': '0,478', 'bold': True,  'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 18', [{'text': 'media', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 19', [{'text': 'media', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 28', [{'text': '+/-0,084', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 29', [{'text': '4,7 vars', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 30', [{'text': '~214 inst.', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 31', [{'text': 'Selecao media', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 32', [
    {'text': 'PSO corrigiu o vies do NB: Acc +0,45 | F1- +0,64 | P+ +0,34 com apenas 4,7 variaveis em media.',
     'bold': False, 'color': C_BODY, 'sz': 19.5},
])
set_tf(s, 'TextBox 33', [{'text': 'F1+', 'bold': True, 'color': C_NAVY, 'sz': 19.5, 'font': F_TITLE}])
set_tf(s, 'TextBox 34', [{'text': 'Acc',  'bold': True, 'color': C_NAVY, 'sz': 19.5, 'font': F_TITLE}])
set_tf(s, 'TextBox 35', [{'text': 'R+ (mortalidade)', 'bold': True, 'color': C_WHITE, 'sz': 19.5, 'font': F_TITLE}])

# ── SLIDE 8 — SINTESE / COMPARACAO ───────────────────────────────────────────
s = slides[7]
set_tf(s, 'TextBox 18', [
    {'text': 'SINTESE DOS RESULTADOS', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'PSO corrige o vies do NB | Leakage descoberto invalida parte do artigo', 'bold': True, 'color': C_NAVY, 'sz': 34, 'font': F_TITLE},
])
set_tf(s, 'TextBox 17', [
    {'text': 'CONTRIBUICAO: LEAKAGE DUPLO IDENTIFICADO', 'bold': True, 'color': C_LABEL, 'sz': 16},
    {'text': 'Colunas o2_* nulas para 100% dos mortos (leakage classico) + DependNOVA com valor=1 para TODOS os 134 mortos (desfecho recodificado). Sem remocao: AUC artificial de 0,99.',
     'bold': False, 'color': C_BODY, 'sz': 18},
])
# Tabela comparacao
set_tf(s, 'TextBox 19', [{'text': 'Metodo', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 20', [{'text': 'AUC-ROC', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 24', [{'text': 'R+', 'bold': True, 'color': C_WHITE, 'sz': 21}])
set_tf(s, 'TextBox 30', [{'text': 'NB (artigo)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 21', [{'text': '0,59', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 25', [{'text': '0,91', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 31', [{'text': 'NB (nosso)', 'bold': True, 'color': C_NAVY, 'sz': 19.5}])
set_tf(s, 'TextBox 22', [{'text': '0,708', 'bold': True, 'color': C_NAVY, 'sz': 21}])
set_tf(s, 'TextBox 26', [{'text': '0,914', 'bold': True, 'color': C_NAVY, 'sz': 21}])
set_tf(s, 'TextBox 32', [{'text': 'PSO+NB (artigo)', 'bold': False, 'color': C_BODY, 'sz': 19.5}])
set_tf(s, 'TextBox 23', [{'text': '0,81', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 27', [{'text': '0,78', 'bold': False, 'color': C_BODY, 'sz': 21}])
set_tf(s, 'TextBox 28', [
    {'text': 'PSO+NB (nosso) - AUC 0,688, mas Acc subiu de 0,34 para 0,79 (+0,45) e F1- de 0,23 para 0,87 (+0,64). O PSO corrige o vies de classe do NB mesmo sem DependNOVA.',
     'bold': False, 'color': C_BODY, 'sz': 19.5},
])
set_tf(s, 'TextBox 29', [
    {'text': 'O artigo provavelmente incluiu DependNOVA, o que inflava o AUC para 0,81. Nossa versao com dados limpos e metodologicamente mais solida e clinicamente valida.',
     'bold': False, 'color': C_BODY, 'sz': 19.5},
])

# ── SLIDE 9 — CONCLUSOES ──────────────────────────────────────────────────────
s = slides[8]
set_tf(s, 'TextBox 4', [
    {'text': 'CONCLUSOES', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'O que aprendemos', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
])
set_tf(s, 'TextBox 2', [
    {'text': 'DESEMPENHO OBTIDO', 'bold': True, 'color': C_MUTED, 'sz': 16},
    '',
    '',
    '',
    '',
    {'text': '1o', 'bold': True, 'color': C_NAVY, 'sz': 36, 'font': F_TITLE},
])
set_tf(s, 'TextBox 3', [{'text': 'DO PONTO DE VISTA DE APRENDIZADO', 'bold': True, 'color': C_MUTED, 'sz': 16}])
set_tf(s, 'TextBox 5', [{'text': 'PSO+NB', 'bold': True, 'color': C_NAVY, 'sz': 22.5}])
set_tf(s, 'TextBox 6', [
    {'text': 'NB limpo: AUC=0,71 (artigo: 0,59). PSO+NB: Acc=0,79 (+0,45 vs NB), F1-=0,87 (+0,64 vs NB), P+=0,60 (+0,34 vs NB). O PSO corrige o vies de classe do NB.',
     'bold': True, 'color': C_NAVY, 'sz': 19.5},
])
set_tf(s, 'TextBox 7', [
    {'text': 'Reducao de 101 para apenas 2-7 variaveis (media 4,7) e de 440 para ~214 instancias - modelo compacto e interpretavel para uso clinico.',
     'bold': False, 'color': C_BODY, 'sz': 19.5},
])
set_tf(s, 'TextBox 8', [
    {'text': 'PSO em 542 dimensoes e inerentemente variavel - AUC de 0,49 a 0,78 em execucoes distintas; comportamento esperado e documentado na literatura.',
     'bold': False, 'color': C_BODY, 'sz': 19.5},
])
set_tf(s, 'TextBox 9', [
    {'text': 'DependNOVA (valor=1 para 100% dos mortos) e leakage oculto que o artigo nao removeu. Identificar isso foi a maior contribuicao metodologica desta replicacao.',
     'bold': False, 'color': C_BODY, 'sz': 19.5},
])
set_tf(s, 'TextBox 10', [
    {'text': 'A exclusao por prefixo (col.lower().startswith) e mais robusta que lista de nomes: captura variacoes de acento e encoding que a lista explicita deixaria passar.',
     'bold': False, 'color': C_BODY, 'sz': 19.5},
])

# ── SLIDE 10 — REFERENCIAS ────────────────────────────────────────────────────
s = slides[9]
set_tf(s, 'TextBox 6', [
    {'text': 'TRABALHOS FUTUROS', 'bold': True, 'color': C_LABEL, 'sz': 18},
    {'text': 'Proximos passos', 'bold': True, 'color': C_NAVY, 'sz': 42, 'font': F_TITLE},
    '',
    {'text': 'Aumentar iteracoes PSO (200->500) para maior estabilidade entre execucoes.',
     'bold': False, 'color': C_BODY, 'sz': 21},
    {'text': 'Comparar com SMOTE para balanceamento de classes e avaliar impacto no R+.',
     'bold': False, 'color': C_BODY, 'sz': 21},
    {'text': 'Testar GA+NB com mesmo protocolo para verificar vantagem do PSO em espacos de alta dimensao.',
     'bold': False, 'color': C_BODY, 'sz': 21},
    {'text': 'Usar validacao cruzada (k-fold) no PSO para estimativas mais robustas e sem vazamento de teste.',
     'bold': False, 'color': C_BODY, 'sz': 21},
])
set_tf(s, 'TextBox 4', [
    {'text': 'REFERENCIAS', 'bold': True, 'color': C_LABEL, 'sz': 18},
    '',
    {'text': '[1] Coimbra, A.G. et al. Uma Nova Abordagem Baseada em PSO e Naive Bayes para Analise de Base de Dados Desbalanceada de Doenca de Chagas. SBMAC 2026. DOI: 10.5540/03.2026.012.01.0347',
     'bold': False, 'color': C_BODY, 'sz': 18},
    {'text': '[2] Ferreira, A.M. et al. Two-year death prediction in Chagas disease (SaMi-Trop). PLoS NTD 2022. DOI: 10.1371/journal.pntd.0010356',
     'bold': False, 'color': C_BODY, 'sz': 18},
    {'text': '[3] Kennedy, J.; Eberhart, R. Particle Swarm Optimization. IEEE ICNN 1995.',
     'bold': False, 'color': C_BODY, 'sz': 18},
])
set_tf(s, 'TextBox 5', [
    {'text': '[4] Shi, Y.; Eberhart, R. PSO parameter selection. IEEE CEC 1998.',
     'bold': False, 'color': C_BODY, 'sz': 18},
    {'text': '[5] Ghanad, N.K.; Ahmadi, S. PSO + Naive Bayes for Parkinson Disease. Adv. Comp. Sci. 2015.',
     'bold': False, 'color': C_BODY, 'sz': 18},
])

# ── SALVAR ────────────────────────────────────────────────────────────────────
prs.save(DEST)
print("OK - Apresentacao salva em:")
print(DEST)
