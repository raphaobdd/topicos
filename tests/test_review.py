from dengue.review import aplicar_revisao
from dengue.safety import verificar_seguranca
from dengue.schemas import DadosPaciente, Resposta


def test_revisao_pode_criar_alerta_e_voltar_a_nao_informado():
    original = DadosPaciente()
    original.sinais_alerta.dificuldade_respirar = Resposta.NAO
    alterado = aplicar_revisao(original, {"sinais_alerta.dificuldade_respirar": "sim"})
    assert verificar_seguranca(alterado).interromper
    assert original.sinais_alerta.dificuldade_respirar == Resposta.NAO
    limpo = aplicar_revisao(alterado, {"sinais_alerta.dificuldade_respirar": "nao_informado"})
    assert not verificar_seguranca(limpo).interromper
    assert limpo.sinais_alerta.dificuldade_respirar == Resposta.NAO_INFORMADO


def test_revisao_rejeita_valor_invalido():
    try:
        aplicar_revisao(DadosPaciente(), {"identificacao.idade": "999"})
    except ValueError:
        pass
    else:
        raise AssertionError("A idade inválida foi aceita")
