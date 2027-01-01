"""Lồng tiếng: đọc script.json -> build/vo/*.wav + build/timeline.json (mốc thời gian từng câu, từng từ)."""
import asyncio, json, os, subprocess, pathlib
import certifi
if os.environ.get("SSL_CERT_FILE"):
    certifi.where = lambda: os.environ["SSL_CERT_FILE"]
import edge_tts

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "build" / "vo"; OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
# speed<1: hạ cả cao độ lẫn âm sắc (giọng dày, già hơn)
VOICES = {
    "nar":   dict(voice="vi-VN-HoaiMyNeural",  rate="-6%",  pitch="-4Hz",  speed=1.0,  af=""),
    "chief": dict(voice="vi-VN-NamMinhNeural", rate="-4%",  pitch="-10Hz", speed=0.885, af="tremolo=f=5.2:d=0.10,"),
    "pre":   dict(voice="vi-VN-NamMinhNeural", rate="-6%",  pitch="+2Hz",  speed=1.0,  af=""),
}
COMMON = "highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=8:release=140:makeup=2,equalizer=f=3000:t=q:w=1:g=1.5"
ECHO = ",aecho=0.8:0.7:90|210|380:0.32|0.22|0.14"

async def synth(line, sem):
    v = VOICES[line["who"]]; mp3 = OUT / f"{line['id']}.mp3"; meta = OUT / f"{line['id']}.json"
    key = json.dumps([line["text"], v["voice"], v["rate"], v["pitch"]], ensure_ascii=False)
    if not (mp3.exists() and meta.exists() and json.loads(meta.read_text())["key"] == key):
        async with sem:
            for attempt in range(4):
                try:
                    c = edge_tts.Communicate(line["text"], v["voice"], rate=v["rate"], pitch=v["pitch"],
                                             boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY"))
                    words, buf = [], b""
                    async for ch in c.stream():
                        if ch["type"] == "audio": buf += ch["data"]
                        else: words.append([ch["offset"]/1e7, (ch["offset"]+ch["duration"])/1e7, ch["text"]])
                    mp3.write_bytes(buf); meta.write_text(json.dumps({"key": key, "words": words}, ensure_ascii=False)); break
                except Exception as e:
                    if attempt == 3: raise
                    await asyncio.sleep(2 + 2*attempt)
    words = json.loads(meta.read_text())["words"]
    s = v["speed"]; wav = OUT / f"{line['id']}.wav"
    lead = max(0, words[0][0] - 0.05); end = words[-1][1] + 0.18
    af = f"atrim={lead}:{end},asetpts=PTS-STARTPTS,aresample={SR}," + (f"asetrate={int(SR*s)},aresample={SR}," if s != 1 else "") + v["af"] + COMMON
    dur = (end - lead) / s
    if line.get("fx") == "echo": af += f",apad=pad_dur=1.2" + ECHO
    subprocess.run(["ffmpeg","-v","error","-y","-i",mp3,"-af",af,"-ac","1","-ar",str(SR),wav], check=True)
    return dict(line, dur=dur, words=[[(a-lead)/s, (b-lead)/s, w] for a, b, w in words])

async def main():
    sc = json.loads((ROOT/"script.json").read_text()); sem = asyncio.Semaphore(3)
    lines = await asyncio.gather(*[synth(l, sem) for l in sc["lines"]])
    t = 1.2
    for l in lines:
        l["start"] = round(t, 3); l["dur"] = round(l["dur"], 3); t += l["dur"] + l["gap"]
    (ROOT/"build"/"timeline.json").write_text(json.dumps({"title": sc["title"], "total": round(t, 3), "lines": lines}, ensure_ascii=False, indent=1))
    for l in lines: print(f"{l['start']:7.2f} {l['dur']:5.2f} {l['shot']:13s} {l['who']:5s} {l['text'][:60]}")
    print("TOTAL", round(t, 2))
asyncio.run(main())
