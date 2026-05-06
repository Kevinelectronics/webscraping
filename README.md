# Web Scraping con Python — Guía Completa de Técnicas Profesionales

> Tutorial paso a paso para hacer **web scraping en Python** sin ser bloqueado: headers, proxies rotativos, reintentos automáticos, scraping asíncrono y validación de respuestas.

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![httpx](https://img.shields.io/badge/httpx-async-orange)](https://www.python-httpx.org/)
[![tenacity](https://img.shields.io/badge/tenacity-retry-red)](https://tenacity.readthedocs.io/)

---

## ¿Por qué este repositorio?

La mayoría de los tutoriales de web scraping con Python te enseñan lo básico — `requests.get(url)` — y paran ahí. Cuando intentas scraping en producción, te encuentras con:

- **Bloqueos por IP** después de pocas peticiones
- **CAPTCHAs** y detección de bots
- **Rate limiting** (HTTP 429, 403, 503)
- **Errores de red** que interrumpen tu pipeline

Este repositorio cubre **todo el stack profesional** de web scraping en Python, desde el script más simple hasta un pipeline asíncrono de producción con rotación de proxies.

---

## Tabla de Contenidos

1. [Instalación](#instalación)
2. [Estructura del proyecto](#estructura-del-proyecto)
3. [Módulo 1 — Scraping básico](#módulo-1--scraping-básico)
4. [Módulo 2 — Headers y User Agents](#módulo-2--headers-y-user-agents)
5. [Módulo 3 — Reintentos automáticos](#módulo-3--reintentos-automáticos)
6. [Módulo 4 — Rotación de Proxies](#módulo-4--rotación-de-proxies)
7. [Módulo 5 — Scraping Asíncrono](#módulo-5--scraping-asíncrono)
8. [Módulo 6 — Validación de respuestas](#módulo-6--validación-de-respuestas)
9. [Módulo 7 — Logging](#módulo-7--logging)
10. [Módulo 8 — Pipeline Final](#módulo-8--pipeline-final-de-producción)
11. [¿Dónde conseguir proxies confiables?](#-dónde-conseguir-proxies-confiables)

---

## Instalación

```bash
# Clonar el repositorio
git clone https://github.com/Kevinelectronics/webscraping.git
cd webscraping

# Instalar dependencias
pip install -r requirements.txt
```

**Requisitos:** Python 3.10 o superior.

---

## Estructura del proyecto

```
webscraping/
│
├── 1-Basic.py            # Scraping básico con requests
├── 2.with Headers.py     # Headers personalizados y user agents
├── retry_logic.py        # Reintentos con backoff exponencial
├── proxies.py            # Rotación de proxies
├── 5.async.py            # Scraping asíncrono con httpx
├── data_validation.py    # Validación de respuestas HTML
├── logging.py            # Sistema de logging para scrapers
└── final_scraper.py      # Pipeline completo de producción
```

Cada archivo es un módulo independiente que introduce un concepto nuevo. El archivo `final_scraper.py` combina todas las técnicas.

---

## Módulo 1 — Scraping básico

**Archivo:** [`1-Basic.py`](1-Basic.py)

El punto de partida: hacer peticiones HTTP simples con `requests` e iterar sobre una lista de URLs.

```python
import requests

urls = [
    "https://example.com",
    "https://httpbin.org/html",
    "https://quotes.toscrape.com/"
]

for url in urls:
    response = requests.get(url)
    print(url, response.status_code)
```

**Cuándo usar esto:** Solo para pruebas locales o scraping de sitios sin protección. Sin headers ni proxies, serás detectado rápidamente en producción.

---

## Módulo 2 — Headers y User Agents

**Archivo:** [`2.with Headers.py`](2.with%20Headers.py)

Los sitios detectan bots cuando no envías headers realistas. Este módulo implementa **rotación de User Agents** para simular navegadores reales.

```python
import requests
import random

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.0 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/119 Safari/537.36",
]

def get_headers():
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept-Language": "en-US,en;q=0.9",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

def fetch_url(url):
    response = requests.get(url, headers=get_headers(), timeout=10)
    return response
```

**Técnica clave:** Rotar entre varios user agents reduce la probabilidad de detección. Añadir `Accept-Language` y `Accept` imita un navegador real.

---

## Módulo 3 — Reintentos automáticos

**Archivo:** [`retry_logic.py`](retry_logic.py)

El scraping en producción falla. Los sitios devuelven `403`, `429` o `503` intermitentemente. La solución: **reintentos con backoff exponencial** usando `tenacity`.

```python
from tenacity import retry, stop_after_attempt, wait_exponential
import requests

BLOCKED_STATUS_CODES = [403, 429, 503]

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=2, max=30)
)
def fetch_with_retry(url):
    response = requests.get(url, headers=get_headers(), timeout=10)

    if response.status_code in BLOCKED_STATUS_CODES:
        raise Exception(f"Blocked or rate limited: {response.status_code}")

    response.raise_for_status()
    return response.text
```

**Cómo funciona el backoff exponencial:**
- Intento 1 → espera 2s
- Intento 2 → espera 4s
- Intento 3 → espera 8s
- Intento 4 → espera 16s
- Intento 5 → espera máximo 30s

---

## Módulo 4 — Rotación de Proxies

**Archivo:** [`proxies.py`](proxies.py)

Aunque rotes user agents, tu IP real puede ser bloqueada. La solución definitiva es **rotar proxies** en cada petición.

```python
PROXIES = [
    "http://user:password@proxy1.example.com:8000",
    "http://user:password@proxy2.example.com:8000",
    "http://user:password@proxy3.example.com:8000",
]

def get_random_proxy():
    proxy = random.choice(PROXIES)
    return {"http": proxy, "https": proxy}

def fetch_with_proxy(url):
    proxy = get_random_proxy()
    response = requests.get(
        url,
        headers=get_headers(),
        proxies=proxy,
        timeout=10
    )
    if response.status_code in BLOCKED_STATUS_CODES:
        raise Exception(f"Proxy blocked: {response.status_code}")
    response.raise_for_status()
    return response.text
```

> **Nota importante:** Para scraping serio necesitas proxies de calidad. Los proxies gratuitos son lentos, inseguros y están bloqueados en la mayoría de sitios. Más abajo te explico dónde conseguir proxies confiables.

---

## Módulo 5 — Scraping Asíncrono

**Archivo:** [`5.async.py`](5.async.py)

Hacer peticiones en serie es lento. Con `asyncio` + `httpx` puedes hacer **cientos de peticiones simultáneas** en el tiempo que tardarías en hacer diez.

```python
import asyncio
import httpx

async def scrape_async(url, client):
    headers = get_headers()
    try:
        response = await client.get(url, headers=headers, timeout=10)
        return {
            "url": url,
            "status": response.status_code,
            "length": len(response.text)
        }
    except Exception as e:
        return {"url": url, "status": "error", "error": str(e)}

async def run_pipeline(urls):
    async with httpx.AsyncClient() as client:
        tasks = [scrape_async(url, client) for url in urls]
        results = await asyncio.gather(*tasks)
    return results

results = asyncio.run(run_pipeline(urls))
```

**Ventaja de rendimiento:** Scraping síncrono de 100 URLs → ~100 segundos. Scraping asíncrono de 100 URLs → ~2-5 segundos.

---

## Módulo 6 — Validación de respuestas

**Archivo:** [`data_validation.py`](data_validation.py)

Recibir un HTTP 200 no significa que obtuviste los datos correctos. Los sitios pueden devolver páginas de CAPTCHA o Cloudflare con código 200. Este módulo detecta esos casos.

```python
def is_valid_response(html):
    if not html or len(html) < 500:
        return False

    blocked_keywords = [
        "captcha", "cloudflare", "access denied",
        "rate limit", "temporarily unavailable"
    ]

    html_lower = html.lower()
    for keyword in blocked_keywords:
        if keyword in html_lower:
            return False

    return True
```

**Casos que detecta:**
- Respuestas vacías o demasiado cortas (< 500 caracteres)
- Páginas de CAPTCHA
- Páginas de bloqueo de Cloudflare
- Mensajes de "Access Denied"
- Rate limiting con respuesta 200

---

## Módulo 7 — Logging

**Archivo:** [`logging.py`](logging.py)

En producción necesitas trazabilidad. Este módulo configura un sistema de logging estructurado que guarda resultados en archivo.

```python
import logging

logging.basicConfig(
    filename="scraper.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def log_result(url, status, length=None, error=None):
    if error:
        logging.error(f"url={url} status={status} error={error}")
    else:
        logging.info(f"url={url} status={status} length={length}")
```

**Salida en `scraper.log`:**
```
2025-01-15 10:23:41 - INFO - url=https://example.com status=200 length=1256
2025-01-15 10:23:42 - ERROR - url=https://blocked.com status=403 error=Blocked
```

---

## Módulo 8 — Pipeline Final de Producción

**Archivo:** [`final_scraper.py`](final_scraper.py)

El scraper completo que combina **todas las técnicas anteriores**: async, headers, proxies, validación y logging en un solo pipeline.

```python
import random, logging, asyncio, httpx
from tenacity import retry, stop_after_attempt, wait_exponential

URLS = ["https://example.com", "https://httpbin.org/html", "https://quotes.toscrape.com/"]
USER_AGENTS = [...]
PROXIES = []  # Añade tus proxies aquí
BLOCKED_STATUS_CODES = [403, 429, 503]

async def scrape_async(url, client):
    headers = get_headers()
    proxy = get_random_proxy()

    try:
        response = await client.get(url, headers=headers, proxy=proxy, timeout=10)
        status = response.status_code
        html = response.text

        if status in BLOCKED_STATUS_CODES:
            logging.warning(f"Blocked: url={url} status={status}")
            return {"url": url, "status": status, "valid": False, "error": "blocked_or_rate_limited"}

        valid = is_valid_response(html)
        logging.info(f"url={url} status={status} valid={valid} length={len(html)}")

        return {"url": url, "status": status, "valid": valid, "length": len(html)}

    except Exception as e:
        logging.error(f"url={url} error={str(e)}")
        return {"url": url, "status": "error", "valid": False, "error": str(e)}

async def run_pipeline(urls):
    async with httpx.AsyncClient() as client:
        tasks = [scrape_async(url, client) for url in urls]
        results = await asyncio.gather(*tasks)
    return results

if __name__ == "__main__":
    results = asyncio.run(run_pipeline(URLS))
    for result in results:
        print(result)
```

**Ejecutar el pipeline:**
```bash
python final_scraper.py
```

---

## 🔐 ¿Dónde conseguir proxies confiables?

Los proxies son la pieza más crítica de cualquier operación de scraping seria. Un proxy malo puede:
- Ser detectado y bloqueado en minutos
- Exponer tu IP real
- Devolver datos incorrectos o incompletos

Para web scraping profesional, necesitas **proxies residenciales o datacenter de calidad**. Recomiendo **[Proxy Seller](https://proxy-seller.com/es/?partner=2D6C62PEJ9KOV7)** — uno de los proveedores más confiables del mercado:

### ¿Por qué Proxy Seller?

- **Proxies residenciales:** IPs reales de usuarios, prácticamente imposibles de detectar
- **Proxies datacenter:** Alta velocidad para scraping masivo
- **Cobertura global:** Miles de IPs en más de 100 países
- **Autenticación por IP o usuario/contraseña:** Compatible con el código de este repo
- **Panel de control:** Gestiona y rota tus proxies fácilmente
- **Soporte técnico 24/7**

### Cómo configurar Proxy Seller en este scraper

Una vez que tengas tus proxies de [Proxy Seller](https://proxy-seller.com/es/?partner=2D6C62PEJ9KOV7), agrégalos en `final_scraper.py`:

```python
PROXIES = [
    "http://usuario:contraseña@ip1.proxy-seller.com:puerto",
    "http://usuario:contraseña@ip2.proxy-seller.com:puerto",
    "http://usuario:contraseña@ip3.proxy-seller.com:puerto",
    # Añade todos los que necesites
]
```

El pipeline rotará automáticamente entre ellos en cada petición.

> **Consejo:** Para scraping a gran escala, usa al menos 10-50 proxies rotativos. Proxy Seller ofrece paquetes desde proxies individuales hasta pools de cientos de IPs.

**[→ Conseguir proxies en Proxy Seller](https://proxy-seller.com/es/?partner=2D6C62PEJ9KOV7)**

---

## Técnicas anti-detección: resumen

| Técnica | Archivo | Nivel de protección |
|---|---|---|
| User Agent básico | `1-Basic.py` | ❌ Ninguno |
| Headers + UA rotation | `2.with Headers.py` | ⚠️ Básico |
| Retry + backoff | `retry_logic.py` | ✅ Medio |
| Proxies rotativos | `proxies.py` | ✅✅ Alto |
| Async (velocidad) | `5.async.py` | ✅ Rendimiento |
| Validación HTML | `data_validation.py` | ✅ Integridad de datos |
| Logging | `logging.py` | ✅ Observabilidad |
| **Pipeline completo** | **`final_scraper.py`** | **✅✅✅ Producción** |

---

## Dependencias

| Librería | Uso |
|---|---|
| `requests` | Peticiones HTTP síncronas |
| `httpx` | Peticiones HTTP asíncronas |
| `tenacity` | Retry con backoff exponencial |
| `asyncio` | Concurrencia asíncrona (stdlib) |

Instalar todo de una vez:
```bash
pip install -r requirements.txt
```

---

## Preguntas frecuentes

**¿Es legal el web scraping?**
Depende del sitio y del país. Verifica siempre el `robots.txt` del sitio y los Términos de Servicio. Este repositorio es para uso educativo y scraping de datos públicos.

**¿Funciona con JavaScript (SPAs, React, Next.js)?**
`requests` y `httpx` solo obtienen el HTML inicial. Para sitios con JavaScript necesitas Playwright o Selenium. Este repo cubre scraping de HTML estático.

**¿Cuántos proxies necesito?**
Para scraping casual: 3-5 proxies. Para producción: mínimo 20-50 proxies con rotación automática. [Proxy Seller](https://proxy-seller.com/es/?partner=2D6C62PEJ9KOV7) tiene paquetes para todos los volúmenes.

**¿Puedo usar proxies gratuitos?**
No se recomienda. Son lentos, poco confiables y están bloqueados en la mayoría de sitios que vale la pena scrapear.

---

## Contribuir

1. Fork el repositorio
2. Crea una rama: `git checkout -b feature/nueva-tecnica`
3. Haz commit de tus cambios
4. Abre un Pull Request

---

## Licencia

MIT — libre para uso personal y comercial.

---

*¿Te resultó útil este repositorio? Dale una ⭐ en GitHub y compártelo con otros desarrolladores que hagan web scraping en Python.*
