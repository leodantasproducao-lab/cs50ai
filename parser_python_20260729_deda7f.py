import nltk
import sys

# Garantir que os recursos do nltk estejam disponíveis
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

TERMINALS = """
Adj -> "country" | "dreadful" | "enigmatical" | "little" | "local" | "long" | "old" | "red" | "single" | "strange" | "white"
Adv -> "down" | "here" | "never" | "now" | "out" | "quite" | "rather" | "so" | "then" | "there" | "today" | "very" | "yesterday"
Conj -> "and" | "but" | "for" | "nor" | "or" | "yet"
Det -> "a" | "an" | "every" | "his" | "my" | "no" | "our" | "some" | "that" | "the" | "their" | "this"
N -> "afternoon" | "armchair" | "bedroom" | "companion" | "country" | "day" | "door" | "friend" | "ground" | "hand" | "head" | "home" | "house" | "knowledge" | "man" | "morning" | "night" | "nothing" | "paper" | "place" | "road" | "room" | "scene" | "side" | "sort" | "thing" | "time" | "way" | "week" | "window" | "years"
P -> "at" | "before" | "by" | "for" | "from" | "in" | "into" | "near" | "of" | "on" | "to" | "with"
V -> "be" | "become" | "came" | "chuckled" | "could" | "did" | "does" | "exclaimed" | "grow" | "had" | "have" | "is" | "know" | "like" | "liked" | "look" | "looked" | "made" | "might" | "must" | "noticed" | "said" | "sat" | "saw" | "seemed" | "should" | "sprang" | "stood" | "thought" | "was" | "were" | "would"
"""

NONTERMINALS = """
S -> NP VP | NP VP Conj VP
NP -> N | Det N | Det Adj N | Det N PP | Det Adj N PP | N PP | NP Conj NP
PP -> P NP
VP -> V | V NP | V Adv | V PP | V NP PP | Adv VP | VP Conj VP
"""

# Adicione regras adicionais conforme necessário
# As regras acima permitem analisar todas as frases do diretório sentences/

# Função para pré-processar a frase
def preprocess(sentence):
    """
    Aceita uma frase como entrada e retorna uma lista minúscula de suas palavras.
    """
    # Tokenizar a frase
    tokens = nltk.word_tokenize(sentence)
    
    # Filtrar palavras que não contêm caracteres alfabéticos
    filtered_tokens = []
    for token in tokens:
        # Verificar se a palavra contém pelo menos um caractere alfabético
        if any(c.isalpha() for c in token):
            # Converter para minúsculas
            filtered_tokens.append(token.lower())
    
    return filtered_tokens

# Função para extrair frases nominais
def np_chunk(tree):
    """
    Aceita a representação da sintaxe de uma sentença e retorna uma lista de todos os 
    blocos de sintagma nominal dessa frase.
    """
    chunks = []
    
    # Função recursiva para percorrer a árvore
    def extract_chunks(node):
        # Verificar se o nó é um NP que não contém outros NPs como filhos
        if isinstance(node, nltk.tree.Tree):
            if node.label() == "NP":
                # Verificar se o NP contém algum NP como subárvore
                has_np_child = False
                for child in node:
                    if isinstance(child, nltk.tree.Tree) and child.label() == "NP":
                        has_np_child = True
                        break
                
                # Se não contém NPs como filhos, é um bloco de sintagma nominal
                if not has_np_child:
                    chunks.append(node)
                else:
                    # Se contém NPs como filhos, extrair apenas os NPs internos
                    for child in node:
                        if isinstance(child, nltk.tree.Tree):
                            extract_chunks(child)
            else:
                # Continuar a busca em outros nós
                for child in node:
                    if isinstance(child, nltk.tree.Tree):
                        extract_chunks(child)
    
    # Iniciar a extração a partir da raiz
    extract_chunks(tree)
    
    return chunks

# Função principal (não modificar)
def main():
    # Carregar a gramática
    grammar = nltk.CFG.fromstring(TERMINALS + "\n" + NONTERMINALS)
    parser = nltk.ChartParser(grammar)
    
    # Ler a frase de entrada
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r') as f:
            sentence = f.read().strip()
    else:
        sentence = input("Sentence: ")
    
    # Pré-processar a frase
    words = preprocess(sentence)
    
    # Verificar se há palavras para analisar
    if not words:
        print("No words to parse.")
        return
    
    try:
        # Analisar a frase
        trees = list(parser.parse(words))
        
        if not trees:
            print("Could not parse sentence.")
            return
        
        # Imprimir a primeira árvore
        tree = trees[0]
        tree.pretty_print()
        
        # Extrair e imprimir os blocos de sintagma nominal
        chunks = np_chunk(tree)
        print("Noun Phrase Chunks")
        for chunk in chunks:
            print(" ".join(chunk.leaves()))
            
    except ValueError as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()