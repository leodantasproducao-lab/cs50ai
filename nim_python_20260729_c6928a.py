import random
import math

class Nim:
    def __init__(self, initial=[1, 3, 5, 7]):
        self.piles = initial.copy()
        self.player = 0
        self.winner = None

    @classmethod
    def available_actions(cls, piles):
        actions = set()
        for i, pile in enumerate(piles):
            for j in range(1, pile + 1):
                actions.add((i, j))
        return actions

    @classmethod
    def other_player(cls, player):
        return 0 if player == 1 else 1

    def switch_player(self):
        self.player = Nim.other_player(self.player)

    def move(self, action):
        pile, count = action
        if self.winner is not None:
            raise Exception("Game already won")
        if pile < 0 or pile >= len(self.piles):
            raise Exception("Invalid pile")
        if count < 1 or count > self.piles[pile]:
            raise Exception("Invalid number of objects")
        self.piles[pile] -= count
        self.switch_player()
        if all(pile == 0 for pile in self.piles):
            self.winner = self.player


class NimAI:
    def __init__(self, alpha=0.5, epsilon=0.1):
        self.q = dict()
        self.alpha = alpha
        self.epsilon = epsilon

    def get_q_value(self, state, action):
        """
        Retorna o Q-value para o par (state, action).
        Se não existir, retorna 0.
        """
        state_tuple = tuple(state)
        action_tuple = tuple(action)
        key = (state_tuple, action_tuple)
        return self.q.get(key, 0)

    def update_q_value(self, state, action, old_q, reward, future_rewards):
        """
        Atualiza o Q-value usando a fórmula Q-learning:
        Q(s,a) <- old_q + alpha * (reward + future_rewards - old_q)
        """
        state_tuple = tuple(state)
        action_tuple = tuple(action)
        key = (state_tuple, action_tuple)
        new_q = old_q + self.alpha * (reward + future_rewards - old_q)
        self.q[key] = new_q

    def best_future_reward(self, state):
        """
        Retorna o melhor Q-value possível para qualquer ação disponível no estado.
        Se nenhuma ação disponível, retorna 0.
        """
        actions = Nim.available_actions(state)
        if not actions:
            return 0
        best = float('-inf')
        for action in actions:
            q_value = self.get_q_value(state, action)
            if q_value > best:
                best = q_value
        return best

    def choose_action(self, state, epsilon=True):
        """
        Escolhe uma ação usando a política epsilon-greedy.
        Se epsilon=False, escolhe a melhor ação (greedy).
        Se epsilon=True, escolhe aleatoriamente com probabilidade self.epsilon,
        caso contrário escolhe a melhor ação.
        """
        actions = list(Nim.available_actions(state))
        if not actions:
            return None

        # Decisão aleatória com probabilidade epsilon
        if epsilon and random.random() < self.epsilon:
            return random.choice(actions)

        # Escolha greedy: ação com maior Q-value
        best_action = None
        best_value = float('-inf')
        for action in actions:
            q_value = self.get_q_value(state, action)
            if q_value > best_value:
                best_value = q_value
                best_action = action
        return best_action


def train(n):
    """
    Treina a IA jogando n partidas contra si mesma.
    Retorna a IA treinada.
    """
    ai = NimAI()

    for i in range(n):
        print(f"Playing training game {i+1}")
        game = Nim()
        last = {
            0: {"state": None, "action": None},
            1: {"state": None, "action": None}
        }

        while game.winner is None:
            state = game.piles.copy()
            action = ai.choose_action(state)
            last[game.player]["state"] = state
            last[game.player]["action"] = action
            game.move(action)
            new_state = game.piles.copy()

            if game.winner is not None:
                # Se o jogador atual perdeu (porque fez a última jogada)
                reward = -1
                ai.update_q_value(
                    last[game.player]["state"],
                    last[game.player]["action"],
                    ai.get_q_value(last[game.player]["state"], last[game.player]["action"]),
                    reward,
                    0
                )
            else:
                # Atualiza Q-value para o jogador anterior (que fez a jogada)
                prev_player = Nim.other_player(game.player)
                reward = 0
                old_q = ai.get_q_value(last[prev_player]["state"], last[prev_player]["action"])
                future = ai.best_future_reward(new_state)
                ai.update_q_value(
                    last[prev_player]["state"],
                    last[prev_player]["action"],
                    old_q,
                    reward,
                    future
                )

    return ai


def play(ai, human_player=None):
    """
    Permite que um humano jogue contra a IA.
    """
    if human_player is None:
        human_player = random.randint(0, 1)

    game = Nim()

    while game.winner is None:
        print()
        print("Piles:")
        for i, pile in enumerate(game.piles):
            print(f"Pile {i}: {pile}")
        print()

        if game.player == human_player:
            print("Human's Turn")
            while True:
                try:
                    pile = int(input("Choose pile: "))
                    count = int(input("Choose count: "))
                    if (pile, count) in Nim.available_actions(game.piles):
                        break
                    print("Invalid move, try again.")
                except ValueError:
                    print("Invalid input, try again.")
            game.move((pile, count))
        else:
            print("AI's Turn")
            state = game.piles.copy()
            action = ai.choose_action(state, epsilon=False)
            print(f"AI chose to take {action[1]} from pile {action[0]}.")
            game.move(action)

    print()
    if game.winner == human_player:
        print("Human wins!")
    else:
        print("AI wins!")