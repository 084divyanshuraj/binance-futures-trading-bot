# Binance Futures Testnet Trading Bot

A Python trading bot for the Binance Futures Testnet (USDT-M) featuring a custom REST client with HMAC-SHA256 request signing, a Typer CLI, and a Streamlit UI dashboard.

## Project Structure

- `bot/` - Core backend logic
  - `client.py` - Binance Futures API client
  - `orders.py` - Order placement logic
  - `validators.py` - Input validation
  - `logging_config.py` - Custom logging setup
- `cli.py` - Typer CLI entry point
- `app.py` - Streamlit UI entry point
- `logs/` - Application logs

## Setup

1. Clone the repository or download the project.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Set up the environment variables:
   - Copy the `.env` template or create a new `.env` file in the project root.
   - Add your Binance Testnet API credentials:
     ```env
     API_KEY=your_binance_testnet_api_key_here
     API_SECRET=your_binance_testnet_api_secret_here
     ```

## Usage

### Command-Line Interface (CLI)
You can use the CLI to place orders directly from the terminal. 

**Example Usage:**
```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

For Limit and Stop-Limit orders:
```bash
python cli.py place-order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 60000.0
python cli.py place-order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.01 --price 59000.0 --stop-price 59500.0
```

### Streamlit UI Dashboard
Launch the web dashboard to visually place and track orders:
```bash
streamlit run app.py
```
This opens a local web application where you can interact with the bot through a clean, professional UI. All actions in the session are logged in the Order History table.

## Logging
The bot automatically logs all requests, responses, and errors.
- **Console output**: Clean and formatted (INFO level).
- **Log file**: `logs/trading_bot.log` captures all detailed traces and API payloads (DEBUG level).
