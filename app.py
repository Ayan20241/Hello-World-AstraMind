#!/usr/bin/env python3
"""
AstraMind Quantum Intelligence Platform — Streamlit edition.
Most Complex Hello World, web frontend. Same popat, prettier.
Run: streamlit run app.py
"""
import base64, codecs, hashlib, heapq, hmac, itertools, json, os, random
import re, socket, sqlite3, threading, time, zlib
from collections import Counter

import streamlit as st

TARGET = "Hello World"

st.set_page_config(page_title="AstraMind Quantum Intelligence Platform",
                   page_icon="✨", layout="centered")

st.markdown("""
<style>
/* Elegant two-colour palette only: deep teal #0F766E + warm gold #D4AF37 on dark */
.stApp { background: #071312; }
h1, h2, h3, p, label { color: #F5F0E1 !important; }
.title {
  color: #D4AF37; font-size: 2.6rem; font-weight: 800; text-align: center;
  letter-spacing: .02rem;
}
.subtitle { color: #0F766E; text-align: center; font-weight: 600; }
.hello-box {
  border: 2px solid #D4AF37; border-radius: 16px; padding: 2rem;
  text-align: center; font-size: 2.4rem; font-weight: 800; color: #D4AF37;
  background: rgba(15,118,110,0.14); letter-spacing: .35rem;
  animation: pulse 1.2s ease-in-out infinite alternate;
}
@keyframes pulse { from { transform: scale(1); } to { transform: scale(1.04); } }
.stProgress > div > div > div { background-color: #0F766E !important; }
.stButton > button, .stFormSubmitButton > button {
  background-color: #0F766E !important; color: #F5F0E1 !important;
  border: 1px solid #D4AF37 !important; border-radius: 10px;
}
.stAlert { background: rgba(15,118,110,0.14) !important;
  border: 1px solid #D4AF37 !important; color: #F5F0E1 !important; }
a { color: #D4AF37 !important; }
</style>
""", unsafe_allow_html=True)

# ---------- session state ----------
ss = st.session_state
ss.setdefault("step", 0)          # 0 form, 1 otp/captcha, 2 pipeline, 3 reveal
ss.setdefault("otp", random.randint(100000, 999999))
ss.setdefault("name", "Guest")
ss.setdefault("chain", [])

def mine(stage, data):
    prev = ss.chain[-1]["hash"] if ss.chain else "0" * 64
    nonce = 0
    while True:
        h = hashlib.sha256(f"{prev}|{stage}|{data}|{nonce}".encode()).hexdigest()
        if h.startswith("0000"):
            break
        nonce += 1
    ss.chain.append({"stage": stage, "hash": h, "prev": prev, "nonce": nonce})
    return data

def loading(task, seconds=2.0):
    bar = st.progress(0, text=task)
    for i in range(101):
        bar.progress(i, text=f"{task} — {i}%")
        time.sleep(seconds / 100)
    bar.empty()
    st.success(f"✓ {task} done")

# ---------- header ----------
st.markdown('<div class="title">Welcome to AstraMind<br>'
            'Quantum Intelligence Platform</div>', unsafe_allow_html=True)
st.markdown("**India's No.1 AI Career & Destiny Prediction System** | "
            "Trusted by 10 Lakh+ Users  \n"
            "Powered by GPT Astra 6.3 Ultra + ISRO Satellite Network 🛰️")

# ---------- step 0: faltu form ----------
if ss.step == 0:
    with st.form("faltu"):
        st.subheader("📋 Create your quantum profile")
        name = st.text_input("Enter your full name")
        st.number_input("Enter your age", 0, 150, 20)
        st.text_input("Enter your city")
        st.color_picker("Enter your favourite colour", "#0F766E")
        st.text_input("Enter your favourite food")
        st.text_input("Enter your crush name (100% private, trust me)")
        st.text_input("Enter your bank name (only name, for verification)")
        st.text_input("Enter your mother's maiden name (security purpose)")
        if st.form_submit_button("🚀 Verify Identity"):
            ss.name = name.strip() or "Guest"
            ss.step = 1
            st.rerun()

# ---------- step 1: OTP + captcha ----------
elif ss.step == 1:
    loading("Verifying identity with Aadhaar server", 2)
    st.info(f"Welcome {ss.name}. Profile created successfully. "
            f"OTP sent to your device: **{ss.otp}**")
    otp_in = st.text_input("Enter OTP")
    captcha = st.text_input("Captcha: 1000 x 1000 =")
    if st.button("🔐 Verify"):
        if otp_in.strip() != str(ss.otp):
            st.error("Wrong OTP. Try again.")
        elif captcha.strip() != "1000000":
            st.error("Wrong. GPT Astra is watching you.")
        else:
            ss.step = 2
            st.rerun()

# ---------- step 2: pipeline ----------
elif ss.step == 2:
    if st.button("🛰️ Connect to Satellite & Reveal My Destiny"):
        loading("Connecting to satellite (INSAT-9X)", 2.5)
        loading("Downloading your kundli from space", 2)
        loading("Analysing 10 years of your future", 2.5)
        with st.spinner("GPT Astra 6.3 is thinking deeply..."):
            time.sleep(2)
        st.info("Astra: 'This human is special. Preparing something extraordinary...'")
        loading("Rendering 8K personalised destiny report", 2)

        ss.chain = []
        text = TARGET
        progress = st.progress(0, text="20-stage quantum pipeline")
        log = st.empty()
        lines = []

        def stage_done(n, title, result):
            lines.append(f"**Stage {n:02d}/20** — {title}  \n"
                         f"⛓ Block #{len(ss.chain):02d} mined, "
                         f"nonce={ss.chain[-1]['nonce']}, "
                         f"hash={ss.chain[-1]['hash'][:16]}...")
            log.markdown("\n\n".join(lines))
            progress.progress(n / 20, text=f"Stage {n}/20: {title}")
            time.sleep(0.35)
            return result

        # 1 genetic
        chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ "
        fit = lambda s: sum(a == b for a, b in zip(s, TARGET))
        pop = ["".join(random.choices(chars, k=len(TARGET))) for _ in range(300)]
        gen = 0
        while pop[0] != TARGET and gen < 100000:
            pop.sort(key=fit, reverse=True)
            if pop[0] == TARGET:
                break
            parents = pop[:30]
            pop = parents + ["".join(
                random.choice([a, b]) if random.random() > 0.05 else random.choice(chars)
                for a, b in zip(*random.sample(parents, 2))) for _ in range(270)]
            gen += 1
        text = stage_done(1, f"Genetic evolution ({gen} generations)", mine("genetic", TARGET))
        # 2 cipher
        enc = codecs.encode(text[::-1], "rot_13")
        text = stage_done(2, f"Reverse + ROT13 cipher ({enc})",
                          mine("cipher", codecs.decode(enc, "rot_13")[::-1]))
        # 3 sqlite
        db = sqlite3.connect(":memory:")
        db.execute("CREATE TABLE destiny (id INTEGER PRIMARY KEY, msg TEXT)")
        db.execute("INSERT INTO destiny VALUES (1, ?)", (text,))
        row = db.execute("SELECT msg FROM destiny WHERE id=1").fetchone()[0]
        db.close()
        text = stage_done(3, "SQLite database round-trip", mine("sqlite", row))
        # 4 tcp
        srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1)
        port = srv.getsockname()[1]; received = {}
        def server():
            conn, _ = srv.accept()
            received["data"] = conn.recv(4096).decode()
            conn.sendall(b"ACK"); conn.close(); srv.close()
        t = threading.Thread(target=server); t.start()
        cli = socket.create_connection(("127.0.0.1", port))
        cli.sendall(text.encode()); ack = cli.recv(16).decode(); cli.close(); t.join()
        text = stage_done(4, f"TCP socket localhost:{port}, ACK={ack}", mine("tcp", received["data"]))
        # 5 regex
        assert all(re.match(p, text) for p in [r"^[A-Z][a-z]+ [A-Z][a-z]+$", r"^.{11}$"] + [r".*"] * 45)
        text = stage_done(5, "Regex validation (47 patterns)", mine("regex", text))
        # 6 xor stream
        key = hashlib.pbkdf2_hmac("sha256", b"AstraMindSecret", os.urandom(16), 600_000, dklen=64)
        ks = hashlib.sha256(key + (0).to_bytes(4, "big")).digest()[:len(text)]
        dec = bytes(a ^ b for a, b in zip(bytes(a ^ b for a, b in zip(text.encode(), ks)), ks)).decode()
        text = stage_done(6, "PBKDF2 + XOR stream cipher (not AES)", mine("xor-stream", dec))
        # 7 hashes
        sig = hmac.new(b"astramind", text.encode(), hashlib.sha256).hexdigest()
        text = stage_done(7, f"SHA-256 + SHA3 + HMAC ({sig[:16]}...)", mine("hashes", text))
        # 8 huffman
        freq = Counter(text); heap = [[w, [c, ""]] for c, w in freq.items()]
        heapq.heapify(heap)
        while len(heap) > 1:
            lo, hi = heapq.heappop(heap), heapq.heappop(heap)
            for pair in lo[1:]: pair[1] = "0" + pair[1]
            for pair in hi[1:]: pair[1] = "1" + pair[1]
            heapq.heappush(heap, [lo[0] + hi[0]] + lo[1:] + hi[1:])
        codes = {c: code for c, code in heap[0][1:]}
        bits = "".join(codes[c] for c in text)
        rev = {v: k for k, v in codes.items()}; out, cur = "", ""
        for b in bits:
            cur += b
            if cur in rev: out += rev[cur]; cur = ""
        text = stage_done(8, f"Huffman compression ({len(bits)} bits)", mine("huffman", out))
        # 9 brainfuck
        prog, prev = "", 0
        for ch in text:
            diff = ord(ch) - prev
            prog += ("+" * diff if diff >= 0 else "-" * -diff) + "."; prev = ord(ch)
        tape, ptr, out = [0] * 30000, 0, ""
        for op in prog:
            if op == "+": tape[ptr] = (tape[ptr] + 1) % 256
            elif op == "-": tape[ptr] = (tape[ptr] - 1) % 256
            elif op == ".": out += chr(tape[ptr])
        text = stage_done(9, f"Brainfuck VM ({len(prog)} ops)", mine("brainfuck", out))
        # 10 bytecode
        code = []
        for ch in text: code += [0x01, ord(ch), 0x02]
        code.append(0xFF); stack, out, pc = [], "", 0
        while code[pc] != 0xFF:
            if code[pc] == 0x01: stack.append(code[pc + 1]); pc += 2
            else: out += chr(stack.pop()); pc += 1
        text = stage_done(10, f"Custom bytecode VM ({len(code)} instructions)", mine("bytecode", out))
        # 11 sorting network
        arr = list(enumerate(text)); random.shuffle(arr)
        for phase in range(len(arr)):
            for i in range(phase % 2, len(arr) - 1, 2):
                if arr[i][0] > arr[i + 1][0]: arr[i], arr[i + 1] = arr[i + 1], arr[i]
        text = stage_done(11, "Odd-even sorting network", mine("sorting-network", "".join(c for _, c in arr)))
        # 12 primes
        limit = 10000; sieve = [True] * (limit + 1)
        for i in range(2, int(limit ** 0.5) + 1):
            if sieve[i]: sieve[i * i::i] = [False] * len(sieve[i * i::i])
        text = stage_done(12, f"Prime sieve ({sum(sieve[2:])} primes)", mine("primes", text))
        # 13 compress
        blob = base64.b64encode(zlib.compress(json.dumps({"msg": text}).encode())).decode()
        out = json.loads(zlib.decompress(base64.b64decode(blob)))["msg"]
        text = stage_done(13, "zlib + Base64 + JSON round-trip", mine("compress", out))
        # 14 threads
        result = [None] * len(text)
        def find(i, ch):
            for code_ in range(256):
                hashlib.sha256(str(code_).encode()).hexdigest()
                if chr(code_) == ch: result[i] = chr(code_); return
        threads = [threading.Thread(target=find, args=(i, c)) for i, c in enumerate(text)]
        for th in threads: th.start()
        for th in threads: th.join()
        text = stage_done(14, "Multithreaded ASCII brute-force (11 threads)", mine("threads", "".join(result)))
        # 15 fibonacci
        from functools import lru_cache
        @lru_cache(maxsize=None)
        def fib(n): return n if n < 2 else fib(n - 1) + fib(n - 2)
        text = stage_done(15, f"Recursive Fibonacci fib(30)={fib(30)}", mine("fibonacci", text))
        # 16 caesar
        shift = lambda s, k: "".join(chr((ord(c) - 32 + k) % 95 + 32) for c in s)
        text = stage_done(16, "Triple Caesar shift", mine("caesar", shift(shift(shift(shift(text, 7), 13), 19), -39)))
        # 17 morse
        MORSE = {".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
                 "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
                 "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
                 "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
                 "-.--": "Y", "--..": "Z", "/": " "}
        revm = {v: k for k, v in MORSE.items()}
        code_m = " ".join(revm[c] for c in text.upper())
        text = stage_done(17, f"Morse code ({code_m})",
                          mine("morse", "".join(MORSE[c] for c in code_m.split()).title()))
        # 18 binary
        binary = " ".join(format(ord(c), "08b") for c in text)
        text = stage_done(18, f"Binary/hex (hex={text.encode().hex()})",
                          mine("binary", "".join(chr(int(b, 2)) for b in binary.split())))
        # 19 bogosort
        indexed = list(enumerate(text)); tries = 0
        while tries < 200000:
            random.shuffle(indexed); tries += 1
            if indexed == sorted(indexed): break
        else:
            indexed.sort()
        text = stage_done(19, f"Bogosort ({tries} shuffles)", mine("bogosort", "".join(c for _, c in indexed)))
        # 20 verify
        valid = all(ss.chain[i]["prev"] == ss.chain[i - 1]["hash"]
                    for i in range(1, len(ss.chain)))
        text = stage_done(20, f"Blockchain verification ({len(ss.chain)} blocks, valid={valid})",
                          mine("final-verify", text))

        assert text == TARGET
        loading("Final verification, do not close this window", 2)
        ss.step = 3
        st.rerun()

# ---------- step 3: reveal ----------
elif ss.step == 3:
    st.balloons()
    st.markdown(f"### {ss.name}, your destiny report is ready 🎉")
    st.markdown('<div class="hello-box">✨ H E L L O &nbsp; W O R L D ✨</div>',
                unsafe_allow_html=True)
    st.markdown(f"{ss.name}, satellite, kundli, future analysis, GPT Astra 6.3, "
                f"20 stages, {len(ss.chain)} blockchain blocks — sab karke bas ye mila.")
    st.markdown("**Popat successful. Thank you for using AstraMind. 😭💀**")
    if st.button("🔁 Popat someone else"):
        ss.step = 0
        ss.otp = random.randint(100000, 999999)
        ss.chain = []
        st.rerun()
