# Signal to TAK Bot

This project allows broadcasting coordinates from Signal messages to the TAK (Cursor on Target events) network.

## Prerequisites

- [Docker](https://docs.docker.com/engine/install/)
- [Docker Compose](https://docs.docker.com/compose/install/)

## Development Environment Setup

### 1. Configuration Preparation

Create a `.env` file in the project root with the required variables:

```bash
touch .env
```

Add the following variables to the `.env` file:

```ini
# The phone number to be used by the bot (with country code)
SIGNAL_PHONE_NUMBER=+380XXXXXXXXX

# URL for connecting to the TAK server
TAK_COT_URL="udp://239.2.3.1:6969"
```

### 2. Signal Device Registration

To operate, the bot needs to link a Signal account. We use `signal-cli` as a "linked device".

1. Run the registration script:
   ```bash
   ./register_phone_for_signal_cli.sh
   ```
2. This script will start a temporary container and generate a link to a QR code.
3. Open the link in a browser (or generate a QR code from the link text).
4. In the Signal mobile app, go to **Settings** -> **Linked Devices** -> **+ (Add)** and scan the QR code.
5. After successful scanning, press Enter in the terminal to stop the temporary container.

The configuration will be saved in the `signal-cli-config` directory.

## Running Development Environment

To start the project in development mode, use the script:

```bash
./run_dev.sh
```

This command executes `docker compose up --watch --build`, providing:
- Startup of `signal-cli` and `signal-bot` services.
- Automatic bot restart when code changes in the `signal_bot/` folder (Hot Reload).
- Container rebuild when dependencies change (`uv.lock` or configuration).

### Usage

The bot expects messages in the format:
```text
LAT LON UID
```
For example:
```text
48.567123 39.87897 tank
```

If the message format is correct, the bot will send a COT event to the specified `TAK_COT_URL`.

### Demonstration

1. Sending a command in Signal:

   <p align="center">
      <img src="assets/signal_message.png" width="25%" alt="Signal Message">
   </p>

2. Receiving the event in WinTAK:

   <p align="center">
      <img src="assets/wintak_receives_cot_event.png" alt="WinTAK Event">
   </p>

## CoT Protocol Formatting

The bot generates Cursor on Target (CoT) events using the `SimpleCOTEvent` class from `pytak`. The generated events have the following structure properties:

- **Type (`cot_type`)**: `h-G-E-V-A-T` (Hostile Ground Equipment Vehicle Armor Tank) - *Note: currently hardcoded example value.*
- **UID (`uid`)**: Unique identifier taken from the message (e.g., "Alpha Team").
- **Coordinates (`lat`, `lon`)**: Latitude and longitude parsed from the message.
- **Stale (`stale`)**: `60` seconds (the event is valid for 1 minute).

## Architecture Note

The bot and PyTAK are implemented in a single file as one service, as this is a simple bot designed for low load. However, in a production environment, a better solution would be to create two microservices with a queue (e.g., Redis) for queuing CoT events.
