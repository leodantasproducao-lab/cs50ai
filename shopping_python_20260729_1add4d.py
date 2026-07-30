import csv
from sklearn.neighbors import KNeighborsClassifier

def load_data(filename):
    """
    Carrega os dados do arquivo CSV e retorna uma tupla (evidências, rótulos).
    """
    evidence = []
    labels = []

    # Mapeamento dos meses para números (0-11)
    month_map = {
        "Jan": 0, "Feb": 1, "Mar": 2, "Apr": 3, "May": 4, "Jun": 5,
        "Jul": 6, "Aug": 7, "Sep": 8, "Oct": 9, "Nov": 10, "Dec": 11
    }

    with open(filename, 'r') as file:
        reader = csv.DictReader(file)
        for row in reader:
            # Extrai os valores das colunas
            evidence_row = [
                int(row["Administrative"]),
                float(row["Administrative_Duration"]),
                int(row["Informational"]),
                float(row["Informational_Duration"]),
                int(row["ProductRelated"]),
                float(row["ProductRelated_Duration"]),
                float(row["BounceRates"]),
                float(row["ExitRates"]),
                float(row["PageValues"]),
                float(row["SpecialDay"]),
                month_map[row["Month"]],          # converte mês para número
                int(row["OperatingSystems"]),
                int(row["Browser"]),
                int(row["Region"]),
                int(row["TrafficType"]),
                1 if row["VisitorType"] == "Returning_Visitor" else 0,
                1 if row["Weekend"] == "TRUE" else 0
            ]
            evidence.append(evidence_row)

            # Rótulo: Revenue
            label = 1 if row["Revenue"] == "TRUE" else 0
            labels.append(label)

    return evidence, labels

def train_model(evidence, labels):
    """
    Treina um classificador k-NN (k=1) com os dados fornecidos.
    """
    model = KNeighborsClassifier(n_neighbors=1)
    model.fit(evidence, labels)
    return model

def evaluate(labels, predictions):
    """
    Calcula a sensibilidade (true positive rate) e especificidade (true negative rate)
    com base nos rótulos verdadeiros e previstos.
    """
    # Inicializa contadores
    true_positive = 0
    false_negative = 0
    true_negative = 0
    false_positive = 0

    for true, pred in zip(labels, predictions):
        if true == 1 and pred == 1:
            true_positive += 1
        elif true == 1 and pred == 0:
            false_negative += 1
        elif true == 0 and pred == 0:
            true_negative += 1
        else:  # true == 0 and pred == 1
            false_positive += 1

    sensitivity = true_positive / (true_positive + false_negative) if (true_positive + false_negative) > 0 else 0
    specificity = true_negative / (true_negative + false_positive) if (true_negative + false_positive) > 0 else 0

    return sensitivity, specificity