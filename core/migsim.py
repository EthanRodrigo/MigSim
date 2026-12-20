import math

PAGE = 4096 # page size is 4KiB in x86
MIB = 1024 * 1024


class Migration:
    def __init__(self, mem_mib=8192, bw_mbps=1000, dirty_mibs=80,
                 wss_frac=0.25, limit_ms=300, max_rounds=30, device_mib=2):
        self.mem_mib = mem_mib
        self.limit_ms = limit_ms
        self.max_rounds = max_rounds
        self.device_mib = device_mib
        self.bw_mbps = bw_mbps
        self.dirty_mibs = dirty_mibs

        self.pages = mem_mib * MIB / PAGE
        self.wss = self.pages * wss_frac
        self.bw = bw_mbps * 1e6 / 8            # bytes per second
        self.rate = dirty_mibs * MIB / PAGE    # pages dirtied per second

    def dirtied_pages(self, t):
        ...
        if t <= 0 or self.rate <= 0:
            return 0
        return self.wss * (1 - math.exp((-self.rate * t) / self.wss))

    def precopy(self):
        t = 0.0
        sent = 0.0
        to_send = self.pages                   # round 1 sends all of RAM
    
        for rnd in range(1, self.max_rounds + 1):
            round_time = to_send * PAGE / self.bw
            dirtied = self.dirtied_pages(round_time)
            t += round_time
            print(rnd, round(to_send, 1), round(dirtied, 1))

            # if the leftover can be sent within limit_ms, do stop-and-copy:
            if ( dirtied * PAGE / self.bw <= self.limit_ms / 1000):
                downtime = dirtied * PAGE / self.bw
                return {"strategy": "precopy", "rounds": rnd, "total_s": t + downtime, "downtime_ms": downtime * 1000, "converged": True}
            to_send = dirtied  # otherwise do another round

        downtime = to_send * PAGE / self.bw
        # if never converged, force a stop-and-copy
        return {"strategy": "precopy", "rounds": self.max_rounds, "total_s": t + downtime, "downtime_ms": downtime * 1000, "converged": False}

    def postcopy(self):
        downtime = self.device_mib * MIB / self.bw    # only the device state in postcopy
        background_ms = self.pages * PAGE / self.bw   # time to send other pages
        return {"strategy": "postcopy", "rounds": 0, "total_s": downtime + background_ms, "downtime_ms": downtime * 1000, "converged": True}

    def compare(self):
        return [self.precopy(), self.postcopy()]
