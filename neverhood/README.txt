THE NEVERHOOD - WEB PORT
========================

This folder IS the game - a normal web folder with index.html in it.
No file in it is 100 MB or larger, so the whole folder can be copied
or uploaded anywhere without hitting size limits.

HOW TO PLAY
-----------
1. Double-click PLAY.bat
2. Your browser opens http://localhost:8000/ - press Start.
3. Keep the server window open while playing.

You can also start it by hand:  python server.py
(Any static server shows the page, but the game needs server.py - see
below.)

HOW THE BIG FILES WORK
----------------------
Two game files are too big for 100 MB limits:
    c.blb  231 MB  ->  c.blb.000, c.blb.001, c.blb.002   (90 MB each)
    t.blb  218 MB  ->  t.blb.000, t.blb.001, t.blb.002   (90 MB each)

They live in data\games\neverhood\ as those pieces. server.py stitches
the pieces back together on the fly while serving, so the game sees
one normal file and you never touch the pieces. Everything else
(index.html, the engine, the other game files) is served as-is.

FILES
-----
index.html, scummvm.*            - the web page / game engine
data\                            - game data and themes
PLAY.bat                         - double-click to launch
server.py                        - the local server run by PLAY.bat
README.txt                       - this file

Do NOT rename or delete the .000/.001/.002 pieces - the game needs
them. If one is missing, startup stops with a clear error instead of
a broken game.

IF YOU COPY TO ANOTHER PC
-------------------------
Copy the WHOLE folder. The target PC needs Python 3 (free, python.org).
Nothing else - no 7-Zip, no installation.

SAVES & SETTINGS
----------------
Stored in your browser (IndexedDB) for localhost:8000, so they survive
restarts. Clearing site data for localhost deletes them.

LEGAL / KEEP IT LOCAL
---------------------
Contains commercial game data - personal, local use only. Do not
upload or host publicly. ScummVM code is GPL; the game files are not
redistributable.
