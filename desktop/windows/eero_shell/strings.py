"""Texts of the shell in English and Italian. The English sentence is the key, as in the macOS app."""

import locale

ITALIAN = {
    "Starting…": "Avvio in corso…",
    "Not connected": "Non connesso",
    "Connected": "Connesso",
    "{name}: connected": "{name}: connesso",
    "Connected, with issues": "Connesso, con problemi",
    "Sign in to eero": "Accedi a eero",
    "Waiting for network data…": "In attesa dei dati di rete…",
    "The dashboard backend is not responding.": "Il backend della dashboard non risponde.",
    "The dashboard backend failed to start.": "Impossibile avviare il backend della dashboard.",
    "The dashboard is repairing its database.": "La dashboard sta riparando il database.",
    "Open the dashboard and log in to your eero account.": "Apri la dashboard e accedi al tuo account eero.",
    "Log in to the dashboard to see network status here.": "Accedi alla dashboard per vedere qui lo stato della rete.",
    "{name} has no internet connection.": "{name} non ha connessione a Internet.",
    "The network has no internet connection.": "La rete non ha connessione a Internet.",
    "eero login expired: sign in again.": "Accesso a eero scaduto: accedi di nuovo.",
    "The eero cloud is unreachable.": "Il cloud eero non è raggiungibile.",
    "eero cloud: {status}.": "Cloud eero: {status}.",
    "Network data is out of date.": "I dati di rete non sono aggiornati.",
    "{offline} of {total} eero nodes offline.": "{offline} nodi eero su {total} offline.",
    "{online} of {total} eero nodes online.": "{online} nodi eero su {total} online.",
    "Network health is {score}/100.": "Salute della rete: {score}/100.",
    "Network health {score}/100.": "Salute della rete {score}/100.",
    "The dashboard backend stopped. Restarting it…": "Il backend della dashboard si è fermato. Lo riavvio…",
    "The dashboard backend keeps stopping. Choose Restart Backend to try again.":
        "Il backend della dashboard continua a fermarsi. Scegli Riavvia backend per riprovare.",
    "Open Dashboard": "Apri dashboard",
    "Restart Backend": "Riavvia backend",
    "Launch at Login": "Apri all'accesso a Windows",
    "Check for Updates": "Controlla aggiornamenti",
    "About": "Informazioni",
    "Quit": "Esci",
    "The port used last time is now taken by another app, so a new one was chosen. Display preferences saved in the "
    "window (filters, view options) start fresh. Your eero data is not affected.":
        "La porta usata l'ultima volta è ora occupata da un'altra app, quindi ne è stata scelta una nuova. Le preferenze "
        "di visualizzazione salvate nella finestra (filtri, opzioni di visualizzazione) ripartono da zero. I tuoi dati "
        "eero restano invariati.",
    "Microsoft Edge WebView2 is not installed, so the dashboard opens in your browser.":
        "Microsoft Edge WebView2 non è installato, quindi la dashboard si apre nel browser.",
    "Independent open-source software. It is not affiliated with, endorsed by or sponsored by Amazon or eero. "
    "eero is a trademark of Amazon.com, Inc. or its affiliates.":
        "Software indipendente e open source. Non è affiliato ad Amazon o eero, né approvato o sponsorizzato da esse. "
        "eero è un marchio di Amazon.com, Inc. o delle sue affiliate.",
    "Notify on Status Changes": "Notifica i cambi di stato",
    "Back to normal": "Di nuovo tutto a posto",
    "Copyright © 2026 Enrico Flammini. Released under the MIT License.":
        "Copyright © 2026 Enrico Flammini. Rilasciato con licenza MIT.",
}

# Languages of the web UI (app/i18n_locales)
DASHBOARD_LANGUAGES = ("en", "it", "fr", "es", "de", "nl", "pt", "pl", "el")


def windows_language() -> str:
    """Two-letter code of the Windows display language, "en" when it cannot be read."""
    try:
        import ctypes

        code = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "en")
    except (ImportError, AttributeError, OSError):
        code = locale.getlocale()[0] or "en"
    return code[:2].lower()


class Translator:
    def __init__(self, language: str):
        self.language = "it" if language == "it" else "en"

    def __call__(self, text: str, **values) -> str:
        if self.language == "it":
            text = ITALIAN[text]
        return text.format(**values)
