"""Cartridge labels -> dist/Backswing_Labels.pdf (print sheets, true size, with bleed and crop marks)
   and dist/labels/*.png (600 dpi, with bleed).  Front 2.75 x 3.375 in, end 2.75 x 0.5625 in."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), 'course', 'tools']
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as H
import fitz
from art import *
IN = 72; FW, FH, EH, B = 2.75 * IN, 3.375 * IN, .5625 * IN, .125 * IN
pdfmetrics.registerFont(TTFont('Vera', 'Vera.ttf')); pdfmetrics.registerFont(TTFont('VeraBd', 'VeraBd.ttf'))
def front(c, x, y, tv):
    """x, y = lower left corner of the trimmed label; the art runs on into the bleed"""
    X, Y, W, HT = x - B, y - B, FW + 2 * B, FH + 2 * B
    scene(c, X, Y, W, HT, mx=.3, mh=.55, horizon=.49, my=.152, clouds=((.84, .665, .75),))
    logo(c, x + 11, y + FH - 52, FW - 25)
    t = '18 HOLES OF GOLF'; pixels(c, t, x + (FW - textw(t, 1.55)) / 2, y + FH - 67, 1.55, '#ffffff', INK)
    rect(c, X, Y, W, B + 17, INK); rect(c, X, y + 17, W, 1.6, GOLD)
    pixels(c, '1-2 PLAYERS', x + 9, y + 6.2, 1.05, '#ffffff'); pixels(c, tv, x + FW - 9 - textw(tv, 1.05), y + 6.2, 1.05, GOLD); t = '2027 NICK WILTON'; pixels(c, t, x + (FW - textw(t, 1.05)) / 2 + 2, y + 6.2, 1.05, '#9fc3ea')
def end(c, x, y, tv):
    X, Y, W, HT = x - B, y - B, FW + 2 * B, EH + 2 * B; n = len(SKY); c.saveState(); p = c.beginPath(); p.rect(X, Y, W, HT); c.clipPath(p, stroke=0)
    for i, col in enumerate(SKY): rect(c, X, Y, W, HT * (1 - i / n), col) if i < 6 else None
    for i, col in enumerate((ROUGH[1], ROUGH[3])): rect(c, X, Y, W, B + 6.5 - 3 * i, col)
    fx = x + 15; rect(c, fx, y + 5, 1.5, 27, '#ffffff'); poly(c, [(fx + 1.5, y + 32), (fx + 16, y + 27.5), (fx + 1.5, y + 23)], RED); poly(c, circle(fx + .75, y + 5, 5, 1.3), INK)
    logo(c, x + 38, y + 14, 120); pixels(c, tv, x + FW - 9 - textw(tv, 1.1), y + 20.5, 1.1, '#ffffff', INK); c.restoreState()
def marks(c, x, y, w, h):
    c.setStrokeColor(H('#000000')); c.setLineWidth(.3)
    for a in (x, x + w): c.line(a, y - B - 2, a, y - B - 10); c.line(a, y + h + B + 2, a, y + h + B + 10)
    for b in (y, y + h): c.line(x - B - 2, b, x - B - 10, b); c.line(x + w + B + 2, b, x + w + B + 10, b)
def sheet():
    c = canvas.Canvas('dist/Backswing_Labels.pdf', (8.5 * IN, 11 * IN)); c.setTitle('Backswing - cartridge labels'); c.setAuthor('Claude')
    for tv in ('NTSC', 'PAL60'):
        c.setFillColor(H(INK)); c.setFont('VeraBd', 11); c.drawString(.75 * IN, 10.35 * IN, f'Backswing cartridge labels: {tv}'); c.setFont('Vera', 7.6)
        for i, s in enumerate(('Print at 100% (no scaling). Front 2.75 x 3.375 in (69.9 x 85.7 mm), end 2.75 x 0.5625 in (69.9 x 14.3 mm), 1/8 in bleed, 2 mm corners.', 'Shells differ a little from maker to maker. Print on plain paper first and try the fit before using label stock.')): c.drawString(.75 * IN, 10.13 * IN - i * 11, s)
        for k in range(2):
            x = .95 * IN + k * 3.65 * IN
            front(c, x, 6 * IN, tv); marks(c, x, 6 * IN, FW, FH); end(c, x, 4.75 * IN, tv); marks(c, x, 4.75 * IN, FW, EH)
        # the same again with the corners cut, to show the finished look
        c.setFillColor(H(INK)); c.setFont('Vera', 7.6); c.drawString(.95 * IN, 4.2 * IN, 'Finished look')
        for w, h, x, y, f in ((FW, FH, .95 * IN, .65 * IN, front), (FW, EH, 4.6 * IN, 2.1 * IN, end)):
            c.saveState(); p = c.beginPath(); p.roundRect(x, y, w, h, 2 / 25.4 * IN); c.clipPath(p, stroke=0); f(c, x, y, tv); c.restoreState()
        c.showPage()
    c.save()
def pngs():
    os.makedirs('dist/labels', exist_ok=True)
    for tv in ('NTSC', 'PAL60'):
        for n, f, h in (('Front', front, FH), ('End', end, EH)):
            t = 'build/label.pdf'; c = canvas.Canvas(t, (FW + 2 * B, h + 2 * B)); f(c, B, B, tv); c.save(); pix = fitz.open(t)[0].get_pixmap(dpi=600); pix.set_dpi(600, 600); pix.save(f'dist/labels/Backswing_{n}_{tv}.png')
if __name__ == '__main__': sheet(); pngs(); print('labels done')
