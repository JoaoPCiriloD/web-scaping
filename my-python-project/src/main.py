import csv
import re
import time
import sys
import argparse
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Tuple
import requests
from bs4 import BeautifulSoup

try:
    import pandas as pd
    HAS_PANDAS = True
except Exception:
    HAS_PANDAS = False

SELENIUM_READY = False
webdriver = None
ChromeDriverManager = None
Options = None

DEFAULT_TIMEOUT = 30
DEFAULT_DELAY = 0.5

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
                  "AppleWebKit/537.36 (KHTML, like Gecko)"
                  "Chrome/58.0.3029.110 Safari/537.3"
}

@dataclass
class Curso:
    instituicao: str
    nome: str
    modalidade: Optional[str]
    duracao: Optional[str]
    preco: Optional[str]
    area: Optional[str]
    cidade: Optional[str]
    observacoes: Optional[str]
    url: str

def init_selenium():
    global SELENIUM_READY, webdriver, ChromeDriverManager, Options
    if SELENIUM_READY:
        return
    try:
        from selenium import _webdriver
        from selenium.webdriver.chrome.options import Options as _Options
        from webdriver_manager.chrome import ChromeDriverManager as _CDM
        webdriver = _webdriver
        Options = _Options
        ChromeDriverManager = _CDM 
        SELENIUM_READY = True
    except Exception as e:
        print("Erro ao importar Selenium ou WebDriver Manager: {e}", file=sys.stderr)
        SELENIUM_READY = False

def get_html(url: str,
             timeout: int = DEFAULT_TIMEOUT,
             use_selenium: bool = False,
             wait_sec: float = 5.0) -> Optional[str]:
    
    if use_selenium:
        init_selenium()
        if SELENIUM_READY:
            try:
                opts = Options()
                opts.add_argument("--headless=new")
                opts.add_argument("--no-sandbox")
                opts.add_argument("--disable-dev-shm-usage")
                driver = webdriver.Chrome(ChromeDriverManager().install(), options=opts)
                driver.get(url)
                time.sleep(wait_sec)
                html = driver.page_source
                driver.quit()
                return html
            except Exception as e:
                print(f"Erro ao usar Selenium para acessar {url}: {e}", file=sys.stderr)
            
    try:
        r = requests.get(url, headers=HEADERS, timeout=timeout)
        r.raise_for_status()
        return r.text
    except requests.RequestException as e:
        print(f"Erro ao acessar {url}: {e}", file=sys.stderr)
        return None
    
def get_soup(html: str,
            timeout: int = DEFAULT_TIMEOUT,
            use_selenium: bool = False,
            wait_sec: float = 5.0) -> Optional[BeautifulSoup]:
    html = get_html(html, timeout = timeout, use_selenium = use_selenium, wait_sec=wait_sec)
    if html is None:
        return None      
    return BeautifulSoup(html, 'html.parser')
