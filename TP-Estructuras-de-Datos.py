# cliente_correo.py

from datetime import datetime

class Mensaje:
    _contador_ids = 0  # ID sencillo autoincremental

    def __init__(self, asunto, cuerpo, remitente, destinatarios):
        if not asunto:
            raise ValueError("El asunto no puede estar vacío.")
        if not destinatarios:
            raise ValueError("Debe haber al menos un destinatario.")

        Mensaje._contador_ids += 1
        self._id = Mensaje._contador_ids
        self._asunto = asunto
        self._cuerpo = cuerpo
        self._remitente = remitente            # string "usuario@dominio"
        self._destinatarios = list(destinatarios)
        self._fecha = datetime.now()
        self._leido = False

    @property
    def id(self): return self._id
    @property
    def asunto(self): return self._asunto
    @property
    def cuerpo(self): return self._cuerpo
    @property
    def remitente(self): return self._remitente
    @property
    def destinatarios(self): return list(self._destinatarios)
    @property
    def fecha(self): return self._fecha
    @property
    def leido(self): return self._leido

    def marcar_leido(self):
        self._leido = True

    def resumen(self):
        texto = self._cuerpo
        if len(texto) > 40:
            texto = texto[:40] + "…"
        return f"[{self._fecha:%Y-%m-%d %H:%M}] {self._asunto} — {self._remitente} :: {texto}"


class Carpeta:
    def __init__(self, nombre):
        if not nombre:
            raise ValueError("El nombre de la carpeta no puede estar vacío.")
        self._nombre = nombre
        self._mensajes = []  # lista de Mensaje

    @property
    def nombre(self): return self._nombre

    def agregar(self, mensaje):
        self._mensajes.append(mensaje)

    def listar(self, mas_recientes_primero=True):
        return sorted(self._mensajes, key=lambda m: m.fecha, reverse=mas_recientes_primero)

    def obtener_por_id(self, id_mensaje):
        for m in self._mensajes:
            if m.id == id_mensaje:
                return m
        return None

    def __len__(self):
        return len(self._mensajes)


class Usuario:
    INBOX = "Bandeja de entrada"
    ENVIADOS = "Enviados"

    def __init__(self, nombre, correo, servidor):
        self._nombre = nombre
        self._correo = correo
        self._servidor = servidor
        self._carpetas = {
            Usuario.INBOX: Carpeta(Usuario.INBOX),
            Usuario.ENVIADOS: Carpeta(Usuario.ENVIADOS)
        }

    @property
    def nombre(self): return self._nombre
    @property
    def correo(self): return self._correo

    def crear_carpeta(self, nombre):
        if nombre in self._carpetas:
            raise ValueError("La carpeta ya existe.")
        self._carpetas[nombre] = Carpeta(nombre)

    def carpeta(self, nombre):
        if nombre not in self._carpetas:
            raise ValueError("No existe la carpeta: " + nombre)
        return self._carpetas[nombre]

    def enviar(self, asunto, cuerpo, destinatarios):
        msg = Mensaje(asunto, cuerpo, self._correo, destinatarios)
        self.carpeta(Usuario.ENVIADOS).agregar(msg)
        self._servidor.entregar(msg)  # delega en el servidor
        return msg

    def recibir(self, mensaje):
        self.carpeta(Usuario.INBOX).agregar(mensaje)

    def listar_mensajes(self, nombre_carpeta=INBOX):
        return [m.resumen() for m in self.carpeta(nombre_carpeta).listar()]


class ServidorCorreo:
    def __init__(self, dominio):
        self._dominio = dominio
        self._usuarios = {}  # correo -> Usuario

    def registrar_usuario(self, nombre, usuario_local):
        correo = f"{usuario_local}@{self._dominio}"
        if correo in self._usuarios:
            raise ValueError("Ya existe el usuario: " + correo)
        u = Usuario(nombre, correo, self)
        self._usuarios[correo] = u
        return u

    def entregar(self, mensaje):
        for dest in mensaje.destinatarios:
            usuario = self._usuarios.get(dest)
            if usuario:
                usuario.recibir(mensaje)
            # Si no existe el destinatario, lo ignoramos en esta entrega.


# -----------------------------
# Prueba manual
# -----------------------------

if __name__ == "__main__":
    servidor = ServidorCorreo("correo.edu")
    ruben = servidor.registrar_usuario("Rubén", "ruben")
    cristian = servidor.registrar_usuario("Cristian", "cristian")

    # Rubén envía un correo a Cristian
    ruben.enviar(
        asunto="Bienvenido",
        cuerpo="Hola Cristian, ¡bienvenido al curso! Recordá revisar el campus.",
        destinatarios=[cristian.correo]
    )

    print("== ENVIADOS de Rubén ==")
    for linea in ruben.listar_mensajes(Usuario.ENVIADOS):
        print(linea)

    print("\n== INBOX de Cristian ==")
    for linea in cristian.listar_mensajes(Usuario.INBOX):
        print(linea)
