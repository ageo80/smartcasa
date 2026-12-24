"""Costanti di SmartCasa Bridge."""
from datetime import timedelta

DOMAIN = "smartcasa"

POLL_INTERVAL = timedelta(seconds=10)
# Ogni quanto rinviare l'elenco entità e rileggere quelle autorizzate dal portale
SYNC_INTERVAL = 30 * 60
SYNC_RETRY = 60

# Attesa massima dell'esito di un comando, in secondi
COMMAND_TIMEOUT = 8
