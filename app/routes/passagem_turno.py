from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_login import current_user, login_required

from app import db
from app.models import PassagemTurno

passagem_turno_bp = Blueprint("passagem_turno", __name__)

TURNOS_VALIDOS = {"MANHA", "TARDE", "NOITE", "MADRUGADA"}


@passagem_turno_bp.route("/passagem-turno", methods=["GET", "POST"])
@login_required
def lista_passagens():
    if request.method == "POST":
        turno = request.form.get("turno", "").strip().upper()
        procedimentos = request.form.get("procedimentos", "").strip()
        atualizacoes = request.form.get("atualizacoes", "").strip()
        equipamentos = request.form.get("equipamentos", "").strip()
        observacoes = request.form.get("observacoes", "").strip()

        if turno not in TURNOS_VALIDOS:
            flash("Selecione um turno válido.", "warning")
            return redirect(url_for("passagem_turno.lista_passagens"))

        if not any([procedimentos, atualizacoes, equipamentos, observacoes]):
            flash(
                "Preencha pelo menos um campo da passagem de turno.",
                "warning",
            )
            return redirect(url_for("passagem_turno.lista_passagens"))

        passagem = PassagemTurno(
            usuario_id=current_user.id,
            turno=turno,
            procedimentos=procedimentos or None,
            atualizacoes=atualizacoes or None,
            equipamentos=equipamentos or None,
            observacoes=observacoes or None,
        )

        db.session.add(passagem)
        db.session.commit()

        flash("Passagem de turno registrada com sucesso.", "success")
        return redirect(url_for("passagem_turno.lista_passagens"))

    passagens = (
        PassagemTurno.query.filter_by(ativo=True)
        .order_by(PassagemTurno.created_at.desc())
        .limit(20)
        .all()
    )

    return render_template(
        "passagem_turno/lista.html",
        passagens=passagens,
    )
