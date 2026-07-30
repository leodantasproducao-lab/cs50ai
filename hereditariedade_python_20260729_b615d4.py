import itertools
from heredity import PROBS  # importação implícita (já presente no arquivo original)

def joint_probability(people, one_gene, two_genes, have_trait):
    """
    Calcula a probabilidade conjunta de uma atribuição específica de genes e traços.
    """
    joint_prob = 1.0

    for person in people:
        # Determina o número de cópias do gene para esta pessoa
        if person in two_genes:
            gene_count = 2
        elif person in one_gene:
            gene_count = 1
        else:
            gene_count = 0

        # Determina se a pessoa tem o traço
        has_trait = person in have_trait

        # Probabilidade condicionada aos pais (se existirem)
        mother = people[person]["mother"]
        father = people[person]["father"]

        if mother is None and father is None:
            # Sem pais: usa a distribuição marginal de genes
            prob_gene = PROBS["gene"][gene_count]
        else:
            # Obtém o número de genes dos pais a partir dos conjuntos
            mother_genes = 2 if mother in two_genes else (1 if mother in one_gene else 0)
            father_genes = 2 if father in two_genes else (1 if father in one_gene else 0)

            # Probabilidade de cada pai transmitir o gene
            def transmit_prob(genes):
                if genes == 0:
                    return PROBS["mutation"]
                elif genes == 1:
                    return 0.5
                else:  # genes == 2
                    return 1 - PROBS["mutation"]

            p_mother = transmit_prob(mother_genes)
            p_father = transmit_prob(father_genes)

            # Probabilidade da criança ter gene_count genes
            if gene_count == 0:
                prob_gene = (1 - p_mother) * (1 - p_father)
            elif gene_count == 1:
                prob_gene = p_mother * (1 - p_father) + (1 - p_mother) * p_father
            else:  # gene_count == 2
                prob_gene = p_mother * p_father

        # Probabilidade do traço condicionada ao número de genes
        prob_trait = PROBS["trait"][gene_count][has_trait]

        # Multiplica na probabilidade conjunta
        joint_prob *= prob_gene * prob_trait

    return joint_prob


def update(probabilities, one_gene, two_genes, have_trait, p):
    """
    Atualiza o dicionário de probabilidades adicionando p às distribuições
    apropriadas para cada pessoa.
    """
    for person in probabilities:
        # Atualiza a distribuição de genes
        gene_dist = probabilities[person]["gene"]
        if person in two_genes:
            gene_dist[2] += p
        elif person in one_gene:
            gene_dist[1] += p
        else:
            gene_dist[0] += p

        # Atualiza a distribuição do traço
        trait_dist = probabilities[person]["trait"]
        if person in have_trait:
            trait_dist[True] += p
        else:
            trait_dist[False] += p


def normalize(probabilities):
    """
    Normaliza todas as distribuições no dicionário de probabilidades
    para que cada uma some 1.
    """
    for person in probabilities:
        # Normaliza distribuição de genes
        gene_dist = probabilities[person]["gene"]
        total = sum(gene_dist.values())
        if total > 0:
            for key in gene_dist:
                gene_dist[key] /= total

        # Normaliza distribuição do traço
        trait_dist = probabilities[person]["trait"]
        total = sum(trait_dist.values())
        if total > 0:
            for key in trait_dist:
                trait_dist[key] /= total