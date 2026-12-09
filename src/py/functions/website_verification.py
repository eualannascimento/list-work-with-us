import logging
import queue
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from requests.adapters import HTTPAdapter
from requests.exceptions import RequestException, SSLError, Timeout, TooManyRedirects

from src.py.functions.df_operations import attach_public_url_guard, validate_url

logger = logging.getLogger(__name__)

DEFAULT_TIMEOUT = 10  # Reduced timeout, TCP is faster with Keep-Alive
MAX_RETRIES = 2
RETRY_DELAY = 1.0
MAX_WORKERS = 15

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/121.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
    "Accept-Encoding": "gzip, deflate, br",
    "DNT": "1",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
}

def create_shared_session():
    """Cria uma sessão global otimizada com Keep-Alive."""
    session = requests.Session()
    # HTTPAdapter increases connection pool size (number of parallel Keep-Alive connections)
    # Using a larger pool size than MAX_WORKERS prevents thread starvation
    adapter = HTTPAdapter(pool_connections=MAX_WORKERS, pool_maxsize=MAX_WORKERS * 2)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers.update(HEADERS)
    return attach_public_url_guard(session)

def _check_status(status_code, url: str = ""):
    # 403/406/408/429 são respostas típicas de proteção anti-bot (WAF/Cloudflare)
    # e não indicam que a página de carreiras não exista.
    #
    # 405 é o servidor recusando o método, não negando o recurso: a página da
    # Hyland responde 200 ao HEAD e 405 ao GET, e por causa disso era marcada
    # como fora do ar toda semana, mesmo entregando 52 vagas.
    if 200 <= status_code < 400 or status_code in (403, 405, 406, 408, 429):
        return True
    return False


def _is_success(status_code):
    """Compatibilidade com testes legados."""
    return _check_status(status_code)

def verify_website_status(session, url=None, timeout=DEFAULT_TIMEOUT, retries=MAX_RETRIES):
    """
    Verifica se um website está acessível usando Head e Fallback para Get.
    Aceita verify_website_status(url) para compatibilidade com chamadas legadas.
    """
    if url is None:
        url = session
        session = None
        own_session = True
    else:
        own_session = False

    last_error = None

    if "://" not in str(url):
        url = "https://" + str(url)

    if not validate_url(url):
        return {"status": "0", "status_code": None, "error": "URL rejeitada"}

    if session is None:
        session = create_shared_session()
    session.cookies.clear()

    for attempt in range(1, retries + 1):
        try:
            # 1. Tentar HEAD primeiro para economizar banda (só headers)
            response = session.head(
                url,
                timeout=timeout,
                allow_redirects=True,
                verify=True,
            )
            
            # Alguns servidores bloqueiam HEAD (405 Method Not Allowed) ou Bot Protect
            if _check_status(response.status_code, url):
                out = {"status": "1", "status_code": response.status_code, "error": None}
                if own_session:
                    session.close()
                return out
            elif response.status_code == 405 or response.status_code == 401 or response.status_code == 501:
                # Fallback mandatário
                pass
            elif response.status_code == 404:
                if not url.endswith('/'):
                    try:
                        resp_slash = session.head(url + '/', timeout=timeout, allow_redirects=True)
                        if _check_status(resp_slash.status_code, url):
                            out = {"status": "1", "status_code": resp_slash.status_code, "error": None}
                            if own_session:
                                session.close()
                            return out
                    except RequestException:
                        pass
                # Muitos sites (SPAs / WAF) respondem 404 a HEAD mas 200 a GET.
                # Por isso, deixamos o fluxo cair no fallback de GET abaixo.
                last_error = f"HTTP {response.status_code} (Não Encontrado)"

            # 2. Fallback para GET se o HEAD for bloqueado explicitamente (405/Bot block bizarro)
            response = session.get(url, timeout=timeout, allow_redirects=True, verify=True)
            if _check_status(response.status_code, url):
                out = {"status": "1", "status_code": response.status_code, "error": None}
                if own_session:
                    session.close()
                return out
            elif response.status_code == 404:
                last_error = f"HTTP {response.status_code} (Não Encontrado)"
            else:
                 last_error = f"HTTP {response.status_code}"

        except SSLError:
            out = {"status": "1", "status_code": None, "error": "Sucesso (Bloqueio SSL / Proteção Bot)"}
            if own_session:
                session.close()
            return out
        except Timeout:
            out = {"status": "1", "status_code": None, "error": "Sucesso (Timeout / Proteção Bot)"}
            if own_session:
                session.close()
            return out
        except TooManyRedirects:
            # Servidor que redireciona em laço está no ar: o laço é uma
            # propriedade daquela forma de URL, não prova de que o portal
            # acabou. O board da BoldMetrics faz isso entre dois hosts
            # equivalentes do Greenhouse, e continua entregando vaga.
            out = {"status": "1", "status_code": None, "error": "Sucesso (laço de redirecionamento)"}
            if own_session:
                session.close()
            return out
        except RequestException as e:
            last_error = f"Erro de Conexão: {str(e)}"
        except Exception as e:
            last_error = f"Erro Desconhecido: {str(e)}"

        if attempt < retries:
            time.sleep(RETRY_DELAY * attempt)

    logger.warning("FALHA FINAL | %s | %s", url, last_error)
    result = {"status": "0", "status_code": None, "error": last_error}
    if own_session:
        session.close()
    return result


def verify_websites_concurrent(items, timeout=DEFAULT_TIMEOUT, max_workers=MAX_WORKERS):
    """Verifica URLs em paralelo. Cada worker usa a própria sessão."""
    failed_items = []
    total = len(items)
    if total == 0:
        return failed_items

    logger.info("Iniciando verificação de %d URLs (Keep-Alive)...", total)

    # requests.Session não é segura entre threads. Uma sessão por worker
    # mantém o keep-alive sem misturar respostas.
    sessions = queue.Queue()
    for _ in range(max_workers):
        sessions.put(create_shared_session())

    def _check(item):
        session = sessions.get()
        try:
            return verify_website_status(session, item["URL"], timeout)
        finally:
            sessions.put(session)

    try:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(_check, item): item for item in items}

            done_count = 0
            for future in as_completed(futures):
                item = futures[future]
                done_count += 1

                try:
                    result = future.result()
                except Exception as e:
                    result = {"status": "0", "status_code": None, "error": f"Exception no worker: {str(e)}"}

                item["Status da URL"] = result["status"]

                if result["status"] == "0":
                    item["_error"] = result.get("error", "Erro não especificado")
                    failed_items.append(item)
                    logger.debug("Falha em %s: %s", item["Nome da Empresa"], item["_error"])
                else:
                    item.pop("_error", None)

                if done_count % 50 == 0 or done_count == total:
                    logger.info("Progresso: %d/%d verificados...", done_count, total)
    finally:
        while not sessions.empty():
            sessions.get().close()

    return failed_items
