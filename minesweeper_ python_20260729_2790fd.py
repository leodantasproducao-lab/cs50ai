import random

class Sentence:
    """
    Representação de uma sentença lógica no formato:
    {cell1, cell2, ...} = count
    onde count é o número de minas entre as células do conjunto.
    """

    def __init__(self, cells, count):
        self.cells = set(cells)
        self.count = count

    def __eq__(self, other):
        return self.cells == other.cells and self.count == other.count

    def __hash__(self):
        return hash((frozenset(self.cells), self.count))

    def known_mines(self):
        """
        Retorna um conjunto de células que são definitivamente minas.
        Se o número de células for igual ao count, todas são minas.
        """
        if len(self.cells) == self.count and self.count > 0:
            return self.cells.copy()
        return set()

    def known_safes(self):
        """
        Retorna um conjunto de células que são definitivamente seguras.
        Se count for 0, todas são seguras.
        """
        if self.count == 0:
            return self.cells.copy()
        return set()

    def mark_mine(self, cell):
        """
        Atualiza a sentença sabendo que 'cell' é uma mina.
        Remove a célula do conjunto e decrementa o count.
        """
        if cell in self.cells:
            self.cells.remove(cell)
            self.count -= 1

    def mark_safe(self, cell):
        """
        Atualiza a sentença sabendo que 'cell' é segura.
        Remove a célula do conjunto, mas não altera o count.
        """
        if cell in self.cells:
            self.cells.remove(cell)


class MinesweeperAI:
    """
    IA para o jogo Minesweeper usando lógica proposicional.
    """

    def __init__(self, height=8, width=8):
        self.height = height
        self.width = width
        self.moves_made = set()          # células já clicadas
        self.mines = set()               # células conhecidas como minas
        self.safes = set()               # células conhecidas como seguras
        self.knowledge = []              # lista de sentenças conhecidas

    def mark_mine(self, cell):
        """
        Marca uma célula como mina e atualiza todas as sentenças.
        """
        self.mines.add(cell)
        for sentence in self.knowledge:
            sentence.mark_mine(cell)

    def mark_safe(self, cell):
        """
        Marca uma célula como segura e atualiza todas as sentenças.
        """
        self.safes.add(cell)
        for sentence in self.knowledge:
            sentence.mark_safe(cell)

    def add_knowledge(self, cell, count):
        """
        Adiciona o conhecimento de que 'cell' é segura e tem 'count' minas vizinhas.
        Realiza inferências iterativas até que não haja mais novas conclusões.
        """
        # 1. Marca a célula como jogada e segura
        self.moves_made.add(cell)
        self.mark_safe(cell)

        # 2. Obtém os vizinhos não revelados e não marcados
        neighbors = set()
        for i in range(max(0, cell[0]-1), min(self.height, cell[0]+2)):
            for j in range(max(0, cell[1]-1), min(self.width, cell[1]+2)):
                neighbor = (i, j)
                if neighbor == cell:
                    continue
                # Ignora células já conhecidas como seguras ou minas, ou já jogadas
                if neighbor in self.mines:
                    count -= 1   # ajusta o count porque já sabemos que este vizinho é mina
                elif neighbor in self.safes:
                    continue     # ignoramos células seguras conhecidas
                elif neighbor in self.moves_made:
                    continue
                else:
                    neighbors.add(neighbor)

        # 3. Adiciona nova sentença se houver vizinhos indeterminados
        if neighbors:
            new_sentence = Sentence(neighbors, count)
            self.knowledge.append(new_sentence)

        # 4. Realiza inferências até não haver mais mudanças
        self._infer_knowledge()

    def _infer_knowledge(self):
        """
        Executa inferências em loop: marca minas/seguras e deriva novas sentenças
        por subconjuntos, até não haver mais alterações.
        """
        changed = True
        while changed:
            changed = False

            # (a) Marca minas e seguras com base nas sentenças atuais
            for sentence in self.knowledge[:]:  # itera sobre cópia
                mines = sentence.known_mines()
                safes = sentence.known_safes()
                if mines:
                    for cell in mines:
                        if cell not in self.mines:
                            self.mark_mine(cell)
                            changed = True
                if safes:
                    for cell in safes:
                        if cell not in self.safes:
                            self.mark_safe(cell)
                            changed = True

            # (b) Remove sentenças vazias
            self.knowledge = [s for s in self.knowledge if s.cells]

            # (c) Inferência por subconjuntos
            new_sentences = []
            for s1 in self.knowledge:
                for s2 in self.knowledge:
                    if s1 is s2:
                        continue
                    # s1.cells subconjunto de s2.cells
                    if s1.cells.issubset(s2.cells) and s1.cells != s2.cells:
                        # Nova sentença: (s2.cells - s1.cells) com count = s2.count - s1.count
                        diff_cells = s2.cells - s1.cells
                        diff_count = s2.count - s1.count
                        if diff_count >= 0 and diff_cells:
                            new_s = Sentence(diff_cells, diff_count)
                            # Evita adicionar sentenças já existentes (por igualdade)
                            if new_s not in self.knowledge and new_s not in new_sentences:
                                new_sentences.append(new_s)
                                changed = True

            if new_sentences:
                self.knowledge.extend(new_sentences)

    def make_safe_move(self):
        """
        Retorna uma célula segura que ainda não foi jogada.
        Se não houver, retorna None.
        """
        for cell in self.safes:
            if cell not in self.moves_made:
                return cell
        return None

    def make_random_move(self):
        """
        Retorna um movimento aleatório entre células não jogadas e não minadas.
        Se não houver, retorna None.
        """
        possible_moves = []
        for i in range(self.height):
            for j in range(self.width):
                cell = (i, j)
                if cell not in self.moves_made and cell not in self.mines:
                    possible_moves.append(cell)
        if not possible_moves:
            return None
        return random.choice(possible_moves)