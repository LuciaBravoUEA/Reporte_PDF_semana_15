# forms/producto_form.py
from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, IntegerField, FileField, SubmitField
from wtforms.validators import DataRequired, NumberRange

class ProductoForm(FlaskForm):
    nombre = StringField("Nombre del producto", validators=[DataRequired()])
    precio = DecimalField("Precio", places=2, validators=[DataRequired(), NumberRange(min=0)])
    cantidad = IntegerField("Cantidad", validators=[DataRequired(), NumberRange(min=0)])
    imagen = FileField("Imagen del producto")  # Opcional subir imagen
    submit = SubmitField("Guardar")