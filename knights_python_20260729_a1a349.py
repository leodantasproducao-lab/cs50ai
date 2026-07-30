from logic import *

# Símbolos proposicionais
AKnight = Symbol("A is a Knight")
AKnave = Symbol("A is a Knave")
BKnight = Symbol("B is a Knight")
BKnave = Symbol("B is a Knave")
CKnight = Symbol("C is a Knight")
CKnave = Symbol("C is a Knave")

# Função auxiliar para garantir que cada personagem é ou Cavaleiro ou Patife, mas não ambos
def unique(person_knight, person_knave):
    return And(Or(person_knight, person_knave), Not(And(person_knight, person_knave)))

# Quebra-cabeça 0: A diz "Sou tanto cavaleiro quanto patife."
knowledge0 = And(
    unique(AKnight, AKnave),
    Biconditional(AKnight, And(AKnight, AKnave))
)

# Quebra-cabeça 1: A diz "Nós dois somos patifes." B não diz nada.
knowledge1 = And(
    unique(AKnight, AKnave),
    unique(BKnight, BKnave),
    Biconditional(AKnight, And(AKnave, BKnave))
)

# Quebra-cabeça 2: A diz "Somos do mesmo tipo." B diz "Somos de tipos diferentes."
knowledge2 = And(
    unique(AKnight, AKnave),
    unique(BKnight, BKnave),
    # A diz: mesmo tipo ↔ (AKnight ↔ BKnight)
    Biconditional(AKnight, Biconditional(AKnight, BKnight)),
    # B diz: tipos diferentes ↔ ¬(AKnight ↔ BKnight)
    Biconditional(BKnight, Not(Biconditional(AKnight, BKnight)))
)

# Quebra-cabeça 3:
# A diz "Eu sou um cavaleiro" ou "Eu sou um patife" (não sabemos qual, mas isso não impõe restrição).
# B diz "A disse 'Eu sou um patife'" e "C é um patife".
# C diz "A é um cavaleiro".
knowledge3 = And(
    unique(AKnight, AKnave),
    unique(BKnight, BKnave),
    unique(CKnight, CKnave),
    # Primeira frase de B: "A disse 'Eu sou um patife'"
    # No contexto, essa frase é equivalente a (AKnight ↔ AKnave)
    Biconditional(BKnight, Biconditional(AKnight, AKnave)),
    # Segunda frase de B: "C é um patife"
    Biconditional(BKnight, CKnave),
    # Frase de C: "A é um cavaleiro"
    Biconditional(CKnight, AKnight)
)

# Função principal (já fornecida, mas mantida para referência)
def main():
    symbols = [AKnight, AKnave, BKnight, BKnave, CKnight, CKnave]
    puzzles = [
        ("Puzzle 0", knowledge0),
        ("Puzzle 1", knowledge1),
        ("Puzzle 2", knowledge2),
        ("Puzzle 3", knowledge3)
    ]
    for label, knowledge in puzzles:
        print(label)
        for symbol in symbols:
            if model_check(knowledge, symbol):
                print(f"    {symbol}")

if __name__ == "__main__":
    main()