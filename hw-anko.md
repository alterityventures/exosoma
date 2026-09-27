# Anko JLR-79408 smart watch — reverse-engineering notes
#   (UPDATED — authoritative protocol findings)

Cheap Kmart (Anko brand) smart watch — fun stopgap / RE sandbox, NOT a
long-term Exosoma sensor. Local-only, disposable, insecure (good for learning,
bad for trusted biometrics).

## Identity
- SKU JLR-79408; BLE/app model **Anko43527533**; app = **Da Fit**.
- "not a medical device", IP68, 230mAh.

## Chipset / protocol (CONFIRMED, authoritative)
- **Jieli AC69-series SoC**, **MOYOUNG-V2 (NIO)** protocol, manufacturer
  string `MOYOUNG-V2` (Device Info `0x2a29`).
- Vendor service **0xFEEA**; write char **0xFEE2** (write-no-response);
  response notify **0xFEE3**.

### Packet format (from Gadgetbridge MoyoungPacketIn/Out source)
```
FE EA [len_h] [len_l] [packetType] [payload...]
```
- len read from bytes[2][3]; when mtu==20, byte[2]=16 and len=byte[3].
- type at byte[4]; payload from byte[5].
- **Command routing**: type==1 → DATA_SPECIAL_1; type==2 → DATA_SPECIAL_2;
  else → DATA_OUT (0xFEE2). We wrote to 0xFEE2, correct for these types.

### HR path (from Gadgetbridge MoyoungDeviceSupport source)
- Start a measure: `CMD_TRIGGER_MEASURE_HEARTRATE` (`0x2f`) with payload
  `{start ? 0 : -1}` → frame `fe ea 20 06 2f 00` (start) / `... 2f ff` (stop).
- Result: watch replies with same type, `payload[0]` = BPM when valid.
- `0x35` = query stored/last HR record (74-byte response, zeros if none).
- Live streaming (where supported) uses the standard BLE `0x2A37` char via the
  HeartRateProfile.

### EMPIRICAL RESULT (why this watch is a sandbox, not a sensor)
On the actual Anko, sending the documented start command returned
`fe ea 20 06 2f 00` — a `00` (no valid reading). `0x2a37` never fired in any
probe; `0x35` returned 74 zero bytes. **The Anko does not stream continuous HR
to an arbitrary BLE host.** It needs the Da Fit app's fuller handshake to run
its PPG, and even then yields a single-shot ~1Hz value — no RR intervals / no
HRV. Verdict: command-driven, single-shot, not a loop sensor. Oura/Muse/H10
remain the real source.

## Tools (in ~/exosoma/code/tools/, all in code/.venv with bleak)
- `dump_gatt.py` — GATT identify/dump (verified live).
- `stream_anko.py` — subscribe notify + decode std HR (verified live).
- `probe_anko.py` — fe-ea + AB command requests (verified live).
- `trial_anko_hr.py` — trigger-candidate sweep (verified live; no live HR).
- `parse_btsnoop.py` — decode ATT from Android btsnoop (verified on synthetic;
  ready for a rooted-phone capture, NOT needed since protocol is now known).
- `btsnoop_capture.py` — enable/pull btsnoop on rooted Android (Magisk su
  grant must be set to "Apps and ADB"; the deny-list/notification-toast issue
  made this unnecessary — we got the protocol from Gadgetbridge source).

## Security (why it's a sandbox)
Unauthenticated (cf. xssfox IDO write-up): anyone in ~10m can connect/read/
write. Sniffing, data injection, firmware-flash all possible. The anti-pattern
the Exosoma design core refuses. Do not route trusted biometrics through it.
