#!/usr/bin/env python3
"""2XKO on Steam Deck: installs the Riot Client + 2XKO into its own Proton prefix (GE-Proton9-27-LoR2),
then adds one "2XKO" tile to Steam with a 60 fps / 60 Hz profile. Safe to re-run (replaces the old tile).
Run through setup-2xko.sh (it installs the Proton build first)."""
import glob, os, select, shutil, struct, subprocess, sys, threading, time, zlib

H = os.path.expanduser('~')
ST = H + '/.local/share/Steam'
D = H + '/.local/share/2xko-steamdeck'
TOOL = 'GE-Proton9-27-LoR2'
PROTON = ST + '/compatibilitytools.d/%s/proton' % TOOL
NAME = '2XKO'
PFX = ST + '/steamapps/compatdata/2xko-steamdeck'
EXE = PFX + '/pfx/drive_c/Riot Games/Riot Client/RiotClientServices.exe'
ARGS = '--locale=en_US --launch-product=lion --launch-patchline=live'
sys.path.insert(0, D)
from steamvdf import rd, wr, parse, dump, path


def say(m):
    print('\n== ' + m, flush=True)


def running(pat):
    return subprocess.call(['pgrep', '-f', pat], stdout=subprocess.DEVNULL) == 0


def steam_user():
    users = [u for u in glob.glob(ST + '/userdata/*/config/localconfig.vdf') if '/userdata/0/' not in u]
    if not users:
        sys.exit('No Steam user found. Start Steam and sign in once, then run this again.')
    return os.path.dirname(max(users, key=os.path.getmtime))


def dx_watchdog(stop):
    # Riot's bundled DirectX installer sometimes hangs forever under Proton; it isn't needed, so stop it after 8 min.
    seen = None
    while not stop.is_set():
        if running('DirectX_'):
            seen = seen or time.time()
            if time.time() - seen > 480:
                subprocess.call(['pkill', '-f', 'DirectX_'])
                print('(stopped a stuck DirectX installer, that is fine)', flush=True)
                seen = None
        else:
            seen = None
        time.sleep(10)


def wait_riot_closed(env):
    print('Waiting for the Riot Client to close... (if its window is gone but this keeps waiting, press Enter)', flush=True)
    while running('Riot'):
        r, _, _ = select.select([sys.stdin], [], [], 5)
        if r:
            sys.stdin.readline()
            subprocess.call([os.path.dirname(PROTON) + '/files/bin/wineserver', '-k'], env=env)
            time.sleep(3)
            break


def main():
    if not os.path.exists(PROTON):
        sys.exit('%s is missing. Run setup-2xko.sh instead of this file.' % TOOL)
    env = dict(os.environ, STEAM_COMPAT_DATA_PATH=PFX, STEAM_COMPAT_CLIENT_INSTALL_PATH=ST, SteamAppId='0', SteamGameId='0',
               WINEPREFIX=PFX + '/pfx')
    if not os.path.exists(EXE):
        inst = sorted(glob.glob(H + '/Downloads/*[2][Xx][Kk][Oo]*.exe'), key=os.path.getmtime)
        if not inst:
            print('First download the 2XKO installer: open Firefox, go to 2xko.riotgames.com, press "Play for free",')
            print('sign in and download "Install 2XKO.exe" (it lands in Downloads). Then run this again.')
            sys.exit(1)
        say('Step 1/3: Riot installer')
        print('Click INSTALL (keep the default location). Sign in to the Riot Client, tick "Stay signed in",')
        print('install 2XKO from the client and wait until it says PLAY. Then fully EXIT the Riot Client')
        print('(right-click its tray icon > Exit). This window carries on after that.', flush=True)
        os.makedirs(PFX, exist_ok=True)
        stop = threading.Event()
        threading.Thread(target=dx_watchdog, args=(stop,), daemon=True).start()
        subprocess.call([PROTON, 'waitforexitandrun', inst[-1]], env=env)
        wait_riot_closed(env)
        stop.set()
    if not os.path.exists(EXE):
        sys.exit('The Riot Client is not installed yet; run this again.')

    say('Step 2/3: adding the 2XKO tile to Steam (Steam restarts once)')
    subprocess.call(['steam', '-shutdown'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(60):
        if subprocess.call(['pgrep', '-x', 'steam'], stdout=subprocess.DEVNULL):
            break
        time.sleep(1)
    if subprocess.call(['pgrep', '-x', 'steam'], stdout=subprocess.DEVNULL) == 0:
        sys.exit('Steam would not close. Close it and run this again.')
    U = steam_user()
    uid = zlib.crc32(('"%s"' % EXE + NAME).encode()) | 0x80000000
    P = U + '/shortcuts.vdf'
    if os.path.exists(P):
        shutil.copy(P, P + '.bak-2xko')
        d, _ = rd(open(P, 'rb').read(), 0)
    else:
        d = {'shortcuts': {}}
    sc = [s for s in d.get('shortcuts', {}).values() if (s.get('AppName') or s.get('appname')) != NAME]
    sc.append({'appid': struct.unpack('<i', struct.pack('<I', uid))[0], 'AppName': NAME, 'Exe': '"%s"' % EXE,
               'StartDir': '"%s"' % os.path.dirname(EXE), 'icon': '', 'ShortcutPath': '',
               'LaunchOptions': 'STEAM_COMPAT_DATA_PATH="%s" %%command%% %s' % (PFX, ARGS),
               'IsHidden': 0, 'AllowDesktopConfig': 1, 'AllowOverlay': 1, 'OpenVR': 0, 'Devkit': 0, 'DevkitGameID': '',
               'DevkitOverrideAppID': 0, 'LastPlayTime': 0, 'FlatpakAppID': '', 'tags': {'0': 'Fighting'}})
    d['shortcuts'] = {str(i): s for i, s in enumerate(sc)}
    open(P, 'wb').write(wr(d))
    CFG = ST + '/config/config.vdf'
    shutil.copy(CFG, CFG + '.bak-2xko')
    cfg = parse(open(CFG).read())
    steam = path(cfg, 'InstallConfigStore', 'Software', 'Valve', 'Steam')
    path(steam, 'CompatToolMapping')[str(uid)] = {'name': TOOL, 'config': '', 'priority': '250'}
    # per-game performance profile: 60 fps cap, 60 Hz (protobuf fields 2=fps, 10=cap on, 13=refresh, 14=per-game)
    prof = bytes([2 << 3, 60, 10 << 3, 1, 13 << 3, 60, 14 << 3, 1]).hex()
    path(steam, 'Perf', 'GameProfiles', 'App', str(uid), '0')['0'] = prof
    open(CFG, 'w').write(dump(cfg))
    parse(open(CFG).read())

    say('Step 3/3: done. Steam is starting again; "2XKO" is in your library (Non-Steam).')
    subprocess.Popen(['steam', '-silent'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    print('Artwork: in Game Mode open the 2XKO tile > gear > Manage > Change artwork (SteamGridDB plugin).')
    print('Handheld tip: if the screen goes dark after the warning screen, hold STEAM and tap the touchpad or R1 a couple of times.')
    print('If the Deck shows up as player 2, reorder controllers from the STEAM menu.')
    input('\nPress Enter to close...')


if __name__ == '__main__':
    main()
