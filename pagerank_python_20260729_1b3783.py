import random

def transition_model(corpus, page, damping_factor):
    """
    Retorna um dicionário de probabilidades de transição a partir da página atual,
    seguindo o modelo do surfista aleatório com fator de amortecimento.
    """
    N = len(corpus)
    # Remove links para a própria página (self‑links são ignorados)
    links = corpus[page] - {page}
    probs = {}

    if len(links) == 0:
        # Sem links de saída: distribuição uniforme sobre todas as páginas
        for p in corpus:
            probs[p] = 1 / N
    else:
        base = (1 - damping_factor) / N
        link_prob = damping_factor / len(links)
        for p in corpus:
            probs[p] = base
            if p in links:
                probs[p] += link_prob

    return probs


def sample_pagerank(corpus, damping_factor, n):
    """
    Estima o PageRank por amostragem, gerando n amostras de acordo com o modelo
    do surfista aleatório.
    """
    pages = list(corpus.keys())
    N = len(pages)

    # Primeira amostra: página escolhida uniformemente
    current = random.choice(pages)
    counts = {p: 0 for p in pages}
    counts[current] += 1

    for _ in range(n - 1):
        # Obtém distribuição de transição a partir da página atual
        dist = transition_model(corpus, current, damping_factor)
        # Escolhe a próxima página de acordo com as probabilidades
        choices = list(dist.keys())
        weights = [dist[p] for p in choices]
        current = random.choices(choices, weights=weights, k=1)[0]
        counts[current] += 1

    # Proporção de vezes que cada página foi visitada
    return {p: counts[p] / n for p in pages}


def iterate_pagerank(corpus, damping_factor):
    """
    Calcula o PageRank por iteração da fórmula até convergência (variação < 0.001).
    """
    N = len(corpus)
    pages = list(corpus.keys())

    # Inicializa ranks com 1/N para todas as páginas
    ranks = {p: 1 / N for p in pages}

    # Pré‑calcula os links de saída (ignorando self‑links) e a quantidade de links
    out_links = {}
    num_links = {}
    for p in pages:
        targets = corpus[p] - {p}
        out_links[p] = targets
        num_links[p] = len(targets)

    while True:
        new_ranks = {}

        for p in pages:
            soma = 0.0
            for i in pages:
                if num_links[i] == 0:
                    # Página sem links contribui como se tivesse links para todas
                    soma += ranks[i] / N
                else:
                    if p in out_links[i]:
                        soma += ranks[i] / num_links[i]

            new_ranks[p] = (1 - damping_factor) / N + damping_factor * soma

        # Verifica convergência
        max_diff = max(abs(new_ranks[p] - ranks[p]) for p in pages)
        ranks = new_ranks

        if max_diff < 0.001:
            break

    return ranks