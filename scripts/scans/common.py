"""Shared settings and helpers for the Vilna Shas page scans (see README at the top of build.py)."""
import json, os, re, subprocess, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'data', 'scans')
UA = 'TorahWorldBot/1.0 (nonprofit)'
SITE = 'https://torah-world.yosefrosner39.workers.dev'
ITEM = 'talmud-bavli-shas-vilna_images'
P = 'Talmud_Bavli_Shas_Vilna_'
# volume key -> (file stem, year, tractates in printed order); tractates not printed in a volume's title are searched for anyway
VOLS = {
 'A01': (P+"A_V01_Berakhot_Seder-Zera'im_1884_images", 1884, ['berakhot']),
 'A02': (P+'A_V02_Shabbat_1883_images', 1883, ['shabbat']),
 'A03': (P+'A_V03_Eruvin_1887_images', 1887, ['eruvin']),
 'A04': (P+'A_V04_Pesahim_Beitzah_1886_images', 1886, ['pesachim', 'beitzah']),
 'A05': (P+'A_V05_Rosh-Hashanah_Yoma_Shekalim_Sukkah_1887_images', 1887, ['rosh-hashanah', 'yoma', 'sukkah']),
 'A06': (P+"A_V06_Megillah_Mo'ed-Katan_Hagigah_Ta'anit_1886_images", 1886, ['megillah', 'moed-katan', 'chagigah', 'taanit']),
 'A07': (P+'A_V07_Yevamot_1883_images', 1883, ['yevamot']),
 'A08': (P+'A_V08_Ketubbot_1887_images', 1887, ['ketubot']),
 'A09': (P+'A_V09_Nedarim_Nazir_1884_images', 1884, ['nedarim', 'nazir']),
 'A10': (P+'A_V10_Gittin_1886_images', 1886, ['gittin']),
 'A11': (P+'A_V11_Kiddushin_Sotah_1884_images', 1884, ['kiddushin', 'sotah']),
 'A12': (P+'A_V12_Bava-Kamma_1882_images', 1882, ['bava-kamma']),
 'A13': (P+'A_V13_Bava-Metziah_1882_images', 1882, ['bava-metzia']),
 'A14': (P+'A_V14_Bava-Batra_1886_images', 1886, ['bava-batra']),
 'A15': (P+"A_V15_Sanhedrin_Shavu'ot_1887_images", 1887, ['sanhedrin', 'shevuot']),
 'A16': (P+"A_V16_Avodah-Zarah_Horayot_'Eduyyot_Makkot_Avot_Masekhtot-Ketanot_1883_images", 1883, ['avodah-zarah', 'horayot', 'makkot']),
 'A17': (P+'A_V17_Zevahim_Menahot_1884_images', 1884, ['zevachim', 'menachot']),
 'A18': (P+'A_V18_Hullin_1885_images', 1885, ['chullin']),
 'A19': (P+"A_V19_Bekhorot_'Arakhin_Temurah_Keritot_Me'ilah_Kinim_Tamid_Middot_1885_images", 1885, ['bekhorot', 'arakhin', 'temurah', 'keritot', 'meilah', 'tamid']),
 'A20': (P+'A_V20_Niddah_Seder-Tohorot_1886_images', 1886, ['niddah']),
}
VOL_OF = {t: v for v, (_, _, ts) in VOLS.items() for t in ts}

def ia_url(stem, suffix): return f'https://archive.org/download/{ITEM}/{urllib.parse.quote(stem + suffix, safe="/'")}'
def page_url(stem, leaf): return f'https://archive.org/details/{ITEM}/{urllib.parse.quote(stem)}/page/n{leaf}/mode/1up'

def fetch(url, path):
    """download with resume and retries"""
    tmp = path + '.part'
    for i in range(12):
        r = subprocess.run(['curl', '-fsSL', '-C', '-', '-A', UA, '--connect-timeout', '30', '--speed-limit', '20000', '--speed-time', '40', '-o', tmp, url])
        if r.returncode == 0: os.replace(tmp, path); return path
        time.sleep(min(60, 3 * (i + 1)))
    raise RuntimeError('download failed: ' + url)

def get_json(url, tries=6):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60) as r: return json.load(r)
        except Exception:
            if i == tries - 1: raise
            time.sleep(2 ** i)

def words(s):
    s = re.sub(r'<[^>]+>', '', s); s = re.sub(r'[\u0591-\u05bd\u05bf-\u05c7]', '', s)
    return [w for w in re.findall(r'[\u05d0-\u05ea]+', s) if len(w) >= 3]
