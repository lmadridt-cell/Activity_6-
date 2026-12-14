
import os
import tempfile
from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk


ARCHIVO = Path.home() / "friendsContact.txt"


def leer_contactos():
    if not ARCHIVO.exists():
        return []

    contactos = []

    with open(ARCHIVO, "r", encoding="utf-8") as archivo:
        for linea in archivo:
            linea = linea.strip()

            if linea:
                nombre, numero = linea.split("!", 1)
                contactos.append((nombre, numero))

    return contactos


def guardar_contactos(contactos):
    temporal = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=ARCHIVO.parent,
            suffix=".tmp",
            delete=False
        ) as archivo:
            temporal = Path(archivo.name)

            for nombre, numero in contactos:
                archivo.write(f"{nombre}!{numero}\n")

        os.replace(temporal, ARCHIVO)

    finally:
        if temporal is not None and temporal.exists():
            temporal.unlink()


def agregar_contacto(nombre, numero):
    contactos = leer_contactos()

    if any(n == nombre or t == numero for n, t in contactos):
        raise ValueError("Ese nombre o número ya existe.")

    contactos.append((nombre, numero))
    guardar_contactos(contactos)


def actualizar_contacto(nombre, numero):
    contactos = leer_contactos()

    if all(n != nombre for n, _ in contactos):
        raise ValueError("Ese nombre no existe.")

    if any(t == numero and n != nombre for n, t in contactos):
        raise ValueError("Ese número ya pertenece a otro contacto.")

    contactos = [
        (n, numero if n == nombre else t)
        for n, t in contactos
    ]

    guardar_contactos(contactos)


def eliminar_contacto(nombre):
    contactos = leer_contactos()

    restantes = [
        (n, t) for n, t in contactos if n != nombre
    ]

    if len(restantes) == len(contactos):
        raise ValueError("Ese nombre no existe.")

    guardar_contactos(restantes)


class Agenda(tk.Tk):

    def __init__(self):
        super().__init__()

        self.title("Agenda de amigos")
        self.geometry("480x400")
        self.minsize(420, 320)

        self.nombre = tk.StringVar()
        self.numero = tk.StringVar()

        self.crear_campos()
        self.crear_botones()
        self.crear_tabla()

        self.mostrar()

    def crear_campos(self):
        datos = ttk.Frame(self, padding=12)
        datos.pack(fill="x")

        datos.columnconfigure(1, weight=1)

        campos = [
            ("Nombre", self.nombre),
            ("Número", self.numero)
        ]

        for fila, (texto, variable) in enumerate(campos):
            ttk.Label(datos, text=texto).grid(
                row=fila, column=0, sticky="w"
            )

            ttk.Entry(
                datos,
                textvariable=variable
            ).grid(
                row=fila,
                column=1,
                sticky="ew",
                padx=(10, 0),
                pady=3
            )

    def crear_botones(self):
        botones = ttk.Frame(self, padding=(12, 0))
        botones.pack(fill="x")

        opciones = [
            ("Agregar", self.agregar),
            ("Actualizar", self.actualizar),
            ("Eliminar", self.eliminar),
            ("Mostrar", self.mostrar)
        ]

        for texto, comando in opciones:
            ttk.Button(
                botones,
                text=texto,
                command=comando
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=2
            )

    def crear_tabla(self):
        self.tabla = ttk.Treeview(
            self,
            columns=("nombre", "numero"),
            show="headings",
            selectmode="browse"
        )

        self.tabla.heading("nombre", text="Nombre")
        self.tabla.heading("numero", text="Número")

        self.tabla.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        self.tabla.bind(
            "<<TreeviewSelect>>",
            self.seleccionar
        )

    def leer_nombre(self):
        nombre = self.nombre.get().strip()

        if not nombre or "!" in nombre:
            raise ValueError(
                "Escribe un nombre (sin el signo !)."
            )

        return nombre

    def leer_numero(self):
        numero = self.numero.get().strip()

        if not numero.isdecimal():
            raise ValueError(
                "El número solo puede tener dígitos."
            )

        return numero

    def seleccionar(self, _evento):
        seleccion = self.tabla.selection()

        if seleccion:
            nombre, numero = self.tabla.item(
                seleccion[0], "values"
            )

            self.nombre.set(nombre)
            self.numero.set(numero)

    def ejecutar(self, accion, mensaje):
        try:
            accion()

        except (ValueError, OSError) as error:
            messagebox.showerror("Error", str(error))
            return

        self.mostrar()

        self.nombre.set("")
        self.numero.set("")

        messagebox.showinfo("Listo", mensaje)

    def agregar(self):
        self.ejecutar(
            lambda: agregar_contacto(
                self.leer_nombre(),
                self.leer_numero()
            ),
            "Contacto agregado."
        )

    def actualizar(self):
        self.ejecutar(
            lambda: actualizar_contacto(
                self.leer_nombre(),
                self.leer_numero()
            ),
            "Contacto actualizado."
        )

    def eliminar(self):

        def accion():
            nombre = self.leer_nombre()

            confirmar = messagebox.askyesno(
                "Eliminar",
                f"¿Eliminar a {nombre}?"
            )

            if not confirmar:
                raise ValueError("Eliminación cancelada.")

            eliminar_contacto(nombre)

        self.ejecutar(
            accion,
            "Contacto eliminado."
        )

    def mostrar(self):
        try:
            contactos = leer_contactos()

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Error al leer el archivo",
                str(error)
            )
            return

        self.tabla.delete(
            *self.tabla.get_children()
        )

        for contacto in contactos:
            self.tabla.insert(
                "",
                "end",
                values=contacto
            )


if __name__ == "__main__":
    app = Agenda()
    app.mainloop()
