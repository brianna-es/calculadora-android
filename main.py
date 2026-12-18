import os
import json
import ast
import operator
import re
from datetime import datetime

from kivy.app import App
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.utils import platform
from kivy.graphics import Color, RoundedRectangle, Ellipse
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup


# ==========================================================
# VENTANA DE PRUEBA EN FORMATO CELULAR 
# ==========================================================

if platform not in ("android", "ios"):
    Window.size = (390, 844)
    Window.minimum_width = 320
    Window.minimum_height = 600


# ==========================================================
# CALCULADORA OSCURA 
# ==========================================================

NEGRO = (0.015, 0.015, 0.018, 1)
GRIS_BOTON = (0.20, 0.20, 0.21, 1)
GRIS_CLARO = (0.66, 0.66, 0.67, 1)
NARANJA = (1.0, 0.59, 0.0, 1)
BLANCO = (1, 1, 1, 1)
GRIS_TEXTO = (0.62, 0.62, 0.64, 1)
PANEL = (0.075, 0.075, 0.08, 1)

def obtener_archivo_historial():
    app = App.get_running_app()
    if app:
        carpeta = app.user_data_dir
    else:
        carpeta = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(carpeta, exist_ok=True)
    return os.path.join(carpeta, "historial.json")


# ==========================================================
# HISTORIAL PERSISTENTE
# ==========================================================

def cargar_historial():
    try:
        with open(obtener_archivo_historial(), "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)
            return datos if isinstance(datos, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def guardar_historial(operacion, resultado):
    historial = cargar_historial()
    historial.append({
        "operacion": operacion,
        "resultado": resultado,
        "fecha": datetime.now().strftime("%d/%m/%Y  %H:%M")
    })
    with open(obtener_archivo_historial(), "w", encoding="utf-8") as archivo:
        json.dump(historial, archivo, indent=4, ensure_ascii=False)


def borrar_historial():
    with open(obtener_archivo_historial(), "w", encoding="utf-8") as archivo:
        json.dump([], archivo, indent=4)


# ==========================================================
# EVALUACION MATEMATICA SEGURA (SIN eval)
# ==========================================================

def resolver(nodo):
    if isinstance(nodo, ast.Expression):
        return resolver(nodo.body)

    if isinstance(nodo, ast.Constant) and type(nodo.value) in (int, float):
        return nodo.value

    if isinstance(nodo, ast.BinOp):
        operaciones = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Mod: operator.mod
        }
        tipo = type(nodo.op)
        if tipo in operaciones:
            return operaciones[tipo](resolver(nodo.left), resolver(nodo.right))

    if isinstance(nodo, ast.UnaryOp):
        if isinstance(nodo.op, ast.UAdd):
            return resolver(nodo.operand)
        if isinstance(nodo.op, ast.USub):
            return -resolver(nodo.operand)

    raise ValueError("Operación no válida")


def calcular(expresion):
    expresion = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", expresion)
    arbol = ast.parse(expresion, mode="eval")
    resultado = resolver(arbol)

    if not isinstance(resultado, (int, float)):
        raise ValueError("Resultado no válido")
    if resultado != resultado or abs(resultado) == float("inf"):
        raise ValueError("Resultado no válido")
    if abs(resultado) > 1e100:
        raise ValueError("Número demasiado grande")

    if isinstance(resultado, float):
        return format(resultado, ".10g")
    return str(resultado)


# ==========================================================
# BOTONES CIRCULARES
# ==========================================================

class BotonCircular(Button):
    def __init__(self, texto, color, color_texto=BLANCO, **kwargs):
        super().__init__(**kwargs)
        self.text = texto
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = color_texto
        self.bold = False
        self.font_size = sp(25)
        self.size_hint_y = None
        self.height = dp(66)

        with self.canvas.before:
            self.color_fondo = Color(*color)
            self.figura = Ellipse(pos=self.pos, size=self.size)

        self.bind(pos=self._actualizar_figura, size=self._actualizar_figura)
        self.bind(state=self._cambiar_estado)

    def _actualizar_figura(self, *args):
        self.figura.pos = self.pos
        self.figura.size = self.size

    def _cambiar_estado(self, instancia, estado):
        if estado == "down":
            self.color_fondo.rgba = tuple(min(1, c * 1.22) for c in self.color_base)
        else:
            self.color_fondo.rgba = self.color_base

    @property
    def color_base(self):
        return self._color_base

    @color_base.setter
    def color_base(self, valor):
        self._color_base = valor


class BotonTeclado(BotonCircular):
    def __init__(self, texto, color, color_texto=BLANCO, **kwargs):
        super().__init__(texto, color, color_texto, **kwargs)
        self.color_base = color


# ==========================================================
# TARJETA DE HISTORIAL
# ==========================================================

class FilaHistorial(BoxLayout):
    def __init__(self, operacion, resultado, fecha, **kwargs):
        super().__init__(orientation="vertical", padding=[dp(12), dp(8)],
                         spacing=dp(3), size_hint_y=None, height=dp(66), **kwargs)
        with self.canvas.before:
            Color(*PANEL)
            self.fondo = RoundedRectangle(pos=self.pos, size=self.size,
                                          radius=[dp(12)])
        self.bind(pos=self._actualizar, size=self._actualizar)

        linea1 = BoxLayout(orientation="horizontal")
        linea1.add_widget(Label(
            text=operacion, color=GRIS_TEXTO, font_size=sp(13),
            halign="left", valign="middle"
        ))
        linea1.add_widget(Label(
            text="= " + resultado, color=BLANCO, font_size=sp(16),
            bold=True, halign="right", valign="middle"
        ))
        linea1.children[1].bind(size=lambda obj, val: setattr(obj, "text_size", val))
        linea1.children[0].bind(size=lambda obj, val: setattr(obj, "text_size", val))
        self.add_widget(linea1)
        self.add_widget(Label(text=fecha, color=GRIS_TEXTO,
                              font_size=sp(10), halign="left"))

    def _actualizar(self, *args):
        self.fondo.pos = self.pos
        self.fondo.size = self.size


# ==========================================================
# APLICACION
# ==========================================================

class CalculadoraApp(App):
    def build(self):
        self.title = "Calculadora"
        self.operacion = ""
        self.resultado_mostrado = False
        self.popup = None

        raiz = BoxLayout(orientation="vertical", padding=[dp(15), dp(12)],
                         spacing=dp(10))
        with raiz.canvas.before:
            Color(*NEGRO)
            self.fondo = RoundedRectangle(pos=raiz.pos, size=raiz.size)
        raiz.bind(pos=self._actualizar_fondo, size=self._actualizar_fondo)

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(2))
        contenido = BoxLayout(orientation="vertical", spacing=dp(12),
                              size_hint_y=None, padding=[0, dp(4), 0, dp(12)])
        contenido.bind(minimum_height=contenido.setter("height"))

        # Cabecera discreta
        cabecera = BoxLayout(size_hint_y=None, height=dp(34))
        cabecera.add_widget(Label(text="CALCULADORA", color=GRIS_TEXTO,
                                  font_size=sp(12), bold=True,
                                  halign="left", valign="middle"))
        contenido.add_widget(cabecera)

        # Pantalla estilo calculadora de teléfono
        pantalla = BoxLayout(orientation="vertical", size_hint_y=None,
                             height=dp(145), padding=[dp(5), dp(8)],
                             spacing=dp(5))
        self.etiqueta_operacion = Label(
            text="", color=GRIS_TEXTO, font_size=sp(20),
            halign="right", valign="bottom", size_hint_y=None, height=dp(40)
        )
        self.etiqueta_operacion.bind(
            size=lambda obj, val: setattr(obj, "text_size", val)
        )
        self.etiqueta_resultado = Label(
            text="0", color=BLANCO, font_size=sp(54), bold=False,
            halign="right", valign="middle"
        )
        self.etiqueta_resultado.bind(
            size=lambda obj, val: setattr(obj, "text_size", val)
        )
        pantalla.add_widget(self.etiqueta_operacion)
        pantalla.add_widget(self.etiqueta_resultado)
        contenido.add_widget(pantalla)

        # Teclado de cuatro columnas
        teclado = GridLayout(cols=4, spacing=dp(9), size_hint_y=None,
                             row_default_height=dp(66), row_force_default=True)
        teclado.bind(minimum_height=teclado.setter("height"))

        botones = [
            ("AC", GRIS_CLARO, NEGRO),
            ("+/-", GRIS_CLARO, NEGRO),
            ("%", GRIS_CLARO, NEGRO),
            ("÷", NARANJA, BLANCO),
            ("7", GRIS_BOTON, BLANCO),
            ("8", GRIS_BOTON, BLANCO),
            ("9", GRIS_BOTON, BLANCO),
            ("×", NARANJA, BLANCO),
            ("4", GRIS_BOTON, BLANCO),
            ("5", GRIS_BOTON, BLANCO),
            ("6", GRIS_BOTON, BLANCO),
            ("−", NARANJA, BLANCO),
            ("1", GRIS_BOTON, BLANCO),
            ("2", GRIS_BOTON, BLANCO),
            ("3", GRIS_BOTON, BLANCO),
            ("+", NARANJA, BLANCO),
            ("⌫", GRIS_BOTON, BLANCO),
            ("0", GRIS_BOTON, BLANCO),
            (".", GRIS_BOTON, BLANCO),
            ("=", NARANJA, BLANCO)
        ]

        for texto, color, color_texto in botones:
            boton = BotonTeclado(texto, color, color_texto)
            boton.bind(on_release=lambda instancia, valor=texto: self.presionar(valor))
            teclado.add_widget(boton)

        contenido.add_widget(teclado)

        # Historial integrado debajo del teclado
        barra = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(8))
        barra.add_widget(Label(text="Historial", color=BLANCO, bold=True,
                               font_size=sp(17), halign="left",
                               valign="middle"))
        borrar = Button(text="Borrar", size_hint_x=None, width=dp(76),
                        background_normal="", background_down="",
                        background_color=(0.16, 0.16, 0.17, 1),
                        color=GRIS_TEXTO, font_size=sp(12))
        borrar.bind(on_release=self.confirmar_borrado)
        barra.add_widget(borrar)
        contenido.add_widget(barra)

        self.lista_historial = BoxLayout(orientation="vertical",
                                         spacing=dp(7), size_hint_y=None)
        self.lista_historial.bind(
            minimum_height=self.lista_historial.setter("height")
        )
        contenido.add_widget(self.lista_historial)

        scroll.add_widget(contenido)
        raiz.add_widget(scroll)
        self.actualizar_historial()
        return raiz

    def _actualizar_fondo(self, obj, *args):
        self.fondo.pos = obj.pos
        self.fondo.size = obj.size

    def presionar(self, valor):
        operadores = ("+", "-", "*", "/")

        if valor == "AC":
            self.operacion = ""
            self.resultado_mostrado = False
            self.etiqueta_operacion.text = ""
            self.mostrar_operacion()
            return

        if valor == "⌫":
            if self.resultado_mostrado:
                self.operacion = ""
                self.resultado_mostrado = False
            else:
                self.operacion = self.operacion[:-1]
            self.mostrar_operacion()
            return

        if valor == "=":
            self.realizar_calculo()
            return

        if valor == "+/-":
            self.cambiar_signo()
            return

        if self.resultado_mostrado:
            if valor in ("+", "-", "×", "÷", "%"):
                self.resultado_mostrado = False
            else:
                self.operacion = ""
                self.etiqueta_operacion.text = ""
                self.resultado_mostrado = False

        if self.operacion == "Error":
            self.operacion = ""

        simbolos = {"÷": "/", "×": "*", "−": "-"}
        nuevo = simbolos.get(valor, valor)

        if valor in ("+", "−", "×", "÷"):
            if not self.operacion and nuevo != "-":
                return
            if self.operacion and self.operacion[-1] in operadores:
                self.operacion = self.operacion[:-1]
            self.operacion += nuevo
        elif valor == ".":
            # Evita dos puntos decimales en el mismo número.
            ultimo_numero = re.split(r"[+\-*/%]", self.operacion)[-1]
            if "." not in ultimo_numero:
                if not ultimo_numero:
                    self.operacion += "0"
                self.operacion += "."
        else:
            self.operacion += nuevo

        self.mostrar_operacion()

    def cambiar_signo(self):
        if not self.operacion:
            return
        if self.resultado_mostrado:
            self.resultado_mostrado = False

        coincidencias = list(re.finditer(r"(\d+(?:\.\d*)?|\.\d+)$", self.operacion))
        if not coincidencias:
            return
        inicio, fin = coincidencias[-1].span()
        numero = self.operacion[inicio:fin]
        prefijo = self.operacion[:inicio]

        if prefijo.endswith("-") and (len(prefijo) == 1 or prefijo[-2] in "+-*/"):
            prefijo = prefijo[:-1]
        else:
            prefijo += "-"
        self.operacion = prefijo + numero
        self.mostrar_operacion()

    def mostrar_operacion(self):
        texto = self.operacion
        texto = texto.replace("*", "×").replace("/", "÷").replace("-", "−")
        self.etiqueta_resultado.text = texto if texto else "0"

    def realizar_calculo(self):
        if not self.operacion:
            return
        try:
            permitidos = "0123456789.+-*/%() "
            if any(c not in permitidos for c in self.operacion):
                raise ValueError()

            expresion = self.operacion
            resultado = calcular(expresion)
            guardar_historial(
                expresion.replace("*", "×").replace("/", "÷").replace("-", "−"),
                resultado
            )

            self.etiqueta_operacion.text = (
                expresion.replace("*", "×").replace("/", "÷").replace("-", "−") + " ="
            )
            self.operacion = resultado
            self.etiqueta_resultado.text = resultado
            self.resultado_mostrado = True
            self.actualizar_historial()

        except ZeroDivisionError:
            self.operacion = "Error"
            self.etiqueta_resultado.text = "No se puede dividir para 0"
            self.resultado_mostrado = True
        except Exception:
            self.operacion = "Error"
            self.etiqueta_resultado.text = "Operación no válida"
            self.resultado_mostrado = True

    def actualizar_historial(self):
        self.lista_historial.clear_widgets()
        historial = cargar_historial()

        if not historial:
            self.lista_historial.add_widget(Label(
                text="Todavía no hay operaciones.",
                color=GRIS_TEXTO, font_size=sp(12),
                size_hint_y=None, height=dp(42)
            ))
            return

        for dato in reversed(historial[-20:]):
            self.lista_historial.add_widget(FilaHistorial(
                dato.get("operacion", ""),
                dato.get("resultado", ""),
                dato.get("fecha", "")
            ))

    def confirmar_borrado(self, instancia):
        caja = BoxLayout(orientation="vertical", padding=dp(15), spacing=dp(12))
        caja.add_widget(Label(text="¿Deseas eliminar todo el historial?",
                              color=BLANCO, font_size=sp(15)))
        botones = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(10))

        cancelar = Button(text="Cancelar", background_normal="",
                          background_color=GRIS_BOTON, color=BLANCO)
        confirmar = Button(text="Eliminar", background_normal="",
                           background_color=NARANJA, color=BLANCO)
        botones.add_widget(cancelar)
        botones.add_widget(confirmar)
        caja.add_widget(botones)

        self.popup = Popup(title="Borrar historial", content=caja,
                           size_hint=(0.86, None), height=dp(175),
                           background_color=PANEL)
        cancelar.bind(on_release=self.popup.dismiss)
        confirmar.bind(on_release=self.borrar_todo)
        self.popup.open()

    def borrar_todo(self, instancia):
        borrar_historial()
        self.popup.dismiss()
        self.actualizar_historial()


if __name__ == "__main__":
    CalculadoraApp().run()
