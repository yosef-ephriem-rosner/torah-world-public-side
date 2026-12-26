#!/usr/bin/env python3
"""python3 scripts/offline/test_firefox.py <firefox program> <library folder> <screenshot folder>
Opens the folder in Firefox from file://, on a machine part that has no network at all (unshare -n), through Firefox's own remote control (Marionette)."""
import base64, json, os, shutil, socket, subprocess, sys, tempfile, time
if '--in' not in sys.argv: sys.exit(subprocess.call(['unshare', '-n', sys.executable, *sys.argv, '--in']))
import fcntl, struct
fcntl.ioctl(socket.socket(), 0x8914, struct.pack('16sh14x', b'lo', 0x1 | 0x40))      # only the inside address 127.0.0.1 is switched on, for the remote control
ff, lib, shots = sys.argv[1:4]; prof = tempfile.mkdtemp(); os.makedirs(shots, exist_ok=True)
p = subprocess.Popen([ff, '--headless', '--marionette', '--no-remote', '--profile', prof], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); n = 0; bad = 0
for _ in range(60):
    try: s = socket.create_connection(('127.0.0.1', 2828), 2); break
    except OSError: time.sleep(.5)
s.settimeout(60); f = s.makefile('rb')
def recv():
    k = b''
    while (c := f.read(1)) != b':': k += c
    return json.loads(f.read(int(k)))
recv()
def cmd(name, **a):
    global n; n += 1; m = json.dumps([0, n, name, a]).encode(); s.sendall(str(len(m)).encode() + b':' + m); r = recv()
    if r[2]: raise RuntimeError(r[2]['message'])
    return r[3]
js = lambda code: cmd('WebDriver:ExecuteScript', script=code, args=[], newSandbox=False, sandbox=None)['value']
def ok(c, m):
    global bad; print('ok  ' if c else 'FAIL', m); bad += not c
def until(code, sec=20):
    t = time.time()
    while time.time() - t < sec:
        if js(code): return True
        time.sleep(.1)
    return False
D = 'const D = window.document, q = s => D.querySelector(s); '
def shot(name): open(os.path.join(shots, name + '.png'), 'wb').write(base64.b64decode(cmd('WebDriver:TakeScreenshot', full=False)['value']))
try:
    cap = cmd('WebDriver:NewSession', capabilities={})['capabilities']; print('Firefox', cap['browserVersion'])
    U = 'file://' + os.path.abspath(lib) + '/index.html'
    for size in ((1366, 900), (500, 900)):
        cmd('WebDriver:SetWindowRect', width=size[0], height=size[1]); t = time.time(); cmd('WebDriver:Navigate', url='about:blank'); cmd('WebDriver:Navigate', url=U + '#/')
        ok(until(D + 'return !!q("#q")'), f'{size[0]}: shelf opens in {int(1000 * (time.time() - t))} ms, seforim: ' + js(D + 'return q("#hint").textContent.split(" ")[0]'))
        for i, sec in (('tanakh-genesis', '3'), ('bavli-berakhot', '14b'), ('halakhah-shulchan-arukh-orach-chayim', '1')):
            if not js(D + f'return !!q("a[href=\'#/book/{i}\']") || (q("#q").value = " ", window.wrappedJSObject ? window.wrappedJSObject.eval("!!WORKS[\'{i}\']") : window.eval("!!WORKS[\'{i}\']"))'): continue
            js(f'window.location.hash = "#/read/{i}/{sec}"'); ok(until(D + f'return D.title && q("#sec") && q("#sec").value === "{sec}" && D.querySelectorAll(".sg").length > 1 && q("#main").textContent.length > 2000'), f'{size[0]}: {i} {sec}, mefarshim: {js(D + "return D.querySelectorAll(`.cm`).length")}'); shot(f'firefox-{size[0]}-{i}')
            js('window.location.hash = "#/"'); until(D + 'return !!q("#q")')
        ok(js(D + 'return D.querySelectorAll(".last a").length') > 0, f'{size[0]}: last place is remembered')
        ok(js(D + 'return D.fonts.check("20px \'Frank Ruhl Libre\'", "א")') is True, f'{size[0]}: letters come from the folder')
        js('window.location.hash = "#/find/tanakh-genesis"'); until(D + 'return !!q("#fq")'); js(D + 'q("#fq").value = "ברא"; q("#ff .go").click()'); ok(until(D + 'return /שניות/.test(q("#fs").textContent)'), f'{size[0]}: search: ' + js(D + 'return q("#fs").textContent'))
        js('window.location.hash = "#/find"'); until(D + 'return !!q("#fc")'); js(D + 'q("#fc").value = "*"; q("#fq").value = "ספק ברכות להקל"; q("#ff .go").click()'); ok(until(D + 'return /שניות/.test(q("#fs").textContent) && D.querySelectorAll("#fr a").length > 5', 40), f'{size[0]}: search over everything: ' + js(D + 'return q("#fs").textContent'))
        for i in ('mishnah-berakhot', 'musar-mesillat-yesharim'):
            js(f'window.location.hash = "#/book/{i}"')
            if not until(D + f'return !!q(".secs a") && q(".secs a").getAttribute("href").includes("{i}/")', 8): continue
            js(D + 'q(".secs a").click()'); ok(until(D + 'return !!q("#sec") && D.querySelectorAll(".sg").length > 0 && q("#txt").textContent.length > 200'), f'{size[0]}: {i} opens'); shot(f'firefox-{size[0]}-{i}')
        js('window.location.hash = "#/find"'); until(D + 'return !!q("#fc")'); js(D + 'q("#fc").value = "Mishnah"; q("#fq").value = "מאימתי קורין"; q("#ff .go").click()'); ok(until(D + 'return /שניות/.test(q("#fs").textContent) && D.querySelectorAll("#fr a").length > 0', 40), f'{size[0]}: search on one shelf: ' + js(D + 'return q("#fs").textContent'))
        js('window.location.hash = "#/"'); until(D + 'return !!q("#q")')
        js(D + 'q("#q").value = String.fromCharCode(1495,1508,1509,32,1495,1497,1497,1501); q("#q").dispatchEvent(new window.Event("input"))')   # Chafetz Chaim: in both sizes
        ok(until(D + 'return !!q("#res a[href^=\'#/author/\']")'), f'{size[0]}: author finder'); js(D + 'q("#res a[href^=\'#/author/\']").click()'); ok(until(D + 'return D.querySelectorAll(".bk a").length > 0 && !q("#q")'), f'{size[0]}: author page lists seforim')
        js('window.location.hash = "#/read/bavli-berakhot/14b"'); ok(until(D + 'return !!q(".shiur.net") && q(".shiur.net").textContent.includes("אינטרנט")'), f'{size[0]}: the shiur notice says that it needs internet')
finally:
    p.terminate(); shutil.rmtree(prof, ignore_errors=True)
print('FAILED' if bad else 'ALL OK'); sys.exit(bool(bad))
