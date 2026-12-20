import argparse
from .migsim import Migration

def print_table(results, m):
    print(f"VM {m.mem_mib:.0f} MiB, link {m.bw_mbps:.0f} Mbit/s, "
          f"dirty rate {m.dirty_mibs:.0f} MiB/s\n")
    print(f"{'strategy':<10}{'total s':>10}{'downtime ms':>14}{'rounds':>8}{'converged':>11}")
    print("-" * 53)
    for r in results:
        print(f"{r['strategy']:<10}{r['total_s']:>10.1f}{r['downtime_ms']:>14.0f}"
              f"{r['rounds']:>8}{str(r['converged']):>11}")

def main():
    p = argparse.ArgumentParser(description="Live VM migration simulator")
    p.add_argument("--mem", type=float, default=8192, help="guest RAM, MiB")
    p.add_argument("--bw", type=float, default=1000, help="link bandwidth, Mbit/s")
    p.add_argument("--dirty", type=float, default=80, help="guest dirty rate, MiB/s")
    args = p.parse_args()

    m = Migration(mem_mib=args.mem, bw_mbps=args.bw, dirty_mibs=args.dirty)
    print_table(m.compare(), m)

if __name__ == "__main__":
    main()
