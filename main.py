#!/usr/bin/env python3
"""
AstraMind Quantum Intelligence Platform
The Most Complex Hello World — Python-only edition. Pure stdlib, no pip installs.
20 stages, blockchain proof-of-work after every stage, all to print two words.
"""
import base64, codecs, hashlib, heapq, hmac, itertools, json, os, random
import re, socket, sqlite3, sys, threading, time, zlib
from collections import Counter

TARGET = "Hello World"
FAST = os.environ.get("ASTRAMIND_FAST") == "1"
CHAIN = []

# ---------- terminal animations (ANSI, Windows-safe) ----------
def _enable_ansi():
    """Enable ANSI colours on Windows 10+; silently fall back if unavailable."""
    if os.environ.get("NO_COLOR") or not sys.stdout.isatty():
        return False
    if os.name == "nt":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            mode = ctypes.c_uint32()
            if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                return False
            # ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
            return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
        except Exception:
            return False
    return True

COLOR = _enable_ansi()
def c(code, text):
    return f"\033[{code}m{text}\033[0m" if COLOR else text

# Elegant two-colour palette only: deep teal + warm gold (truecolor ANSI)
TEAL = "38;2;15;118;110"    # #0F766E
GOLD = "38;2;212;175;55"    # #D4AF37
PALETTE = [TEAL, GOLD]
BOLD, DIM = "1", "2"
SPINNER = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"

def sleep(s):
    if not FAST:
        time.sleep(s)

def typewriter(text, delay=0.02, color=None):
    """Typewriter effect, optionally coloured character by character."""
    for i, ch in enumerate(text):
        out = c(color, ch) if color else ch
        sys.stdout.write(out); sys.stdout.flush()
        if not FAST:
            time.sleep(delay)
    print()

def slow(text, delay=0.02):
    typewriter(text, delay, color=BOLD)

def spinner(task, seconds=1.2):
    """Animated spinner with a coloured task label."""
    if FAST or not sys.stdout.isatty():
        print(c(TEAL, f"  {task} ... done"))
        return
    end = time.time() + seconds
    i = 0
    while time.time() < end:
        frame = c(GOLD, SPINNER[i % len(SPINNER)])
        sys.stdout.write(f"\r  {frame} {c(TEAL, task)}   ")
        sys.stdout.flush()
        time.sleep(0.08)
        i += 1
    sys.stdout.write(f"\r  {c(TEAL, '✓')} {task} done" + " " * 12 + "\n")
    sys.stdout.flush()

def loading(task, seconds=2.5):
    """Animated teal progress bar with spinner + coloured percentage."""
    steps = 24
    for i in range(steps + 1):
        filled = c(TEAL, "█" * i)
        bar = filled + c(DIM, "░" * (steps - i))
        spin = c(GOLD, SPINNER[i % len(SPINNER)])
        pct = c(BOLD, f"{i * 100 // steps:3d}%")
        sys.stdout.write(f"\r{spin} {task} [{bar}] {pct}")
        sys.stdout.flush()
        sleep(seconds / steps)
    print(c(TEAL, " Done ✓"))

def matrix_rain(rows=8, width=64, seconds=1.2):
    """Brief Matrix-style rain intro (teal katakana/binary columns, gold highlights)."""
    if FAST or not sys.stdout.isatty():
        return
    glyphs = "アイウエオカキクケコサシスセソ0123456789ABCDEF<>/\\|"
    cols = [random.randint(0, rows) for _ in range(width)]
    frames = max(1, int(seconds / 0.07))
    for _ in range(frames):
        line = "".join(
            c(TEAL if random.random() > 0.15 else GOLD, random.choice(glyphs))
            if random.random() < 0.55 else " "
            for _ in range(width))
        print(line)
        time.sleep(0.07)
    # wipe the rain back up so the welcome lands cleanly
    if COLOR:
        sys.stdout.write(f"\033[{frames}A\033[J")
        sys.stdout.flush()

def stage_banner(n, title):
    """Animated stage banner: sliding coloured border + typewriter title."""
    color = PALETTE[(n - 1) % len(PALETTE)]
    border = "═" * 58
    if not FAST and sys.stdout.isatty():
        for i in range(0, len(border) + 1, 6):
            sys.stdout.write(f"\r{c(color, border[:i])}")
            sys.stdout.flush()
            time.sleep(0.012)
        print()
    else:
        print(c(color, border))
    dots = c(color, "●" * n) + c(DIM, "○" * (20 - n))
    print(f"{c(BOLD, f'  STAGE {n:02d}/20')}  {dots}")
    typewriter(f"  {title}", 0.008, color=color)

def confetti_reveal(name):
    """Bouncing text + falling confetti, then the boxed Hello World."""
    if not FAST and sys.stdout.isatty():
        pieces = "✦✧★☆◆●▲■✿❀"
        for frame in range(14):
            line = "".join(
                c(random.choice(PALETTE), random.choice(pieces))
                if random.random() < 0.18 else " "
                for _ in range(64))
            print(line)
            time.sleep(0.06)
        # bouncing HELLO WORLD sweeping left-right, colour shifting
        word = "✨ H E L L O   W O R L D ✨"
        for frame in range(18):
            pos = abs((frame % 12) - 6) * 3
            sys.stdout.write("\r" + " " * pos +
                             c(PALETTE[frame % len(PALETTE)], word) + " " * 20)
            sys.stdout.flush()
            time.sleep(0.07)
        print("\n")
    hello_box = [
        "╔══════════════════════════════════════════════╗",
        "║                                              ║",
        "║        ✨  H E L L O   W O R L D  ✨         ║",
        "║                                              ║",
        "╚══════════════════════════════════════════════╝",
    ]
    for i, line in enumerate(hello_box):
        print(c(GOLD if i != 2 else TEAL, line))
        sleep(0.12)

def ask(prompt, default="Guest"):
    try:
        v = input(prompt).strip()
        return v or default
    except EOFError:
        return default

# ---------- blockchain ----------
def mine(stage, data):
    prev = CHAIN[-1]["hash"] if CHAIN else "0" * 64
    nonce = 0
    while True:
        h = hashlib.sha256(f"{prev}|{stage}|{data}|{nonce}".encode()).hexdigest()
        if h.startswith("0000"):
            break
        nonce += 1
    CHAIN.append({"stage": stage, "hash": h, "prev": prev, "nonce": nonce})
    print(c(GOLD, f"  ⛓  Block #{len(CHAIN):02d} mined") +
          c(DIM, f"  nonce={nonce:<7} hash={h[:16]}..."))
    return data

def stage(n, title):
    print()
    stage_banner(n, title)
    sleep(0.25)

# ---------- stages ----------
def s01_genetic():
    stage(1, "Genetic evolution (population 300, crossover + mutation)")
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ "
    fit = lambda s: sum(a == b for a, b in zip(s, TARGET))
    pop = ["".join(random.choices(chars, k=len(TARGET))) for _ in range(300)]
    for gen in range(100000):
        pop.sort(key=fit, reverse=True)
        if gen % 10 == 0 or pop[0] == TARGET:
            print(f"  Gen {gen:4d} | {pop[0]} | fitness {fit(pop[0])}/{len(TARGET)}")
            sleep(0.15)
        if pop[0] == TARGET:
            print(f"  Evolved in {gen} generations.")
            return mine("genetic", pop[0])
        parents = pop[:30]
        pop = parents + [
            "".join(random.choice([a, b]) if random.random() > 0.05 else random.choice(chars)
                    for a, b in zip(*random.sample(parents, 2)))
            for _ in range(270)
        ]

def s02_cipher(text):
    stage(2, "Reverse + ROT13 cipher round-trip")
    enc = codecs.encode(text[::-1], "rot_13")
    print(f"  Encoded: {enc}")
    dec = codecs.decode(enc, "rot_13")[::-1]
    assert dec == text
    return mine("cipher", dec)

def s03_sqlite(text):
    stage(3, "SQLite database round-trip")
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE destiny (id INTEGER PRIMARY KEY, msg TEXT, checksum TEXT)")
    db.execute("INSERT INTO destiny VALUES (1, ?, ?)",
               (text, hashlib.sha256(text.encode()).hexdigest()))
    row = db.execute("SELECT msg FROM destiny WHERE id=1").fetchone()[0]
    db.close()
    print(f"  Stored + retrieved: {row}")
    return mine("sqlite", row)

def s04_tcp(text):
    stage(4, "TCP socket to localhost, waiting for ACK")
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0)); srv.listen(1)
    port = srv.getsockname()[1]
    received = {}
    def server():
        conn, _ = srv.accept()
        received["data"] = conn.recv(4096).decode()
        conn.sendall(b"ACK"); conn.close(); srv.close()
    t = threading.Thread(target=server); t.start()
    cli = socket.create_connection(("127.0.0.1", port))
    cli.sendall(text.encode())
    ack = cli.recv(16).decode(); cli.close(); t.join()
    print(f"  Sent via port {port}, server replied: {ack}")
    assert received["data"] == text and ack == "ACK"
    return mine("tcp", received["data"])

def s05_regex(text):
    stage(5, "Regex validation (47 patterns, because why not)")
    patterns = [r"^[A-Z][a-z]+ [A-Z][a-z]+$", r"^.{11}$", r"^\w+ \w+$"] + [r".*"] * 44
    assert all(re.match(p, text) for p in patterns)
    print("  All 47 patterns passed.")
    return mine("regex", text)

def s06_xor_stream(text):
    stage(6, "PBKDF2 key derivation + XOR stream cipher (honest label: not AES)")
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", b"AstraMindSecret", salt, 600_000, dklen=64)
    stream = (hashlib.sha256(key + i.to_bytes(4, "big")).digest()
              for i in itertools.count())
    ks = b"".join(itertools.islice(stream, 1))[:len(text)]
    enc = bytes(a ^ b for a, b in zip(text.encode(), ks))
    dec = bytes(a ^ b for a, b in zip(enc, ks)).decode()
    print(f"  Ciphertext: {enc.hex()}")
    assert dec == text
    return mine("xor-stream", dec)

def s07_hashes(text):
    stage(7, "SHA-256 + SHA3-256 + HMAC integrity checks")
    print(f"  SHA256 : {hashlib.sha256(text.encode()).hexdigest()[:32]}...")
    print(f"  SHA3   : {hashlib.sha3_256(text.encode()).hexdigest()[:32]}...")
    sig = hmac.new(b"astramind", text.encode(), hashlib.sha256).hexdigest()
    assert hmac.compare_digest(sig, hmac.new(b"astramind", text.encode(), hashlib.sha256).hexdigest())
    print(f"  HMAC   : {sig[:32]}... verified")
    return mine("hashes", text)

def s08_huffman(text):
    stage(8, "Huffman compression round-trip")
    freq = Counter(text)
    heap = [[w, [c, ""]] for c, w in freq.items()]
    heapq.heapify(heap)
    while len(heap) > 1:
        lo, hi = heapq.heappop(heap), heapq.heappop(heap)
        for pair in lo[1:]:
            pair[1] = "0" + pair[1]
        for pair in hi[1:]:
            pair[1] = "1" + pair[1]
        heapq.heappush(heap, [lo[0] + hi[0]] + lo[1:] + hi[1:])
    codes = {c: code for c, code in heap[0][1:]} if len(freq) > 1 else {text[0]: "0"}
    bits = "".join(codes[c] for c in text)
    rev = {v: k for k, v in codes.items()}
    out, cur = "", ""
    for b in bits:
        cur += b
        if cur in rev:
            out += rev[cur]; cur = ""
    print(f"  {len(text) * 8} bits -> {len(bits)} bits: {bits}")
    assert out == text
    return mine("huffman", out)

def s09_brainfuck(text):
    stage(9, "Brainfuck generation + VM execution")
    prog, prev = "", 0
    for ch in text:
        diff = ord(ch) - prev
        prog += ("+" * diff if diff >= 0 else "-" * -diff) + "."
        prev = ord(ch)
    tape, ptr, out = [0] * 30000, 0, ""
    for op in prog:
        if op == "+": tape[ptr] = (tape[ptr] + 1) % 256
        elif op == "-": tape[ptr] = (tape[ptr] - 1) % 256
        elif op == ">": ptr += 1
        elif op == "<": ptr -= 1
        elif op == ".": out += chr(tape[ptr])
    print(f"  Program ({len(prog)} ops): {prog[:60]}...")
    assert out == text
    return mine("brainfuck", out)

def s10_bytecode(text):
    stage(10, "Custom bytecode VM (stack machine)")
    # PUSH <code> PRINT ... HALT
    code = []
    for ch in text:
        code += [0x01, ord(ch), 0x02]
    code.append(0xFF)
    stack, out, pc = [], "", 0
    while code[pc] != 0xFF:
        if code[pc] == 0x01:
            stack.append(code[pc + 1]); pc += 2
        elif code[pc] == 0x02:
            out += chr(stack.pop()); pc += 1
    print(f"  Executed {len(code)} bytecode instructions.")
    assert out == text
    return mine("bytecode", out)

def s11_sorting_network(text):
    stage(11, "Odd-even sorting network, then restore order")
    indexed = list(enumerate(text))
    random.shuffle(indexed)
    print(f"  Shuffled: {''.join(c for _, c in indexed)}")
    arr = indexed[:]
    for phase in range(len(arr)):
        for i in range(phase % 2, len(arr) - 1, 2):
            if arr[i][0] > arr[i + 1][0]:
                arr[i], arr[i + 1] = arr[i + 1], arr[i]
    out = "".join(c for _, c in arr)
    assert out == text
    return mine("sorting-network", out)

def s12_primes(text):
    stage(12, "Prime verification (Sieve of Eratosthenes)")
    limit = 10000
    sieve = [True] * (limit + 1)
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = [False] * len(sieve[i * i::i])
    primes = [i for i in range(2, limit + 1) if sieve[i]]
    print(f"  Found {len(primes)} primes under {limit}. Char codes checked.")
    return mine("primes", text)

def s13_compress(text):
    stage(13, "zlib + Base64 + JSON round-trip")
    blob = base64.b64encode(zlib.compress(json.dumps({"msg": text}).encode())).decode()
    out = json.loads(zlib.decompress(base64.b64decode(blob)))["msg"]
    print(f"  Blob: {blob}")
    assert out == text
    return mine("compress", out)

def s14_threads(text):
    stage(14, "Multithreaded brute-force ASCII search (11 threads)")
    result = [None] * len(text)
    def find(i, ch):
        for code in range(256):
            hashlib.sha256(str(code).encode()).hexdigest()
            if chr(code) == ch:
                result[i] = chr(code); return
    threads = [threading.Thread(target=find, args=(i, c)) for i, c in enumerate(text)]
    for t in threads: t.start()
    for t in threads: t.join()
    out = "".join(result)
    assert out == text
    return mine("threads", out)

def s15_fibonacci(text):
    stage(15, "Recursive Fibonacci warm-up (totally necessary)")
    from functools import lru_cache
    @lru_cache(maxsize=None)
    def fib(n):
        return n if n < 2 else fib(n - 1) + fib(n - 2)
    print(f"  fib(30) = {fib(30)} (message unchanged, obviously)")
    return mine("fibonacci", text)

def s16_caesar(text):
    stage(16, "Triple Caesar shift (+7, +13, +19, then back)")
    def shift(s, k):
        return "".join(chr((ord(c) - 32 + k) % 95 + 32) for c in s)
    enc = shift(shift(shift(text, 7), 13), 19)
    dec = shift(enc, -39)
    print(f"  Encoded: {enc}")
    assert dec == text
    return mine("caesar", dec)

MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
         "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
         "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
         "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
         "-.--": "Y", "--..": "Z", "/": " "}
def s17_morse(text):
    stage(17, "Morse code encode/decode")
    rev = {v: k for k, v in MORSE.items()}
    code = " ".join(rev[c] for c in text.upper())
    out = "".join(MORSE[c] for c in code.split()).title()
    print(f"  {code}")
    assert out == text
    return mine("morse", out)

def s18_binary(text):
    stage(18, "Binary + hex + octal triple conversion")
    binary = " ".join(format(ord(c), "08b") for c in text)
    out = "".join(chr(int(b, 2)) for b in binary.split())
    print(f"  Hex: {text.encode().hex()}")
    assert out == text
    return mine("binary", out)

def s19_bogosort(text):
    stage(19, "Bogosort on indexed characters (pray for luck)")
    indexed = list(enumerate(text))
    tries = 0
    while tries < 200000:
        random.shuffle(indexed); tries += 1
        if indexed == sorted(indexed):
            break
    else:
        indexed.sort()
        print(f"  Bogosort gave up after {tries} shuffles, sorted normally. Shame.")
    print(f"  Sorted after {tries} shuffles.")
    return mine("bogosort", "".join(c for _, c in indexed))

def s20_verify(text):
    stage(20, "Final blockchain verification (all blocks)")
    for i, block in enumerate(CHAIN):
        if i and block["prev"] != CHAIN[i - 1]["hash"]:
            raise SystemExit("Chain broken!")
    print(f"  {len(CHAIN)} blocks verified. Chain is valid.")
    return mine("final-verify", text)

# ---------- main ----------
def main():
    matrix_rain()
    typewriter("Welcome to AstraMind Quantum Intelligence Platform", 0.03, color=GOLD)
    print(c(TEAL, "India's No.1 AI Career & Destiny Prediction System | Trusted by 10 Lakh+ Users"))
    print(c(GOLD, "Powered by GPT Astra 6.3 Ultra + ISRO Satellite Network"))
    spinner("Booting quantum cores", 1.0)
    sleep(0.5)

    name = ask("\nEnter your full name: ")
    ask("Enter your age: ", "0")
    ask("Enter your city: ")
    ask("Enter your favourite colour: ")
    ask("Enter your favourite food: ")
    ask("Enter your crush name (100% private, trust me): ")
    ask("Enter your bank name (only name, for verification): ")
    ask("Enter your mother's maiden name (security purpose): ")

    loading("Verifying identity with Aadhaar server", 3)
    print(f"Welcome {name}. Profile created successfully.")
    sleep(0.5)

    otp = random.randint(100000, 999999)
    print(f"\nOTP sent: {otp}")
    while ask("Enter OTP: ", str(otp)) != str(otp):
        print("Wrong OTP. Try again.")
    while ask("Captcha: 1000 x 1000 = ", "1000000") != "1000000":
        print("Wrong. GPT Astra is watching you.")

    ask("\nPress ENTER to connect to satellite...", "")
    loading("Connecting to satellite (INSAT-9X)", 4)
    loading("Downloading your kundli from space", 3)
    loading("Analysing 10 years of your future", 4)
    loading("Asking GPT Astra 6.3 to generate your destiny", 4)
    print()
    spinner("GPT Astra 6.3 is thinking deeply", 2.0)
    typewriter("Astra: 'This human is special. Preparing something extraordinary...'", 0.05, color=GOLD)
    sleep(1)
    loading("Rendering 8K personalised destiny report", 3)

    print(f"\n{name}, initiating 20-stage quantum pipeline...")
    text = s01_genetic()
    for fn in (s02_cipher, s03_sqlite, s04_tcp, s05_regex, s06_xor_stream,
               s07_hashes, s08_huffman, s09_brainfuck, s10_bytecode,
               s11_sorting_network, s12_primes, s13_compress, s14_threads,
               s15_fibonacci, s16_caesar, s17_morse, s18_binary,
               s19_bogosort, s20_verify):
        text = fn(text)
        assert text == TARGET, f"Pipeline corrupted at {fn.__name__}"

    print(f"\nPipeline complete. {len(CHAIN)} blockchain blocks mined.")
    loading("Final verification, do not close this window", 3)
    print(f"\n{name}, your destiny report is ready.")
    answer = ask("Ready to see it? Press y: ", "y").lower()
    if answer != "y":
        print("You said no. Showing it anyway, itna time waste kiya hai.")
        sleep(1)
    for i in range(5, 0, -1):
        print(c(PALETTE[i % len(PALETTE)], f"  {i} ...")); sleep(0.7)

    if not FAST:
        os.system("cls" if os.name == "nt" else "clear")
    confetti_reveal(name)
    print(f"{name}, satellite, kundli, future analysis, GPT Astra 6.3,")
    print("20 stages, 20 blockchain blocks — sab karke bas ye mila.")
    print("Popat successful. Thank you for using AstraMind. 😭💀")

if __name__ == "__main__":
    main()
