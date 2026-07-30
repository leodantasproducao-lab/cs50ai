import numpy as np

def get_mask_token_index(mask_token_id, inputs):
    """
    Retorna o índice do token [MASK] na sequência de entrada.
    Se não houver, retorna None.
    """
    input_ids = inputs["input_ids"][0]  # primeiro batch
    for i, token_id in enumerate(input_ids.numpy()):
        if token_id == mask_token_id:
            return i
    return None

def get_color_for_attention_score(score):
    """
    Retorna uma cor em escala de cinza com base na pontuação de atenção (0 a 1).
    """
    intensity = int(round(score * 255))
    return (intensity, intensity, intensity)

def visualize_attentions(tokens, attentions):
    """
    Gera diagramas de atenção para todas as camadas e cabeças.
    """
    # attentions é uma tupla de tensores, um por camada
    for layer_idx, layer_attention in enumerate(attentions):
        # layer_attention tem shape (batch, heads, seq_len, seq_len)
        # pegamos batch 0
        for head_idx in range(layer_attention.shape[1]):
            # extrai a matriz de atenção para esta cabeça
            attention_matrix = layer_attention[0][head_idx].numpy()
            # gera o diagrama (1-indexado)
            generate_diagram(
                layer_number=layer_idx + 1,
                head_number=head_idx + 1,
                tokens=tokens,
                attention=attention_matrix
            )