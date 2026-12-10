from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)

from flask_login import login_required, current_user

from app import db
from app.models import (
    Ocorrencia,
    Cidade,
    Circuito,
    Operadora,
    HistoricoOcorrencia,
    agora,
)


ocorrencias_bp = Blueprint(
    "ocorrencias",
    __name__,
)

STATUS_VALIDOS = {
    "ABERTA",
    "EM ACOMPANHAMENTO",
    "AGUARDANDO OPERADORA",
    "ESCALONADA",
    "RESOLVIDA",
    "FINALIZADA",
}

STATUS_ENCERRAMENTO = {
    "RESOLVIDA",
    "FINALIZADA",
}


# ==========================================================
# LISTAGEM
# ==========================================================

@ocorrencias_bp.route("/ocorrencias")
@login_required
def lista_ocorrencias():

    ocorrencias = Ocorrencia.query.order_by(
        Ocorrencia.created_at.desc()
    ).all()

    return render_template(
        "ocorrencias/lista.html",
        ocorrencias=ocorrencias,
    )


# ==========================================================
# NOVA OCORRÊNCIA
# ==========================================================

@ocorrencias_bp.route(
    "/ocorrencias/nova",
    methods=["GET", "POST"],
)
@login_required
def nova_ocorrencia():

    cidades = Cidade.query.filter_by(
        ativo=True
    ).order_by(
        Cidade.cidade
    ).all()

    operadoras = Operadora.query.filter_by(
        ativo=True
    ).order_by(
        Operadora.nome
    ).all()

    circuitos = Circuito.query.filter_by(
        ativo=True
    ).order_by(
        Circuito.designacao
    ).all()

    if request.method == "POST":

        cidade_id = request.form.get("cidade_id")
        circuito_id = request.form.get("circuito_id")
        operadora_id = request.form.get("operadora_id")

        protocolo = request.form.get("protocolo", "").strip()
        tipo = request.form.get("tipo", "").strip()
        prioridade = request.form.get("prioridade", "").strip()
        sintoma = request.form.get("sintoma", "").strip()
        tecnico = request.form.get("tecnico", "").strip()
        previsao = request.form.get("previsao", "").strip()
        observacao = request.form.get("observacao", "").strip()

        if not cidade_id or not circuito_id or not operadora_id:
            flash(
                "Cidade, circuito e operadora são obrigatórios.",
                "warning",
            )

            return render_template(
                "ocorrencias/formulario.html",
                cidades=cidades,
                operadoras=operadoras,
                circuitos=circuitos,
            )

        if not tipo or not prioridade or not sintoma:
            flash(
                "Tipo, prioridade e sintoma são obrigatórios.",
                "warning",
            )

            return render_template(
                "ocorrencias/formulario.html",
                cidades=cidades,
                operadoras=operadoras,
                circuitos=circuitos,
            )

        ocorrencia = Ocorrencia(
            cidade_id=int(cidade_id),
            circuito_id=int(circuito_id),
            operadora_id=int(operadora_id),
            usuario_id=current_user.id,
            protocolo=protocolo or None,
            tipo=tipo,
            prioridade=prioridade,
            sintoma=sintoma,
            status="ABERTA",
            tecnico=tecnico or None,
            previsao=previsao or None,
            observacao=observacao or None,
            tecnico_campo=False,
        )

        db.session.add(ocorrencia)
        db.session.flush()

        descricao_inicial = "Ocorrência criada."
        if observacao:
            descricao_inicial = f"Ocorrência criada. Observação inicial: {observacao}"

        historico = HistoricoOcorrencia(
            ocorrencia_id=ocorrencia.id,
            usuario_id=current_user.id,
            descricao=descricao_inicial,
        )

        db.session.add(historico)
        db.session.commit()

        flash(
            "Ocorrência cadastrada com sucesso.",
            "success",
        )

        return redirect(
            url_for(
                "ocorrencias.detalhes_ocorrencia",
                id=ocorrencia.id,
            )
        )

    return render_template(
        "ocorrencias/formulario.html",
        cidades=cidades,
        operadoras=operadoras,
        circuitos=circuitos,
    )


# ==========================================================
# DETALHES
# ==========================================================

@ocorrencias_bp.route("/ocorrencias/<int:id>")
@login_required
def detalhes_ocorrencia(id):

    ocorrencia = Ocorrencia.query.get_or_404(id)

    historico = HistoricoOcorrencia.query.filter_by(
        ocorrencia_id=id
    ).order_by(
        HistoricoOcorrencia.created_at.desc()
    ).all()

    return render_template(
        "ocorrencias/detalhes.html",
        ocorrencia=ocorrencia,
        historico=historico,
    )


# ==========================================================
# ATUALIZAR OCORRÊNCIA
# ==========================================================

@ocorrencias_bp.route(
    "/ocorrencias/<int:id>/atualizar",
    methods=["POST"],
)
@login_required
def atualizar_ocorrencia(id):

    ocorrencia = Ocorrencia.query.get_or_404(id)

    status = request.form.get("status", "").strip()
    tecnico = request.form.get("tecnico", "").strip() or None
    previsao = request.form.get("previsao", "").strip() or None
    tecnico_campo = request.form.get("tecnico_campo") == "sim"
    observacao = request.form.get("observacao", "").strip()

    if not status or status not in STATUS_VALIDOS:
        flash(
            "Selecione um status válido para a ocorrência.",
            "warning",
        )
        return redirect(
            url_for(
                "ocorrencias.detalhes_ocorrencia",
                id=id,
            )
        )

    alteracoes = []

    if status != ocorrencia.status:
        alteracoes.append(
            f"Status alterado de {ocorrencia.status} para {status}."
        )
        ocorrencia.status = status

        if status in STATUS_ENCERRAMENTO:
            if not ocorrencia.data_encerramento:
                ocorrencia.data_encerramento = agora()
        else:
            ocorrencia.data_encerramento = None

    if tecnico != ocorrencia.tecnico:
        alteracoes.append(
            f"Técnico alterado para: {tecnico or 'Não informado'}."
        )
        ocorrencia.tecnico = tecnico

    if previsao != ocorrencia.previsao:
        alteracoes.append(
            f"Previsão alterada para: {previsao or 'Não informada'}."
        )
        ocorrencia.previsao = previsao

    if tecnico_campo != bool(ocorrencia.tecnico_campo):
        alteracoes.append(
            f"Técnico em campo: {'Sim' if tecnico_campo else 'Não'}."
        )
        ocorrencia.tecnico_campo = tecnico_campo

    if observacao:
        ocorrencia.observacao = observacao
        alteracoes.append(f"Observação: {observacao}")

    if not alteracoes:
        flash(
            "Nenhuma alteração identificada.",
            "info",
        )
        return redirect(
            url_for(
                "ocorrencias.detalhes_ocorrencia",
                id=id,
            )
        )

    historico = HistoricoOcorrencia(
        ocorrencia_id=ocorrencia.id,
        usuario_id=current_user.id,
        descricao=" ".join(alteracoes),
    )

    db.session.add(historico)
    db.session.commit()

    flash(
        "Ocorrência atualizada com sucesso.",
        "success",
    )

    return redirect(
        url_for(
            "ocorrencias.detalhes_ocorrencia",
            id=id,
        )
    )
