"""Edição validada dos dados antes da geração do resultado."""
from __future__ import annotations

from pydantic import ValidationError

from .schemas import DadosPaciente, Resposta


def aplicar_revisao(dados: DadosPaciente, alteracoes: dict[str, object]) -> DadosPaciente:
    """Cria uma cópia validada; permite voltar um campo a não informado."""
    bruto = dados.model_dump(mode="json")
    for caminho, valor in alteracoes.items():
        grupo, campo = caminho.split(".", 1)
        if grupo not in bruto or campo not in bruto[grupo]:
            raise ValueError(f"Campo desconhecido: {caminho}")
        atual = dados.obter(caminho)
        if isinstance(atual, Resposta):
            if valor not in ("sim", "nao", "nao_informado"):
                raise ValueError(f"Resposta inválida: {caminho}")
        elif valor == "":
            valor = None
        bruto[grupo][campo] = valor
    try:
        novo = DadosPaciente.model_validate(bruto)
    except ValidationError as exc:
        raise ValueError("Confira os valores informados: há campos fora do formato ou intervalo permitido.") from exc
    novo.campos_sem_resposta = [
        caminho for caminho in novo.campos_sem_resposta if not novo.resolvido(caminho)
    ]
    return novo
