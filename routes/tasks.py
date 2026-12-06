from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from extensions import db
from models import Task
from forms import TaskForm

bp = Blueprint("tasks", __name__)


def get_own_task(task_id):
    """Só retorna a tarefa se ela for do usuário logado (senão, 404)."""
    return Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()


@bp.route("/", methods=["GET", "POST"])
@login_required                                   # rota protegida
def index():
    form = TaskForm()
    if form.validate_on_submit():                 # CREATE
        task = Task(title=form.title.data.strip(),
                    description=form.description.data,
                    due_at=form.due_at.data,
                    priority=form.priority.data,
                    user_id=current_user.id)
        db.session.add(task)
        db.session.commit()
        flash("Tarefa criada!", "success")
        return redirect(url_for("tasks.index"))

    # READ (com filtro e busca)
    status = request.args.get("status", "todas")
    busca = request.args.get("q", "").strip()
    query = Task.query.filter_by(user_id=current_user.id)
    if status == "pendentes":
        query = query.filter_by(done=False)
    elif status == "concluidas":
        query = query.filter_by(done=True)
    if busca:
        query = query.filter(Task.title.ilike(f"%{busca}%"))
    tasks = query.order_by(Task.done, Task.due_at.is_(None), Task.due_at).all()

    total = Task.query.filter_by(user_id=current_user.id).count()
    feitas = Task.query.filter_by(user_id=current_user.id, done=True).count()
    return render_template("tasks.html", form=form, tasks=tasks, status=status,
                           busca=busca, total=total, feitas=feitas)


@bp.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit(task_id):                                # UPDATE
    task = get_own_task(task_id)
    form = TaskForm(obj=task)
    if form.validate_on_submit():
        form.populate_obj(task)
        db.session.commit()
        flash("Tarefa atualizada!", "success")
        return redirect(url_for("tasks.index"))
    return render_template("edit.html", form=form, task=task)


@bp.route("/tasks/<int:task_id>/toggle", methods=["POST"])
@login_required
def toggle(task_id):
    task = get_own_task(task_id)
    task.done = not task.done
    db.session.commit()
    return redirect(request.referrer or url_for("tasks.index"))


@bp.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete(task_id):                              # DELETE
    task = get_own_task(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Tarefa excluída.", "success")
    return redirect(url_for("tasks.index"))