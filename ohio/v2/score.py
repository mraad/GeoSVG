"""Synthesize a stereo score from the reviewed shot list."""
import json
import subprocess
from pathlib import Path
import numpy as np
from imageio_ffmpeg import get_ffmpeg_exe

direction = json.loads(Path("direction.json").read_text())
shots = direction["shots"]
rate = 48000
length = sum(s["seconds"] for s in shots)
mix = np.zeros((length * rate, 2))

def voice(start, seconds, note, gain, pan, kind):
    part = mix[round(start*rate):round((start+seconds)*rate)]
    t = np.arange(len(part)) / rate
    phase = 2*np.pi*440*2**((note-69)/12)*t
    if kind == "strings":
        phase += .09*np.sin(2*np.pi*4.7*t)
        sound = sum(np.sin(h*phase)/h**1.5 for h in range(1,8))
        sound *= np.minimum(t/.85,1)*(.76+.24*np.cos(2*np.pi*t/seconds))
    elif kind == "pulse":
        sound = np.sin(phase+4*(1-np.exp(-45*t)))+.36*np.sin(2*phase)
        sound *= np.minimum(t/.012,1)*np.exp(-6*t)
    else:
        sound = np.sin(phase)+.41*np.sin(2.002*phase)+.17*np.sin(3.01*phase)*np.exp(-3*t)
        sound *= np.minimum(t/.016,1)*np.exp(-1.45*t)
    sound *= gain*np.clip((seconds-t)/min(seconds*.4,1.5),0,1)
    part += sound[:,None]*np.sqrt([1-pan,pan])

start = 0
for i,shot in enumerate(shots):
    d = shot["seconds"]
    chord = shot["chord"]
    assert len(chord)==4 and all(30<=n<=84 for n in chord)
    for j,n in enumerate(chord):
        for offset,pan in [(-.045,.22),(.045,.78)]:
            voice(start,d+1.3,n+offset,.105-j*.012,pan,"strings")
    beat = d/12
    for b in range(12):
        if i==3 and b>=7:
            break
        if b%3==0 or i==2:
            voice(start+b*beat,.85,chord[0],.48 if b%3==0 else .19,.5,"pulse")
        if b in (0,3,5,8,9) or (i==2 and b%2==0):
            note = chord[[2,1,3,2,1,3][b%6]]
            voice(start+b*beat,3,note+12,.18,.32 if b%2 else .68,"keys")
    start += d
for delay,level in [(.31,.17),(.49,.11),(.71,.07)]:
    k = round(delay*rate)
    mix[k:] += level*mix[:-k,::-1]
mix[-rate*3:] *= np.linspace(1,0,rate*3)[:,None]**1.5
mix *= .80/np.max(np.abs(mix))
if direction.get("narrate"):
    mix *= .22
    start = 0
    subtitles = []
    for i, shot in enumerate(shots, 1):
        text = shot["caption"]
        subprocess.run(["say", "-v", "Samantha", "-r", "165", "-o", f"{i}.aiff"], input=text.encode(), check=True)
        pcm = subprocess.check_output([get_ffmpeg_exe(), "-loglevel", "error", "-i", f"{i}.aiff",
                                       "-ar", str(rate), "-ac", "1", "-f", "f32le", "-"])
        speech = np.frombuffer(pcm, "<f4")
        peak = np.max(np.abs(speech), initial=0)
        if not peak or len(speech) > (shot["seconds"]-1)*rate:
            raise ValueError(f"Check the voice or increase the duration of shot {i}.")
        offset = start*rate + rate//2
        mix[offset:offset+len(speech)] += speech[:,None]*(.72/peak)
        end = start + shot["seconds"]
        subtitles.append(f"{i}\n00:00:{start:02},500 --> 00:00:{end:02},000\n{text}\n\n")
        start = end
    Path("story.srt").write_text("".join(subtitles))
assert np.isfinite(mix).all() and np.max(np.abs(mix[-1]))==0
subprocess.run([get_ffmpeg_exe(),"-loglevel","error","-y","-f","f32le","-ar",str(rate),
                "-ac","2","-i","-","-b:a","192k","score.m4a","-b:a","192k","score.mp3"], input=mix.astype("<f4").tobytes(),check=True)
