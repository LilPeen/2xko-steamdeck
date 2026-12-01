# 2XKO on Steam Deck

Play Riot's free-to-play fighter **2XKO** on a Steam Deck under SteamOS. No Windows needed. You get one **2XKO** tile in your Steam library that starts the Riot Client straight into the game.

> **Unofficial.** Riot doesn't support Linux or the Steam Deck. This works today because a community Proton build patches the Riot Client. A Riot update can break it at any time, and you play on your own account at your own risk. It is not affiliated with Riot Games.

## Setup (about 20 minutes, mostly downloading)

1. Press the **Steam** button → **Power** → **Switch to Desktop**.
2. Open **Firefox** and go to **2xko.riotgames.com**. Press **Play for free**, sign in, and download **Install 2XKO.exe**. Leave it in Downloads.
3. Open **Konsole** and paste this (paste in Konsole is **Ctrl+Shift+V**):

   ```bash
   bash <(curl -fsSL https://raw.githubusercontent.com/LilPeen/2xko-steamdeck/main/setup-2xko.sh)
   ```

4. The script downloads the patched Proton (about 490 MB, checksum verified) and starts the Riot installer:
   - Click **Install** and keep the default location.
   - Sign in to the Riot Client and tick **Stay signed in**.
   - Install **2XKO** from the client and wait until it says **Play**.
   - **Exit** the Riot Client completely: right-click its tray icon → **Exit**.
5. The script adds the **2XKO** tile, sets a 60 fps / 60 Hz profile and restarts Steam.
6. Go back to Game Mode. 2XKO is in your library under **Non-Steam**.

**Artwork:** open the tile, then ⚙ → **Manage** → **Change artwork**. That needs the SteamGridDB Decky plugin, which the [E-Flix Deck Kit](https://github.com/LilPeen/eflix-deck-kit) installs.

## If something sticks

- **The installer sits at "DirectX" forever.** The script stops it after 8 minutes; the game doesn't need it.
- **The Riot window is gone but the script keeps waiting.** Press **Enter** in Konsole and it cleans up the leftover Riot processes.
- **The screen goes dark after the warning screen (handheld).** Hold **STEAM** and tap the touchpad or **R1** a couple of times.
- **The Deck shows up as player 2.** Reorder controllers from the **STEAM** menu.
- **It feels choppy.** The profile caps 2XKO at 60 fps / 60 Hz. Check the in-game graphics settings, and plug in for long sessions.
- **Re-running** is safe. It replaces the tile and keeps your install, in `~/.local/share/Steam/steamapps/compatdata/2xko-steamdeck`.

## Uninstall

1. Delete the 2XKO tile in Steam.
2. Delete `~/.local/share/Steam/steamapps/compatdata/2xko-steamdeck`. That folder holds the Riot Client, the game and your Riot login.
3. Optionally, remove **GE-Proton9-27-LoR2** with the Wine Cellar plugin.

## Credits

- **Patched Proton:** [Maksim-Nikolaev/legends-of-runeterra-linux](https://github.com/Maksim-Nikolaev/legends-of-runeterra-linux) (GE-Proton 9-27 plus Riot Client fixes).
- **The method:** the r/2XKO community guide "2XKO works on Steam Deck".
