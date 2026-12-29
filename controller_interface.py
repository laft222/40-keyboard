"""Shared logical order for the soldered lower-tray XIAO interface."""

SIGNALS = tuple(f"R{i}" for i in range(6)) + tuple(f"C{i}" for i in range(8))
HARNESS = SIGNALS + ("GND",)
# Seeed SKU 102010672 (Plus) D0 through D13, not the original XIAO BLE.
GPIO_PINS = (
    (0, 2), (0, 3), (0, 28), (0, 29), (0, 4), (0, 5),
    (1, 11), (1, 12), (1, 13), (1, 14), (1, 15), (0, 15), (0, 19), (1, 1),
)
