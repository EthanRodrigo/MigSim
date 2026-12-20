import math
import argparse

PAGE = 4096 # page size is 4KiB in x86
MIB = 1024 * 1024

# return the number of dirtied pages during t seconds.
def dirtied_pages(t, rate, wss):
    if t <= 0 or rate <= 0:
        return 0
    return wss * (1 - math.exp((-rate * t) / wss))

def precopy(mem_mib=8192, bw_mbps=1000, dirty_mibs=80, wss_frac=0.25,
            limit_ms=300, max_rounds=30):
    pages = mem_mib * MIB / PAGE
    wss = pages * wss_frac
    bw = bw_mbps * 1e6 / 8            # bytes per second
    rate = dirty_mibs * MIB / PAGE    # pages dirtied per second

    t = 0.0
    sent = 0.0
    to_send = pages                   # round 1 sends all of RAM
    for rnd in range(1, max_rounds + 1):
        round_time = to_send * PAGE / bw
        dirtied = dirtied_pages(round_time, rate, wss)
        t += round_time
        print(rnd, round(to_send, 1), round(dirtied, 1))

        # if the leftover can be sent within limit_ms, do stop-and-copy:
        if ( dirtied * PAGE / bw <= limit_ms / 1000):
            downtime = dirtied * PAGE / bw
            return {"rounds": rnd, "total_s": t + downtime, "downtime_ms": downtime * 1000, "converged": True}
        to_send = dirtied  # otherwise do another round

    downtime = to_send * PAGE / bw
    # if never converged, force a stop-and-copy
    return {"rounds": max_rounds, "total_s": t + downtime, "downtime_ms": downtime * 1000, "converged": False}

def postcopy(mem_mib=8192, bw_mbps=1000, device_mib=2):
    pages = mem_mib * MIB / PAGE
    bw = bw_mbps * 1e6 / 8

    downtime = device_mib * MIB / bw    # only the device state in postcopy
    background_ms = pages * PAGE / bw   # time to send other pages
    return {"rounds": 0, "total_s": downtime + background_ms , "downtime_ms": downtime * 1000, "converged": True}

def compare(mem_mib=8192, bw_mbps=1000, dirty_mibs=80):
    pre = precopy(mem_mib=mem_mib, bw_mbps=bw_mbps, dirty_mibs=dirty_mibs)
    post = postcopy(mem_mib=mem_mib, bw_mbps=bw_mbps)

    print(f"VM {mem_mib:.0f} MiB, link {bw_mbps:.0f} Mbit/s, dirty rate {dirty_mibs:.0f} MiB/s\n")
    print(f"{'strategy':<10}{'total s':>10}{'downtime ms':>14}{'rounds':>8}{'converged':>11}")
    print("-" * 53)
    for name, r in [("precopy", pre), ("postcopy", post)]:
        print(f"{name:<10}{r['total_s']:>10.1f}{r['downtime_ms']:>14.0f}"
              f"{r['rounds']:>8}{str(r['converged']):>11}")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Live VM migration simulator")
    p.add_argument("--mem", type=float, default=8192, help="guest RAM, MiB")
    p.add_argument("--bw", type=int, default=1000, help="bandwidth in Mbit/s")
    p.add_argument("--dirty", type=int, default=80, help="dirty rate in MiB/s")
    args = p.parse_args()
    compare(args.mem, args.bw, args.dirty) 
