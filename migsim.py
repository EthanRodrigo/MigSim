import math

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

    # if never converged, force a stop-and-copy
    return {"rounds": max_rounds, "converged": False}

def postcopy(mem_mib=8192, bw_mbps=1000, device_mib=2):
    pages = mem_mib * MIB / PAGE
    bw = bw_mbps * 1e6 / 8

    # TODO 1: downtime = time to send the device state (MiB -> bytes, then / bw)
    downtime = device_mib * MIB / bw
    # TODO 2: background = time to send every page once (pages -> bytes, then / bw)
    background_ms = pages * PAGE / bw
    # TODO 3: total = downtime + background
    t = downtime + background_ms
    # TODO 4: return a dict with rounds=0, total_s, downtime_ms, converged=True
    return {"rounds": 0, "total_s": t , "downtime_ms": downtime * 1000, "converged": True}


if __name__ == "__main__":
    print(precopy())
    print(precopy(dirty_mibs=150))
    print(postcopy())
