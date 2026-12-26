"""Costanti di SmartCasa Bridge."""
from homeassistant.const import Platform

DOMAIN = "smartcasa"

# Dispositivi del portale che diventano entità di Home Assistant
PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.COVER,
    Platform.LOCK,
    Platform.SENSOR,
    Platform.SWITCH,
]

# Secondi tra una richiesta e l'altra: il portale può accorciarli mentre
# qualcuno sta guardando la dashboard
POLL_DEFAULT = 10
POLL_MIN = 2
POLL_MAX = 60
# Dopo un comando dato da Home Assistant si controlla più spesso per un po'
FAST_PERIOD = 20

# Ogni quanto rinviare l'elenco entità e rileggere quelle scelte nel portale
SYNC_INTERVAL = 30 * 60
SYNC_RETRY = 60

# Attesa massima dell'esito di un comando, in secondi
COMMAND_TIMEOUT = 8
