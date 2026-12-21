from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, EqualTo, Length, Regexp


class LoginForm(FlaskForm):
    username = StringField("Usuario", validators=[DataRequired(), Length(max=40)])
    password = PasswordField("Contraseña", validators=[DataRequired(), Length(max=128)])
    submit = SubmitField("Entrar")


class RegisterForm(FlaskForm):
    username = StringField(
        "Usuario",
        validators=[
            DataRequired(),
            Length(min=3, max=40),
            Regexp(r"^[A-Za-z0-9_.-]+$", message="Usa solo letras, números, punto, guion y guion bajo."),
        ],
    )
    password = PasswordField("Contraseña", validators=[DataRequired(), Length(min=12, max=128)])
    confirm = PasswordField(
        "Repite la contraseña",
        validators=[DataRequired(), EqualTo("password", message="Las contraseñas no coinciden.")],
    )
    submit = SubmitField("Crear cuenta")


class OrdenForm(FlaskForm):
    title = StringField("Título", validators=[DataRequired(), Length(max=120)])
    description = TextAreaField("Descripción", validators=[DataRequired(), Length(max=2000)])
    asset_id = SelectField("Activo", coerce=int)
    submit = SubmitField("Crear orden")