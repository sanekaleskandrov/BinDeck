"""Offline DOM fixtures, no accounts or outgoing requests."""
import io
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
from DeckApps import Client,URL,encode,video_frame

def chart(tall):
    im=Image.new('RGB',(90,160) if tall else (160,90),'blue')
    d=ImageDraw.Draw(im)
    if tall:d.rectangle((0,0,89,79),fill='red')
    else:d.rectangle((0,0,79,89),fill='red')
    return im

for tall in (False,True):
    frame=video_frame(chart(tall))
    assert frame.size==(240,135)
    assert encode(frame)[:2]==(b'\x1f\x00' if tall else b'\0\xf8')
    assert len(encode(frame))==64800
assert video_frame(Image.new('RGB',(100,100),'green')).getbbox()==(52,0,187,135)

with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    page=browser.new_page(viewport={'width':600,'height':500})
    def serve(route):
        url=route.request.url
        if url.endswith('.png'):
            b=io.BytesIO()
            chart('tall' in url).save(b,'PNG')
            route.fulfill(body=b.getvalue(),content_type='image/png')
        elif url==URL['V']:
            route.fulfill(content_type='text/html',body="""<article>
            <video style="width:480px;height:340px" poster="/tall.png"></video>
            <button onclick="this.textContent='OK'" data-e2e="like-icon">Like</button>
            <button onclick="document.querySelector('p').textContent='First'" data-e2e="comment-icon">Comments</button>
            <p data-e2e="comment-level-1"></p>
            </article>
            <script>
            const v=document.querySelector('video');
            function resize(tall) {
                v.poster=tall?'/tall.png':'/wide.png';
                Object.defineProperties(v,{videoWidth:{value:tall?90:160,configurable:true},
                                          videoHeight:{value:tall?160:90,configurable:true}});
            }
            resize(true);
            onkeydown=(e)=>{if(e.key.startsWith('Arrow'))resize(e.key=='ArrowUp')}
            </script>""")
        else:
            route.fulfill(content_type='text/html',body="""<div id="column-left"><div class="chatlist">
            <a class="chatlist-chat" data-peer-id="101">Alice</a>
            <a class="chatlist-chat" onclick="this.classList.add('active')" data-peer-id="102">Bob</a></div></div>
            <div id="column-center"><div class="bubbles-inner"><div class="bubble"><div class="message">Hi</div></div></div>
            <div class="chat-input"><div class="input-message-input" contenteditable="true"
            onkeydown="if(event.key==='Enter'){document.title=this.innerText;event.preventDefault()}"></div></div></div>""")
    page.route('**/*',serve)
    page.goto(URL['V'])
    video=Client(page,'V',True)
    for key in [52,54,52]:
        video.key(key)
        page.evaluate('()=>new Promise(resolve=>{let i=new Image();i.onload=()=>resolve(true);i.src=document.querySelector("video").poster})')
        im=video.draw()
        assert im.size==(240,135)
        assert im.getpixel((8,67))[2 if key==52 else 0]>220
        assert im.getpixel((228,67))[0 if key==52 else 2]>220
    video.key(41);assert page.locator('button').first.inner_text()=='OK'
    video.key(53);video.key(41);assert video.comments and page.locator('p').inner_text()=='First'
    video.draw();video.key(13);assert not video.comments
    page.goto(URL['T'])
    tg=Client(page,'T',False)
    tg.draw();tg.key(53);tg.key(41)
    assert tg.chat=='Bob'
    tg.draw();tg.key(41);tg.key(14);tg.key(34);tg.key(35)
    assert tg.draft=='пр'
    tg.key(41);assert page.title()=='пр'
    tg.key(13);assert not tg.chat
    browser.close()
print('PASS: offline Telegram chat, RU reply, TikTok portrait/landscape/portrait, like, comments, RGB565')
