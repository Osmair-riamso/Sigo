from datetime import datetime, time

from flask import Blueprint, render_template

from app.models import HistoricoOcorrencia, Ocorrencia, PassagemTurno, agora

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def dashboard():
    ocorrencias = (
        Ocorrencia.query.filter(
            Ocorrencia.status.notin_(["RESOLVIDA", "FINALIZADA"])
        )
        .order_by(Ocorrencia.created_at.desc())
        .all()
    )

    inicio_dia = datetime.combine(agora().date(), time.min)

    total_hoje = Ocorrencia.query.filter(
        Ocorrencia.created_at >= inicio_dia
    ).count()
    total_abertas = len(ocorrencias)
    total_finalizadas_hoje = Ocorrencia.query.filter(
        Ocorrencia.data_encerramento >= inicio_dia
    ).count()

    if total_hoje > 0 or total_abertas > 0 or total_finalizadas_hoje > 0:
        resumo = (
            f"Abertas hoje: {total_hoje} | "
            f"Em aberto no momento: {total_abertas} | "
            f"Encerradas hoje: {total_finalizadas_hoje}"
        )
    else:
        resumo = None

    ultimo_historico = HistoricoOcorrencia.query.order_by(
        HistoricoOcorrencia.created_at.desc()
    ).first()

    if ultimo_historico:
        ultima_atualizacao = (
            f"Ocorrência #{ultimo_historico.ocorrencia_id} — "
            f"{ultimo_historico.descricao} "
            f"({ultimo_historico.created_at.strftime('%d/%m/%Y %H:%M')})"
        )
    else:
        ultima_atualizacao = None

    criticas = (
        Ocorrencia.query.filter(
            Ocorrencia.status.notin_(["RESOLVIDA", "FINALIZADA"]),
            Ocorrencia.prioridade.in_(["CRITICA", "ALTA"]),
        )
        .order_by(Ocorrencia.created_at.desc())
        .all()
    )

    if criticas:
        alertas = (
            f"{len(criticas)} ocorrência(s) de prioridade Alta/Crítica em aberto."
        )
    else:
        alertas = None

    passagem_turno = (
        PassagemTurno.query.filter_by(ativo=True)
        .order_by(PassagemTurno.created_at.desc())
        .first()
    )

    return render_template(
        "dashboard.html",
        ocorrencias=ocorrencias,
        passagem_turno=passagem_turno,
        agenda=None,
        resumo=resumo,
        ultima_atualizacao=ultima_atualizacao,
        agenda_prioritaria=None,
        alertas=alertas,
    )
