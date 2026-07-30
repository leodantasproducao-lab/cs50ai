# Analysis of Attention Heads

## Head 5, Layer 2: Attention to Subject-Verb Agreement

In this attention head, I noticed that the model often aligns subjects with their corresponding verbs, especially in sentences where the subject and verb are not adjacent. For example:

- **Sentence 1**: "The quick brown fox [MASK] over the lazy dog."
- **Sentence 2**: "The children [MASK] playing in the garden."

In both cases, the attention scores between the subject ("fox" and "children") and the masked verb are notably high, indicating that the head is capturing subject-verb relationships. This head appears to have learned to link a sentence's subject with its main verb, which is crucial for predicting the correct verb form.

## Head 8, Layer 6: Attention to Prepositional Objects

This attention head seems to focus on the relationship between prepositions and their objects. When a preposition appears, the head assigns high attention to the noun or noun phrase that follows it. Examples:

- **Sentence 3**: "He walked through the [MASK] forest."
- **Sentence 4**: "The cat sat on the [MASK] table."

In both sentences, the preposition ("through" and "on") attends strongly to the masked noun that serves as its object. This suggests that the head has learned to connect prepositions with the nouns they govern, which is important for understanding spatial and temporal relationships in text.