#!/usr/bin/env python3
"""Generate and verify TOTP two-factor codes locally (RFC 4226 / RFC 6238).

Your 2FA secret never leaves your machine: no network, no dependencies,
Python standard library only. The secret is read from an environment
variable or a hidden prompt by default, so it does not land in your
shell history.

Built with AI assistance and published under Mohamed's (Dark Soul)
supervision and review -- not hand-written by him.
"""

from __future__ import annotations

import argparse
import base64
import getpass
import hashlib
import hmac
import os
import struct
import sys
import time

ALGORITHMS = {"sha1": hashlib.sha1, "sha256": hashlib.sha256, "sha512": hashlib.sha512}


def decode_secret(secret: str) -> bytes:
    """Decode a Base32 secret, tolerating spaces, dashes and lowercase."""
    cleaned = secret.replace(" ", "").replace("-", "").strip().upper()
    if not cleaned:
        raise ValueError("empty secret")
    cleaned += "=" * (-len(cleaned) % 8)  # restore missing padding
    try:
        return base64.b32decode(cleaned)
    except Exception as exc:  # binascii.Error and friends
        raise ValueError("secret is not valid Base32") from exc


def hotp(secret_bytes: bytes, counter: int, digits: int = 6, algorithm: str = "sha1") -> str:
    """One counter-based code (RFC 4226)."""
    if not 6 <= digits <= 10:
        raise ValueError("digits must be between 6 and 10")
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unknown algorithm: {algorithm}")
    digest = hmac.new(secret_bytes, struct.pack(">Q", counter), ALGORITHMS[algorithm]).digest()
    offset = digest[-1] & 0x0F
    binary = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(binary % (10 ** digits)).zfill(digits)


def totp(secret: str, at: float | None = None, period: int = 30,
         digits: int = 6, algorithm: str = "sha1") -> str:
    """The code for a moment in time (RFC 6238). `at` is Unix seconds."""
    if period <= 0:
        raise ValueError("period must be positive")
    moment = time.time() if at is None else at
    return hotp(decode_secret(secret), int(moment // period), digits, algorithm)


def seconds_remaining(at: float | None = None, period: int = 30) -> int:
    """Seconds until the current code rolls over."""
    moment = time.time() if at is None else at
    return period - int(moment % period)


def verify(secret: str, code: str, at: float | None = None, period: int = 30,
           digits: int = 6, algorithm: str = "sha1", window: int = 1) -> bool:
    """Check a code, allowing `window` steps of clock drift each way."""
    moment = time.time() if at is None else at
    counter = int(moment // period)
    secret_bytes = decode_secret(secret)
    candidate = code.replace(" ", "").strip()
    return any(
        hmac.compare_digest(
            hotp(secret_bytes, counter + step, digits, algorithm), candidate)
        for step in range(-window, window + 1)
    )


def read_secret(args: argparse.Namespace) -> str:
    if args.secret:
        return args.secret
    from_env = os.environ.get("TOTP_SECRET", "").strip()
    if from_env:
        return from_env
    return getpass.getpass("Base32 secret (hidden): ")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate/verify TOTP 2FA codes offline. Secret from "
                    "$TOTP_SECRET or a hidden prompt (safest).")
    parser.add_argument("--secret", help="Base32 secret (visible in shell history -- prefer env/prompt)")
    parser.add_argument("--verify", metavar="CODE", help="verify this code instead of generating one")
    parser.add_argument("--period", type=int, default=30, help="code lifetime in seconds (default 30)")
    parser.add_argument("--digits", type=int, default=6, help="code length 6-10 (default 6)")
    parser.add_argument("--algorithm", choices=sorted(ALGORITHMS), default="sha1")
    parser.add_argument("--at", type=float, help="Unix time to compute for (default: now)")
    parser.add_argument("--lang", choices=["en", "ar"], default="en")
    args = parser.parse_args(argv)
    ar = args.lang == "ar"
    try:
        secret = read_secret(args)
        if args.verify:
            ok = verify(secret, args.verify, at=args.at, period=args.period,
                        digits=args.digits, algorithm=args.algorithm)
            print("الكود صحيح ✅" if ok and ar else "الكود غلط ❌" if ar
                  else "Code is valid ✅" if ok else "Code is NOT valid ❌")
            return 0 if ok else 1
        code = totp(secret, at=args.at, period=args.period,
                    digits=args.digits, algorithm=args.algorithm)
        left = seconds_remaining(at=args.at, period=args.period)
        print(f"{code}  ({'صالح لـ' if ar else 'valid for'} {left}s)")
        return 0
    except ValueError as exc:
        print(f"خطأ: {exc}" if ar else f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
