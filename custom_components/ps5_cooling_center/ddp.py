"""Device Discovery Protocol (DDP) status query for the PS5.

The console answers a unicast "SRCH" on UDP 9302 both when awake (200 Ok) and in
rest mode (620 Server Standby), without any credentials. Message format follows
playactor / ps5-mqtt (MIT).
"""
from __future__ import annotations

import asyncio

from .const import DDP_PORT, DDP_PROTOCOL_VERSION, POWER_ON, POWER_STANDBY

_SEARCH = (
    f"SRCH * HTTP/1.1\ndevice-discovery-protocol-version:{DDP_PROTOCOL_VERSION}\n"
).encode()

_STATUS_TO_POWER = {"200": POWER_ON, "620": POWER_STANDBY}

_ATTEMPT_TIMEOUTS_S = (1.0, 1.5)


class _ReplyProtocol(asyncio.DatagramProtocol):
    def __init__(self, reply: asyncio.Future[bytes]) -> None:
        self._reply = reply

    def datagram_received(self, data: bytes, addr: tuple[str, int]) -> None:
        if not self._reply.done():
            self._reply.set_result(data)

    def error_received(self, exc: Exception) -> None:
        if not self._reply.done():
            self._reply.set_exception(exc)


def parse_reply(data: bytes) -> dict[str, str] | None:
    """Turn a DDP reply into its header fields plus a "power" key, or None."""
    lines = data.decode("utf-8", "replace").splitlines()
    if not lines:
        return None
    parts = lines[0].split(" ", 2)
    power = _STATUS_TO_POWER.get(parts[1] if len(parts) > 1 else "")
    if power is None:
        return None
    fields: dict[str, str] = {}
    for line in lines[1:]:
        key, sep, value = line.partition(":")
        if sep:
            fields[key.strip()] = value.strip()
    fields["power"] = power
    return fields


async def async_query(host: str) -> dict[str, str] | None:
    """Ask the console for its state; None means no answer (off or unreachable)."""
    loop = asyncio.get_running_loop()
    reply: asyncio.Future[bytes] = loop.create_future()
    try:
        transport, _ = await loop.create_datagram_endpoint(
            lambda: _ReplyProtocol(reply), remote_addr=(host, DDP_PORT)
        )
    except OSError:
        return None
    try:
        for timeout in _ATTEMPT_TIMEOUTS_S:
            transport.sendto(_SEARCH)
            try:
                async with asyncio.timeout(timeout):
                    return parse_reply(await asyncio.shield(reply))
            except TimeoutError:
                continue
            except OSError:
                return None
        return None
    finally:
        transport.close()


class _CollectProtocol(asyncio.DatagramProtocol):
    def __init__(self) -> None:
        self.replies: dict[str, dict[str, str]] = {}

    def datagram_received(self, data: bytes, addr: tuple[str, int]) -> None:
        fields = parse_reply(data)
        if fields is not None:
            self.replies[addr[0]] = fields

    def error_received(self, exc: Exception) -> None:
        """An unreachable broadcast address must not end the search."""


async def async_discover(
    addresses: list[str], timeout: float = 2.0
) -> dict[str, dict[str, str]]:
    """Broadcast a search; returns {IP address: reply fields} of every console that answered."""
    loop = asyncio.get_running_loop()
    try:
        transport, protocol = await loop.create_datagram_endpoint(
            _CollectProtocol, local_addr=("0.0.0.0", 0), allow_broadcast=True
        )
    except OSError:
        return {}
    try:
        for _ in range(2):
            for address in addresses:
                transport.sendto(_SEARCH, (address, DDP_PORT))
            await asyncio.sleep(timeout / 2)
        return protocol.replies
    finally:
        transport.close()
