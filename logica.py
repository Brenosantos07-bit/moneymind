from datetime import datetime

def criar_movimentacao(descricao, valor, tipo, categoria):
    """Cria e retorna um dicionario com os dados de uma movimentaçao financeira."""

    return {
        "data": datetime.now().strftime("%d/%m/%y"),
        "descricao": descricao,
        "categoria": categoria,
        "tipo": tipo,
        "valor": valor,

    }

def calcular_saldo(lista):
    """Percorre a lista e retorna o saldo atual."""
    saldo = 0.0

    for item in lista:
        if item["tipo"] == "Receita":
            saldo += item["valor"]

        else:
            saldo -= item["valor"]

    return saldo 

def calcular_total_receitas(lista):
    """Soma todos os valores do tipo Receita."""

    return sum(item["valor"] for item in lista if item["tipo"] == "Receita")

def calcular_total_despesas(lista):
    """Soma todos os valores do tipo Despesas."""

    return sum(item["valor"] for item in lista if item["tipo"] == "Despesa")

def filtrar_por_categoria(lista, categoria):
    """Retorna apenas os itens da categoria selecionada."""

    if categoria == "todas":
        return lista
    return [item for item in lista if item ["categoria"] == categoria]

def remover_movimentacao(lista, data, descricao, categoria, tipo, valor):

    for i, mov in enumerate(lista):

        if (
            str(mov["data"]).strip() == str(data).strip()
            and str(mov["descricao"]).strip() == str(descricao).strip()
            and str(mov["categoria"]).strip() == str(categoria).strip()
            and str(mov["tipo"]).strip() == str(tipo).strip()
        ):
            lista.pop(i)
            return True

    return False

