"""The manual: 16 half-letter pages -> dist/Backswing_Manual.pdf   (needs build/shots from capture.py)"""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), 'course', 'tools']
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as H
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image
from art import *
from course import length
from holes import HOLES
W, HT = 396, 612; M = 30
for n in ('Vera', 'VeraBd', 'VeraIt'): pdfmetrics.registerFont(TTFont(n, n + '.ttf'))
c = canvas.Canvas('dist/Backswing_Manual.pdf', (W, HT)); c.setTitle('Backswing - game manual'); c.setAuthor('Claude'); c.setSubject('Golf for the Atari 2600')
page = [0]
def text(s, x, y, size=8.2, font='Vera', col=INK): c.setFillColor(H(col)); c.setFont(font, size); c.drawString(x, y, s)
def para(s, x, y, w, size=8.2, lead=11.6, font='Vera', col='#22304a', gap=5):
    """paragraph; **bold** words allowed; returns the next y"""
    words = []; bold = False
    for k, part in enumerate(s.split('**')):
        for t in part.split(' ') if part else []: words.append((t, k % 2))
    # glue pieces that were split inside a word (punctuation after bold)
    line = []; lw = 0; sp = pdfmetrics.stringWidth(' ', font, size); f = lambda b: 'VeraBd' if b else font
    def flush():
        nonlocal line, lw, y
        cx = x
        for t, b in line: text(t, cx, y, size, f(b), col); cx += pdfmetrics.stringWidth(t, f(b), size) + (0 if t == '' else sp)
        y -= lead; line = []; lw = 0
    out = []
    for t, b in words:
        if t and t[0] in '.,;:)' and out and len(t) <= 2: out[-1] = (out[-1][0] + t, out[-1][1])
        elif t: out.append((t, b))
    for t, b in out:
        tw = pdfmetrics.stringWidth(t, f(b), size)
        if lw + tw > w and line: flush()
        line.append((t, b)); lw += tw + sp
    if line: flush()
    return y - gap
def bullets(L, x, y, w, **k):
    for s in L: rect(c, x, y + 1.2, 4, 4, GOLD); y = para(s, x + 11, y, w - 11, gap=3.5, **k)
    return y - 2
def head(s, y, x=M, px=2.3, col=INK): pixels(c, s, x, y, px, col, py=px * 1.15); return y - 15
def sub(s, y, x=M): text(s, x, y, 9.6, 'VeraBd', '#1d6c31'); return y - 14
def start(title=None):
    page[0] += 1; rect(c, 0, 0, W, HT, '#ffffff')
    if title:
        n = len(SKY)
        for i, col in enumerate(SKY): rect(c, 0, HT - 50 + 50 * (1 - (i + 1) / n), W, 50 / n + .4, col)
        rect(c, 0, HT - 56, W, 6, ROUGH[2]); pixels(c, title, M, HT - 36, 3.1, '#ffffff', INK, py=3.5)
        rect(c, 0, 0, W, 20, ROUGH[2]); rect(c, 0, 20, W, 3, FAIR[0]); pixels(c, 'BACKSWING', M, 6.5, 1.5, '#cfe8b8'); t = str(page[0]); pixels(c, t, W - M - textw(t, 1.5), 6.5, 1.5, '#ffffff')
    return HT - 80
def end(): c.showPage()
def img(name, x, y, w, crop=None, border=True):
    """screen shot with 4:3 pixels; crop in console pixels; y = bottom; returns the height"""
    i = Image.open(f'build/shots/{name}.png')
    if crop: i = i.crop(crop)
    h = w * (i.size[1] * 5) / (i.size[0] * 9); i = i.resize((i.size[0] * 9, i.size[1] * 5), 0)
    if border: rect(c, x - 2, y - 2, w + 4, h + 4, INK)
    c.drawImage(ImageReader(i), x, y, w, h); return h
def table(rows, x, y, cols, size=7.8, lead=13, headrow=True):
    tw = sum(cols)
    for r, row in enumerate(rows):
        if headrow and r == 0: rect(c, x, y - 3.6, tw, lead, INK)
        elif r % 2 == 0: rect(c, x, y - 3.6, tw, lead, '#e9f4e1')
        cx = x + 5
        for k, t in enumerate(row): text(t, cx, y, size, 'VeraBd' if (r == 0 and headrow) or k == 0 else 'Vera', '#ffffff' if r == 0 and headrow else INK); cx += cols[k]
        y -= lead
    return y - 6
def note(s, x, y, w, title=None):
    L = len(simpleSplit(s.replace('**', ''), 'Vera', 7.8, w - 20)); h = L * 11 + (22 if title else 12); rect(c, x, y - h + 10, w, h, '#fdf3d2'); rect(c, x, y - h + 10, 4, h, GOLD); yy = y - 2
    if title: text(title, x + 12, yy, 8, 'VeraBd', '#8a6400'); yy -= 11.5
    para(s, x + 12, yy, w - 20, 7.8, 11); return y - h

# 1 --- cover ---------------------------------------------------------------
page[0] = 1; scene(c, 0, 0, W, HT, mx=.3, mh=.56, horizon=.5, my=.115, clouds=((.84, .7, .7), (.62, .945, .6), (.1, .955, .45))); logo(c, 30, 498, W - 64)
pixels(c, '18 HOLES OF GOLF', (W - textw('18 HOLES OF GOLF', 3)) / 2, 470, 3, '#ffffff', INK)
rect(c, 0, 0, W, 30, INK); t = 'GAME MANUAL - ATARI 2600 - 1 OR 2 PLAYERS'; pixels(c, t, (W - textw(t, 1.9)) / 2, 10, 1.9, '#ffffff'); end()
# 2 --- welcome -------------------------------------------------------------
y = start('WELCOME'); y = para("Morning mist is lifting off the water at **Tarnwick Links** and the first tee is yours. Eighteen holes are waiting: dog-legs, lakes, an island green, and a long walk home along the shore. Pick a club, read the wind, and make a smooth **backswing**.", M, y, W - 2 * M, 8.8, 12.6)
y -= 2; y = head('QUICK START', y - 8) - 2
for i, s in enumerate(("Plug a joystick into the **left** port. Plug a second one into the **right** port for two players.", "On the title screen, push **left** or **right** for one or two players, and **up** or **down** for 18 holes, the front nine or the back nine. Press **fire**.", "Your caddie has already picked a club. Push **left** or **right** to aim, **up** for a longer club, **down** for a shorter one.",
        "**Hold fire** to draw the club back. **Let go** at the power you want.", "As the club comes down, **press fire again** when the marker reaches the gold block at the left end of the meter.", "Watch it fly.")):
    rect(c, M, y - 5, 16, 16, RED); pixels(c, str(i + 1), M + 5, y - 2, 2.1, '#ffffff'); y = para(s, M + 24, y, W - 2 * M - 24) - 2
img('tee9', (W - 232) / 2, y - 172, 232); y -= 186; text('The ninth tee, with the bay all down the right.', M + 52, y, 7.4, 'VeraIt', '#55637a'); end()
# 3 --- the screen ----------------------------------------------------------
y = start('THE SCREEN'); w = 250; x0 = (W - w) / 2; h = w * .75; yb = y - h; img('appr4', x0, yb, w)
P = lambda px, py: (x0 + px * w / 160, yb + h - py * h / 216)
def call(n, px, py, side, ly):
    a = P(px, py); ex = x0 - 20 if side == 'l' else x0 + w + 20; c.setStrokeColor(H(GOLD)); c.setLineWidth(1.1); c.line(a[0], a[1], ex, ly)
    poly(c, circle(a[0], a[1], 2), GOLD); poly(c, circle(ex, ly, 8.5), RED); pixels(c, str(n), ex - 2.8, ly - 4.6, 1.9, '#ffffff')
call(1, 93, 85, 'r', yb + h - 52); call(2, 77, 132, 'l', yb + 62); call(3, 25, 120, 'l', yb + h - 62); call(4, 105, 120, 'r', yb + h - 92); call(5, 57, 181, 'l', yb + 34); call(6, 104, 181, 'r', yb + 44); call(7, 56, 190, 'l', yb + 12); call(8, 101, 199, 'r', yb + 14)
y = yb - 24
for n, s in enumerate(("**The pin.** The view always looks straight at it, drawn in true perspective.", "**You.** Red shirt for player 1, blue shirt and gold cap for player 2.", "**Water.** Best admired from a distance.", "**Fairway**, mown in stripes. Lighter stripes are the green; sandy yellow is a bunker; everything else is rough.",
        "**Hole and par.**", "**Distance to the pin** in yards (Y), or in feet (F) on the green.", "**Your club** and how far it carries with a full swing.", "**Your lie, and the wind:** the arrow shows where it blows (up is towards the pin), the number how hard, from 0 to 15. On the green this line shows the slope instead.")):
    poly(c, circle(M + 7, y + 2.6, 7.5), RED); pixels(c, str(n + 1), M + 4.4, y - 1.4, 1.7, '#ffffff'); y = para(s, M + 22, y, W - 2 * M - 22, 8, 11.2) - .5
y = para("While you aim, a small white **mark** blinks on the course. It shows where a full swing with this club would come down in still air.", M, y - 2, W - 2 * M, 8, 11.2); end()
# 4 --- setting up ----------------------------------------------------------
y = start('SETTING UP'); iw = 160; h = iw * .75; img('title', M, y - h, iw); img('options', W - M - iw, y - h, iw); y -= h + 16
y = para("The credits turn their own pages. Any push of the left joystick, or GAME SELECT, brings up the options.", M, y, W - 2 * M)
y = table([('ON THE TITLE SCREEN', ''), ('Left / right', '1 player or 2 players'), ('Up / down', '18 holes, front nine or back nine'), ('Fire', 'Tee off')], M, y - 4, (120, W - 2 * M - 120))
y = table([('CONSOLE SWITCH', ''), ('GAME SELECT', '1 or 2 players (title screen)'), ('GAME RESET', 'Back to the title, at any time'), ('LEFT DIFFICULTY', 'Player 1: A = expert, B = friendly'), ('RIGHT DIFFICULTY', 'Player 2: A = expert, B = friendly')], M, y, (120, W - 2 * M - 120))
y = sub('Friendly or expert?', y - 2); y = para("In **B** you may leave out the second press of the button, and the ball flies straight. Time it anyway if you want to bend a shot. In **A** every full shot must be timed: forget the second press and the ball slices badly. Each player has a separate switch, so a beginner and a club champion can share a round.", M, y, W - 2 * M)
y = sub('Two players', y - 2); para("Player 1 uses the left joystick and player 2 the right one. Only the stick of the golfer on screen is live, except that either player may press fire to put away the score card.", M, y, W - 2 * M); end()
# 5 --- clubs ---------------------------------------------------------------
y = start('CLUBS'); y = para("There are thirteen clubs and a putter in the bag. Before each shot the caddie offers the shortest club that reaches the pin from your lie. You do not have to agree.", M, y, W - 2 * M)
y = table([('CLUB', 'CARRY', 'BEST FOR'), ('Driver', '235 yd', 'Tee shots on long holes'), ('3 wood', '215 yd', 'A little less, a little higher'), ('5 wood', '200 yd', 'Second shots on par fives'), ('3 iron', '185 yd', 'Low and long'), ('4 iron', '175 yd', ''), ('5 iron', '165 yd', ''), ('6 iron', '154 yd', 'The middle of the bag'), ('7 iron', '142 yd', ''), ('8 iron', '130 yd', ''), ('9 iron', '118 yd', 'High, and stops quickly'), ('Pitching wedge', '104 yd', ''), ('Gap wedge', '85 yd', ''), ('Sand wedge', '65 yd', 'Bunkers, and short shots over trouble'), ('Putter', '6-96 ft', 'Chosen for you on the green')], M, y - 2, (100, 62, W - 2 * M - 162))
y = para("**Carry** is the distance through the air with a 100% swing in still air. The ball then bounces and rolls on: about 25 yards for a driver on the fairway, next to nothing for a wedge.", M, y, W - 2 * M)
y = sub('Your lie', y - 2); y = bullets(["**Tee, fairway and green:** no loss.", "**Rough:** about a fifth of the distance, and never quite the same twice.", "**Bunker:** about 40% of it. The sand wedge was made for this and loses only a little."], M, y, W - 2 * M)
note("Hold the joystick up or down to run through the clubs. Hold it left or right to keep turning.", M, y - 4, W - 2 * M, 'TIP'); end()
# 6 --- swing ---------------------------------------------------------------
y = start('THE SWING'); names = ['swing_00', 'swing_02', 'swing_03', 'swing_04', 'swing_05', 'swing_top', 'swing_10', 'swing_11']; fw = (W - 2 * M - 7 * 4) / 8
fh = fw * 52 * 5 / (40 * 9)
for i, n in enumerate(names): img(n, M + i * (fw + 4), y - fh + 8, fw, (58, 108, 98, 160), False)
y -= fh + 8; y = para("One button does it all. The golfer follows the meter at the bottom of the screen.", M, y, W - 2 * M)
def meter(y, cur, mark=None, lab=None):
    """the meter as on screen, one console pixel = s points"""
    s = (W - 2 * M) / 128; rect(c, M, y, 128 * s, 9, '#3a4358'); X = lambda p: M + (p - 24) * s
    for a, b in ((36, 44), (48, 64), (68, 88), (92, 112), (116, 136)): rect(c, X(a), y, (b - a) * s, 9, '#e2c93a')
    if mark: rect(c, X(mark), y - 1.5, 2 * s, 12, RED)
    rect(c, X(cur), y - 3, 2.2 * s, 15, INK); rect(c, X(cur) + .8, y - 2.2, 2.2 * s - 1.6, 13.4, '#ffffff')
    for p, t in ((40, '0'), (64, '25'), (88, '50'), (112, '75'), (136, '100%')): text(t, X(p) - 4, y - 12, 6.6, 'Vera', '#55637a')
    return y - 24
y = sub('1  Hold fire: the backswing', y - 2); y = para("The white marker climbs and the club goes back. Each stretch of the meter is a quarter of full power.", M, y, W - 2 * M); y = meter(y - 8, 100)
y = sub('2  Let go: the downswing', y - 4); y = para("A red line stays at the power you chose, and the marker races back. Let go before the club has moved and nothing happens; that is only a waggle.", M, y, W - 2 * M); y = meter(y - 8, 84, 121)
y = sub('3  Press fire again: impact', y - 4); y = para("Press as the marker crosses the **middle of the gold block at the left end**. Too early and the ball hooks to the left. Too late and it slices to the right.", M, y, W - 2 * M); y = meter(y - 8, 39, 121)
note("You can draw back a little past 100%, to about 112%, for extra yards. But an overswing makes every timing error worse.", M, y - 2, W - 2 * M, 'THE RED LINE'); end()
# 7 --- flight --------------------------------------------------------------
y = start('BALL IN THE AIR'); iw = 160; h = iw * .75; img('appr16', M, y - h, iw); img('bunker10', W - M - iw, y - h, iw); y -= h + 16
y = para("The ball flies through three real dimensions. It shrinks into the distance, climbs across the sky, and its **shadow** runs along the ground below it. Watch the shadow, not the ball, to see where it will land.", M, y, W - 2 * M)
y = sub('Timing', y - 2); y = table([('AT IMPACT', 'A FULL DRIVE ENDS UP'), ('Perfect', 'On line'), ('A touch early or late', '10 to 30 yards left or right'), ('Clearly early or late', '35 to 45 yards left or right'), ('Badly early or late', '60 yards or more; find a map')], M, y, (150, W - 2 * M - 150))
y = sub('Wind', y - 2); y = para("The wind is drawn afresh for every hole and holds until you have finished it. Its arrow turns with your view, so read it again before each shot. Here is what it does to a full swing:", M, y, W - 2 * M)
y = table([('WIND', 'DRIVER', '7 IRON', 'SAND WEDGE'), ('15 behind you', '+20 yd', '+10 yd', '+4 yd'), ('15 against you', '-21 yd', '-13 yd', '-4 yd'), ('15 from the side', '20 yd across', '10 yd across', '3 yd across')], M, y, (110, 76, 76, W - 2 * M - 262))
y = sub('Ground', y - 2); para("Bounce and roll depend on where the ball comes down. Fairways run, rough grabs, sand stops the ball dead, and water needs no explanation. Some holes play uphill, some downhill: you can see it in the lie of the land.", M, y, W - 2 * M); end()
# 8 --- putting -------------------------------------------------------------
y = start('PUTTING'); iw = 214; h = iw * .75; img('putt', (W - iw) / 2, y - h, iw); y -= h + 16
y = para("On the green the caddie hands you the putter, and the camera moves in until you can see the cup.", M, y, W - 2 * M)
y = bullets(["**Range.** Push up or down to choose 6, 12, 24, 48 or 96 feet. That is how far a 100% stroke rolls on a level green.", "**Power.** Hold fire and let go. A putt needs no second press.", "**Slope.** The arrow points **downhill** and the number, 0 to 4, says how steep. The ball bends that way, most of all when it is slowing down. Aim to the high side.", "**Pace.** A ball that arrives too fast runs over the hole. Aim to finish a foot or two past."], M, y - 2, W - 2 * M)
y = note("23 feet to go. Take the 24-foot range and hit it at 100%. The slope falls gently to the left and towards you, so aim one or two taps to the right. Uphill putts need more power, downhill ones less.", M, y - 4, W - 2 * M, 'IN THE PICTURE ABOVE') - 8
y = sub('Gimmes', y - 6); para("When a ball stops within about two feet of the cup the tap-in is played for you. It still counts as a stroke.", M, y, W - 2 * M); end()
# 9 --- rules ---------------------------------------------------------------
y = start('RULES'); y = para("Backswing follows the Rules of Golf. The fewest strokes win.", M, y, W - 2 * M)
y = sub('Penalties', y - 2); y = table([('WHAT HAPPENED', 'COST', 'WHERE YOU PLAY NEXT'), ('Water', '+1 stroke', 'The last dry spot on the line of flight'), ('Out of bounds', '+1 stroke', 'The same place again (stroke and distance)'), ('Twelve strokes', '-', 'You pick up, and 12 goes on the card')], M, y, (92, 62, W - 2 * M - 154))
y = sub('Order of play', y - 2); y = para("Player 1 has the honour on the first tee. After that, the winner of the last hole tees off first; after a tie the order stays as it was. Once both balls are in play, the golfer **farther from the hole** goes next.", M, y, W - 2 * M)
y = sub('Scoring', y - 2); y = table([('STROKES', 'CALLED'), ('1 on any hole', 'Hole in one'), ('3 under par', 'Albatross'), ('2 under par', 'Eagle'), ('1 under par', 'Birdie'), ('Level', 'Par'), ('1 over par', 'Bogey'), ('2 over par or more', 'Double bogey')], M, y, (130, W - 2 * M - 130), lead=12)
iw = 124; h = iw * .30; y = sub('The card', y - 2); ii = Image.open('build/shots/score.png') if os.path.exists('build/shots/score.png') else None
y0 = y
if ii: h = img('score', W - M - iw, y - 48, iw, (44, 176, 116, 210))
para("After each hole you see nine holes at a time: par on top, then each player, with the total at the right. Ten, eleven and twelve strokes appear as A, B and C. A lone golfer also sees the running score against par, where E means even. Press fire to walk to the next tee.", M, y, W - 2 * M - (iw + 14 if ii else 0), 8, 11.2); end()
# 10-12 --- the course --------------------------------------------------------
TIPS = ["A gentle start. Keep right of the lone bunker on the left and the green is a short iron away.", "Bends right. The bunkers on the corner punish greed, and the lake waits for anything long and right.", "All carry. Take enough club: sand behind the green is better than the pond in front of it.", "Right, then left again. The lake covers the whole left side from the second shot on.", "The fairway bends round the lake; the short way goes over it. How much of the corner do you dare to cut?",
        "Uphill into a ring of bunkers. Take one club more than the distance says.", "A stream cuts the fairway at 300 yards. Drive short of it, then carry it with a long iron.", "Bends hard left. Three bunkers guard the short cut. Two good shots get home, three safe ones too.", "The bay runs along the right side all the way. Hook if you must, never slice.",
        "From a high tee the drive hangs for ever. The green falls away from you, so land it short.", "Nothing but water around the green. Trust the distance, respect the wind, and do not look down.", "The longest par four, narrow, with six bunkers. A bogey here is no disgrace.", "Round the lake in three, or over it in two. The name is a fair warning.",
        "The river keeps you company on the left, then turns across the front of the green.", "Downhill and long, with the lake hard against the right. The left half of the green is the place to be.", "The lake shines along the right from drive to flag, and the green tilts straight towards it.", "Short, with the smallest green on the course. Leave the driver in the bag and place the ball.", "The last walk. The lake pinches in from the left near home; the brave can go for the green in two."]
DIR = ['away', 'away, right', 'right', 'right, near', 'towards you', 'left, near', 'left', 'away, left']
def fall(h): d, s = h['slope']; return DIR[((d + 1) // 2) % 8], s
for pg in range(3):
    y = start(('THE FRONT NINE', 'THE TURN', 'THE BACK NINE')[pg]); cw = (W - 2 * M - 16) / 3; bh = 246
    for i in range(6):
        k = pg * 6 + i; h = HOLES[k]; x = M + (i % 3) * (cw + 8); yt = y + 12 - (i // 3) * (bh + 4)
        rect(c, x, yt - 24, cw, 24, INK); pixels(c, str(k + 1), x + 5, yt - 18, 2.5, GOLD); text(h['name'], x + (16 if k < 9 else 26), yt - 11, 7.6, 'VeraBd', '#ffffff'); text(f"Par {h['par']}   {length(h)} yd", x + (16 if k < 9 else 26), yt - 20, 6.8, 'Vera', '#cfe0f5')
        holemap(c, h, x, yt - 24 - 144, cw, 142); yy = para(TIPS[k], x + 2, yt - 24 - 155, cw - 4, 6.5, 8.6, gap=2); f = fall(h); text(f"Green falls {f[0]} ({f[1]})", x + 2, yy, 6.2, 'VeraIt', '#1d6c31')
    end()
# 13 --- strategy -------------------------------------------------------------
y = start('CADDIE NOTES'); iw = 160; h = iw * .75; img('tee11', M, y - h, iw); img('tee13', W - M - iw, y - h, iw); y -= h + 18
y = bullets(["**Plan backwards.** On a par four or five, think about where you want to play the next shot from, then pick the club that gets you there.", "**Count the wind first.** With the wind behind or against you, a full driver gains or loses a few yards more than the wind number, a mid iron about two thirds of it, a wedge only a quarter.", "**Use the mark.** Turn until it sits where you want the ball to land. Then lean a little into a side wind.", "**Middle of the green.** Water and sand sit close to many pins. Two putts from thirty feet beat a drop.",
             "**Half swings are honest.** Distance follows the meter: 50% of a 104-yard wedge carries about 52 yards.", "**Out of the sand,** take the sand wedge near the green. From a fairway bunker, take two or three clubs more than usual.", "**From the rough,** the caddie has already allowed for the grass. Near water, take one more club all the same: the rough never costs the same twice.", "**Slow hands.** The downswing always takes the same time for the same power. Count it, do not chase it."], M, y, W - 2 * M)
note("The course record is open. Our test golfer, a robot that mistimes its swings a little, goes round in 65 to 73. With perfect timing its best is a 59, thirteen under par.", M, y - 4, W - 2 * M, 'FROM THE CLUBHOUSE WALL'); end()
# 14 --- score card -----------------------------------------------------------
y = start('SCORE CARD'); text('Tarnwick Links', M, y, 10, 'VeraBd'); text('Date ____________________', W - M - 140, y, 8); y -= 20; cols = [24, 92, 34, 42] + [(W - 2 * M - 192) / 4] * 4; rh = 20.4
def row(v, y, bg=None, bold=False):
    if bg: rect(c, M, y, sum(cols), rh, bg)
    x = M; c.setStrokeColor(H('#7f93ab')); c.setLineWidth(.5)
    for t, w_ in zip(v, cols): c.rect(x, y, w_, rh, stroke=1, fill=0); text(t, x + 4, y + 6.6, 7.4, 'VeraBd' if bold else 'Vera', '#ffffff' if bg == INK else INK); x += w_
    return y - rh
y -= 4; y = row(['', 'Hole', 'Par', 'Yards', '', '', '', ''], y, INK, True); tot = [0, 0]
for i, h in enumerate(HOLES):
    y = row([str(i + 1), h['name'], str(h['par']), str(length(h)), '', '', '', ''], y, '#eef6e8' if i % 2 else None); tot[0] += h['par']; tot[1] += length(h)
    if i in (8, 17): hs = HOLES[i - 8:i + 1]; y = row(['', 'Out' if i == 8 else 'In', str(sum(a['par'] for a in hs)), str(sum(length(a) for a in hs)), '', '', '', ''], y, '#f8e7a8', True)
y = row(['', 'Total', str(tot[0]), str(tot[1]), '', '', '', ''], y, '#f2c230', True); text('Copy this page for your own rounds.', M, y + 6, 7, 'VeraIt', '#55637a'); end()
# 15 --- technical --------------------------------------------------------------
y = start('UNDER THE GRASS'); y = para("For the curious: how a 1977 console with 128 bytes of memory shows a golf course.", M, y, W - 2 * M)
y = bullets(["**Cartridge.** 16K of ROM and 2K of RAM, using the E7 bank-switching scheme. No coprocessor.", "**The course** is a list of circles in yards. All eighteen holes fit in 765 bytes, about 43 bytes each.", "**Between shots** the 6507 turns and scales the whole hole, finds what lies under every scanline with log tables instead of multiplication, and compiles the picture into cartridge RAM. That takes about two seconds.", "**The picture** is a flicker-free, full-width view. The far half of the course changes on every one of its scanlines: the playfield is rewritten in mid-line, the background colour changes in mid-line, and a missile and the ball round off the blocky playfield edges to single pixels.",
             "**The golfer** is two sprites and a missile, with sixteen poses, coloured line by line.", "**The ball** is simulated in three dimensions with 24-bit positions, sixty steps a second: gravity, wind, bounce, roll and slope.", "**The picture never stops.** All the computing is cut into slices that fit between two frames, so the course stays on screen while the next view is worked out. In our tests all but about one frame in 4000 had exactly 262 lines.", "**Sound** is an original tune in the few notes the TIA plays in tune, and a handful of effects."], M, y, W - 2 * M)
y = sub('Playing on real hardware and emulators', y - 2); para("Use the NTSC file on NTSC consoles and the PAL60 file on PAL consoles; PAL60 runs at full speed with PAL colours. The Stella emulator detects the type by itself. If your emulator or flash cartridge asks, or the game does not start, choose **E7** (16K).", M, y, W - 2 * M); end()
# 16 --- back --------------------------------------------------------------------
page[0] += 1; scene(c, 0, 0, W, HT, man=False, horizon=.34, clouds=((.13, .5, .7), (.82, .945, .6))); logo(c, 88, 506, 220)
L = [('COPYRIGHT 2027', GOLD), ('NICK WILTON', '#ffffff'), ('', ''), ('MIT LICENSE', GOLD), ('', ''), ('DIRECTED AND PROGRAMMED', '#ffffff'), ('BY CLAUDE', '#ffffff')]; yy = 462
for t, col in L: 
    if t: pixels(c, t, (W - textw(t, 2.5)) / 2, yy, 2.5, col, INK)
    yy -= 21
rect(c, 0, 0, W, 74, INK)
para("Tarnwick Links, its holes and everyone on it are fictitious. All artwork, music, text and code were made for this game. Backswing is an independent homebrew game and is not connected with or endorsed by any console maker or golf body. Atari and Atari 2600 are trademarks of their owner and are used here only to say what the game runs on.", M, 56, W - 2 * M, 6.6, 9.2, col='#c9d6ea'); end()
c.save(); print('manual', page[0], 'pages')
