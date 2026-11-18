"""Avisos de Windows cuando el pipeline falla."""

import logging

log = logging.getLogger("secop")


def notificar(titulo: str, mensaje: str) -> None:
    """Muestra una notificación de Windows. Si no se puede, solo lo deja en el log."""
    try:
        from win11toast import notify

        notify(titulo, mensaje)
    except Exception:  # la notificación nunca debe tumbar el pipeline
        log.warning("No se pudo mostrar la notificación: %s", mensaje)
