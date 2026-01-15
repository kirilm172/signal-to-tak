import asyncio
import logging
import os
import re
from configparser import ConfigParser

import pytak
from pytak.classes import SimpleCOTEvent
from signalbot import Command, Context, SignalBot, enable_console_logging


class SendCOTCommand(Command):
    """Command to send a COT event based on a message containing
    lat, lon, and uid."""

    def __init__(self, cli_tool: pytak.CLITool) -> None:
        self.cli_tool = cli_tool
        # Regex to match messages like: "-34.056 117.195 My Unit"
        self.regex = re.compile(
            r'^\s*([-]?\d{1,2}\.\d+)\s+([-]?\d{1,3}\.\d+)\s+(.+?)\s*$'
        )

    async def handle(self, c: Context) -> None:
        # Parse the message for lat, lon, and uid
        match = self.regex.match(c.message.text)
        if not match:
            # If the message doesn't match the expected format, ignore it
            return

        # Extract lat, lon, and uid from the message
        lat = float(match.group(1))
        lon = float(match.group(2))
        uid = match.group(3).strip()

        # Create the COT event using pytak's cot event data class
        # Used Hostile Gnd/Equip/Vehic/Armor/Tank as example cot_type
        cot_message = SimpleCOTEvent(
            lat=lat,
            lon=lon,
            uid=uid,
            stale=60,  # seconds until stale
            cot_type='a-h-G-E-V-A-T',
        )
        try:
            # Put the COT event into the pytak transmission queue
            self.cli_tool.tx_queue.put_nowait(cot_message.to_bytes())
            # Notify the user that the COT event was accepted
            await c.react('👍')
        except asyncio.QueueFull:
            # Handle the case where the transmission queue is full and
            # notify the user
            await c.react('❌')


def get_pytak_cli_tool() -> pytak.CLITool:
    # Configure pytak CLITool using environment variable for COT URL
    config = ConfigParser()
    config['mycottool'] = {'COT_URL': os.environ['TAK_COT_URL']}
    config = config['mycottool']
    cli_tool = pytak.CLITool(config)
    return cli_tool


def get_signal_bot() -> SignalBot:
    # Configure SignalBot using environment variables for service and phone number
    bot = SignalBot(
        {
            'signal_service': os.environ['SIGNAL_SERVICE'],
            'phone_number': os.environ['SIGNAL_PHONE_NUMBER'],
            'storage': {'type': 'in-memory'},
        }
    )
    return bot


async def main() -> None:
    cli_tool = get_pytak_cli_tool()
    await cli_tool.setup()

    enable_console_logging(logging.INFO)
    bot = get_signal_bot()
    bot.register(SendCOTCommand(cli_tool))

    # Start SignalBot in non-blocking mode (run_forever=False).
    # This adds bot tasks to the event loop and yields control.
    bot.start(run_forever=False)
    bot.scheduler.start()

    # Run PyTAK CLITool. This acts as the main blocking call (await)
    # because PyTAK workers run indefinitely. It keeps the event loop alive,
    # allowing both PyTAK and SignalBot tasks to run concurrently.
    await cli_tool.run()


if __name__ == '__main__':
    asyncio.run(main())
