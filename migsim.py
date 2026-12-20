import math

PAGE = 4096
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
        # TODO 1: how long does this round take? (bytes to send / bw)
        round_time = to_send * PAGE / bw
        # TODO 2: how many pages got dirtied during that time?
        dirtied = dirtied_pages(round_time, rate, wss)
        # TODO 3: update t and sent, then print the round number, time and MiB left
        t += round_time
        print(rnd, round(to_send, 1), round(dirtied, 1))
        # TODO 4: if the leftover can be sent within limit_ms, do stop-and-copy:
        #         downtime = leftover bytes / bw. Return a dict with
        #         total_time, downtime_ms, rounds, converged=True, sent_mib
        if ( dirtied * PAGE / bw <= limit_ms / 1000):
            downtime = dirtied * PAGE / bw
            return {"rounds": rnd, "total_s": t + downtime, "downtime_ms": downtime * 1000, "converged": True}
        # TODO 5: otherwise the leftover becomes the next round's to_send
        to_send = dirtied
    # TODO 6: you only get here if it never converged. Force a stop-and-copy
    #         anyway and return the same dict with converged=False
    return {"rounds": max_rounds, "converged": False}

if __name__ == "__main__":
    print(precopy())
    print(precopy(dirty_mibs=150))
