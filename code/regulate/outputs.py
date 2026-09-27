"""Exosoma — output device (actuator) base + a logging device.

OutputDevice subscribes to RegulateCommands on the bus and maps them to
hardware. For the initial build every device just logs the directive; a real
tVNS adapter would map modality/intensity to its protocol in `apply`.

This is where REGULATE ends: the model produced a StateEstimate, the policy
chose a modality, and the *device* physically acts. The device is the final
link — and the only one that touches hardware.
"""
from __future__ import annotations

from core.registry import LOGGER
from core.types import EventBus, OutputDevice, RegulateCommand


class LoggingOutput(OutputDevice):
    """A no-op actuator that records every command it receives.

    Proves the REGULATE half of the loop end-to-end without any hardware. In
    production this is replaced by whatever tVNS / vibration / visual/bilateral
    hardware we integrate.
    """

    def __init__(self, device_id: str, bus: EventBus) -> None:
        super().__init__(device_id, bus)   # subscribes to RegulateCommand
        self.log: list[RegulateCommand] = []

    def apply(self, cmd: RegulateCommand) -> None:
        self.log.append(cmd)
        LOGGER.info(
            "output[%s] modality=%s intensity=%.2f dur=%.1fs target=%s",
            self.device_id,
            cmd.modality.value,
            cmd.intensity,
            cmd.duration_s,
            cmd.target_state.value if cmd.target_state else "-",
        )
