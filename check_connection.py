import cx_Oracle
import os
import threading
import logging
import sys


# =============================
# CONFIGURAZIONE LOGGING
# =============================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)


# =============================
# DSN SINGLE-ADDRESS
# =============================
host = os.environ.get("ORA_HOST")
port = os.environ.get("ORA_PORT")
service_name = os.environ.get("ORA_SERVICE_NAME")

if not host or not port or not service_name:
    raise ValueError("Variabili ORA_HOST, ORA_PORT e ORA_SERVICE_NAME non impostate.")

DSN = cx_Oracle.makedsn(
    host=host,
    port=port,
    service_name=service_name
)


# =============================
# FUNZIONE DI CONNESSIONE
# =============================

def try_connect(timeout_seconds=10):
    """
    Prova a connettersi al DB Oracle con timeout Python.
    Ritorna la connessione o solleva un'eccezione.
    """

    username = os.environ.get("ORA_USER")
    password = os.environ.get("ORA_PASS")

    if not username or not password:
        raise ValueError("Variabili ORA_USER e ORA_PASS non impostate.")

    result = {}

    def connect():
        try:
            logging.info("Tentativo di connessione in corso...")
            conn = cx_Oracle.connect(
                user=username,
                password=password,
                dsn=DSN,
                encoding="UTF-8"
            )
            result["connection"] = conn

        except Exception as e:
            result["error"] = e

    # Thread per poter impostare timeout
    thread = threading.Thread(target=connect)
    thread.start()
    thread.join(timeout_seconds)

    if thread.is_alive():
        raise TimeoutError(f"Connessione bloccata oltre {timeout_seconds}s")

    if "error" in result:
        raise result["error"]

    return result.get("connection")


# =============================
# TEST DELLA CONNESSIONE
# =============================

def test_connection():
    try:
        conn = try_connect(timeout_seconds=10)
        logging.info("Connessione stabilita con successo!")

        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM dual")
        result = cursor.fetchone()

        logging.info(f"Test query OK, risultato: {result}")

        cursor.close()
        conn.close()
        logging.info("Connessione chiusa correttamente.")

    except TimeoutError as te:
        logging.error(f"⛔ Timeout: {te}")

    except cx_Oracle.DatabaseError as e:
        logging.error("⛔ Errore Oracle:")
        logging.error(e)

    except Exception as e:
        logging.error("⛔ Errore generale:")
        logging.error(e)


# =============================
# ENTRY POINT
# =============================

if __name__ == "__main__":
    test_connection()