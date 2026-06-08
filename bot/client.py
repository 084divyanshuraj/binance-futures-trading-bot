import hashlib
import hmac
import time
import requests
import logging
from urllib.parse import urlencode

logger = logging.getLogger(__name__)

class BinanceClient:
    def __init__(self, api_key: str, api_secret: str, base_url: str = "https://testnet.binancefuture.com"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        })

    def _sign(self, params: dict) -> dict:
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    def _get(self, endpoint: str, params: dict = None) -> dict:
        if params is None:
            params = {}
        
        # If it's an endpoint that requires signing (e.g. account, orders)
        # Note: exchangeInfo doesn't require signing, but we sign if api_key is present and it's not a public endpoint
        # For simplicity, we can sign all authenticated endpoints and skip for public ones.
        if "fapi/v1/exchangeInfo" not in endpoint:
            params = self._sign(params)
            
        url = f"{self.base_url}{endpoint}"
        logger.debug(f"GET Request to {url} with params {params}")
        
        try:
            response = self.session.get(url, params=params)
            logger.debug(f"Response status: {response.status_code}")
            response.raise_for_status()
            res_json = response.json()
            logger.debug(f"Response json: {res_json}")
            return res_json
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTPError on GET {url}: {e.response.text}", exc_info=True)
            raise Exception(f"API Error: {e.response.json().get('msg', e.response.text)}")
        except requests.exceptions.RequestException as e:
            logger.error(f"RequestException on GET {url}: {str(e)}", exc_info=True)
            raise e

    def _post(self, endpoint: str, params: dict = None) -> dict:
        if params is None:
            params = {}
        params = self._sign(params)
        url = f"{self.base_url}{endpoint}"
        logger.debug(f"POST Request to {url} with params {params}")
        
        try:
            response = self.session.post(url, data=params)
            logger.debug(f"Response status: {response.status_code}")
            
            # Allow raise_for_status but capture custom Binance messages
            if response.status_code >= 400:
                error_msg = response.text
                try:
                    error_json = response.json()
                    error_msg = f"Code: {error_json.get('code')}, Message: {error_json.get('msg')}"
                except ValueError:
                    pass
                logger.error(f"API Error on POST {url}: {error_msg}")
                raise Exception(f"API Error: {error_msg}")
                
            response.raise_for_status()
            res_json = response.json()
            logger.debug(f"Response json: {res_json}")
            return res_json
        except requests.exceptions.RequestException as e:
            logger.error(f"RequestException on POST {url}: {str(e)}", exc_info=True)
            raise e

    def get_exchange_info(self) -> dict:
        # get_exchange_info is public, no signature needed usually, but we handle it in _get
        endpoint = "/fapi/v1/exchangeInfo"
        return self._get(endpoint)
