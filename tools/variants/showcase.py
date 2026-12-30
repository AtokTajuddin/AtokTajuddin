"""Render self-contained project artwork and the profile README."""
import json
from base64 import b64encode
from html import escape
from xml.etree import ElementTree
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets' / 'showcase'
OUT.mkdir(exist_ok=True)
WHITE = '#faf9ff'
INK = '#171724'
MUTED = '#c8c6d8'


def rect(x,y,w,h,color,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{color}"/>'


def text(x,y,label,size,color=WHITE,weight=400,mono=False):
    face = 'Courier New,monospace' if mono else 'Arial,Helvetica,sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{face}" font-weight="{weight}" font-size="{size}" fill="{color}">{escape(label)}</text>'


MOTION = {
    'about': """
        @keyframes trace {0%{stroke-dashoffset:15} 52%,100%{stroke-dashoffset:-102}}
        .signal {animation:trace 3.8s linear infinite}
        @keyframes scan {0%,53%{transform:translateY(0);opacity:0}
          58%{opacity:1} 85%{opacity:1} 90%,100%{transform:translateY(50px);opacity:0}}
        .scan {animation:scan 3.8s ease-in-out infinite}
    """,
    'boar': """
        @keyframes fill {0%,8%,100%{opacity:.22} 15%,68%{opacity:1} 78%{opacity:.22}}
        .cell {animation:fill 5s ease-in-out infinite}
    """,
    'forensics': """
        @keyframes play {0%{opacity:0} 6%,80%{opacity:1}
          88%,100%{transform:translateX(329px);opacity:0}}
        .playhead {animation:play 6s linear infinite}
    """,
}


def save(name,w,h,body):
    if name in MOTION:
        body = '<style>@media (prefers-reduced-motion:no-preference){'+MOTION[name]+'}</style>'+body
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>\n'
    (OUT / f'{name}.svg').write_text(svg)


def card(name,w,h,art,title,lang,accent,lines,cta='View on GitHub'):
    body = rect(0,0,w,h,INK,15)+art
    body += text(21,266,title,24,WHITE,700)
    body += f'<circle cx="{w-97}" cy="259" r="5" fill="{accent}"/>'
    body += text(w-84,265,lang,16,MUTED,600)
    for i,line in enumerate(lines):
        body += text(21,296+i*23,line,17,MUTED)
    body += rect(20,h-49,w-40,1,'#39364c')
    body += text(21,h-18,cta,16,WHITE,700)
    body += f'<path d="M{w-36} {h-18}l13 -13m-12 0h12v12" fill="none" stroke="{WHITE}" stroke-width="2"/>'
    save(name,w,h,body)


def nexus():
    a = ('<linearGradient id="violet" x2="1" y2="1">'
         '<stop stop-color="#5d3dae"/><stop offset="1" stop-color="#a46fe9"/></linearGradient>')
    a += rect(9,9,822,218,'url(#violet)',10)
    for i in range(11):
        a += f'<path d="M{12+i*28} 226q140 -72 158 -216" fill="none" stroke="#c6a9ff" stroke-width="1.5"/>'
    a += rect(64,29,715,183,'#c1a0f4',10)+rect(52,39,716,188,'#faf8ff',10)
    a += text(78,78,'NEXUS   /   SOC LAB',15,'#5e32a4',700,True)
    a += text(76,125,'From alert',41,INK,700)+text(76,169,'to response.',41,INK,700)
    a += text(78,200,'Docker Compose',16,'#564f6a')
    for i,(label,value) in enumerate([('Collect','Suricata + Tetragon'),('Enrich','ML + CVE matching'),('Respond','Shuffle')]):
        y = 57+i*54
        a += rect(405,y,342,45,INK if i==2 else '#eae3fc',7)
        c = WHITE if i==2 else INK
        a += text(420,y+29,label,16,c,700)+text(518,y+29,value,16,c)
    card('nexus',840,384,a,'Nexus Sentinel','Python','#bc9afa',[
        'My SOC lab collects network and runtime alerts, adds CVE context with an ML service,',
        'and triggers automated responses through Shuffle.'])


def boar():
    a = rect(9,9,394,218,'#52319d',10)
    a += text(29,51,'BOAR',22,WHITE,700,True)
    a += text(29,97,'Where does the',32,WHITE,700)
    a += text(29,134,'buffer end?',32,'#d6caff',700)
    for i in range(19):
        a += f'<g class="cell" style="animation-delay:{i*74}ms">'
        a += rect(29+i*19,165,15,37,'#fffaff' if i<12 else '#b08aee',3) + '</g>'
    a += rect(254,152,2,62,WHITE)
    card('boar',412,405,a,'BOAR','Python','#bc9afa',[
        'Finds buffer overflows in C and C++ code,',
        'checks crashes with GDB, and exports',
        'the findings as SARIF.'])


def pe():
    a = rect(9,9,394,218,'#c4aff7',10)
    for i,(offset,signature,label) in enumerate([('0000','4D 5A','MZ'),('0080','50 45','PE')]):
        y = 36+89*i
        a += rect(39,y+4,334,72,'#9d80ce',10)+rect(39,y,334,72,'#faf8ff',10)
        a += text(54,y+43,offset,16,'#64567d',400,True)
        a += text(116,y+47,signature,34,INK,700,True)
        a += rect(278,y+15,74,42,INK,7)+text(301,y+43,label,22,'#dfbbff',700,True)
    card('pe',412,405,a,'Nim PE Analyzer','Nim','#c4aff7',[
        'Reads the MZ and PE headers in Windows',
        'executables and flags changes to their',
        'signature bytes.'])


def forensics():
    mist = '#ddd1ff'
    a = rect(9,9,822,218,mist,10)
    a += text(36,52,'DIGITAL FORENSICS  /  FP',16,INK,700,True)
    a += text(34,108,'From packets',38,INK,700)
    a += text(34,150,'to a timeline.',38,INK,700)
    a += text(36,195,'Zeek  +  Wireshark  +  SQLite',17,INK)
    a += rect(361,28,446,180,'#1b1631',10)
    a += text(383,59,'PACKET CAPTURE',14,mist,700,True)
    a += text(745,59,'UTC',14,mist,700,True)
    for x in range(455,790,40):
        a += rect(x,74,1,112,'#3e3759')
    for i,(label,start,widths,color) in enumerate([
        ('DNS',455,[14,8,0,0,0,0,10,7],mist),
        ('TCP',501,[9,9,12,0,5,6,15,9,16,8,10],'#a387ff'),
        ('TLS',556,[21,15,18,7,0,18,31,8,16],'#faf8ff')
    ]):
        y = 83+i*38
        a += text(383,y+15,label,16,WHITE,700,True)
        for width in widths:
            if width:
                a += rect(start,y,width,18,color,3)
            start += (width or 18)+5
    a += ('<g class="playhead" opacity="0" fill="#fff">'
          '<path d="M451 73h8l-4 6Z"/><rect x="454" y="77" width="2" height="109"/></g>')
    card('forensics',840,384,a,'Network Forensics Pipeline','Python','#bc9afa',[
        'Our Digital Forensics final project turns PCAP and PCAPNG files into UTC attack timelines',
        'and host profiles. It runs locally or in Azure.'])


def logo(name, color):
    path = ROOT / 'tools' / 'icons' / f'{name}.svg'
    d = ElementTree.parse(path).find('{http://www.w3.org/2000/svg}path').get('d')
    return f'<path transform="translate(146 58) scale(5)" fill="{color}" d="{d}"/>'


def labs():
    lime = '#9fef00'
    grid = ('<defs><pattern id="grid" width="72" height="84" patternUnits="userSpaceOnUse">'
            '<path d="M0 0v21l36 21 36-21V0M0 63l36-21v42M36 42l36 21" '
            'fill="none" stroke="#172702" stroke-opacity=".18"/></pattern></defs>')
    htb = rect(9,9,394,218,lime,10) + grid + rect(9,9,394,218,'url(#grid)',10)
    htb += logo('hackthebox','#111927')
    card('htb',412,382,htb,'Hack The Box','HTB',lime,[
        'I work through Linux and Windows',
        'machines to practice privilege escalation.'], 'View profile')

    red = '#ed3946'
    thm = rect(9,9,394,218,red,10)
    for radius in range(80,230,22):
        thm += (f'<circle cx="206" cy="118" r="{radius}" fill="none" '
                'stroke="white" stroke-opacity=".22" clip-path="url(#frame)"/>')
    thm = '<clipPath id="frame">'+rect(9,9,394,218,WHITE,10)+'</clipPath>'+thm
    thm += logo('tryhackme',WHITE)
    card('thm',412,382,thm,'TryHackMe','THM',red,[
        'I practice web exploitation in guided',
        'rooms under the name Hadamard.'], 'View profile')


    violet = '#bf90ff'
    art = rect(9,9,394,218,'#111328',10)
    art += '<clipPath id="banner">'+rect(9,9,394,218,WHITE,10)+'</clipPath>'
    art += '<g clip-path="url(#banner)">'
    for i in range(15):
        x = 197 + i*14
        art += (f'<path d="M{x} 250l89 -132 -89 -132" fill="none" '
                f'stroke="{violet}" stroke-width="{1+i/3:.1f}" opacity="{.25+i*.05:.2f}"/>')
    art += '</g>'
    art += text(34,136,'OffSec',55,WHITE,700)
    card('offsec',412,382,art,'OffSec','Labs',violet,[
        'I practice penetration testing in',
        'OffSec labs.'], 'View profile')

    lilac = '#d8b4ff'
    swan = rect(9,9,394,218,'#101115',10)
    swan += '<circle cx="206" cy="111" r="81" fill="#e9e2f9"/>'
    swan += ('<path fill="#101115" d="M118 173Q132 158 152 156C114 88 200 50 202 93'
             'Q202 104 189 106Q178 94 171 107C157 134 195 149 209 146'
             'Q235 120 293 113Q288 144 254 168L288 174Q208 205 118 173Z"/>'
             '<path fill="#454954" d="M179 163Q208 108 276 89Q266 140 179 163Z"/>'
             '<path fill="#777c87" d="M187 151Q205 103 255 78Q251 117 187 151Z"/>'
             '<path fill="#101115" d="M169 160Q188 144 207 108Q225 81 236 77Q220 155 169 160Z"/>'
             '<path fill="#9768cb" d="M188 102L201 98L212 112Z"/>'
             '<circle cx="191" cy="92" r="2" fill="white"/>')
    for x,y,w in [(91,178,230),(123,186,110),(243,186,44),(168,194,85)]:
        swan += rect(x,y,w,2,lilac,1)
    card('gray-swan',412,382,swan,'Gray Swan Arena','AI Sec',lilac,[
        'I take part in AI security challenges',
        'to see where AI safeguards fail.'], 'View profile')


def github_cards():
    assets = ROOT / 'assets'
    metrics = json.loads((assets / 'stats.json').read_text())['metrics']
    trophies = rect(0,0,412,202,INK,14) + text(21,38,'Trophies',22,WHITE,700)
    for i,(label,key,color) in enumerate([
        ('Repositories','repositories','#c498ff'),
        ('Stars','stars','#f2efff'),
        ('Forks','forks','#a7a6ff')
    ]):
        x = 76 + i*130
        trophies += f'<g transform="translate({x} 61)" fill="{color}">'
        trophies += ('<path d="M-17 0h34v9q0 18-14 22v8h10v5h-26v-5h10v-8q-14-4-14-22Z"/>'
                     '<path d="M-16 4h-9q0 17 15 17M16 4h9q0 17-15 17" fill="none" stroke="'
                     + color + '" stroke-width="3"/>'
                     '<path d="M0 5l3 6 7 1-5 5 1 7-6-4-6 4 1-7-5-5 7-1Z" fill="#171724"/>')
        trophies += '<g text-anchor="middle">'+text(0,84,str(metrics[key]),26,WHITE,700)
        trophies += text(0,113,label,15,MUTED)+'</g></g>'
    save('trophies',412,202,trophies)

    badges = json.loads((assets / 'achievements.json').read_text())
    rows = max(1,(len(badges)+2)//3)
    height = 202 + 135*(rows-1)
    art = rect(0,0,412,height,INK,14) + text(21,38,'Achievements',22,WHITE,700)
    for i,badge in enumerate(badges):
        file = assets / 'achievements' / (badge['slug']+'.png')
        data = b64encode(file.read_bytes()).decode()
        x,y = 76+(i%3)*130,54+(i//3)*135
        art += f'<g transform="translate({x} {y})" text-anchor="middle">'
        art += f'<image x="-50" width="100" height="100" href="data:image/png;base64,{data}"/>'
        label = badge['name'] + (f" ×{badge['tier']}" if badge['tier']>1 else '')
        art += text(0,120,label,15,MUTED)+'</g>'
    save('badges',412,height,art)
    return ', '.join(b['name'] for b in badges)


def about():
    lavender = '#dbadff'
    periwinkle = '#aca1ff'
    art = ('<linearGradient id="dusk"><stop stop-color="#141320"/>'
           '<stop offset="1" stop-color="#241b3d"/></linearGradient>')
    art += rect(0,0,840,142,'url(#dusk)',13)
    art += text(32,35,'ABOUT ME',15,lavender,700,True)
    art += text(30,77,'When code breaks,',32,WHITE,700)
    art += text(30,114,'what shows up on the wire?',32,WHITE,700)
    # A packet trace flowing from a terminal into a magnifying glass.
    art += rect(496,39,91,65,'#433862',8)
    art += rect(501,44,81,55,'#0e0c1c',5)
    art += text(514,82,'>_',30,lavender,700,True)
    wire = 'M587 72H605l6 -14 7 30 9 -47 9 63 8 -32H667'
    art += (f'<g fill="none" stroke-linejoin="round" stroke-linecap="round">'
            f'<path d="{wire}" stroke="#aca1ff" stroke-width="3"/>'
            f'<path d="{wire}" class="signal" pathLength="100" stroke="white" '
            'stroke-width="4" stroke-dasharray="14 120" stroke-dashoffset="15"/></g>')
    for i in range(5):
        art += rect(662+i*26,63,21,18,periwinkle if i!=2 else lavender,4)
    art += '<path d="M752 96l24 24" stroke="#dbadff" stroke-width="8" stroke-linecap="round"/>'
    art += '<circle cx="724" cy="70" r="38" fill="#201935" stroke="#dbadff" stroke-width="4"/>'
    for i,w in enumerate([32,48,39,25]):
        art += rect(700,48+i*12,w,6,lavender if i==1 else periwinkle,3)
    art += '<path class="scan" opacity="0" d="M698 45h52" stroke="#fff" stroke-width="2"/>'
    save('about',840,142,art)


def tech_tile(name, slug, width):
    w = 840 // width
    art = rect(4,4,w-8,96,INK,11)
    if slug == 'javascript':
        art += rect(w//2-20,18,40,40,'#f7df1e',4)
        art += text(w//2-10,53,'JS',23,'#151515',700)
    elif slug == 'terraform':
        art += ('<g transform="translate(%d 17)" fill="#a78bfa">' % (w//2-19)
                + '<path d="M0 0l12 7v14L0 14zm14 8 12 7v14l-12-7zm0 16 12 7v14l-12-7z"/>'
                  '<path fill="#7951e5" d="M28 15l12-7v14l-12 7Z"/></g>')
    elif slug == 'c':
        art += ('<g transform="translate(%d 15)">' % (w//2-21)
                + '<path fill="#89bff4" d="M21 0L42 12V35L21 47L0 35V12Z"/>'
                  '<path fill="#3876ae" d="M0 35L42 12V35L21 47Z"/>'
                  '<path d="M31 17a12 12 0 1 0 0 13" fill="none" stroke="white" stroke-width="6"/></g>')
    else:
        if slug == "zeek":
            art += rect(w//2-24,14,48,48,"#e1f4ff",9)
        data = b64encode((ROOT / 'tools' / 'stack-icons' / f'{slug}.png').read_bytes()).decode()
        art += f'<image x="{w//2-22}" y="16" width="44" height="44" href="data:image/png;base64,{data}"/>'
    art += '<g text-anchor="middle">'+text(w//2,85,name,15 if slug == 'bash' else 17,WHITE,600)+'</g>'
    save('tech-'+slug,w,104,art)
    return f'<img src="assets/showcase/tech-{slug}.svg" width="{99.9/width:.2f}%" alt="{name}" />'


def tech_stack():
    groups = {
        'Languages & scripting': [('Python', 'python'), ('Rust', 'rust'), ('C++', 'c-plusplus'),
                      ('C', 'c'), ('Nim', 'nim'), ('JavaScript', 'javascript'),
                                  ('Shell scripting', 'bash')],
        'Cloud & automation': [('Terraform', 'terraform'), ('Azure', 'azure'),
                               ('Docker', 'docker'), ('Podman', 'podman'),
                               ('Portainer', 'portainer'), ('GitHub Actions', 'github-actions')],
        'Databases & API tools': [('PostgreSQL', 'postgresql'), ('Redis', 'redis'),
                                  ('SQLite', 'sqlite'), ('Bruno', 'bruno')],
        'Network simulation': [('GNS3', 'gns3'), ('Cisco Packet Tracer', 'packet-tracer')],
        'Traffic analysis & detection': [('Zeek', 'zeek'), ('TShark', 'wireshark'),
                                         ('Snort', 'snort'), ('Suricata', 'suricata')],
    }
    rows = []
    for group, tools in groups.items():
        tiles = ''.join(tech_tile(name, slug, len(tools)) for name, slug in tools)
        rows.append(f'**{group}**\n\n<p align="center">{tiles}</p>')
    return '\n\n'.join(rows)


def link(repo,slug,alt,width='100%'):
    url = repo if repo.startswith('https://') else 'https://github.com/AtokTajuddin' + repo
    return f'<a href="{url}"><img src="assets/showcase/{slug}.svg" width="{width}" alt="{escape(alt)}" /></a>'


if __name__ == '__main__':
    badges = github_cards()
    trophy = ('<a href="assets/showcase/trophies.svg"><img src="assets/showcase/trophies.svg" '
              'width="49%" alt="GitHub trophies · Repositories, stars and forks" /></a>')
    achievements = link('?tab=achievements','badges','GitHub achievements · '+badges,'49%')
    raw = 'https://raw.githubusercontent.com/AtokTajuddin/AtokTajuddin/output/'
    snake = (f'<a href="{raw}github-snake-dark.svg"><picture>'
             f'<source media="(prefers-color-scheme: dark)" srcset="{raw}github-snake-dark.svg" />'
             f'<img src="{raw}github-snake.svg" alt="GitHub contribution snake animation" width="100%" />'
             '</picture></a>')
    about()
    labs()
    htb = link('https://profile.hackthebox.com/profile/019cfed2-60ce-730f-a565-c66876cfda10','htb','Hack The Box profile · Linux and Windows machines','49%')
    thm = link('https://tryhackme.com/p/Hadamard','thm','TryHackMe profile · Hadamard · Web exploitation','49%')
    offsec = link('https://portal.offsec.com/public-profile/c91eada0-b5f4-44a1-ba8c-8a52c3ed1ae5',
                  'offsec', 'OffSec public profile · Penetration testing labs','49%')
    gray = link('https://app.grayswan.ai/arena/user/6b0901c4376eb79578c033f0',
                'gray-swan', 'Gray Swan Arena profile · AI security','49%')
    nexus()
    boar()
    pe()
    forensics()
    fp = link('/network-forensics-fp-kelompok3-fordig','forensics','Network Forensics Pipeline · Digital Forensics final project · Packet captures to UTC attack timelines and host profiles')
    intro = link('?tab=repositories','intro','Atok Tajuddin · Offensive security, AI security and DevSecOps · IT student at ITS Surabaya')
    featured = link('/big_architectiure_soc_project','nexus','Nexus Sentinel · Docker Compose SOC lab with CVE enrichment and automated response')
    left = link('/BOAR_Project','boar','BOAR · Buffer overflow analysis for C and C++ with GDB and SARIF','49%')
    right = link('/nim-pe-analyzer','pe','Nim PE Analyzer · Checks Windows executable headers for tampering','49%')
    (ROOT / 'README.md').write_text(f"""{intro}

<img src="assets/showcase/about.svg" width="100%" alt="About me. When code breaks, what shows up on the wire?" />

I’m **Atok**, an IT student at **Institut Teknologi Sepuluh Nopember** in Surabaya. I like following a bug from the source code to the packet capture. With **BOAR**, I look for buffer overflows in C and C++. In my **SOC lab**, I investigate what triggered an alert.

Lately, I’ve been testing AI safeguards on **Gray Swan Arena**. If you’re putting together a CTF team or building an open source security tool, I’d love to join.

## Selected projects

{featured}

<p align="center">{left} {right}</p>

{fp}

[All repositories →](https://github.com/AtokTajuddin?tab=repositories)

## Tech stack

{tech_stack()}

## Security labs & competitions

<p align="center">{htb} {thm}</p>

<p align="center">{offsec} {gray}</p>

## GitHub activity

{snake}

<p align="center">{trophy} {achievements}</p>
""")
