# 🏠 SmartCasa Bridge for Home Assistant

SmartCasa è un'integrazione personalizzata che permette di collegare il tuo server Home Assistant a una dashboard esterna basata su **PHP e MySQL**. 

Il componente sincronizza automaticamente le entità (luci, tapparelle, interruttori) sul tuo database MySQL e permette il controllo remoto bidirezionale senza necessità di aprire porte sul router (tramite polling).

## 🚀 Caratteristiche
- **Auto-Discovery**: Sincronizza le entità all'avvio e poi ogni 30 minuti, e rilegge subito le autorizzazioni quando cambiano nel portale.
- **Stato in Tempo Reale**: Invia i cambiamenti di stato al server PHP istantaneamente.
- **Controllo Remoto**: Riceve comandi dalla dashboard web solo per le entità scelte nella dashboard: ogni 10 secondi, ogni 2 mentre qualcuno la sta guardando.
- **Conferma dei comandi**: Comunica al portale se ogni comando è riuscito o no.
- **Dispositivi del portale in Home Assistant**: Tapparelle, luci, varchi e sensori registrati nel portale diventano entità di Home Assistant, utilizzabili anche nelle automazioni. Si attiva dal portale, modulo Home Assistant.
- **Marketplace**: Facilmente installabile e aggiornabile.

## 🛠️ Requisiti
- accesso al server Smartcasa
- Home Assistant 2026.11 o successivo con il **Marketplace**, oppure [HACS](https://hacs.xyz/) nelle versioni precedenti.

## 📦 Installazione

1. Apri Home Assistant e vai nel **Marketplace** (o in **HACS**).
2. Clicca sui tre puntini in alto a destra e seleziona **Repository personalizzati**.
3. Incolla l'URL di questo repository: `https://github.com/ageo80/smartcasa`
4. Seleziona **Integrazione** come categoria e clicca su **Aggiungi**.
5. Cerca "SmartCasa Bridge" nella lista e clicca su **Installa**.
6. Riavvia Home Assistant.

## ⚙️ Configurazione

Dopo il riavvio:
1. Vai in **Impostazioni** > **Dispositivi e Servizi**.
2. Clicca su **Aggiungi Integrazione** e cerca **SmartCasa**.
3. Inserisci i parametri richiesti:
   - **Nome Casa**: Un nome identificativo.
   - **URL Server**: `https://www.tuosito.it/smarthome/api` (l'indirizzo esatto è mostrato dal portale)
   - **Token**
   - **API KEY**



## 📝 Debug
Per attivare i log dettagliati, aggiungi quanto segue al tuo `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.smartcasa: debug
```
