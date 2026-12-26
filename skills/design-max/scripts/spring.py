#!/usr/bin/env python3
"""Compile a physical spring into a CSS linear() easing. Zero dependencies.

Usage: python spring.py --duration 0.5 --bounce 0.2 [--name hero]
  duration : perceptual duration in seconds (how fast it feels)
  bounce   : 0 = no overshoot, 0.15 = crisp, 0.3 = playful (max 0.6)
The printed CSS duration is the real settle time: always use it with the curve.
"""
import argparse
import math


def response(t, duration, bounce):
    """Unit step response of a mass-1 spring (position at time t)."""
    w = 2 * math.pi / duration
    z = 1 - bounce
    if z >= 1:
        return 1 - math.exp(-w * t) * (1 + w * t)
    wd = w * math.sqrt(1 - z * z)
    return 1 - math.exp(-z * w * t) * (math.cos(wd * t) + z * w / wd * math.sin(wd * t))


def settle_time(duration, bounce, tolerance=0.002):
    step, last = 0.001, 0.0
    for i in range(1, int(duration * 8 / step)):
        if abs(1 - response(i * step, duration, bounce)) > tolerance:
            last = i * step
    return last + step


def compile_spring(duration, bounce, points=40):
    total = settle_time(duration, bounce)
    values = [response(total * i / points, duration, bounce) for i in range(points + 1)]
    values[0], values[-1] = 0.0, 1.0
    easing = "linear(" + ", ".join(f"{v:.4f}".rstrip("0").rstrip(".") for v in values) + ")"
    return round(total * 1000), easing


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--duration", type=float, default=0.5)
    ap.add_argument("--bounce", type=float, default=0.15)
    ap.add_argument("--name", default="custom")
    a = ap.parse_args()
    if not (0.05 <= a.duration <= 3 and 0 <= a.bounce <= 0.6):
        ap.error("duration must be 0.05..3 and bounce 0..0.6")
    ms, easing = compile_spring(a.duration, a.bounce)
    print(f"--mk-dur-{a.name}: {ms}ms;\n--mk-spring-{a.name}: {easing};")


if __name__ == "__main__":
    main()
