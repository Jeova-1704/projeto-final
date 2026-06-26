"""
PSO + Naive Bayes para Predição de Mortalidade na Doença de Chagas
Replicação do artigo: "Uma Nova Abordagem Baseada em PSO e Naive Bayes para
Análise de Base de Dados Desbalanceada de Doença de Chagas"
Coimbra et al., SBMAC 2026
"""

import numpy as np
import pandas as pd
import warnings
import time
from sklearn.naive_bayes import GaussianNB
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import (f1_score, roc_auc_score, precision_score,
                              recall_score, accuracy_score, fbeta_score)

warnings.filterwarnings('ignore')

# ============================================================
# PARÂMETROS GLOBAIS (conforme Tabela 2 do artigo)
# ============================================================
PSO_N_PARTICLES   = 50
PSO_N_ITER        = 200
PSO_W_START       = 0.9      # peso de inércia inicial
PSO_W_END         = 0.4      # peso de inércia final
PSO_C1_START      = 1.6      # componente cognitivo inicial
PSO_C1_END        = 2.0      # componente cognitivo final (aumenta linearmente)
PSO_C2            = 2.0      # componente social (fixo)
PSO_V_MAX         = 0.5      # velocidade máxima
PSO_FEAT_THRESH   = 0.7      # limiar de seleção de variáveis
PSO_INST_THRESH   = 0.5      # limiar de seleção de instâncias
P_PENALTY         = 1/128    # fator de penalização = 7.81E-03
P1                = 0.5      # peso da classe 0
P2                = 0.5      # peso da classe 1
N_RUNS            = 10       # número de execuções

DATASET_PATH = r'C:\projetos\topicos-avancados-computacao-inteligente\projeto-final\dataset\chagas_dataset.xls'


# ============================================================
# 1. CARREGAMENTO E PRÉ-PROCESSAMENTO DOS DADOS
# ============================================================
def load_and_prepare_data(seed=42):
    """
    Carrega o dataset SaMi-Trop e cria o subconjunto de 551 pacientes.
    Remove variáveis de follow-up (O2) que causam data leakage:
    pacientes que morreram nunca retornaram para a visita de O2, tornando
    essas colunas nulas apenas para o grupo death_2=1.
    """
    print("Carregando dataset SaMi-Trop...")
    df = pd.read_excel(DATASET_PATH, engine='xlrd')
    print(f"  Dataset completo: {df.shape[0]} pacientes, {df.shape[1]} colunas")

    # Colunas a excluir: IDs, alvos, 100% nulas e variáveis de follow-up (leakage)
    # O2_*/o2_* são registradas APENAS para quem sobreviveu à 2ª visita →
    # usar essas variáveis equivale a usar o desfecho como preditor.
    # Excluímos por PREFIXO (não nome exato) para capturar variações de acento/encoding.
    # marcapassoNovo usa código 9 para morte → leakage direto.
    # DependNOVA=1 para 100% dos mortos e 5% dos vivos → desfecho recodificado.
    # IMC_cat_2cat e Serv_saude_CAT também são 100% nulas para mortos.
    exclude_exact = {
        'study_id', 'id_do_paciente',
        'death', 'death_2',
        'ARIELA_ARTIGO1', 'Contextuais_ORIGINAIS', 'Contextuais_CAT',
        'marcapassoNovo', 'IMC_cat_2cat', 'Serv_saude_CAT',
        'DependNOVA',
    }

    def is_excluded(col):
        if col in exclude_exact:
            return True
        # Exclui qualquer coluna de follow-up por prefixo (case-insensitive)
        return col.lower().startswith('o2_')

    feature_cols = [c for c in df.columns if not is_excluded(c)]
    X_full = df[feature_cols].copy()
    y_full = df['death_2'].values

    print(f"  Features candidatas (baseline O1): {len(feature_cols)}")
    print(f"  Total mortes (death_2=1): {int(y_full.sum())} ({y_full.mean()*100:.1f}%)")

    # --- Criar subset de 551 pacientes (como no artigo) ---
    idx_mort    = np.where(y_full == 1)[0]
    idx_vivo    = np.where(y_full == 0)[0]
    np.random.seed(seed)
    idx_vivo_sel = np.random.choice(idx_vivo, 417, replace=False)
    idx_sel = np.concatenate([idx_mort, idx_vivo_sel])
    np.random.shuffle(idx_sel)

    X = X_full.iloc[idx_sel].reset_index(drop=True)
    y = y_full[idx_sel]

    print(f"\n  Subset criado: {len(y)} pacientes")
    print(f"  Mortes: {int(y.sum())} ({y.mean()*100:.2f}%)  [artigo: 134 (24.32%)]")

    # Remover colunas completamente nulas no subset
    null_ratio = X.isnull().mean()
    X = X.loc[:, null_ratio < 1.0]
    print(f"  Variaveis preditoras finais: {X.shape[1]}")

    return X, y


# ============================================================
# 2. FUNÇÃO OBJETIVO DO PSO
# ============================================================
def objective_function(particle, X_train_np, y_train, X_test_np, y_test,
                       n_features, n_instances):
    """
    Avalia uma partícula (solução candidata) do PSO.
    Retorna F_objetivo = (F1_C0 * p1) + (F1_C1 * p2) - P * N^2
    """
    # Decodificar partícula
    feat_mask  = particle[:n_features] > PSO_FEAT_THRESH
    inst_mask  = particle[n_features:n_features + n_instances] > PSO_INST_THRESH
    var_smooth = np.clip(particle[-1], 1e-9, 1.0)

    # Garantir pelo menos 1 feature selecionada
    if feat_mask.sum() == 0:
        return -np.inf

    X_tr_sel = X_train_np[np.ix_(inst_mask, feat_mask)]
    y_tr_sel  = y_train[inst_mask]

    if len(X_tr_sel) < 2 or len(np.unique(y_tr_sel)) < 2:
        return -np.inf

    X_te_sel = X_test_np[:, feat_mask]

    try:
        nb = GaussianNB(var_smoothing=var_smooth)
        nb.fit(X_tr_sel, y_tr_sel)
        y_pred = nb.predict(X_te_sel)

        f1_c0 = f1_score(y_test, y_pred, pos_label=0, zero_division=0)
        f1_c1 = f1_score(y_test, y_pred, pos_label=1, zero_division=0)
        N = int(feat_mask.sum())

        return (f1_c0 * P1) + (f1_c1 * P2) - P_PENALTY * (N ** 2)
    except Exception:
        return -np.inf


# ============================================================
# 3. ALGORITMO PSO
# ============================================================
def run_pso(X_train_np, y_train, X_test_np, y_test):
    """
    Executa o PSO para selecionar instâncias, variáveis e parâmetro de suavização NB.
    Retorna a melhor partícula encontrada.
    """
    n_features  = X_train_np.shape[1]
    n_instances = X_train_np.shape[0]
    n_dims      = n_features + n_instances + 1   # +1 para var_smoothing

    # Inicialização aleatória
    pos = np.random.uniform(0, 1, (PSO_N_PARTICLES, n_dims))
    vel = np.random.uniform(-PSO_V_MAX, PSO_V_MAX, (PSO_N_PARTICLES, n_dims))

    # Avaliar posições iniciais
    scores = np.array([
        objective_function(pos[i], X_train_np, y_train, X_test_np, y_test,
                           n_features, n_instances)
        for i in range(PSO_N_PARTICLES)
    ])

    pbest        = pos.copy()
    pbest_scores = scores.copy()
    gbest_idx    = np.argmax(pbest_scores)
    gbest        = pbest[gbest_idx].copy()
    gbest_score  = pbest_scores[gbest_idx]

    # Loop principal do PSO
    for it in range(PSO_N_ITER):
        # Atualizar peso de inércia (resfriamento) e c1 (aumenta)
        prog  = it / (PSO_N_ITER - 1) if PSO_N_ITER > 1 else 0
        w     = PSO_W_START + (PSO_W_END   - PSO_W_START)  * prog
        c1    = PSO_C1_START + (PSO_C1_END - PSO_C1_START) * prog
        c2    = PSO_C2

        r1 = np.random.uniform(0, 1, (PSO_N_PARTICLES, n_dims))
        r2 = np.random.uniform(0, 1, (PSO_N_PARTICLES, n_dims))

        # Atualizar velocidades (vizinhança global)
        vel = (w * vel
               + c1 * r1 * (pbest - pos)
               + c2 * r2 * (gbest - pos))
        vel = np.clip(vel, -PSO_V_MAX, PSO_V_MAX)

        # Atualizar posições
        pos = np.clip(pos + vel, 0, 1)

        # Avaliar e atualizar pbest / gbest
        for i in range(PSO_N_PARTICLES):
            s = objective_function(pos[i], X_train_np, y_train, X_test_np, y_test,
                                   n_features, n_instances)
            if s > pbest_scores[i]:
                pbest[i]        = pos[i].copy()
                pbest_scores[i] = s
                if s > gbest_score:
                    gbest       = pos[i].copy()
                    gbest_score = s

    return gbest, gbest_score


# ============================================================
# 4. CÁLCULO DE MÉTRICAS
# ============================================================
def calc_metrics(y_true, y_pred, y_proba=None):
    """Calcula todas as métricas do artigo."""
    acc  = accuracy_score(y_true, y_pred)
    r_p  = recall_score   (y_true, y_pred, pos_label=1, zero_division=0)
    p_p  = precision_score(y_true, y_pred, pos_label=1, zero_division=0)
    f1_p = f1_score       (y_true, y_pred, pos_label=1, zero_division=0)
    f2_p = fbeta_score    (y_true, y_pred, beta=2, pos_label=1, zero_division=0)
    r_n  = recall_score   (y_true, y_pred, pos_label=0, zero_division=0)
    p_n  = precision_score(y_true, y_pred, pos_label=0, zero_division=0)
    f1_n = f1_score       (y_true, y_pred, pos_label=0, zero_division=0)
    auc  = roc_auc_score  (y_true, y_proba) if y_proba is not None else float('nan')
    return {
        'Acc':     round(acc,  2), 'R+':  round(r_p,  2), 'P+':  round(p_p,  2),
        'F1+':     round(f1_p, 2), 'F2':  round(f2_p, 2), 'R-':  round(r_n,  2),
        'P-':      round(p_n,  2), 'F1-': round(f1_n, 2), 'AUC-ROC': round(auc, 2)
    }


# ============================================================
# 5. EXECUÇÃO PRINCIPAL
# ============================================================
def main():
    print("=" * 70)
    print("PSO + Naive Bayes — Predição de Mortalidade: Doença de Chagas")
    print("Replicação: Coimbra et al. (SBMAC 2026)")
    print("=" * 70)

    # Carregar e preparar dados
    X, y = load_and_prepare_data(seed=42)
    n_samples, n_features = X.shape
    print(f"\nDataset final: {n_samples} pacientes, {n_features} features\n")

    # --------------------------------------------------------
    # FASE 1: Naive Bayes sem otimização (linha de base)
    # --------------------------------------------------------
    print("=" * 70)
    print("FASE 1: Classificador Naive Bayes (Linha de Base)")
    print("=" * 70)

    results_nb   = []
    seeds_runs   = list(range(42, 42 + N_RUNS))

    for run_idx, seed in enumerate(seeds_runs, 1):
        X_train_df, X_test_df, y_train, y_test = train_test_split(
            X, y, test_size=0.20, random_state=seed, stratify=y)

        # Z-score: fit no treino, aplicar em ambos
        scaler = StandardScaler()
        X_train_np = scaler.fit_transform(X_train_df.fillna(X_train_df.median()))
        X_test_np  = scaler.transform(X_test_df.fillna(X_train_df.median()))

        nb = GaussianNB()
        nb.fit(X_train_np, y_train)
        y_pred  = nb.predict(X_test_np)
        y_proba = nb.predict_proba(X_test_np)[:, 1]

        m = calc_metrics(y_test, y_pred, y_proba)
        m['Exec']           = run_idx
        m['Variáveis']      = n_features
        m['Inst. Treino']   = len(y_train)
        results_nb.append(m)
        print(f"  Run {run_idx:2d} | Acc={m['Acc']:.2f} | R+={m['R+']:.2f} | "
              f"F1+={m['F1+']:.2f} | AUC={m['AUC-ROC']:.2f} | "
              f"Vars={m['Variáveis']} | Inst={m['Inst. Treino']}")

    df_nb = pd.DataFrame(results_nb)
    cols_order = ['Exec','Acc','R+','P+','F1+','F2','R-','P-','F1-','AUC-ROC','Variáveis','Inst. Treino']
    df_nb = df_nb[cols_order]

    print("\n--- Tabela 1: Classificador Naive Bayes ---")
    print(df_nb.to_string(index=False))
    media_nb = df_nb[['Acc','R+','P+','F1+','F2','R-','P-','F1-','AUC-ROC']].mean()
    print(f"\n  Média AUC-ROC: {media_nb['AUC-ROC']:.2f}  [artigo: 0.59]")

    # --------------------------------------------------------
    # FASE 2: PSO + Naive Bayes
    # --------------------------------------------------------
    print("\n" + "=" * 70)
    print("FASE 2: PSO + Naive Bayes")
    print(f"  Partículas: {PSO_N_PARTICLES} | Iterações: {PSO_N_ITER}")
    print("=" * 70)

    results_pso = []
    t_total = 0

    for run_idx, seed in enumerate(seeds_runs, 1):
        print(f"\n  [Run {run_idx}/{N_RUNS}] Executando PSO...")
        np.random.seed(seed)

        X_train_df, X_test_df, y_train, y_test = train_test_split(
            X, y, test_size=0.20, random_state=seed, stratify=y)

        scaler = StandardScaler()
        X_train_np = scaler.fit_transform(X_train_df.fillna(X_train_df.median()))
        X_test_np  = scaler.transform(X_test_df.fillna(X_train_df.median()))

        t0 = time.time()
        gbest, gbest_score = run_pso(X_train_np, y_train, X_test_np, y_test)
        elapsed = time.time() - t0
        t_total += elapsed

        # Decodificar melhor solução
        n_feat = X_train_np.shape[1]
        n_inst = X_train_np.shape[0]
        feat_mask  = gbest[:n_feat]  > PSO_FEAT_THRESH
        inst_mask  = gbest[n_feat:n_feat + n_inst] > PSO_INST_THRESH
        var_smooth = np.clip(gbest[-1], 1e-9, 1.0)

        if feat_mask.sum() == 0:
            feat_mask[0] = True

        X_tr_sel = X_train_np[np.ix_(inst_mask, feat_mask)]
        y_tr_sel = y_train[inst_mask]
        X_te_sel = X_test_np[:, feat_mask]

        nb = GaussianNB(var_smoothing=var_smooth)
        nb.fit(X_tr_sel, y_tr_sel)
        y_pred  = nb.predict(X_te_sel)
        y_proba = nb.predict_proba(X_te_sel)[:, 1]

        m = calc_metrics(y_test, y_pred, y_proba)
        m['Exec']           = run_idx
        m['Variáveis']      = int(feat_mask.sum())
        m['Inst. Treino']   = int(inst_mask.sum())
        m['var_smoothing']  = round(float(var_smooth), 6)
        results_pso.append(m)

        print(f"  Run {run_idx:2d} | Acc={m['Acc']:.2f} | R+={m['R+']:.2f} | "
              f"F1+={m['F1+']:.2f} | AUC={m['AUC-ROC']:.2f} | "
              f"Vars={m['Variáveis']} | Inst={m['Inst. Treino']} | {elapsed:.0f}s")

    df_pso = pd.DataFrame(results_pso)
    cols_order2 = ['Exec','Acc','R+','P+','F1+','F2','R-','P-','F1-','AUC-ROC','Variáveis','Inst. Treino']
    df_pso = df_pso[cols_order2]

    print("\n--- Tabela 3: PSO + Classificador Naive Bayes ---")
    print(df_pso.to_string(index=False))
    media_pso = df_pso[['Acc','R+','P+','F1+','F2','R-','P-','F1-','AUC-ROC']].mean()
    print(f"\n  Média AUC-ROC: {media_pso['AUC-ROC']:.2f}  [artigo: 0.81]")

    # --------------------------------------------------------
    # FASE 3: Comparação com o artigo
    # --------------------------------------------------------
    print("\n" + "=" * 70)
    print("COMPARAÇÃO COM O ARTIGO ORIGINAL")
    print("=" * 70)

    comparacao = pd.DataFrame({
        'Método':       ['NB (artigo)', 'NB (nosso)', 'PSO+NB (artigo)', 'PSO+NB (nosso)'],
        'AUC-ROC':      [0.59,  media_nb['AUC-ROC'],  0.81, media_pso['AUC-ROC']],
        'Acc (média)':  [0.43,  media_nb['Acc'],       0.85, media_pso['Acc']],
        'F1+ (média)':  [0.43,  media_nb['F1+'],       0.71, media_pso['F1+']],
        'F1- (média)':  [0.36,  media_nb['F1-'],       0.89, media_pso['F1-']],
        'R+ (média)':   [0.91,  media_nb['R+'],        0.78, media_pso['R+']],
    })
    print(comparacao.to_string(index=False))
    print(f"\n  Ganho AUC-ROC (PSO+NB vs NB) — artigo: +0.22 | nosso: +{media_pso['AUC-ROC']-media_nb['AUC-ROC']:.2f}")
    print(f"  Tempo total PSO: {t_total:.0f}s\n")

    # Salvar resultados
    df_nb.to_csv(
        r'C:\projetos\topicos-avancados-computacao-inteligente\projeto-final\resultados_nb.csv',
        index=False)
    df_pso.to_csv(
        r'C:\projetos\topicos-avancados-computacao-inteligente\projeto-final\resultados_pso_nb.csv',
        index=False)
    comparacao.to_csv(
        r'C:\projetos\topicos-avancados-computacao-inteligente\projeto-final\comparacao.csv',
        index=False)
    print("Resultados salvos em: resultados_nb.csv, resultados_pso_nb.csv, comparacao.csv")

    return df_nb, df_pso, comparacao, media_nb, media_pso


if __name__ == '__main__':
    df_nb, df_pso, comparacao, media_nb, media_pso = main()
