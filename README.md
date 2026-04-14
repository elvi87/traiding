# Traiding Bot (Alpaca)

Минимальный бот для отправки ордера на покупку через Alpaca API.

## 1. Подготовка

```bash
cp .env.example .env
nano .env
```

Заполните:

- `ALPACA_API_KEY`
- `ALPACA_SECRET_KEY`
- `ALPACA_PAPER=true` для paper-счета

## 2. Запуск через Docker Compose

```bash
docker compose up -d --build
```

Логи:

```bash
docker logs -f traiding-bot
```

## 3. Поведение

- По умолчанию покупает `SYMBOL=AAPL`, `QTY=1`.
- Перед отправкой ордера проверяет, открыт ли рынок.
- Если рынок закрыт, ордер не отправляется.
- Чтобы отправлять ордер даже при закрытом рынке, установите `FORCE_BUY_WHEN_CLOSED=true`.
