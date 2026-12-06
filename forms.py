from flask_wtf import FlaskForm
from wtforms import (StringField, PasswordField, TextAreaField,
                     SelectField, DateTimeLocalField)
from wtforms.validators import (DataRequired, Email, Length, EqualTo,
                                Optional, ValidationError)
from models import User


class RegisterForm(FlaskForm):
    name = StringField("Nome", validators=[DataRequired(), Length(max=80)])
    email = StringField("E-mail", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Senha", validators=[DataRequired(), Length(min=6, max=72)])
    confirm = PasswordField("Confirmar senha",
                            validators=[DataRequired(), EqualTo("password", "As senhas não coincidem.")])

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.lower()).first():
            raise ValidationError("Este e-mail já está cadastrado.")


class LoginForm(FlaskForm):
    email = StringField("E-mail", validators=[DataRequired(), Email()])
    password = PasswordField("Senha", validators=[DataRequired()])


class TaskForm(FlaskForm):
    title = StringField("Título", validators=[DataRequired(), Length(max=100)])
    description = TextAreaField("Descrição", validators=[Optional(), Length(max=500)])
    due_at = DateTimeLocalField("Lembrete (data e hora)", format="%Y-%m-%dT%H:%M",
                                validators=[Optional()])
    priority = SelectField("Prioridade",
                           choices=[("baixa", "Baixa"), ("media", "Média"), ("alta", "Alta")])