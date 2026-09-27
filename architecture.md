# EXOSOMA — Session Architecture (Local Entrainment Mesh)

**Status:** Working draft v1
**Date:** 2026-09-09
**Scope:** The secure, resilient, redundant local architecture for same-room
multi-user entrainment and facilitated sessions. Applies the agreed principles:
standard mesh (no FPGA), data-minimization as the security core, custom protocol
only for domain semantics.

---

## 1. Design principles

1. **Edge-first / local-first.** Each participant's biometric data and personal model
   live on their own device. Nothing raw leaves the node.
2. **Data minimization is the security core.** The mesh carries only *derived
   entrainment state* (per-participant "converged / approaching / divergent" + a
   synchronized clock), never raw HRV/EDA/EEG. Privacy by construction — there is
   no sensitive payload on the wire to protect.
3. **Boring transport, smart domain logic.** Standard DTLS for transport; a custom
   application protocol only for entrainment timing/state semantics. Never roll your
   own crypto.
4. **Isolation by construction.** Physically- and route-isolated local fabric — no
   WAN gateway by design. More "locked down" than any encryption.
5. **No single point of failure.** Session state is replicated; the coordinator is
   elected and rotates; any node can recover the session.
6. **Consent and erasure are first-class.** Signed enrollment, per-session consent
   tokens, automatic erasure on exit. Trauma-safe by construction.

---

## 2. Components and topology

```
                       ┌─────────────────────────────┐
                       │   LOCAL FABRIC (isolated)    │
                       │  authenticated multicast +   │
                       │  point-to-point DTLS only    │
                       │  NO WAN route by design      │
                       └─────────────────────────────┘
        ┌──────────────────┬───────────────┬──────────────────┐
        ▼                  ▼               ▼                  ▼
   ┌─────────┐       ┌─────────┐     ┌─────────┐        ┌─────────┐
   │ Nodal   │       │ Nodal   │     │ Nodal   │  ...   │ Nodal   │
   │ Edge 1  │       │ Edge 2  │     │ Edge 3  │        │ Edge N  │
   └─────────┘       └─────────┘     └─────────┘        └─────────┘
        │                 │               │                  │
   ┌─────────┐       ┌─────────┐     ┌─────────┐        ┌─────────┐
   │ Sensors │       │ Sensors │     │ Sensors │        │ Sensors │
   │ Local   │       │ Local   │     │ Local   │        │ Local   │
   │ model   │       │ model   │     │ model   │        │ model   │
   │ Local   │       │ Local   │     │ Local   │        │ Local   │
   │ store   │       │ store   │     │ store   │        │ store   │
   └─────────┘       └─────────┘     └─────────┘        └─────────┘
```

**Nodal Edge (NE)** — the participant's device. Owns its sensors, its personal model,
and its private local store. This is the trust boundary: raw data never crosses it.

**Session Coordinator (SC)** — a *role*, not a fixed node. Elected from one NE,
responsible for the entrainment clock, session-ledger consensus, and member
management. Rotates; any capable NE can take it. Holds no raw data.

**Facilitator node (B2B)** — a special Nodal Edge (or dedicated controller) with the
clinician's session view. It participates in the mesh like any node but has read
permission for the consented aggregate state during a session. In the consumer
(single-user / self-guided) mode there is no facilitator node.

---

## 3. Layers

| Layer | Responsibility | Notes |
|---|---|---|
| **Sensing** | Biometrics from wearables/camera | Node-local only |
| **Model** | Personal nervous-system model | Node-local, private |
| **Entrainment protocol** | Shared clock + derived state | The only thing on the wire |
| **Session fabric** | Authenticated local mesh, DTLS | Standard, boring, secure |
| **Trust / policy** | Enrollment, consent, erasure | Software-enforced lockdown |

---

## 4. Threat model (what we defend against and how)

| Threat | Defense |
|---|---|
| **Raw biometric exfiltration** | Never transmitted — only derived state leaves a node |
| **Impersonation / rogue device joins** | Signed enrollment + firmware attestation (node proves genuineness before joining) |
| **Eavesdropping** | DTLS in transit; derived-state-only payload is low-value even if captured |
| **Session tampering** | Hash-chained session ledger, consensus-checked by replica |
| **Coordinator loss / compromise** | Redundant ledger on every node; elected rotation; any node re-establishes the session |
| **Data lingering after exit** | Automatic erasure on participant exit / session end |
| **Forced participation** | Per-session consent tokens; leave is always a valid move (trauma-safe) |

---

## 5. Key flows

**Enrollment (one-time / per-session):**
1. Out-of-band session code (facilitator-issued) + device attestation.
2. Node proves it is genuine hardware via signed attestation.
3. Node receives a per-session consent token (revocable; scoped to derived-state share).
4. Node joins the authenticated mesh. No join without (code + attestation + token).

**Session run (steady state):**
1. Each NE runs its model locally, computes its entrainment state.
2. NE publishes only its derived state to the mesh (multicast) + timestamps on the
   shared clock.
3. SC aggregates derived states into the session ledger, syncs the entrainment clock
   (the "world breathing" cue timing).
4. Facilitator node (if present) reads the consented aggregate — never raw data.
5. Ledger is replicated to replica nodes for redundancy.

**Failure / redundancy:**
- **Coordinator lost:** replica NEs detect liveness loss → re-elect the highest-
  fidelity clock → session continues. Ledger recovered from replicas (no data loss).
- **Node lost:** the group's entrainment state re-converges; the lost node's derived
  state drops out. No raw-data loss vector (nothing raw was shared).
- **Consensus mismatch:** replica hashes compared; most-entropy-of-nodes wins (byzantine
  majority); disputed entries logged, not trusted.

**Erasure:**
- Participant exits → consent token revoked, derived state dropped from the ledger,
  node leaves the mesh, local store retained only per user setting (default: keep).
- Session ends → facilitator revokes all tokens; ledger and derived state erased.

---

## 6. Why this is simple, resilient, redundant, and secure without an FPGA

- **Simple:** one trust boundary (the Nodal Edge), one wire protocol (derived
  state + clock over DTLS), standard components.
- **Resilient:** no single point of failure — coordinator is an elected, rotating
  role; ledger is replicated; any node recovers.
- **Redundant:** session state mirrored on every node; consensus and re-election
  handle loss.
- **Secure:** the real security is the **data-minimization design decision** — raw
  data never leaves a node. Crypto, attestation, consent, and erasure are applied to
  protect a low-value wire payload, which makes them cheap and robust.

**Reserved for FPGA/neuromorphic (NOT the mesh):** sensing/processing (event-camera
breath + on-device neural model — the founder's ICNS background) and optionally the
certified B2B instrument tier for hardware-anchored attestation. The network stays
boring and standard; the exotic hardware belongs in the sensing, not the mesh.

---

## 7. Open questions

1. **Clock discipline** — sub-10ms entrainment sync is achievable with commodity
   silicon; confirm the timing budget from the signal reality (session-level vs live).
2. **Device attestation depth** — full hardware root-of-trust (TPM/secure element) vs
   software attestation; decide by tier (consumer vs certified B2B instrument).
3. **Fabric choice** — ESP-NOW (tight, low-power) vs UDP multicast (open, standard);
   pick by target platform.
4. **Consensus level** — full byzantine consensus vs lightweight liveness-based
   re-election; over-engineering consensus is a real risk for a small same-room mesh.

---

*Working draft. The mesh is deliberately the most boring part of the system; the
product value lives in the model, the narrative, and the sensing.*
