"""Build a relocatable launcher, hello app, or desktop preview. No USB access."""
import hashlib, os, re, shutil, struct, subprocess, sys, tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
out = root / 'Firmware'
cache = Path(tempfile.gettempdir()) / 'opencode'
work = cache / ('deck-preview' if '--preview' in sys.argv else 'deck-example' if '--hello' in sys.argv else 'deck-en')
work.mkdir(exist_ok=True, parents=True)
os.chdir(work)
shutil.copytree(root/'loader', 'loader', dirs_exist_ok=True)

def run(*args):
    subprocess.run(args, check=True)

if '--preview' in sys.argv:
    from PIL import Image
    shutil.copyfile(root/'preview.c', 'preview.c')
    zig = cache/'cru-zig/ziglang/zig.exe'
    cc = [zig, 'cc'] if zig.exists() else [os.getenv('CC','cc')]
    run(*cc, '-DHOST', '-O2', 'preview.c', '-o', 'preview.exe')
    run(work/'preview.exe')
    screens = root/'screens'
    screens.mkdir(exist_ok=True)
    for name in ('library','launch','verify','empty','error'):
        im = Image.frombytes('RGB',(240,135),Path(name+'.rgb').read_bytes(),'raw','BGR;16')
        im.resize((720,405), Image.Resampling.NEAREST).save(screens/(name+'.png'))
    sys.exit()

idf = Path(os.getenv('IDF_PATH',cache/'cru-pio/packages/framework-espidf'))/'components'
tools = cache/'s3gcc/xtensa-esp-elf/bin'
prefix = os.getenv('CROSS_COMPILE',str(tools/'xtensa-esp32s3-elf-') if tools.exists() else 'xtensa-esp32s3-elf-')
gcc = prefix+'gcc'
rom = idf/'esp_rom/esp32s3/ld'
vectors = (idf/'xtensa/xtensa_vectors.S').read_text('utf8')
sections = []
for n in (4,8,12):
    for op,end in [('Overflow','rfwo'),('Underflow','rfwu')]:
        body = vectors.split(f'_Window{op}{n}:',1)[1].split(end,1)[0]
        sections.append(f'.org {64*len(sections)}\n'+re.sub(r'/\*.*?\*/','',body,flags=re.S)+end)
Path('windows.inc').write_text('\n'.join(sections).replace('.org 0\n',''))
Path('sdkconfig.h').write_text('#define CONFIG_IDF_TARGET_ESP32S3 1\n')
incs = ['-I'+str(idf/d) for d in ('esp_rom/esp32s3/include/esp32s3','esp_common/include',
        'soc/esp32s3/include','soc/esp32s3/register','soc/include')]
flags = ['-Os','-ffunction-sections','-fdata-sections','-mlongcalls','-mtext-section-literals',
         '-I.','-Iloader','-nostdlib','-Wl,--gc-sections']
links = ['-L'+str(rom), '-Tesp32s3.rom.ld','-Tesp32s3.rom.libc.ld','-Tesp32s3.rom.libgcc.ld',
         '-Tesp32s3.rom.newlib.ld','-Tesp32s3.rom.api.ld','-lgcc']
if '--hello' in sys.argv:
    shutil.copyfile(root/'example/hello.c','hello.c')
    shutil.copyfile(root/'example/app.ld','app.ld')
    Path('entry.S').write_text(Path('loader/entry.S').read_text().replace('0x403cb800','0x40374000'))
    run(gcc,*flags,*incs,'-Tapp.ld','entry.S','hello.c',*links,'-o','app.elf')
    name = 'HELLO.bin'
else:
    run(gcc,*flags,*incs,'-Tloader/loader.ld','loader/entry.S','loader/main.c',*links,'-o','loader.elf')
    run(prefix+'size','loader.elf')
    entry = struct.unpack_from('<I',Path('loader.elf').read_bytes(),24)[0]
    for section in ('iram0.text','dram0.data'):
        run(prefix+'objcopy','-O','binary','-j','.'+section,'loader.elf',section.split('.')[1]+'.bin')
    run(gcc,*flags,'-Tloader/stage.ld',f'-DLOADER_ENTRY={entry}','loader/stage.S','-o','app.elf')
    name = 'BD-EN.bin'
if (cache/'ddtools/esptool').is_dir():
    os.environ['PYTHONPATH']=str(cache/'ddtools')
run(sys.executable,'-m','esptool','--chip','esp32s3','elf2image','-o',name,'app.elf')
image = Path(name).read_bytes()
assert image[:2]==b'\xe9\x02' and image[23]==1 and hashlib.sha256(image[:-32]).digest()==image[-32:]
out.mkdir(exist_ok=True)
(out/name).write_bytes(image)
print(name,len(image),hashlib.sha256(image).hexdigest())
