from util import Node, QueueFrontier

def shortest_path(source, target):
    """
    Returns the shortest list of (movie_id, person_id) pairs
    that connect the source to the target.

    If no possible path, returns None.
    """
    # Inicializa a fronteira com o nó fonte
    start = Node(state=source, parent=None, action=None)
    frontier = QueueFrontier()
    frontier.add(start)

    # Mantém um conjunto de estados explorados
    explored = set()

    while True:
        # Se a fronteira estiver vazia, não há caminho
        if frontier.empty():
            return None

        # Remove um nó da fronteira
        node = frontier.remove()
        explored.add(node.state)

        # Se chegamos ao alvo, reconstrói o caminho
        if node.state == target:
            path = []
            while node.parent is not None:
                path.append((node.action, node.state))
                node = node.parent
            path.reverse()
            return path

        # Adiciona os vizinhos à fronteira
        for movie_id, person_id in neighbors_for_person(node.state):
            if not frontier.contains_state(person_id) and person_id not in explored:
                child = Node(state=person_id, parent=node, action=movie_id)
                # Otimização: verifica se o filho é o alvo antes de adicionar
                if child.state == target:
                    path = []
                    while child.parent is not None:
                        path.append((child.action, child.state))
                        child = child.parent
                    path.reverse()
                    return path
                frontier.add(child)

    # Caso a fronteira se esgote sem encontrar o alvo
    return None