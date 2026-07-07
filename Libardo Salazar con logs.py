"""
Sistema Integral de Gestión de Clientes, Servicios y Reservas
Empresa: Software FJ
Curso: Programación 213023 - UNAD
Fase 4 - Componente Práctico

Este programa gestiona clientes, servicios y reservas usando
Programación Orientada a Objetos (POO) con manejo de excepciones.
"""

# ============================================================
# IMPORTACIONES
# ============================================================
import tkinter as tk
from tkinter import messagebox, scrolledtext
from abc import ABC, abstractmethod  # Para clases abstractas
import datetime                       # Para fecha y hora
import logging                        # Para el archivo de logs


# ============================================================
# CONFIGURACIÓN DEL ARCHIVO DE LOGS
# ============================================================
# Crea un archivo llamado "sistema_fj.log" donde se guardan
# todos los errores y eventos importantes del sistema.
logging.basicConfig(
    filename="sistema_fj.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)


# ============================================================
# EXCEPCIONES PERSONALIZADAS
# ============================================================

class ErrorCliente(Exception):
    """Error relacionado con datos de clientes."""
    pass

class ErrorServicio(Exception):
    """Error relacionado con servicios del sistema."""
    pass

class ErrorReserva(Exception):
    """Error relacionado con reservas."""
    pass

class ErrorDuracion(Exception):
    """Error cuando la duración es inválida."""
    pass

class ErrorServicioNoDisponible(ErrorServicio):
    """Error cuando un servicio no está disponible.
    Hereda de ErrorServicio (encadenamiento de herencia).
    """
    pass


# ============================================================
# CLASE ABSTRACTA BASE - EntidadSistema
# ============================================================

class EntidadSistema(ABC):
    """
    Clase abstracta base para todas las entidades del sistema.
    Define métodos que TODAS las entidades deben tener.
    """

    def __init__(self, id_entidad):
        self.__id = id_entidad
        self.__fecha_creacion = datetime.datetime.now()

    @abstractmethod
    def obtener_descripcion(self):
        """Retorna una descripción de la entidad."""
        pass

    @abstractmethod
    def validar(self):
        """Valida que la entidad tenga datos correctos."""
        pass

    @property
    def id(self):
        return self.__id

    @property
    def fecha_creacion(self):
        return self.__fecha_creacion.strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# CLASE CLIENTE
# ============================================================

class Cliente(EntidadSistema):
    """
    Representa un cliente de Software FJ.
    Usa encapsulación para proteger los datos personales.
    """

    _contador_clientes = 0

    def __init__(self, nombre, email, telefono):
        Cliente._contador_clientes += 1
        super().__init__(f"CLI-{Cliente._contador_clientes:03d}")

        self.__nombre = None
        self.__email = None
        self.__telefono = None

        self.nombre = nombre
        self.email = email
        self.telefono = telefono

    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or not valor.strip():
            raise ErrorCliente("El nombre del cliente no puede estar vacío.")
        if len(valor.strip()) < 2:
            raise ErrorCliente("El nombre debe tener al menos 2 caracteres.")
        self.__nombre = valor.strip()

    @property
    def email(self):
        return self.__email

    @email.setter
    def email(self, valor):
        if not valor or "@" not in valor or "." not in valor:
            raise ErrorCliente(f"El email '{valor}' no es válido. Debe contener '@' y '.'")
        self.__email = valor.strip().lower()

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        telefono_limpio = str(valor).replace("-", "").replace(" ", "")
        if not telefono_limpio.isdigit():
            raise ErrorCliente("El teléfono solo debe contener números.")
        if len(telefono_limpio) < 7 or len(telefono_limpio) > 15:
            raise ErrorCliente("El teléfono debe tener entre 7 y 15 dígitos.")
        self.__telefono = valor

    def obtener_descripcion(self):
        return f"Cliente: {self.__nombre} | Email: {self.__email} | Tel: {self.__telefono}"

    def validar(self):
        return (self.__nombre is not None and
                self.__email is not None and
                self.__telefono is not None)

    def __str__(self):
        return f"[{self.id}] {self.__nombre}"


# ============================================================
# CLASE ABSTRACTA SERVICIO
# ============================================================

class Servicio(EntidadSistema, ABC):
    """
    Clase abstracta para todos los servicios de Software FJ.
    """

    _contador_servicios = 0

    def __init__(self, nombre, precio_hora, disponible=True):
        Servicio._contador_servicios += 1
        super().__init__(f"SRV-{Servicio._contador_servicios:03d}")
        self._nombre = nombre
        self._precio_hora = precio_hora
        self._disponible = disponible

    @property
    def nombre(self):
        return self._nombre

    @property
    def disponible(self):
        return self._disponible

    @disponible.setter
    def disponible(self, valor):
        self._disponible = valor

    @property
    def precio_hora(self):
        return self._precio_hora

    @abstractmethod
    def calcular_costo(self, horas):
        """Calcula el costo del servicio según las horas."""
        pass

    def obtener_descripcion(self):
        estado = "Disponible" if self._disponible else "No disponible"
        return f"{self._nombre} | ${self._precio_hora}/hora | {estado}"

    def validar(self):
        if not self._disponible:
            raise ErrorServicioNoDisponible(
                f"El servicio '{self._nombre}' no está disponible actualmente."
            )
        if self._precio_hora <= 0:
            raise ErrorServicio(f"El precio del servicio '{self._nombre}' debe ser mayor a 0.")
        return True

    def __str__(self):
        return f"[{self.id}] {self._nombre}"


# ============================================================
# SERVICIOS ESPECIALIZADOS
# ============================================================

class ReservaSala(Servicio):
    """Servicio de reserva de salas de reunión."""

    def __init__(self, nombre_sala, capacidad, precio_hora, disponible=True):
        super().__init__(nombre_sala, precio_hora, disponible)
        self.__capacidad = capacidad

    @property
    def capacidad(self):
        return self.__capacidad

    def calcular_costo(self, horas, personas=1, descuento=0):
        """
        Calcula el costo de reservar la sala.
        Método sobrecargado: acepta parámetros opcionales.
        """
        if horas <= 0:
            raise ErrorDuracion("Las horas deben ser mayor a 0.")
        if personas > self.__capacidad:
            raise ErrorReserva(
                f"La sala '{self._nombre}' tiene capacidad para {self.__capacidad} "
                f"personas, pero se solicitaron {personas}."
            )
        if descuento < 0 or descuento > 100:
            raise ErrorServicio("El descuento debe estar entre 0 y 100.")
        costo = self._precio_hora * horas
        if personas > self.__capacidad * 0.7:
            costo *= 1.1
        costo = costo * (1 - descuento / 100)
        return round(costo, 2)

    def obtener_descripcion(self):
        base = super().obtener_descripcion()
        return f"{base} | Capacidad: {self.__capacidad} personas | Tipo: Sala"

    def validar(self):
        super().validar()
        if self.__capacidad <= 0:
            raise ErrorServicio("La capacidad de la sala debe ser mayor a 0.")
        return True


class AlquilerEquipo(Servicio):
    """Servicio de alquiler de equipos tecnológicos."""

    def __init__(self, nombre_equipo, tipo_equipo, precio_hora, disponible=True):
        super().__init__(nombre_equipo, precio_hora, disponible)
        self.__tipo_equipo = tipo_equipo

    @property
    def tipo_equipo(self):
        return self.__tipo_equipo

    def calcular_costo(self, horas, con_seguro=False, descuento=0):
        """
        Calcula el costo de alquilar el equipo.
        Método sobrecargado: acepta parámetros opcionales.
        """
        if horas <= 0:
            raise ErrorDuracion("Las horas de alquiler deben ser mayor a 0.")
        if descuento < 0 or descuento > 100:
            raise ErrorServicio("El descuento debe estar entre 0 y 100.")
        costo = self._precio_hora * horas
        if con_seguro:
            costo *= 1.15
        costo = costo * (1 - descuento / 100)
        return round(costo, 2)

    def obtener_descripcion(self):
        base = super().obtener_descripcion()
        return f"{base} | Tipo: {self.__tipo_equipo} | Categoría: Equipo"

    def validar(self):
        super().validar()
        if not self.__tipo_equipo:
            raise ErrorServicio("El tipo de equipo no puede estar vacío.")
        return True


class AsesoriaTecnica(Servicio):
    """Servicio de asesorías especializadas."""

    def __init__(self, area_especialidad, nivel_experto, precio_hora, disponible=True):
        nombre = f"Asesoria en {area_especialidad}"
        super().__init__(nombre, precio_hora, disponible)
        self.__area = area_especialidad
        self.__nivel = nivel_experto

    @property
    def area(self):
        return self.__area

    @property
    def nivel(self):
        return self.__nivel

    def calcular_costo(self, horas, incluye_informe=False, descuento=0):
        """
        Calcula el costo de la asesoría.
        Método sobrecargado: acepta parámetros opcionales.
        """
        if horas <= 0:
            raise ErrorDuracion("Las horas de asesoría deben ser mayor a 0.")
        if horas > 8:
            raise ErrorDuracion("Una asesoría no puede durar más de 8 horas seguidas.")
        if descuento < 0 or descuento > 100:
            raise ErrorServicio("El descuento debe estar entre 0 y 100.")
        multiplicadores = {"Junior": 1.0, "Senior": 1.3, "Experto": 1.6}
        multiplicador = multiplicadores.get(self.__nivel, 1.0)
        costo = self._precio_hora * horas * multiplicador
        if incluye_informe:
            costo *= 1.20
        costo = costo * (1 - descuento / 100)
        return round(costo, 2)

    def obtener_descripcion(self):
        base = super().obtener_descripcion()
        return f"{base} | Area: {self.__area} | Nivel: {self.__nivel} | Tipo: Asesoria"

    def validar(self):
        super().validar()
        niveles_validos = ["Junior", "Senior", "Experto"]
        if self.__nivel not in niveles_validos:
            raise ErrorServicio(
                f"Nivel '{self.__nivel}' no valido. Use: {', '.join(niveles_validos)}"
            )
        return True


# ============================================================
# CLASE RESERVA
# ============================================================

class Reserva(EntidadSistema):
    """
    Integra un Cliente con un Servicio para crear una reserva.
    """

    _contador_reservas = 0

    ESTADO_PENDIENTE  = "Pendiente"
    ESTADO_CONFIRMADA = "Confirmada"
    ESTADO_CANCELADA  = "Cancelada"
    ESTADO_PROCESADA  = "Procesada"

    def __init__(self, cliente, servicio, horas, notas=""):
        Reserva._contador_reservas += 1
        super().__init__(f"RES-{Reserva._contador_reservas:03d}")
        self.__cliente    = cliente
        self.__servicio   = servicio
        self.__horas      = horas
        self.__estado     = self.ESTADO_PENDIENTE
        self.__costo_total = 0.0
        self.__notas      = notas

    @property
    def cliente(self):
        return self.__cliente

    @property
    def servicio(self):
        return self.__servicio

    @property
    def estado(self):
        return self.__estado

    @property
    def costo_total(self):
        return self.__costo_total

    @property
    def horas(self):
        return self.__horas

    def confirmar(self):
        """Confirma la reserva si el estado es Pendiente."""
        try:
            if self.__estado != self.ESTADO_PENDIENTE:
                raise ErrorReserva(
                    f"No se puede confirmar una reserva en estado '{self.__estado}'."
                )
            self.__servicio.validar()
            self.__costo_total = self.__servicio.calcular_costo(self.__horas)
            self.__estado = self.ESTADO_CONFIRMADA
            logging.info(
                f"Reserva {self.id} confirmada | Cliente: {self.__cliente.nombre} | "
                f"Servicio: {self.__servicio.nombre} | Costo: ${self.__costo_total}"
            )
            return True

        except ErrorServicioNoDisponible as e:
            logging.error(f"Error al confirmar reserva {self.id}: {e}")
            raise ErrorReserva(f"No se pudo confirmar: {e}") from e

        except (ErrorServicio, ErrorDuracion) as e:
            logging.error(f"Error al confirmar reserva {self.id}: {e}")
            raise ErrorReserva(f"Error en el servicio: {e}") from e

    def cancelar(self, motivo="Sin motivo especificado"):
        """Cancela la reserva si no ha sido procesada."""
        try:
            if self.__estado == self.ESTADO_PROCESADA:
                raise ErrorReserva("No se puede cancelar una reserva ya procesada.")
            if self.__estado == self.ESTADO_CANCELADA:
                raise ErrorReserva("La reserva ya está cancelada.")
            self.__estado = self.ESTADO_CANCELADA
            logging.info(f"Reserva {self.id} cancelada | Motivo: {motivo}")
            return True
        except ErrorReserva as e:
            logging.error(f"Error al cancelar reserva {self.id}: {e}")
            raise

    def procesar(self):
        """Procesa la reserva (solo si está confirmada)."""
        try:
            if self.__estado != self.ESTADO_CONFIRMADA:
                raise ErrorReserva(
                    f"Solo se pueden procesar reservas confirmadas. "
                    f"Estado actual: '{self.__estado}'"
                )
            self.__estado = self.ESTADO_PROCESADA
            logging.info(f"Reserva {self.id} procesada exitosamente.")
            return True
        except ErrorReserva as e:
            logging.error(f"Error al procesar reserva {self.id}: {e}")
            raise

    def obtener_descripcion(self):
        return (
            f"Reserva {self.id} | Cliente: {self.__cliente.nombre} | "
            f"Servicio: {self.__servicio.nombre} | Horas: {self.__horas} | "
            f"Estado: {self.__estado} | Costo: ${self.__costo_total:.2f}"
        )

    def validar(self):
        return (self.__cliente is not None and
                self.__servicio is not None and
                self.__horas > 0)

    def __str__(self):
        return (
            f"[{self.id}] {self.__cliente.nombre} -> {self.__servicio.nombre} "
            f"({self.__horas}h) - {self.__estado}"
        )


# ============================================================
# SISTEMA PRINCIPAL
# ============================================================

class SistemaFJ:
    """
    Clase principal que administra clientes, servicios y reservas.
    Toda la información se guarda en listas (sin base de datos).
    """

    def __init__(self):
        self.__clientes  = []
        self.__servicios = []
        self.__reservas  = []

    def agregar_cliente(self, nombre, email, telefono):
        try:
            nuevo_cliente = Cliente(nombre, email, telefono)
            for c in self.__clientes:
                if c.email == email.strip().lower():
                    raise ErrorCliente(f"Ya existe un cliente con el email '{email}'.")
            self.__clientes.append(nuevo_cliente)
            logging.info(f"Cliente registrado: {nuevo_cliente.obtener_descripcion()}")
            return nuevo_cliente
        except ErrorCliente as e:
            logging.error(f"Error al agregar cliente: {e}")
            raise

    def buscar_cliente(self, id_cliente):
        for cliente in self.__clientes:
            if cliente.id == id_cliente:
                return cliente
        return None

    def obtener_clientes(self):
        return list(self.__clientes)

    def agregar_servicio(self, servicio):
        try:
            servicio.validar()
            self.__servicios.append(servicio)
            logging.info(f"Servicio registrado: {servicio.obtener_descripcion()}")
            return servicio
        except (ErrorServicio, ErrorServicioNoDisponible) as e:
            logging.error(f"Error al agregar servicio: {e}")
            raise

    def obtener_servicios(self):
        return list(self.__servicios)

    def buscar_servicio(self, id_servicio):
        for servicio in self.__servicios:
            if servicio.id == id_servicio:
                return servicio
        return None

    def crear_reserva(self, id_cliente, id_servicio, horas):
        try:
            cliente = self.buscar_cliente(id_cliente)
            if cliente is None:
                raise ErrorReserva(f"No se encontró el cliente con ID '{id_cliente}'.")
            servicio = self.buscar_servicio(id_servicio)
            if servicio is None:
                raise ErrorReserva(f"No se encontró el servicio con ID '{id_servicio}'.")
            if not isinstance(horas, (int, float)) or horas <= 0:
                raise ErrorDuracion("Las horas deben ser un número mayor a 0.")
            nueva_reserva = Reserva(cliente, servicio, horas)
            self.__reservas.append(nueva_reserva)
            logging.info(f"Reserva creada: {nueva_reserva.obtener_descripcion()}")
            return nueva_reserva
        except (ErrorReserva, ErrorDuracion) as e:
            logging.error(f"Error al crear reserva: {e}")
            raise

    def confirmar_reserva(self, id_reserva):
        reserva = self.__buscar_reserva(id_reserva)
        if reserva is None:
            raise ErrorReserva(f"No se encontró la reserva con ID '{id_reserva}'.")
        return reserva.confirmar()

    def cancelar_reserva(self, id_reserva, motivo=""):
        reserva = self.__buscar_reserva(id_reserva)
        if reserva is None:
            raise ErrorReserva(f"No se encontró la reserva con ID '{id_reserva}'.")
        return reserva.cancelar(motivo)

    def procesar_reserva(self, id_reserva):
        reserva = self.__buscar_reserva(id_reserva)
        if reserva is None:
            raise ErrorReserva(f"No se encontró la reserva con ID '{id_reserva}'.")
        return reserva.procesar()

    def __buscar_reserva(self, id_reserva):
        for reserva in self.__reservas:
            if reserva.id == id_reserva:
                return reserva
        return None

    def obtener_reservas(self):
        return list(self.__reservas)

    def obtener_estadisticas(self):
        total     = len(self.__reservas)
        confirmadas = sum(1 for r in self.__reservas if r.estado == Reserva.ESTADO_CONFIRMADA)
        canceladas  = sum(1 for r in self.__reservas if r.estado == Reserva.ESTADO_CANCELADA)
        procesadas  = sum(1 for r in self.__reservas if r.estado == Reserva.ESTADO_PROCESADA)
        ingresos = sum(
            r.costo_total for r in self.__reservas
            if r.estado in [Reserva.ESTADO_CONFIRMADA, Reserva.ESTADO_PROCESADA]
        )
        return {
            "clientes":        len(self.__clientes),
            "servicios":       len(self.__servicios),
            "total_reservas":  total,
            "confirmadas":     confirmadas,
            "canceladas":      canceladas,
            "procesadas":      procesadas,
            "ingresos_totales": round(ingresos, 2)
        }



# ============================================================
# INTERFAZ GRÁFICA - TKINTER SIMPLE
# Una sola ventana con pestañas de texto (Frames apilados).
# Widgets usados: tk.Frame, tk.Label, tk.Button, tk.Entry,
#                 tk.Listbox, tk.Text, tk.Scrollbar, tk.Radiobutton
# ============================================================

class AplicacionFJ:
    """
    Interfaz simple con un Frame de título y botones de sección
    en la parte superior. El contenido cambia debajo.
    """

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Software FJ")
        self.ventana.geometry("800x560")
        self.ventana.resizable(True, True)

        self.sistema = SistemaFJ()
        self.__cargar_datos_ejemplo()
        self.__construir_interfaz()

    # ----------------------------------------------------------
    # DATOS DE EJEMPLO
    # ----------------------------------------------------------

    def __cargar_datos_ejemplo(self):
        """Carga datos de prueba con operaciones válidas e inválidas."""

        # Servicios
        try:
            self.sistema.agregar_servicio(ReservaSala("Sala Privada", 10, 50000))
            self.sistema.agregar_servicio(ReservaSala("Sala Conferencias", 30, 80000))
            self.sistema.agregar_servicio(AlquilerEquipo("Laptop Dell", "Laptop", 25000))
            self.sistema.agregar_servicio(
                AlquilerEquipo("Proyector 4K", "Proyector", 35000, disponible=False)
            )
            self.sistema.agregar_servicio(AsesoriaTecnica("Python", "Senior", 90000))
            self.sistema.agregar_servicio(AsesoriaTecnica("Ciberseguridad", "Experto", 120000))
        except ErrorServicio as e:
            logging.error(f"Error cargando servicios: {e}")

        # Clientes válidos
        try:
            self.sistema.agregar_cliente("Ana Garcia",   "ana@email.com",    "3001234567")
            self.sistema.agregar_cliente("Carlos Lopez", "carlos@email.com", "3109876543")
            self.sistema.agregar_cliente("Maria Torres", "maria@email.com",  "3207654321")
        except ErrorCliente as e:
            logging.error(f"Error cargando clientes: {e}")

        # Operacion invalida 1: email sin @
        try:
            self.sistema.agregar_cliente("Pedro", "emailinvalido", "3001111111")
        except ErrorCliente as e:
            logging.warning(f"[ESPERADO] {e}")

        # Operacion invalida 2: nombre vacio
        try:
            self.sistema.agregar_cliente("", "vacio@email.com", "3002222222")
        except ErrorCliente as e:
            logging.warning(f"[ESPERADO] {e}")

        # Reservas válidas
        try:
            clientes    = self.sistema.obtener_clientes()
            servicios   = self.sistema.obtener_servicios()
            disponibles = [s for s in servicios if s.disponible]

            if len(clientes) >= 1 and len(disponibles) >= 1:
                r1 = self.sistema.crear_reserva(clientes[0].id, disponibles[0].id, 3)
                self.sistema.confirmar_reserva(r1.id)

            if len(clientes) >= 2 and len(disponibles) >= 2:
                r2 = self.sistema.crear_reserva(clientes[1].id, disponibles[1].id, 5)
                self.sistema.confirmar_reserva(r2.id)
                self.sistema.procesar_reserva(r2.id)

            if len(clientes) >= 3 and len(disponibles) >= 3:
                r3 = self.sistema.crear_reserva(clientes[2].id, disponibles[2].id, 2)
                self.sistema.cancelar_reserva(r3.id, "Cliente cambio de fecha")

        except (ErrorReserva, ErrorDuracion) as e:
            logging.error(f"Error en reservas de ejemplo: {e}")

        # Operacion invalida 3: servicio no disponible
        try:
            clientes  = self.sistema.obtener_clientes()
            servicios = self.sistema.obtener_servicios()
            no_disp   = next((s for s in servicios if not s.disponible), None)
            if clientes and no_disp:
                r = self.sistema.crear_reserva(clientes[0].id, no_disp.id, 2)
                self.sistema.confirmar_reserva(r.id)
        except ErrorReserva as e:
            logging.warning(f"[ESPERADO] {e}")

        # Operacion invalida 4: horas negativas
        try:
            clientes  = self.sistema.obtener_clientes()
            servicios = self.sistema.obtener_servicios()
            if clientes and servicios:
                self.sistema.crear_reserva(clientes[0].id, servicios[0].id, -5)
        except (ErrorReserva, ErrorDuracion) as e:
            logging.warning(f"[ESPERADO] {e}")

    # ----------------------------------------------------------
    # CONSTRUCCIÓN DE LA INTERFAZ
    # ----------------------------------------------------------

    def __construir_interfaz(self):
        """Construye el título, los botones de sección y el área de contenido."""

        # ---- Título ----
        tk.Label(
            self.ventana,
            text="Software FJ - Sistema de Gestion",
            font=("Arial", 14, "bold")
        ).pack(pady=(8, 0))

        tk.Label(
            self.ventana,
            text="Programmed by: Libardo Salazar  |  Group 10",
            font=("Arial", 9)
        ).pack(pady=(0, 6))

        # ---- Botones de sección ----
        frame_botones = tk.Frame(self.ventana)
        frame_botones.pack()

        secciones = [
            ("Clientes",     self.__mostrar_clientes),
            ("Servicios",    self.__mostrar_servicios),
            ("Reservas",     self.__mostrar_reservas),
            ("Logs",         self.__mostrar_logs),
            ("Estadisticas", self.__mostrar_estadisticas),
        ]
        for texto, comando in secciones:
            tk.Button(frame_botones, text=texto, width=12,
                      command=comando).pack(side="left", padx=3, pady=4)

        tk.Frame(self.ventana, height=1, bd=0, relief="flat",
                 bg="gray").pack(fill="x", padx=8, pady=2)

        # ---- Área de contenido ----
        self.frame_contenido = tk.Frame(self.ventana)
        self.frame_contenido.pack(fill="both", expand=True, padx=8, pady=4)

        # Mostrar clientes al iniciar
        self.__mostrar_clientes()

    def __limpiar(self):
        """Borra todos los widgets del área de contenido."""
        for w in self.frame_contenido.winfo_children():
            w.destroy()

    # ----------------------------------------------------------
    # SECCIÓN: CLIENTES
    # ----------------------------------------------------------

    def __mostrar_clientes(self):
        self.__limpiar()

        tk.Label(self.frame_contenido, text="Clientes",
                 font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=4,
                                                   sticky="w", pady=(0, 4))

        # Campos del formulario en una sola fila
        tk.Label(self.frame_contenido, text="Nombre:").grid(row=1, column=0, sticky="w")
        self.e_nombre = tk.Entry(self.frame_contenido, width=18)
        self.e_nombre.grid(row=1, column=1, padx=4)

        tk.Label(self.frame_contenido, text="Email:").grid(row=1, column=2, sticky="w")
        self.e_email = tk.Entry(self.frame_contenido, width=20)
        self.e_email.grid(row=1, column=3, padx=4)

        tk.Label(self.frame_contenido, text="Telefono:").grid(row=2, column=0, sticky="w")
        self.e_tel = tk.Entry(self.frame_contenido, width=18)
        self.e_tel.grid(row=2, column=1, padx=4, pady=2)

        tk.Button(self.frame_contenido, text="Registrar",
                  command=self.__registrar_cliente).grid(row=2, column=3, padx=4)

        # Lista
        tk.Label(self.frame_contenido, text="Clientes registrados:",
                 font=("Arial", 9, "bold")).grid(row=3, column=0, columnspan=4,
                                                  sticky="w", pady=(6, 0))

        frame_lb = tk.Frame(self.frame_contenido)
        frame_lb.grid(row=4, column=0, columnspan=4, sticky="nsew")
        self.frame_contenido.rowconfigure(4, weight=1)
        self.frame_contenido.columnconfigure(3, weight=1)

        sb = tk.Scrollbar(frame_lb)
        sb.pack(side="right", fill="y")
        self.lb_clientes = tk.Listbox(frame_lb, font=("Courier", 9),
                                       yscrollcommand=sb.set)
        self.lb_clientes.pack(fill="both", expand=True)
        sb.config(command=self.lb_clientes.yview)

        self.__refrescar_clientes()

    def __registrar_cliente(self):
        try:
            c = self.sistema.agregar_cliente(
                self.e_nombre.get(), self.e_email.get(), self.e_tel.get()
            )
        except ErrorCliente as e:
            messagebox.showerror("Error", str(e))
        else:
            messagebox.showinfo("OK", f"Cliente registrado. ID: {c.id}")
            self.e_nombre.delete(0, tk.END)
            self.e_email.delete(0, tk.END)
            self.e_tel.delete(0, tk.END)
            self.__refrescar_clientes()
        finally:
            logging.info("Intento de registro de cliente completado.")

    def __refrescar_clientes(self):
        self.lb_clientes.delete(0, tk.END)
        for c in self.sistema.obtener_clientes():
            self.lb_clientes.insert(
                tk.END,
                f"{c.id}  {c.nombre:<20}  {c.email:<25}  {c.telefono}"
            )

    # ----------------------------------------------------------
    # SECCIÓN: SERVICIOS
    # ----------------------------------------------------------

    def __mostrar_servicios(self):
        self.__limpiar()

        tk.Label(self.frame_contenido, text="Servicios",
                 font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=4,
                                                   sticky="w", pady=(0, 4))

        # Tipo (radio buttons en fila)
        tk.Label(self.frame_contenido, text="Tipo:").grid(row=1, column=0, sticky="w")
        self.var_tipo = tk.StringVar(value="Sala")
        frame_tipo = tk.Frame(self.frame_contenido)
        frame_tipo.grid(row=1, column=1, columnspan=3, sticky="w")
        for t in ["Sala", "Equipo", "Asesoria"]:
            tk.Radiobutton(frame_tipo, text=t, variable=self.var_tipo,
                           value=t).pack(side="left")

        tk.Label(self.frame_contenido, text="Nombre:").grid(row=2, column=0, sticky="w")
        self.e_srv_nombre = tk.Entry(self.frame_contenido, width=18)
        self.e_srv_nombre.grid(row=2, column=1, padx=4)

        tk.Label(self.frame_contenido, text="Precio/h:").grid(row=2, column=2, sticky="w")
        self.e_srv_precio = tk.Entry(self.frame_contenido, width=10)
        self.e_srv_precio.grid(row=2, column=3, padx=4)

        tk.Label(self.frame_contenido,
                 text="Extra (capacidad / tipo-equipo / Junior|Senior|Experto):"
                 ).grid(row=3, column=0, columnspan=2, sticky="w")
        self.e_srv_extra = tk.Entry(self.frame_contenido, width=18)
        self.e_srv_extra.grid(row=3, column=2, padx=4)

        self.var_disp = tk.IntVar(value=1)
        tk.Checkbutton(self.frame_contenido, text="Disponible",
                       variable=self.var_disp).grid(row=3, column=3, sticky="w")

        tk.Button(self.frame_contenido, text="Agregar Servicio",
                  command=self.__agregar_servicio).grid(row=4, column=0, columnspan=4, pady=4)

        # Lista
        tk.Label(self.frame_contenido, text="Servicios registrados:",
                 font=("Arial", 9, "bold")).grid(row=5, column=0, columnspan=4,
                                                  sticky="w", pady=(4, 0))

        frame_lb = tk.Frame(self.frame_contenido)
        frame_lb.grid(row=6, column=0, columnspan=4, sticky="nsew")
        self.frame_contenido.rowconfigure(6, weight=1)
        self.frame_contenido.columnconfigure(3, weight=1)

        sb = tk.Scrollbar(frame_lb)
        sb.pack(side="right", fill="y")
        self.lb_servicios = tk.Listbox(frame_lb, font=("Courier", 9),
                                        yscrollcommand=sb.set)
        self.lb_servicios.pack(fill="both", expand=True)
        sb.config(command=self.lb_servicios.yview)

        self.__refrescar_servicios()

    def __agregar_servicio(self):
        tipo   = self.var_tipo.get()
        nombre = self.e_srv_nombre.get()
        extra  = self.e_srv_extra.get()
        disp   = bool(self.var_disp.get())

        try:
            try:
                precio = float(self.e_srv_precio.get())
            except ValueError:
                raise ErrorServicio("El precio debe ser un numero.")

            if tipo == "Sala":
                try:
                    cap = int(extra)
                except ValueError:
                    raise ErrorServicio("La capacidad debe ser un numero entero.")
                nuevo = ReservaSala(nombre, cap, precio, disp)
            elif tipo == "Equipo":
                if not extra:
                    raise ErrorServicio("Indique el tipo de equipo.")
                nuevo = AlquilerEquipo(nombre, extra, precio, disp)
            else:
                if extra not in ["Junior", "Senior", "Experto"]:
                    raise ErrorServicio("Nivel invalido. Use: Junior, Senior o Experto.")
                nuevo = AsesoriaTecnica(nombre, extra, precio, disp)

            self.sistema.agregar_servicio(nuevo)

        except (ErrorServicio, ErrorServicioNoDisponible) as e:
            messagebox.showerror("Error", str(e))
        else:
            messagebox.showinfo("OK", f"Servicio agregado. ID: {nuevo.id}")
            self.__refrescar_servicios()
        finally:
            logging.info("Intento de agregar servicio completado.")

    def __refrescar_servicios(self):
        self.lb_servicios.delete(0, tk.END)
        tipos = {"ReservaSala": "Sala", "AlquilerEquipo": "Equipo",
                 "AsesoriaTecnica": "Asesoria"}
        for s in self.sistema.obtener_servicios():
            t    = tipos.get(type(s).__name__, "?")
            disp = "SI" if s.disponible else "NO"
            self.lb_servicios.insert(
                tk.END,
                f"{s.id}  {t:<8}  {s.nombre:<25}  ${s.precio_hora:>8,.0f}/h  Disp:{disp}"
            )

    # ----------------------------------------------------------
    # SECCIÓN: RESERVAS
    # ----------------------------------------------------------

    def __mostrar_reservas(self):
        self.__limpiar()

        tk.Label(self.frame_contenido, text="Reservas",
                 font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=6,
                                                   sticky="w", pady=(0, 4))

        # Formulario crear reserva en una fila
        tk.Label(self.frame_contenido, text="ID Cliente:").grid(row=1, column=0, sticky="w")
        self.e_res_cli = tk.Entry(self.frame_contenido, width=10)
        self.e_res_cli.grid(row=1, column=1, padx=3)

        tk.Label(self.frame_contenido, text="ID Servicio:").grid(row=1, column=2, sticky="w")
        self.e_res_srv = tk.Entry(self.frame_contenido, width=10)
        self.e_res_srv.grid(row=1, column=3, padx=3)

        tk.Label(self.frame_contenido, text="Horas:").grid(row=1, column=4, sticky="w")
        self.e_res_horas = tk.Entry(self.frame_contenido, width=6)
        self.e_res_horas.grid(row=1, column=5, padx=3)

        tk.Button(self.frame_contenido, text="Crear",
                  command=self.__crear_reserva).grid(row=2, column=0, columnspan=2, pady=3)

        # Gestionar reserva existente
        tk.Label(self.frame_contenido, text="ID Reserva:").grid(row=2, column=2, sticky="w")
        self.e_res_id = tk.Entry(self.frame_contenido, width=10)
        self.e_res_id.grid(row=2, column=3, padx=3)

        tk.Button(self.frame_contenido, text="Confirmar",
                  command=self.__confirmar_reserva).grid(row=2, column=4, padx=2)
        tk.Button(self.frame_contenido, text="Procesar",
                  command=self.__procesar_reserva).grid(row=2, column=5, padx=2)
        tk.Button(self.frame_contenido, text="Cancelar",
                  command=self.__cancelar_reserva).grid(row=3, column=4, padx=2)

        # IDs de referencia rápida
        clientes_str  = "  ".join(f"{c.id}={c.nombre}" for c in self.sistema.obtener_clientes())
        servicios_str = "  ".join(
            f"{s.id}={s.nombre}{'[NO]' if not s.disponible else ''}"
            for s in self.sistema.obtener_servicios()
        )
        tk.Label(self.frame_contenido,
                 text=f"Clientes: {clientes_str}",
                 font=("Courier", 8), justify="left", wraplength=700
                 ).grid(row=4, column=0, columnspan=6, sticky="w", pady=(4, 0))
        tk.Label(self.frame_contenido,
                 text=f"Servicios: {servicios_str}",
                 font=("Courier", 8), justify="left", wraplength=700
                 ).grid(row=5, column=0, columnspan=6, sticky="w")

        # Lista de reservas
        tk.Label(self.frame_contenido, text="Reservas:",
                 font=("Arial", 9, "bold")).grid(row=6, column=0, columnspan=6,
                                                  sticky="w", pady=(6, 0))

        frame_lb = tk.Frame(self.frame_contenido)
        frame_lb.grid(row=7, column=0, columnspan=6, sticky="nsew")
        self.frame_contenido.rowconfigure(7, weight=1)
        self.frame_contenido.columnconfigure(5, weight=1)

        sb = tk.Scrollbar(frame_lb)
        sb.pack(side="right", fill="y")
        self.lb_reservas = tk.Listbox(frame_lb, font=("Courier", 9),
                                       yscrollcommand=sb.set)
        self.lb_reservas.pack(fill="both", expand=True)
        sb.config(command=self.lb_reservas.yview)

        self.__refrescar_reservas()

    def __crear_reserva(self):
        try:
            id_cli = self.e_res_cli.get().strip()
            id_srv = self.e_res_srv.get().strip()
            if not id_cli or not id_srv:
                raise ErrorReserva("Ingrese el ID del cliente y del servicio.")
            try:
                horas = float(self.e_res_horas.get())
            except ValueError:
                raise ErrorDuracion("Las horas deben ser un numero.")
            r = self.sistema.crear_reserva(id_cli, id_srv, horas)
        except (ErrorReserva, ErrorDuracion) as e:
            messagebox.showerror("Error", str(e))
        else:
            messagebox.showinfo("OK", f"Reserva creada. ID: {r.id}  (use ese ID para confirmarla)")
            self.__refrescar_reservas()
        finally:
            logging.info("Intento de crear reserva completado.")

    def __confirmar_reserva(self):
        id_res = self.e_res_id.get().strip()
        try:
            self.sistema.confirmar_reserva(id_res)
        except ErrorReserva as e:
            messagebox.showerror("Error", str(e))
        else:
            messagebox.showinfo("OK", f"Reserva {id_res} confirmada.")
            self.__refrescar_reservas()
        finally:
            logging.info(f"Intento confirmar {id_res} completado.")

    def __procesar_reserva(self):
        id_res = self.e_res_id.get().strip()
        try:
            self.sistema.procesar_reserva(id_res)
        except ErrorReserva as e:
            messagebox.showerror("Error", str(e))
        else:
            messagebox.showinfo("OK", f"Reserva {id_res} procesada.")
            self.__refrescar_reservas()
        finally:
            logging.info(f"Intento procesar {id_res} completado.")

    def __cancelar_reserva(self):
        id_res = self.e_res_id.get().strip()
        if not messagebox.askyesno("Confirmar", f"Cancelar reserva {id_res}?"):
            return
        try:
            self.sistema.cancelar_reserva(id_res, "Cancelada por usuario")
        except ErrorReserva as e:
            messagebox.showerror("Error", str(e))
        else:
            messagebox.showinfo("OK", f"Reserva {id_res} cancelada.")
            self.__refrescar_reservas()
        finally:
            logging.info(f"Intento cancelar {id_res} completado.")

    def __refrescar_reservas(self):
        self.lb_reservas.delete(0, tk.END)
        for r in self.sistema.obtener_reservas():
            costo = f"${r.costo_total:,.2f}" if r.costo_total > 0 else "Por calcular"
            self.lb_reservas.insert(
                tk.END,
                f"{r.id}  {r.cliente.nombre:<18}  {r.servicio.nombre:<22}"
                f"  {r.horas}h  {r.estado:<12}  {costo}"
            )

    # ----------------------------------------------------------
    # SECCIÓN: LOGS
    # ----------------------------------------------------------

    def __mostrar_logs(self):
        self.__limpiar()

        tk.Label(self.frame_contenido, text="Logs del Sistema  (sistema_fj.log)",
                 font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 4))

        frame_txt = tk.Frame(self.frame_contenido)
        frame_txt.pack(fill="both", expand=True)

        sb = tk.Scrollbar(frame_txt)
        sb.pack(side="right", fill="y")

        self.txt_log = tk.Text(frame_txt, font=("Courier", 9),
                                yscrollcommand=sb.set, state="disabled")
        self.txt_log.pack(fill="both", expand=True)
        sb.config(command=self.txt_log.yview)

        tk.Button(self.frame_contenido, text="Actualizar",
                  command=self.__leer_log).pack(pady=4)

        self.__leer_log()

    def __leer_log(self):
        self.txt_log.config(state="normal")
        self.txt_log.delete(1.0, tk.END)
        try:
            with open("sistema_fj.log", "r", encoding="utf-8") as f:
                contenido = f.read()
            self.txt_log.insert(tk.END, contenido or "El log esta vacio.")
        except FileNotFoundError:
            self.txt_log.insert(tk.END, "No se encontro el archivo de logs.")
        except Exception as e:
            self.txt_log.insert(tk.END, f"Error al leer el log: {e}")
        finally:
            self.txt_log.config(state="disabled")
            self.txt_log.see(tk.END)

    # ----------------------------------------------------------
    # SECCIÓN: ESTADÍSTICAS
    # ----------------------------------------------------------

    def __mostrar_estadisticas(self):
        self.__limpiar()

        stats = self.sistema.obtener_estadisticas()

        tk.Label(self.frame_contenido, text="Estadisticas",
                 font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 8))

        datos = [
            ("Clientes registrados",  stats["clientes"]),
            ("Servicios cargados",    stats["servicios"]),
            ("Total de reservas",     stats["total_reservas"]),
            ("Reservas confirmadas",  stats["confirmadas"]),
            ("Reservas procesadas",   stats["procesadas"]),
            ("Reservas canceladas",   stats["canceladas"]),
            ("Ingresos totales",      f"${stats['ingresos_totales']:,.2f}"),
        ]

        for etiqueta, valor in datos:
            fila = tk.Frame(self.frame_contenido)
            fila.pack(fill="x", pady=1)
            tk.Label(fila, text=etiqueta, font=("Arial", 10),
                     width=26, anchor="w").pack(side="left")
            tk.Label(fila, text=str(valor), font=("Arial", 10, "bold"),
                     anchor="w").pack(side="left")

        tk.Label(
            self.frame_contenido,
            text="\nLos ingresos incluyen reservas confirmadas y procesadas.",
            font=("Arial", 9, "italic")
        ).pack(anchor="w")


# ============================================================
# PUNTO DE ENTRADA
# ============================================================

def main():
    """Función principal que inicia la aplicación."""
    try:
        ventana = tk.Tk()
        app = AplicacionFJ(ventana)
        ventana.mainloop()
    except Exception as e:
        logging.critical(f"Error critico al iniciar la aplicacion: {e}")
        print(f"Error al iniciar la aplicacion: {e}")
    finally:
        logging.info("Aplicacion cerrada.")


if __name__ == "__main__":
    main()
