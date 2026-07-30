import sys
import random
from crossword import *


class CrosswordCreator:
    def __init__(self, crossword):
        self.crossword = crossword
        self.domains = {
            var: list(crossword.words.copy()) for var in crossword.variables
        }

    def letter_grid(self, assignment):
        """Retorna uma grade de letras 2D que representa a atribuição."""
        grid = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            for i in range(len(word)):
                if variable.direction == Variable.ACROSS:
                    grid[variable.row][variable.col + i] = word[i]
                else:
                    grid[variable.row + i][variable.col] = word[i]
        return grid

    def print(self, assignment):
        """Imprime a atribuição como uma grade de palavras cruzadas."""
        grid = self.letter_grid(assignment)
        for row in grid:
            print("".join(cell if cell else "█" for cell in row))

    def save(self, assignment, filename):
        """Salva a atribuição como uma imagem PNG."""
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        grid = self.letter_grid(assignment)

        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size, self.crossword.height * cell_size),
            "black",
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                rect = [
                    (j * cell_size + cell_border, i * cell_size + cell_border),
                    (
                        (j + 1) * cell_size - cell_border,
                        (i + 1) * cell_size - cell_border,
                    ),
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if grid[i][j]:
                        w, h = draw.textsize(grid[i][j], font=font)
                        draw.text(
                            (
                                rect[0][0] + ((interior_size - w) / 2),
                                rect[0][1] + ((interior_size - h) / 2) - 10,
                            ),
                            grid[i][j],
                            fill="black",
                            font=font,
                        )
        img.save(filename)

    # ======================================================================
    # Implementações exigidas
    # ======================================================================

    def enforce_node_consistency(self):
        """
        Atualiza self.domains para que cada variável seja consistente com o nó.
        Remove valores que não têm o comprimento correto.
        """
        for var in self.crossword.variables:
            # Obtém os valores atuais do domínio
            values = self.domains[var]
            # Mantém apenas os que têm o comprimento igual ao comprimento da variável
            self.domains[var] = [v for v in values if len(v) == var.length]

    def revise(self, x, y):
        """
        Torna o arco (x, y) consistente, removendo valores de x que não têm
        suporte em y. Retorna True se houve alteração no domínio de x.
        """
        revised = False
        overlap = self.crossword.overlaps[x, y]
        if overlap is None:
            return revised  # sem sobreposição, nenhuma restrição binária

        # Índices de caracteres que devem coincidir
        i, j = overlap
        new_domain = []
        for word_x in self.domains[x]:
            # Verifica se existe algum valor em y que seja compatível
            has_support = False
            for word_y in self.domains[y]:
                if word_x[i] == word_y[j]:
                    has_support = True
                    break
            if has_support:
                new_domain.append(word_x)
            else:
                revised = True

        self.domains[x] = new_domain
        return revised

    def ac3(self, arcs=None):
        """
        Aplica o algoritmo AC3 para impor consistência de arco.
        Se arcs for None, começa com todos os arcos. Caso contrário, usa a lista fornecida.
        Retorna False se algum domínio se tornar vazio.
        """
        # Inicializa a fila de arcos
        if arcs is None:
            queue = []
            for x in self.crossword.variables:
                for y in self.crossword.neighbors(x):
                    queue.append((x, y))
        else:
            queue = list(arcs)

        while queue:
            x, y = queue.pop(0)
            if self.revise(x, y):
                if not self.domains[x]:  # domínio vazio
                    return False
                # Adiciona todos os arcos (z, x) onde z é vizinho de x, z != y
                for z in self.crossword.neighbors(x):
                    if z != y:
                        queue.append((z, x))
        return True

    def assignment_complete(self, assignment):
        """
        Verifica se todas as variáveis receberam um valor.
        """
        return len(assignment) == len(self.crossword.variables)

    def consistent(self, assignment):
        """
        Verifica se a atribuição atual é consistente.
        - Todos os valores são distintos (palavras únicas).
        - Cada palavra tem o comprimento correto.
        - Não há conflitos de sobreposição entre variáveis vizinhas.
        """
        # 1. Verifica unicidade das palavras
        words = list(assignment.values())
        if len(set(words)) != len(words):
            return False

        # 2. Verifica comprimento para cada variável
        for var, word in assignment.items():
            if len(word) != var.length:
                return False

        # 3. Verifica conflitos de sobreposição
        for var1, word1 in assignment.items():
            for var2 in self.crossword.neighbors(var1):
                if var2 in assignment:
                    word2 = assignment[var2]
                    overlap = self.crossword.overlaps[var1, var2]
                    if overlap is not None:
                        i, j = overlap
                        if word1[i] != word2[j]:
                            return False
        return True

    def order_domain_values(self, var, assignment):
        """
        Retorna os valores do domínio de var ordenados pela heurística
        de menor valor restritivo.
        """
        # Se não houver variáveis vizinhas não atribuídas, retorna qualquer ordem
        neighbors = self.crossword.neighbors(var)
        unassigned_neighbors = [n for n in neighbors if n not in assignment]

        def count_eliminations(value):
            """Conta quantos valores são eliminados dos domínios dos vizinhos não atribuídos."""
            eliminations = 0
            for neighbor in unassigned_neighbors:
                overlap = self.crossword.overlaps[var, neighbor]
                if overlap is None:
                    continue
                i, j = overlap
                # Verifica quantos valores do domínio do vizinho não são compatíveis com este value
                for neighbor_value in self.domains[neighbor]:
                    if value[i] != neighbor_value[j]:
                        eliminations += 1
            return eliminations

        # Ordena pelo número de eliminações (crescente)
        return sorted(self.domains[var], key=count_eliminations)

    def select_unassigned_variable(self, assignment):
        """
        Seleciona a variável não atribuída com a heurística MRV (menor domínio)
        e, em caso de empate, maior grau (mais vizinhos).
        """
        unassigned = [v for v in self.crossword.variables if v not in assignment]

        # MRV: menor tamanho de domínio
        def mrv(var):
            return len(self.domains[var])

        # Grau: número de vizinhos (negativo para ordenar decrescente)
        def degree(var):
            return -len(self.crossword.neighbors(var))

        return min(unassigned, key=lambda v: (mrv(v), degree(v)))

    def backtrack(self, assignment):
        """
        Busca retrocedendo para encontrar uma atribuição completa e consistente.
        """
        # Se a atribuição está completa, retorna
        if self.assignment_complete(assignment):
            return assignment

        # Seleciona a próxima variável
        var = self.select_unassigned_variable(assignment)

        # Tenta cada valor na ordem da heurística de menor restrição
        for value in self.order_domain_values(var, assignment):
            # Cria uma nova atribuição
            new_assignment = assignment.copy()
            new_assignment[var] = value

            # Verifica se a atribuição parcial é consistente
            if self.consistent(new_assignment):
                # Salva o estado atual dos domínios
                old_domains = {v: self.domains[v].copy() for v in self.crossword.variables}

                # Aplica inferência: impõe consistência de arco com este novo assignment
                # Inicializa a fila de arcos com arcos envolvendo a variável atribuída
                arcs = []
                for neighbor in self.crossword.neighbors(var):
                    arcs.append((neighbor, var))
                if self.ac3(arcs):
                    # Se a inferência não falhou, chama backtrack recursivamente
                    result = self.backtrack(new_assignment)
                    if result is not None:
                        return result

                # Restaura domínios (backtracking)
                self.domains = old_domains

        return None

    def solve(self):
        """
        Envoltório que aplica consistência de nó, AC3 e backtracking para resolver o problema.
        """
        self.enforce_node_consistency()
        if not self.ac3():
            return None
        return self.backtrack({})


def main():
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()