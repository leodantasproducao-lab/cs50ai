"""
Tic-Tac-Toe Player using Minimax
"""

import copy
import math

X = "X"
O = "O"
EMPTY = None


def initial_state():
    """Returns the starting state of the board."""
    return [[EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY],
            [EMPTY, EMPTY, EMPTY]]


def player(board):
    """Returns player who has the next turn on a board."""
    # Conta o número de X e O no tabuleiro
    x_count = sum(row.count(X) for row in board)
    o_count = sum(row.count(O) for row in board)
    
    # Se o jogo acabou, qualquer retorno é aceitável, mas seguimos a lógica
    if terminal(board):
        return None
    
    # X começa, então se o número de X for igual ao de O, é a vez de X
    return X if x_count == o_count else O


def actions(board):
    """Returns set of all possible actions (i, j) available on the board."""
    possible = set()
    for i in range(3):
        for j in range(3):
            if board[i][j] == EMPTY:
                possible.add((i, j))
    return possible


def result(board, action):
    """Returns the board that results from making move (i, j) on the board."""
    if action not in actions(board):
        raise Exception("Invalid action")
    
    # Cria uma cópia profunda do tabuleiro para não modificar o original
    new_board = copy.deepcopy(board)
    i, j = action
    new_board[i][j] = player(board)
    return new_board


def winner(board):
    """Returns the winner of the game, if there is one."""
    # Verifica linhas
    for row in board:
        if row[0] == row[1] == row[2] and row[0] is not None:
            return row[0]
    
    # Verifica colunas
    for j in range(3):
        if board[0][j] == board[1][j] == board[2][j] and board[0][j] is not None:
            return board[0][j]
    
    # Verifica diagonais
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] is not None:
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] is not None:
        return board[0][2]
    
    return None


def terminal(board):
    """Returns True if game is over, False otherwise."""
    # Se há um vencedor, o jogo acabou
    if winner(board) is not None:
        return True
    
    # Se todas as células estão preenchidas, o jogo acabou (empate)
    for row in board:
        for cell in row:
            if cell == EMPTY:
                return False
    return True


def utility(board):
    """Returns 1 if X has won the game, -1 if O has won, 0 otherwise."""
    win = winner(board)
    if win == X:
        return 1
    elif win == O:
        return -1
    else:
        return 0


def minimax(board):
    """Returns the optimal action for the current player on the board."""
    if terminal(board):
        return None
    
    current_player = player(board)
    
    # Se for a vez de X (maximizador), escolhe a ação com maior valor
    if current_player == X:
        best_value = -math.inf
        best_action = None
        for action in actions(board):
            value = min_value(result(board, action))
            if value > best_value:
                best_value = value
                best_action = action
        return best_action
    
    # Se for a vez de O (minimizador), escolhe a ação com menor valor
    else:
        best_value = math.inf
        best_action = None
        for action in actions(board):
            value = max_value(result(board, action))
            if value < best_value:
                best_value = value
                best_action = action
        return best_action


def max_value(board):
    """Returns the maximum utility achievable from this board (X's turn)."""
    if terminal(board):
        return utility(board)
    v = -math.inf
    for action in actions(board):
        v = max(v, min_value(result(board, action)))
    return v


def min_value(board):
    """Returns the minimum utility achievable from this board (O's turn)."""
    if terminal(board):
        return utility(board)
    v = math.inf
    for action in actions(board):
        v = min(v, max_value(result(board, action)))
    return v