# ==============================
# IMPORTS
# ==============================
from abc import ABC, abstractmethod
import datetime
import tkinter as tk
from tkinter import messagebox


# ==============================
# LOG FUNCTION
# ==============================
def registrar_log(mensaje):
    with open("logs.txt", "a") as archivo:
        archivo.write(f"{datetime.datetime.now()} - {mensaje}\n")


# ==============================
# CUSTOM EXCEPTIONS
# ==============================
class ClienteError(Exception):
    pass

class ServicioError(Exception):
    pass

class ReservaError(Exception):
    pass


# ==============================
# ABSTRACT CLASS PERSONA
# ==============================
class Persona(ABC):
    def __init__(self, nombre):
        self.nombre = nombre

    @abstractmethod
    def mostrar_info(self):
        pass


# ==============================
# CLIENT CLASS
# ==============================
class Cliente(Persona):
    def __init__(self, nombre, email):
        super().__init__(nombre)

        if "@" not in email:
            raise ClienteError("Email inválido")

        self.__email = email

    def mostrar_info(self):
        return f"Cliente: {self.nombre} - {self.__email}"


# ==============================
# ABSTRACT SERVICE
# ==============================
class Servicio(ABC):
    def __init__(self, nombre, precio_base):
        if precio_base <= 0:
            raise ServicioError("Precio inválido")

        self.nombre = nombre
        self.precio_base = precio_base

    @abstractmethod
    def calcular_costo(self, horas):
        pass


# ==============================
# SERVICE TYPES
# ==============================
class Sala(Servicio):
    def calcular_costo(self, horas):
        return self.precio_base * horas


class Equipo(Servicio):
    def calcular_costo(self, horas):
        return (self.precio_base * horas) * 1.1


class Asesoria(Servicio):
    def calcular_costo(self, horas):
        return (self.precio_base * horas) + 50


# ==============================
# RESERVATION CLASS
# ==============================
class Reserva:
    def __init__(self, cliente, servicio, horas):
        if horas <= 0:
            raise ReservaError("Horas inválidas")

        self.cliente = cliente
        self.servicio = servicio
        self.horas = horas
        self.estado = "pendiente"

    def confirmar(self):
        try:
            costo = self.servicio.calcular_costo(self.horas)
        except Exception as e:
            raise ReservaError("Error en cálculo") from e

        self.estado = "confirmada"
        return costo


# ==============================
# LISTS (NO DATABASE)
# ==============================
clientes = []
servicios = []
reservas = []


# ==============================
# TKINTER FUNCTIONS
# ==============================

def crear_cliente():
    try:
        nombre = entry_nombre.get()
        email = entry_email.get()

        cliente = Cliente(nombre, email)
        clientes.append(cliente)

        output.insert(tk.END, cliente.mostrar_info() + "\n")

    except ClienteError as e:
        messagebox.showerror("Error Cliente", str(e))
        registrar_log(e)


def crear_servicio(tipo):
    try:
        precio = float(entry_precio.get())

        if tipo == "Sala":
            s = Sala("Sala", precio)
        elif tipo == "Equipo":
            s = Equipo("Equipo", precio)
        else:
            s = Asesoria("Asesoría", precio)

        servicios.append(s)
        output.insert(tk.END, f"Servicio creado: {tipo}\n")

    except Exception as e:
        messagebox.showerror("Error Servicio", str(e))
        registrar_log(e)


def crear_reserva():
    try:
        if not clientes or not servicios:
            raise ReservaError("Debe crear cliente y servicio primero")

        horas = int(entry_horas.get())

        cliente = clientes[-1]
        servicio = servicios[-1]

        reserva = Reserva(cliente, servicio, horas)
        costo = reserva.confirmar()

        reservas.append(reserva)

        output.insert(tk.END, f"Reserva costo: {costo}\n")

    except Exception as e:
        messagebox.showerror("Error Reserva", str(e))
        registrar_log(e)


# ==============================
# TKINTER WINDOW
# ==============================
ventana = tk.Tk()
ventana.title("Sistema Software FJ")
ventana.geometry("500x500")

# Labels + inputs
tk.Label(ventana, text="Nombre").pack()
entry_nombre = tk.Entry(ventana)
entry_nombre.pack()

tk.Label(ventana, text="Email").pack()
entry_email = tk.Entry(ventana)
entry_email.pack()

tk.Button(ventana, text="Crear Cliente", command=crear_cliente).pack()

tk.Label(ventana, text="Precio Servicio").pack()
entry_precio = tk.Entry(ventana)
entry_precio.pack()

tk.Button(ventana, text="Crear Sala", command=lambda: crear_servicio("Sala")).pack()
tk.Button(ventana, text="Crear Equipo", command=lambda: crear_servicio("Equipo")).pack()
tk.Button(ventana, text="Crear Asesoría", command=lambda: crear_servicio("Asesoria")).pack()

tk.Label(ventana, text="Horas Reserva").pack()
entry_horas = tk.Entry(ventana)
entry_horas.pack()

tk.Button(ventana, text="Crear Reserva", command=crear_reserva).pack()

# Output area
output = tk.Text(ventana, height=15, width=50)
output.pack()

# Run app
ventana.mainloop()
