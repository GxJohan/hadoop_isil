#!/usr/bin/env python3
# ABOUTME: Mapper de Hadoop Streaming (Semana 13) que audita la calidad de ventas_ecommerce_peru.csv.
# ABOUTME: Emite "CLAVE\t1" por fila y por regla incumplida; se combina con week7/scripts/reducer_count.py.
"""Auditoria de calidad de datos (veracidad) para el dataset de ventas.

Compatible con Python 3.5.3 (sin f-strings).
"""

import sys

COLUMNAS = 16
ESTADOS = ("Entregado", "Cancelado", "Devuelto")


def emitir(clave):
    print("{}\t1".format(clave))


def auditar(campos):
    """Devuelve la lista de problemas encontrados en una fila ya separada."""
    if len(campos) != COLUMNAS:
        return ["FILA_MALFORMADA"]

    try:
        precio = float(campos[7])
        cantidad = int(campos[8])
        descuento = int(campos[9])
        monto = float(campos[10])
    except ValueError:
        return ["VALOR_NO_NUMERICO"]

    problemas = []
    estado = campos[13]
    dias = campos[14]
    calificacion = campos[15]

    if estado not in ESTADOS:
        problemas.append("ESTADO_DESCONOCIDO")

    if cantidad < 1 or precio <= 0:
        problemas.append("CANTIDAD_O_PRECIO_INVALIDO")

    esperado = round(cantidad * precio * (1 - descuento / 100.0), 2)
    if abs(esperado - monto) > 0.015:
        problemas.append("MONTO_INCONSISTENTE")

    if estado == "Cancelado" and dias != "":
        problemas.append("CANCELADO_CON_ENTREGA")
    if estado in ("Entregado", "Devuelto") and dias == "":
        problemas.append("ENTREGA_SIN_DIAS")

    if calificacion != "" and calificacion not in ("1", "2", "3", "4", "5"):
        problemas.append("CALIFICACION_FUERA_DE_RANGO")

    return problemas


def main():
    for linea in sys.stdin:
        linea = linea.rstrip("\r\n")
        if not linea or linea.startswith("id_pedido,"):
            continue

        emitir("TOTAL_REGISTROS")
        campos = linea.split(",")
        problemas = auditar(campos)
        if problemas:
            emitir("REGISTRO_CON_ERRORES")
        else:
            emitir("REGISTRO_VALIDO")
        for problema in problemas:
            emitir("ERROR_" + problema)

        # Dato faltante permitido por el negocio: se informa, pero no invalida la fila.
        if len(campos) == COLUMNAS and campos[15] == "":
            emitir("INFO_SIN_CALIFICACION")


if __name__ == "__main__":
    main()
