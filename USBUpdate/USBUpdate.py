"""K132-Adv DeckDuo USB updater. Only the verified deckdu partition is writable."""
import argparse,datetime,hashlib,re,subprocess,sys,time
from pathlib import Path
from urllib.request import urlopen
import serial
from serial.tools import list_ports
from cryptography.hazmat.primitives import hashes,serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.exceptions import InvalidSignature
from check_update import check,OFFSET,CAPACITY

ROOT=Path(__file__).resolve().parent
BASE='https://raw.githubusercontent.com/sanekaleskandrov/Cardputer-Ports/main/store/v2/apps/'
def signed(data):
    if not data or not 64<=data[0]<=72 or len(data)<=data[0]+1:
        raise ValueError('Malformed release signature')
    n=data[0]+1
    pub=serialization.load_der_public_key((ROOT/'channel.der').read_bytes())
    try:pub.verify(data[1:n],data[n:],ec.ECDSA(hashes.SHA256()))
    except InvalidSignature as exc:raise ValueError('Invalid release signature') from exc
    lines=data[n:].decode('ascii').splitlines()
    if not lines or lines[0]!='DECKAP1':raise ValueError('Unknown app channel')
    (_,rev,size,sha),=[line.split('|') for line in lines if line.startswith('K132-Adv|')]
    if not 112<int(size)<=CAPACITY or int(rev)<14 or not re.fullmatch('[a-f0-9]{64}',sha):
        raise ValueError('Invalid release')
    return int(rev),int(size),sha

def download(name,limit):
    with urlopen(BASE+name,timeout=45) as f:
        body=f.read(limit+1)
    if len(body)>limit:raise ValueError('Oversized update')
    return body

def ensure(port,serial_id):
    dev,=[p for p in list_ports.comports() if p.device==port]
    if (dev.vid,dev.pid,(dev.serial_number or '').upper())!=(0x303a,0x1001,serial_id.upper()):
        raise ValueError('Unexpected USB device')
    # Refuse even a different removable disk rather than reset a mounted card.
    subprocess.run(['powershell.exe','-NoProfile','-Command',
        "$ErrorActionPreference='Stop'\n"
        "if(Get-CimInstance Win32_LogicalDisk | Where-Object { $_.DriveType -eq 2 -or $_.VolumeName -eq 'CARDPUTER' -or $_.VolumeSerialNumber -eq '54239B19' }) {exit 4}\n"
        "if(Get-Disk | Where-Object { $_.BusType -in 'USB','SD','MMC' }) {exit 5}"],check=True)

def status(port):
    s=serial.Serial(None,115200,timeout=2,write_timeout=1)
    s.dtr=s.rts=False
    s.port=port
    with s:
        s.reset_input_buffer()
        s.write(b'?')
        line=s.readline()
    match=re.match(rb'GD APPS (\d+) (\d+) (\d+) ',line)
    if not match:raise RuntimeError('Open DeckDuo 13+ home and finish Wi-Fi sync first')
    return tuple(map(int,match.groups()))

def watch(port,serial_id):
    """Stay in the foreground. Start a backup only if a signed update is available."""
    print('Watching DeckDuo at Home. New versions restart the Cardputer. Ctrl+C stops monitoring.')
    while True:
        try:
            ensure(port,serial_id)
            installed,_,_=status(port)
            rev,_,_=signed(download('catalog.dat',2048))
        except (OSError,ValueError,RuntimeError,subprocess.CalledProcessError) as err:
            print('Waiting for idle DeckDuo, network and ejected SD:',err,flush=True)
            time.sleep(120)
            continue
        if rev>installed:
            print(f'Beta {rev} ready. Restart in 15 seconds. Ctrl+C cancels.',flush=True)
            time.sleep(15)
            # Do not retry a failed write automatically.
            update(port,serial_id)
        time.sleep(3600)

def validate(release,image,backup):
    rev,size,sha=release
    if len(image)!=size:raise ValueError('Length mismatch')
    check('K132-Adv',image,backup,'0.2.0-beta.'+str(rev),sha)
    prev=backup[OFFSET+48:OFFSET+80].rstrip(b'\0')
    found=re.fullmatch(rb'0\.2\.0-beta\.(\d+)',prev)
    if not found or int(found[1])>=rev:raise ValueError('Unknown, same or newer firmware')
    return int(found[1])

def update(port,serial_id):
    ensure(port,serial_id)
    version,count,browser=status(port)
    print(f'DeckDuo beta {version}, {count} apps, SD Web {browser}')
    catalog=download('catalog.dat',2048)
    release=signed(catalog)
    if version>=release[0]:print('Up to date.');return
    image=download('deckdu.bin',release[1])
    if hashlib.sha256(image).hexdigest()!=release[2]:raise ValueError('Image mismatch')
    backup=ROOT.parent/'Cardputer-Backups'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-usb')
    backup.mkdir(parents=True)
    binary=backup/'update.bin'
    binary.write_bytes(image)
    def run(*args,reset=False,read=False):
        ensure(port,serial_id)
        tool=[ROOT/'read_usb.py'] if read else ['-m','esptool']
        subprocess.run([sys.executable,*tool,'--chip','esp32s3','--port',port,'--baud','460800',
                        '--after','hard_reset' if reset else 'no_reset',*args],check=True)
    if status(port)[0]!=version:raise ValueError('Version changed')
    print('Cardputer will restart for backup and update.',flush=True)
    before=backup/'before.bin'
    for attempt in range(3):
        try:
            run('read_flash','0','0x800000',before,read=True)
            break
        except subprocess.CalledProcessError:
            if attempt==2:raise
    if validate(release,image,before.read_bytes())!=version:raise ValueError('Wrong slot version')
    run('verify_flash','0',before)
    if binary.read_bytes()!=image:raise ValueError('File changed')
    run('write_flash',hex(OFFSET),binary)
    run('verify_flash',hex(OFFSET),binary,reset=True)
    print('Verified, backup:',backup)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--port',required=True)
    p.add_argument('--serial',required=True)
    p.add_argument('--status',action='store_true')
    p.add_argument('--watch',action='store_true')
    args=p.parse_args()
    if args.status:
        ensure(args.port,args.serial)
        print('Beta / app count / executing browser module:',status(args.port))
    elif args.watch:watch(args.port,args.serial)
    else:update(args.port,args.serial)
