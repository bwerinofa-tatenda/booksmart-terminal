# Is the free Oracle VPS sufficient for BookSmart?

Date: 2026-08-27. Question asked by the operator: can the free Oracle VPS host this project?

## Verdict

**No, not the current three-product stack.** CPU is the binding constraint and it misses by
roughly a factor of four. Everything else about the free tier would fit: memory, storage, egress,
and CPU architecture are all comfortably inside the limits.

The gap is not marginal, so no amount of tuning closes it. Dropping to a single product narrows it
but still does not fit.

## What the free tier gives you today

Oracle **halved the Always Free Ampere allowance on 2026-06-15**, from 4 OCPU / 24 GB to
2 OCPU / 12 GB, with no announcement. Oracle terminated instances above the new limit on
2026-08-18, so the cut is fully enforced as of today. Any guide written before mid-2026 quotes
the old numbers.

| Resource | Always Free allowance | Evidence |
| --- | --- | --- |
| Ampere A1 compute | 1,500 OCPU-hours and 9,000 GB-hours per month, that is **2 OCPU and 12 GB total** across all instances | Oracle docs, fetched 2026-08-27 |
| AMD micro compute | 2 x `VM.Standard.E2.1.Micro`, 1/8 OCPU and 1 GB each | Oracle docs |
| Block volume | **200 GB total**, boot volumes included; minimum boot volume 47 GB per instance | Oracle docs |
| Outbound transfer | 10 TB per month | Oracle docs |
| Region | Always Free resources are **home-region only**; volumes elsewhere are billed at normal rates | Oracle docs |
| Idle reclamation | Reclaimed if 95th-percentile CPU, network and memory are all under 20% over 7 days | Oracle docs |

An A1 OCPU is one physical Ampere Altra core. There is no SMT, so 2 OCPU means two cores, not two
hyperthreads.

## What this stack actually uses

Measured on the operator's host on 2026-08-27, `docker stats` averaged over 7 samples with the full
production stack running. The host is an i7-11370H, 4 physical cores and 8 threads, 15.7 GB RAM.

| Container | Avg CPU | Peak CPU | Memory |
| --- | --- | --- | --- |
| booksmart-es | 102.1% | 104.3% | 842 MB |
| booksmart-nq | 99.5% | 106.2% | 766 MB |
| booksmart (GC) | 95.4% | 114.0% | 901 MB |
| timescaledb | 61.7% | 96.4% | 2,933 MB |
| rithmic-bridge | 28.4% | 41.2% | 78 MB |
| nats | 14.2% | 17.6% | 18 MB |
| caddy | 3.4% | 7.0% | 12 MB |
| watchdog | 0.1% | 0.7% | 107 MB |
| **Total** | **404.8%** | | **~5.6 GB** |

`docker stats` reports CPU as a percentage of one core, so 404.8% means the stack consumes about
**4.05 full cores of an 11th-generation Intel laptop CPU, continuously**.

## Where the gap is

**CPU, and only CPU.**

The floor is easy to state and needs no benchmark: 4.05 cores are needed and 2 are available. Even
at core-for-core parity that is a 2x shortfall.

Parity does not hold. The Ampere Altra scores about **807 on Geekbench 5 single-core**, which the
reviewer who measured it describes as comparable to a 6th or 7th generation Intel chip. The
measurement host is an 11th-generation Tiger Lake part running at 3.3 GHz base and boosting to
4.8 GHz. A realistic per-core ratio is close to 2:1 against Ampere, which puts the effective
shortfall near **3.5x to 4x**. (Labelled *estimate*: the 807 figure is published and cited, the
ratio is inferred rather than measured on both parts.)

**The shape of the load makes this worse than the ratio suggests.** Each of the three product
processes independently sits near 100% of a core. That is not a batch workload you can queue and
let run long: it is three real-time event loops consuming a live tape. A process that falls behind
the tape does not run slower, it falls behind and stays behind.

**A single-product deployment still does not fit.** GC alone would need roughly 95% for the product
process, plus its share of TimescaleDB, the bridge and NATS: about 1.3 Tiger Lake cores, or
2.5 to 2.7 Ampere cores. That is over the 2 OCPU ceiling before any headroom.

## What would fit

None of these is the blocker, recorded so the assessment is not re-derived later.

**Memory.** 5.6 GB in use against a 12 GB allowance. TimescaleDB's 2.9 GB is mostly shared buffers
and page cache, which shrink on a smaller host at some cost to query latency. Comfortable.

**Storage.** `pgdata` is 21.7 GB today and the database reports 21 GB. It is not at steady state:
`bbo_quotes` has 90-day retention and only about 50 days of data, and `trades` has 730-day
retention against 76 days of data. Projecting current per-day rates forward to each table's own
retention window, with the existing compression policies already reflected in the measured sizes:

| Hypertable | Current | Days of data | Retention | Projected steady state |
| --- | --- | --- | --- | --- |
| bbo_quotes | 13.7 GB | 50 | 90 d | ~24.7 GB |
| trades | 2,444 MB | 76 | 730 d | ~22.9 GB |
| heatmap_columns | 1,314 MB | 3.75 | 7 d | ~2.5 GB |
| options_strike_data | 2,006 MB | 84 | 90 d | ~2.1 GB |
| options_trades | 170 MB | 73 | 730 d | ~1.7 GB |
| delta_metrics | 767 MB | 77 | 120 d | ~1.2 GB |
| system_metrics | 751 MB | 91 | 90 d | ~0.75 GB (at steady state) |
| Others | ~0.2 GB | | | ~0.3 GB |
| **Total** | **~21 GB** | | | **~56 GB** |

Call it 70 GB with WAL, index bloat and logs, reached in about two years because `trades` has the
longest retention. Usable free-tier space is 200 GB minus a 47 GB boot volume, so about 153 GB.
Storage fits, with room, and would not need a retention change.

**Egress.** 10 TB per month. Actual outbound traffic is Telegram messages, dashboard sessions and
LLM API calls, which is negligible at this scale. The Rithmic market data feed is inbound, and
ingress is not billed.

**CPU architecture.** Ampere is aarch64, so every image has to be rebuilt, but nothing blocks that.
Verified with `docker manifest inspect` on 2026-08-27, every base image in the stack publishes
`linux/arm64`: `python:3.11-slim`, `timescale/timescaledb:2.26.1-pg16`, `nats:2-alpine`,
`caddy:2.11.4`, and `mcr.microsoft.com/dotnet/runtime:8.0`. The Rithmic bridge is pure managed
.NET 8; its only package references are `Google.Protobuf`, `Grpc.Tools`, `MessagePack`,
`NATS.Net` and `Serilog`, with no native dependency to port.

## Secondary constraints worth knowing before choosing OCI at all

- **Home region is locked at signup.** Always Free compute and block volumes exist only in the
  tenancy's home region, and it is awkward to change afterwards. This interacts with feed latency:
  `RithmicConfig.cs` defaults the gateway to `rprotocol-za.rithmic.com`, so the region choice and
  the gateway choice have to be made together, not separately.
- **A1 capacity is frequently unavailable.** "Out of host capacity" on Ampere is a well-documented
  and persistent problem, worse in single-availability-domain regions. Provisioning can take days
  of retries.
- **Idle reclamation is not a risk here.** This stack runs far above the 20% thresholds.
- **Builds compete with the live stack.** `deploy.ps1` builds on the host: pip install with
  build-essential, `dotnet publish`, and `npm run build`. On two cores that build runs alongside
  three saturated event loops.

## Sizing that would work

| Option | Spec | Approximate cost | Notes |
| --- | --- | --- | --- |
| **Hetzner CAX41 (ARM)** | 16 Ampere Altra vCPU / 32 GB / 320 GB SSD | ~EUR 31.49/mo | Same core type as OCI A1, roughly a third the price for twice the cores. Real headroom over the ~7 to 8 Ampere cores the stack needs, and 320 GB covers the projected 70 GB. |
| Hetzner CAX31 (ARM) | 8 Ampere Altra vCPU / 16 GB / 160 GB SSD | ~EUR 15.99/mo | Sits exactly on the estimated requirement, so it works only if the per-core estimate is right. Measure before committing. |
| Hetzner CCX23 (x86) | 4 dedicated AMD cores / 16 GB / 160 GB NVMe | ~EUR 24.49/mo | Keeps the existing amd64 images, so no rebuild, and per-core performance closest to the current host. |
| OCI A1 Flex, paid | 8 OCPU / 24 GB | ~$85/mo compute | $0.01/OCPU-hr + $0.0015/GB-hr, block volume billed separately. Same silicon as the Hetzner ARM rows at several times the price. |

**On ARM specifically.** ARM is not the problem and the port is not the problem. Every base image
publishes `linux/arm64` and the bridge has no native dependency, as verified above. The problem is
that Oracle's free ARM allocation is 2 Ampere cores, and this stack needs about 7 to 8 of them.
Paid ARM is a good fit for this workload; it is just much cheaper somewhere other than OCI.

Worth noting for context: the old 4 OCPU / 24 GB free allowance, which most guides still quote,
would have carried a **single product** comfortably (GC alone needs about 2.5 to 2.7 Ampere cores)
but would still have been short of the full three-product stack. The June 2026 halving took even
the single-product option off the table.

Between the two shortlisted rows: CAX41 is the better buy if the ARM rebuild is acceptable, because
it buys headroom rather than a fit against an estimate. CCX23 is the lower-risk one, because it
needs no rebuild and its per-core performance is in the same class as the host these numbers were
measured on. Both are EU-hosted, so latency to the `rprotocol-za` gateway needs checking either
way.

## Caveats on the measurement

- The CPU figure is a 7-sample snapshot over a few minutes on one day, not a full-session profile.
  Load varies between RTH and overnight. A full-session profile would tighten the number, and it is
  cheap to run if the decision turns on the margin. At a 4x gap it does not.
- The host runs Docker Desktop on WSL2, which carries virtualization overhead a native Linux host
  would not. This biases the measurement high by some unmeasured amount, but not by the factor
  needed to change the verdict.
- The steady-state storage projection assumes tape volume and retention policies stay as they are.

## Sources

- Oracle, Always Free Resources: <https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm>
- Oracle, Always Free resource reference: <https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm>
- InfoQ, Oracle quietly halves free tier Ampere A1 limits: <https://www.infoq.com/news/2026/07/oracle-cloud-free-tier-limits/>
- TerminalBytes, Oracle free tier 2026 changes: <https://terminalbytes.com/oracle-cloud-free-tier-changes-2026/>
- Jeff Geerling, Testing a 96-core Ampere Altra developer platform: <https://www.jeffgeerling.com/blog/2023/testing-96-core-ampere-altra-developer-platform/>
- Oracle, Ampere A1 compute pricing: <https://www.oracle.com/cloud/compute/arm/>
- Hetzner CCX23 listing: <https://www.whtop.com/plans/hetzner.com/128291>
- Hetzner ARM (CAX) pricing: <https://sparecores.com/server/hcloud/cax41>
