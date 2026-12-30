"""Telegram Web K and TikTok companion. Only a dedicated browser profile is used."""
import argparse
from functools import lru_cache
import io
import os
from pathlib import Path
import socket
import struct
import time
import textwrap
from urllib.parse import urlsplit

from PIL import Image, ImageDraw, ImageFont, ImageOps
from playwright.sync_api import sync_playwright, Error
import RemotePlay as rp

URL={'T':'https://web.telegram.org/k/', 'V':'https://www.tiktok.com/foryou'}
PLAIN="`1234567890-= " " qwertyuiop[]\\" "  asdfghjkl;' " "   zxcvbnm,./ "
SHIFT='~!@#$%^&*()_+ ' ' QWERTYUIOP{}|' '  ASDFGHJKL:" ' '   ZXCVBNM<>? '
CYR=str.maketrans("qwertyuiop[]asdfghjkl;'zxcvbnm,.QWERTYUIOP{}ASDFGHJKL:\"ZXCVBNM<>",
                  'йцукенгшщзхъфывапролджэячсмитьбюЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ')
BG='#101e2b'
CYAN='#68dbff'

@lru_cache
def font(size):
    return ImageFont.truetype('segoeui.ttf',size)

def label(draw,xy,string,color='white',size=12,width=226):
    f=font(size)
    text=' '.join(string.split())[:100]
    while text and f.getlength(text)>width:text=text[:-1]
    draw.text(xy,text,font=f,fill=color)

def screen(title,hint):
    im=Image.new('RGB',(240,135),BG)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,239,20),fill='#20567d')
    label(d,(7,1),title,size=13)
    label(d,(7,116),hint,CYAN,11)
    return im,d

def encode(im):
    # Native little-endian RGB565. Skip Python per-pixel loops.
    r,g,b=im.convert('RGB').split()
    high=Image.frombytes('L',im.size,bytes(a|c for a,c in zip(
        r.point(lambda x:x&248).tobytes(),g.point(lambda x:x>>5).tobytes())))
    low=Image.frombytes('L',im.size,bytes(a|c for a,c in zip(
        b.point(lambda x:x>>3).tobytes(),g.point(lambda x:(x&28)<<3).tobytes())))
    return Image.merge('LA',(low,high)).tobytes()

def video_frame(image,selected=None):
    tall=image.height>image.width
    bounds=(135,240) if tall else (240,135)
    im=ImageOps.pad(image.convert('RGB'),bounds,method=Image.Resampling.LANCZOS,color='black')
    if selected is not None:
        draw=ImageDraw.Draw(im)
        for i in range(2):
            x,y=bounds[0]-15,bounds[1]//2+i*25
            draw.ellipse((x-10,y-10,x+10,y+10),fill='#ff285e' if i==selected else '#12121e',
                         outline='white' if i==selected else '#78808c')
            if not i:
                draw.ellipse((x-6,y-5,x,y+1),fill='white')
                draw.ellipse((x,y-5,x+6,y+1),fill='white')
                draw.polygon([(x-6,y-1),(x+6,y-1),(x,y+6)],fill='white')
            else:
                draw.rounded_rectangle((x-6,y-5,x+6,y+3),3,fill='white')
                draw.polygon([(x-3,y+1),(x+2,y+1),(x-3,y+6)],fill='white')
                for j in (-3,0,3):draw.point((x+j,y-1),fill='black')
    return im.transpose(Image.Transpose.ROTATE_270) if tall else im

# Use the visible video and its own action bar. Never click the first matching
# button elsewhere in an infinite feed. A missing control is a recoverable error.
ACTIVE="""(action) => {
    let best=null,area=0;
    for (const v of document.querySelectorAll('video')) {
        const r=v.getBoundingClientRect();
        let a=Math.max(0,Math.min(innerWidth,r.right)-Math.max(0,r.left))*
              Math.max(0,Math.min(innerHeight,r.bottom)-Math.max(0,r.top));
        if (v.videoWidth && v.videoHeight && a>area) {area=a;best=v}
    }
    if(!best)return null;
    const v=best;
    if(action==='pause'){if(v.paused)v.play();else v.pause();return true}
    if(action){
        const root=v.closest('article,[data-e2e="recommend-list-item-container"],[data-e2e="feed-video"]')||v.parentElement;
        const selector=action==='like'?'[data-e2e="like-icon"],[data-e2e="browse-like-icon"],button[aria-label*="Like"]':
            '[data-e2e="comment-icon"],[data-e2e="browse-comment-icon"],button[aria-label*="Comment"]';
        let p=root;
        for(let i=0;p&&i<6;i++,p=p.parentElement){
            if(p.querySelectorAll('video').length>1)break;
            const el=p.querySelector(selector);
            if(el){(el.closest('button')||el).click();return true}
        }
        return false;
    }
    v.style.setProperty('object-fit','contain','important');
    let b=v.getBoundingClientRect(),s=Math.min(b.width/v.videoWidth,b.height/v.videoHeight);
    let w=v.videoWidth*s,h=v.videoHeight*s,x=b.x+(b.width-w)/2,y=b.y+(b.height-h)/2;
    if(x< -1||y< -1||x+w>innerWidth+1||y+h>innerHeight+1)return null;
    return {x:Math.max(0,x),y:Math.max(0,y),width:w,height:h};
}"""
CHATS='#column-left .chatlist .chatlist-chat, #column-left .chatlist > a[data-peer-id]'
MESSAGES='#column-center .bubbles-inner .bubble .message'
COMPOSE='#column-center .chat-input .input-message-input[contenteditable=true]'
COMMENTS='[data-e2e="comment-level-1"],[data-e2e="comment-level-2"]'

class Client:
    def __init__(self,page,mode,ru):
        self.page,self.mode,self.ru=page,mode,ru
        self.index=self.action=self.offset=0
        self.chat=self.draft=self.note=''
        self.typing=self.cyr=self.comments=False
        self.rows=[]
        self.until=0
        self.peer=''

    def tr(self,en,ru):return ru if self.ru else en
    def allowed(self):
        url=urlsplit(self.page.url)
        return url.scheme=='https' and url.hostname==urlsplit(URL[self.mode]).hostname and url.port in (None,443)
    def warn(self):
        self.note=self.tr('Check the page on PC','Проверьте страницу на ПК')
        self.until=time.monotonic()+2
    def draw(self):
        if not self.allowed():raise ConnectionError('Left app site')
        if self.mode=='V' and not self.comments:
            rect=self.page.evaluate(ACTIVE,None)
            if rect:
                shot=self.page.screenshot(clip=rect,type='jpeg',quality=78,timeout=1400)
                return video_frame(Image.open(io.BytesIO(shot)),self.action)
            return screen('TikTok',self.tr('Open a video on PC','Откройте видео на ПК'))[0]
        if self.comments or self.chat:
            texts=self.page.locator(COMMENTS if self.comments else MESSAGES).evaluate_all(
                "(xs,first)=>(first?xs.slice(0,60):xs.slice(-60)).map(e=>e.innerText.slice(0,512))",self.comments)
            lines=[s for text in texts for s in textwrap.wrap(' '.join(text.split()),32)]
            self.offset=min(self.offset,max(0,len(lines)-5))
            top=self.offset if self.comments else max(0,len(lines)-5-self.offset)
            title=self.tr('Comments','Комментарии') if self.comments else self.chat
            hint=self.tr('Back  Close   W/S  Scroll','Back  Назад   W/S  Листать') if self.comments else self.tr('Enter  Reply    Back  Chats','Enter  Ответить    Back  Чаты')
            if self.typing:hint=('RU ' if self.cyr else 'EN ')+'> '+self.draft[-29:]+'_'
            im,d=screen(title,hint)
            for i,line in enumerate(lines[top:top+5]):label(d,(8,23+18*i),line)
            if not lines:label(d,(9,55),self.tr('Waiting for messages…','Загрузка сообщений…'),CYAN)
            return im
        self.rows=self.page.locator(CHATS).evaluate_all("""xs=>xs.filter(x=>x.offsetHeight).slice(0,100)
            .map(x=>[x.getAttribute('data-peer-id'),x.innerText.slice(0,200)])""")
        self.rows=[row for row in self.rows if row[0] and row[0].lstrip('-').isdigit()]
        self.index=min(self.index,max(0,len(self.rows)-1))
        im,d=screen(self.tr('Telegram   /   Chats','Telegram   /   Чаты'),self.tr('W/S  Select    Enter  Open','W/S  Выбор    Enter  Открыть'))
        if not self.rows:label(d,(8,55),self.tr('Open Telegram Web K on PC','Откройте Telegram Web K на ПК'),CYAN)
        for i,(_,text) in enumerate(self.rows[self.index//3*3:][:3]):
            y=23+31*i
            if self.index%3==i:d.rounded_rectangle((3,y,236,y+29),6,fill='#26597e')
            lines=text.splitlines() or ['?']
            d.ellipse((8,y+3,31,y+26),fill='#279ed4')
            label(d,(15,y+5),lines[0][:1])
            label(d,(37,y-1),lines[0],width=194)
            label(d,(37,y+13),' '.join(lines[1:]),CYAN,10,194)
        return im

    def key(self,k,shift=False):
        if not self.allowed():raise ConnectionError('Left app site')
        if self.typing:
            if k==0:self.typing=False;self.draft=''
            elif k==13:self.draft=self.draft[:-1]
            elif k==14:self.cyr=not self.cyr
            elif k==41 and self.draft.strip():
                # Do not send into a different PC chat or overwrite its draft.
                active=self.page.locator(f'#column-left .chatlist .active[data-peer-id="{self.peer}"]')
                box=self.page.locator(COMPOSE+':visible').last
                if not active.count() or not box.count() or box.inner_text().strip():self.warn();return
                box.fill(self.draft,timeout=700)
                box.press('Enter',timeout=700)
                self.draft='';self.typing=False;self.offset=0
            elif (15<=k<=27 or 30<=k<=40 or 45<=k<=55 or 1<=k<=12) and len(self.draft)<1024:
                ch=(SHIFT if shift else PLAIN)[k]
                self.draft+=ch.translate(CYR) if self.cyr else ch
            return
        up=k in (16,39)
        dy=1 if k in (31,53) else -1 if up else 0
        if self.comments or self.chat:
            if k in (0,13):
                if self.comments:self.page.keyboard.press('Escape')
                self.chat='';self.comments=False;self.offset=0
            elif dy:self.offset=max(0,self.offset+(dy if self.comments else -dy))
            elif k==41 and self.chat:self.typing=True
        elif self.mode=='V':
            if k in (30,32,52,54):
                self.page.keyboard.press('ArrowUp' if k in (30,52) else 'ArrowDown')
            elif dy:self.action^=1
            elif k==55:self.page.evaluate(ACTIVE,'pause')
            elif k==41:
                if not self.page.evaluate(ACTIVE,'comment' if self.action else 'like'):self.warn()
                elif self.action:self.comments=True
        elif self.rows:
            if dy:self.index=(self.index+dy)%len(self.rows)
            if k==41:
                peer,name=self.rows[self.index]
                self.page.locator(f'#column-left .chatlist [data-peer-id="{peer}"]:visible').first.click(timeout=1000)
                self.peer=peer
                self.chat=(name.splitlines() or ['Telegram'])[0] or 'Telegram'

class Bridge:
    def __init__(self,page,mode):self.page,self.mode=page,mode
    def play(self,stream,fps):
        code=rp.exact(stream,1).decode('ascii')
        if code.upper()!=self.mode:
            print('Select the same app on both devices.');return
        client=Client(self.page,self.mode,code.islower())
        stream.settimeout(3)
        held=0
        while not self.page.is_closed():
            start=time.monotonic()
            try:im=client.draw()
            except Error:
                client.warn()
                im=screen('DeckApps',client.note)[0]
            if time.monotonic()<client.until:
                d=ImageDraw.Draw(im)
                d.rectangle((0,111,240,135),fill=BG)
                label(d,(6,114),client.note)
            stream.sendall(b'F'+encode(im))
            while True:
                mask,=struct.unpack('<Q',rp.exact(stream,8))
                for k in range(56):
                    if mask&~held&(1<<k):
                        try:client.key(k,bool(mask&(1<<29)))
                        except Error:client.warn()
                held=mask
                if mask&rp.ACK:break
            time.sleep(max(0,start+1/fps-time.monotonic()))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('app',choices=['telegram','tiktok'])
    p.add_argument('--host')
    args=p.parse_args()
    mode='T' if args.app=='telegram' else 'V'
    profile=Path(os.environ['LOCALAPPDATA'])/'DeckApps'/args.app
    with sync_playwright() as pw:
        ctx=pw.chromium.launch_persistent_context(profile,channel='chrome',headless=False,
            viewport={'width':1100,'height':720},accept_downloads=False)
        try:
            page=ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(URL[mode],wait_until='commit')
            input('Sign in on the official site in Chrome. Open chats or a video, then press Enter here. ')
            with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as s:
                if not args.host:s.connect(('192.0.2.1',9))
                rp.serve(args.host or s.getsockname()[0],12,Bridge(page,mode))
        finally:ctx.close()

if __name__=='__main__':
    try:main()
    except (OSError,KeyboardInterrupt):print('Disconnected.')
