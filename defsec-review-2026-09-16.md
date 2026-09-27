# DEFSEC REVIEW — "extemporal" (Mac15,13, macOS 26.3)

**Date:** 2026-09-16 (light-touch passive pass)
**Scope:** attack surface + vector assessment, persistence hunt, assume-breach
triage. Read-only throughout — no agents installed, no scans that trip
sensitive EDR-style tripwires, no state changes beyond /tmp files.
**Verdict up front:** no indicators of active or persistent compromise.
Every persistence mechanism enumerated resolves to a known, validly-signed,
user-installed product. The machine's security posture has real gaps
(documented below), but nothing observed matches attacker behavior.

---

## 1. Hostile-load conclusion (the assume-breach question)

Assume-breach triage looks for: unknown persistence, unsigned/rogue
binaries in autorun paths, anomalous network beacons, hidden users,
tampered security boundaries. Findings against each:

| Check | Result |
|---|---|
| LaunchAgents/Daemons (user + system) | All 27 items accounted for: Adobe, Docker, Microsoft, Zoom, Canon, Tuxera, Google, Steam, Wireshark-ChmodBPF, Hermes (your own launchd-supervised gateway) |
| Background Task Management (86 items) | Every non-Apple item maps to an installed vendor; no orphaned or unknown entries except one benign note below |
| Privileged helpers (/Library/PrivilegedHelperTools) | All validly code-signed (Adobe, Docker, Zoom, MS licensing/autoupdate). One orphaned registration: Canon MasterInstaller BTM entry with no on-disk binary — leftover from an uninstall, not a threat, but a registration worth cleaning |
| System extensions | Only ProtonVPN WireGuard + Transparent-Proxy (both 6.5.1, activated). Stale 6.3.0 Transparent-Proxy duplicate is in "terminated, waiting to uninstall on reboot" — the reboot pending from the earlier session clears it |
| Kernel extensions | HighPoint RAID kexts on disk (signed, 2024-era, not loaded); Tuxera NTFS StartupItem (known driver) |
| Users/admins | admin = root + curtisfox only. macports (UID 502) = MacPorts service account. No hidden users |
| SSH | No ~/.ssh directory at all; sshd not running; no authorized_keys |
| Remote access | No TeamViewer/AnyDesk/RustDesk/LogMeIn/VNC servers. CoreParsec process = Apple system media framework, not Parsec remote-desktop. Remote Management framework subscribers running are macOS-managed-settings plumbing, not ARD |
| MDM/enrollment | Zero configuration profiles; not MDM-enrolled |
| Login/shell hooks | No loginwindow hooks, no shell rc tampering (all four rc files = PATH exports + brew/cargo, consistent with your MacPorts install) |
| Cron/periodic/emond | Empty across all |
| DNS | ProtonVPN resolver (10.2.0.1) + 9.9.9.9/8.8.8.8 fallback; /etc/hosts stock; no proxy configured; no DoH hijack |
| XProtect (last 30d) | Zero detections logged; XProtect payloads current (156.x/5329.x, Feb 2026) |
| Auth failures (7d unified log) | Zero |
| Quarantine DB (457 events) | All recent arrivals = Zen agent-browser downloads + one Homebrew Cask — matches your Hermes/Exosoma workflow; no odd origins |
| Python/Ruby interpreter hooks | No sitecustomize/usercustomize |
| Browser extensions | Brave: Proton Pass only. Zen: stock Mozilla system add-ons only. Chrome: effectively unused |
| Running processes | Nothing unexplained. Top CPU = Hermes gateway (16.7%, expected). Only unusual path = browser-use python (Hermes tool) |

**Bottom line: this machine does not currently exhibit compromise.**
The assume-breach hypothesis is not confirmed by any artifact class.

## 2. Notable-but-benign observations

- **~/.1.txt.swp … ~/.5.txt.swp** — five vim swap files from May 6, each
  referencing ~/1.txt etc. Recovered content = large JSON exports of AI
  chat sessions (an OpenAI-style chat-history DB), including a Dec 2025
  conversation hardening a Linux box (GRUB kernel-hardening walkthrough).
  These are YOUR data, but they contain months of personal chat history
  sitting unencrypted in swap files in ~. Recommend deleting them (they
  are orphans — the .txt files are gone).
- **OllamaChat.dmg in /Applications** — unsigned disk image left sitting
  in /Applications (downloaded 15 Jul from GitHub: rijieli/OllamaChat, a
  legit open-source Ollama GUI). DMGs don't belong in /Applications; if
  you installed the app, the dmg is a leftover.
- **13 root tty logins** in wtmp (Apr 13, May 6, May 11 clusters, all
  00:00-duration) — pattern is consistent with `sudo`/root shells via
  Terminal.app (the May 6 one ended in "crash" — a Terminal crash), not
  console root logins. Unified log has rotated past May, so I can't
  fully reconstruct; no other May-11 artifacts are anomalous. Low
  suspicion; flagged for completeness.
- **adb daemon listening on 127.0.0.1:5037** with no devices attached —
  Android platform-tools residue (from the Oura key-extraction work).
- **en1/en2 PROMISC interfaces** — inactive virtual NICs (VM/paravirt
  NICs from virtualization software; the flags are their default, not
  live promiscuous sniffing).
- **Zen browser profile dir** contains agent-side artifacts
  (CaptchaProviders, AmountExtractionHeuristicRegexes) = the Hermes
  browser-use integration, not adware.

## 3. Attack surface inventory (what an attacker WOULD target)

**Externally reachable (bind 0.0.0.0):**
1. `*:8000` — Exosoma dash backend (uvicorn, FastAPI). Hardened app
   (Argon2, JWT pinned HS256, refresh rotation with reuse detection,
   strict Host allowlist, CSP, rate limit) but plain HTTP on LAN; the
   phone path currently depends on VPN killswitch being off. Firewall:
   enabled ("block all non-essential"), venv python explicitly allowed —
   so this port is reachable from the LAN whenever the Mac is on Wi-Fi.
2. `*:5177` — http.server serving the phone testbed (python). Static
   files only, no CGI; also LAN-reachable.
3. `*:64397` — rapportd (Apple Continuity/AirDrop). Apple-managed,
   signed; normal on any Mac with Wi-Fi.

**Loopback-only listeners:** ollama serve (:11434 — note: any local
process can drive your models / exfiltrate prompts), Adobe resource sync,
adb (:5037), Ollama app-internal, python :5173 (dev server).

**The one structural exposure:** the Exosoma backend + testbed on
0.0.0.0 with a macOS application firewall that permits them. On trusted
home Wi-Fi this is acceptable; on hotel/airport Wi-Fi (Marriott, OPTUS,
Meriton all in your preferred networks list) your LAN exposure is
whatever network you join. The Host allowlist + CORS discipline in the
app mitigate this well. The 8000/5177 listeners die with the terminal
sessions that started them.

**Attack vectors ranked for this machine:**
1. **Supply chain via your dev tooling** (the realistic #1): uv/pip,
   brew, npm, cargo all in constant use; Hermes installs skills/plugins
   from GitHub. You already run unsigned GitHub releases
   (OllamaChat.dmg). This is how this class of machine actually gets
   popped — not launchd plists.
2. **Chat-export data at rest** — the swap files above, plus whatever
   else in ~/Documents: months of AI chat history unencrypted on a
   FileVault-OFF disk.
3. **Physical/OSI proximity** — no FileVault means a stolen/powered-off
   Mac leaks everything; on-Wi-Fi exposure across hotel networks as
   above.
4. **Local privilege escalation** — macOS 26.3 is current (Feb 2026
   build), SIP on, Gatekeeper on. Patch level is good.

## 4. Hardening gaps found (ranked, fix-cheap-first)

1. **FileVault is OFF** — the single highest-impact fix on this
   machine. On a laptop that travels (your WiFi list says it does),
   disk encryption is table stakes. (Reversible only with a wipe, so
   decide knowing that.)
2. **Screen saver password / lock** — askForPassword unset; verify
   Settings → Lock Screen requires password immediately.
3. **Five orphaned swap files with chat history** — `rm ~/.1.txt.swp`
   through `~/.5.txt.swp` (or shred if paranoid).
4. **Canon MasterInstaller orphaned BTM registration** pointing at a
   nonexistent binary — clean with `sudo sfltool resetbtm` (reboot
   re-registers legit items) or leave (harmless).
5. **Stale ProtonVPN 6.3.0 Transparent-Proxy duplicate** — clears at
   the reboot you already have pending.
6. **OllamaChat.dmg left in /Applications** — delete after confirming
   you don't need it.
7. **No outbound firewall** (no Little Snitch/Lulu) — your inbound
   firewall is on, but nothing flags anomalous outbound. Given Hermes
   runs arbitrary-ish tooling, a Lulu-style outbound prompt would give
   you visibility for ~$0.
8. **adb daemon running with no devices** — kill it when not doing
   Android work (`adb kill-server`).
9. Session hygiene: the 33-day uptime means the pending reboot has
   accumulated multiple OS updates' worth of "restart to complete"
   state; security patches are staged, not applied.

## 5. What I did NOT do (and could, on your go)

- EDR/YARA-style deep scan (ClamXav/MetaDefender/orthrus or
  Objective-See tools: KnockKnock/TaskExplorer/OverSight/LuLu). Read-only
  but they enumerate more aggressively; light-touch mandate said not yet.
- Keychain item-by-item audit (84 service entries — I counted, didn't
  dump; a full audit needs your keychain password anyway).
- Kernel memory/kext full verification via `kmutil` (needs root).
- Full 457-event quarantine-DB origin-URL dump (I sampled recent only).
- File-system-wide signature sweep (find + codesign across /Applications
  is done; /usr/local, /opt, ~ were spot-checked, not exhaustively).
- Network capture baseline (Wireshark is installed; a 60s capture of
  background traffic would confirm no odd beacons — visible in the
  capture UI though, so it breaks "light touch").

## 6. Recommended posture

The machine is clean by every artifact class available to a passive
review. The exposure story is: current macOS, SIP/Gatekeeper/XProtect
all doing their jobs, zero persistence anomalies, but FileVault off, no
outbound firewall, no screen-lock confirmation, dev-supply-chain as the
realistic threat, and two servers on the LAN interface as needed for
your phone testbed work. Fix #1-#3 above and this box is in the top
decile of hygiene for a developer Mac.

---

*Artifacts kept for reference: /tmp/btm-dump.txt (86-item BTM dump),
/tmp/auth-log.txt (auth-failure query), /tmp/may11.log (rotated-empty).*
*No system state was modified. All queries read-only.*