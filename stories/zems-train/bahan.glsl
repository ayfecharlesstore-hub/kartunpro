void deform(inout vec3 p,inout vec3 n){}
float awanh(vec2 p){                          // noise() yang dihaluskan 4x4 titik: tepi awan besar tidak bergerigi kotak-kotak
    ivec2 z=textureSize(field,0);vec2 u=p*vec2(z)-.5,i=floor(u),f=u-i,g=1.-f;
    vec2 w0=g*g*g/6.,w1=(4.-6.*f*f+3.*f*f*f)/6.,w2=(4.-6.*g*g+3.*g*g*g)/6.,w3=f*f*f/6.;float r=0.;
    for(int y=0;y<4;y++){float a=0.;for(int x=0;x<4;x++){ivec2 q=ivec2(mod(i+vec2(x-1,y-1),vec2(z)));a+=texelFetch(field,q,0).x*(x==0?w0.x:x==1?w1.x:x==2?w2.x:w3.x);}r+=a*(y==0?w0.y:y==1?w1.y:y==2?w2.y:w3.y);}
    return r;
}
vec3 palet(float v){
    vec3 w[98]=vec3[98](vec3(.90,.20,.16),vec3(.12,.42,.78),vec3(1.,.74,.16),vec3(.16,.62,.36),vec3(1.02,.98,.90),vec3(.10,.66,.68),vec3(1.,.50,.14),vec3(.96,.50,.58),vec3(.52,.32,.20),vec3(.70,.30,.20),
        vec3(.78,.64,.40),vec3(.14,.20,.40),vec3(.52,.54,.60),vec3(.16,.11,.14),vec3(.40,.22,.13),vec3(1.02,1.,1.),vec3(.26,.44,.70),vec3(.52,.34,.72),vec3(.40,.06,.11),vec3(1.,.46,.45),vec3(.95,.80,.56),vec3(.10,.07,.12),
        vec3(.27,.47,.20),vec3(.56,.62,.34),vec3(.52,.74,.88),vec3(.99,.86,.50),vec3(.74,.31,.23),vec3(.30,.32,.43),vec3(.82,.86,.93),vec3(.17,.17,.21),vec3(.68,.57,.85),vec3(.66,.43,.26),vec3(.33,.23,.20),vec3(1.,.77,.18),vec3(1.04,1.01,.93),vec3(.45,.68,.58),
        vec3(.30,.16,.46),vec3(.50,.14,.24),vec3(.09,.43,.50),vec3(.94,.50,.26),vec3(1.05,.98,.84),vec3(.62,.24,.82),vec3(.20,.62,.40),vec3(.23,.21,.33),vec3(.92,.16,.20),vec3(.34,.30,.44),
        vec3(.70,.12,.34),vec3(.74,.80,.72),vec3(.17,.08,.20),vec3(1.02,.82,.68),vec3(.64,.42,.29),vec3(.74,.70,.95),vec3(.58,.11,.08),vec3(.34,.40,.22),vec3(.20,.34,.28),vec3(.87,.60,.39),vec3(1.03,.86,.74),vec3(.55,.34,.23),
        // 58 rambut Zems, 59 mantel, 60 celana Zems, 61 toska baju Nell, 62 sarung tangan, 63 jubah merah, 64 kayu, 65 biru rambut, 66 rambut Nell, 67 lapisan mantel
        vec3(.95,.98,1.04),vec3(.19,.20,.29),vec3(.12,.12,.18),vec3(.12,.70,.78),vec3(.15,.16,.22),vec3(.92,.13,.15),vec3(.80,.52,.28),vec3(.10,.56,1.05),vec3(.20,.09,.10),vec3(.08,.30,.78),
        // (kuil: 69 janggut, 72 kulit tua, 73 papan, 74 merah kuil, 76 kulit Gorr, 77 loreng, 78 perunggu, 79 krem, 81 tulang) 68 topi bulu, 69 badan nyamuk, 70 belang nyamuk, 71 kayu lambung, 72 kayu gelap, 73 geladak, 74 jas merah, 75 merah tua, 76 kulit Brask, 77 kumis, 78 kuningan, 79 layar, 80 batu, 81 batu terang
        vec3(.16,.15,.27),vec3(.17,.11,.14),vec3(.80,.82,.96),vec3(.74,.40,.24),vec3(.40,.22,.17),vec3(.88,.62,.36),vec3(.88,.25,.17),vec3(.58,.07,.14),vec3(.84,.53,.36),vec3(1.0,.55,.13),vec3(.92,.62,.22),vec3(1.04,.94,.78),vec3(.40,.44,.66),vec3(1.0,.95,.82),
        // 82 baja, 83 baja gelap, 84 rumput gelap, 85 rumput terang, 86 kulit prajurit, 87 tali, 88 bunga, 89 putih biru
        vec3(.62,.68,.84),vec3(.24,.26,.40),vec3(.08,.30,.34),vec3(.22,.60,.46),vec3(1.0,.78,.62),vec3(.74,.58,.38),vec3(1.0,.86,.46),vec3(.86,.94,1.10),
        // 90 jubah zamrud Raja Tock, 91 lapisan gelap, 92 kulit, 93 rambut perak, 94 kuningan, 95 selempang anggur, 96 bata menara, 97 batu krem
        vec3(.10,.44,.52),vec3(.02,.24,.28),vec3(1.0,.72,.55),vec3(.84,.87,.97),vec3(.90,.60,.18),vec3(.74,.10,.20),vec3(.80,.47,.38),vec3(1.0,.88,.70));
    return w[int(v+.5)];
}
vec3 bunga(vec3 Q,vec3 dasar,vec3 kelopak){
    vec2 p=vec2(atan(Q.x,Q.z)*1.15,Q.y*2.6);p.x+=.5*mod(floor(p.y*1.35),2.);p*=vec2(1.35);
    vec2 f=fract(p)-.5,i=floor(p);
    float h=hash(i),a=atan(f.x,f.y)+h*6.;
    float r=length(f);
    vec3 c=dasar;
    if(r<.23+.09*cos(5.*a))c=kelopak;
    if(r<.09)c=vec3(1.,.76,.18);
    return c;
}
// ---- sihir: warna pijar 0 api, 1 ungu, 2 merah gelap, 3 emas, 4 biru petir
vec3 pijar(float v){return v<.5?vec3(1.40,.62,.10):v<1.5?vec3(.86,.22,1.55):v<2.5?vec3(1.20,.12,.10):v<3.5?vec3(1.42,.98,.30):v<4.5?vec3(.70,.88,1.70):v<5.5?vec3(.42,1.50,.72):v<6.5?vec3(.62,.34,1.60):vec3(1.12,1.18,1.28);}   // 5 hijau pemulih, 6 ungu Raja Iblis
vec3 kaliMalam(){return mix(vec3(1.),vec3(.249,.363,.647),storm);}
vec3 kabutMesin(){return mix(mix(air,vec3(1.,.745,.671),dawn*.69),vec3(.157,.261,.489),storm);}
float tebalKabut(vec3 P){float d=length(eye-P);return mix(1.-exp(-mix(.0068,.00153,wide)*max(0.,d-6.)),1.-exp(-.014*d),storm);}
vec3 pancar(vec3 c,vec3 P){float f=tebalKabut(P);return ((c-kabutMesin()*f)/max(1.-f,.004))/kaliMalam();}
float garisLingkar(float r,float a,float w){return smoothstep(w,w*.4,abs(r-a));}
float rune(vec2 p,float ph){                  // 1 = garis bercahaya lingkaran sihir
    float r=length(p),a=atan(p.x,p.y);
    float g=max(garisLingkar(r,.965,.034),max(garisLingkar(r,.80,.024),max(garisLingkar(r,.44,.024),garisLingkar(r,.13,.05))));
    float b=a+ph;
    vec2 q=r*vec2(sin(b),cos(b));
    for(int i=0;i<6;i++){float t=float(i)*1.04719755;vec2 d=vec2(cos(t),sin(t));if(i<3||r<.80)g=max(g,smoothstep(.026,.010,abs(dot(q,d)-.40))*step(r,.80));}
    float c=a*18./6.2831853-ph*2.8;
    vec2 u=vec2(fract(c)-.5,(r-.885)/.055);
    float h=hash(vec2(floor(c),3.));
    if(abs(u.y)<1.&&abs(u.x)<.34){
        float s=min(abs(u.x-.18*sin(9.*h)),min(abs(u.y-(h*1.6-.8))*.5,abs(u.x*1.6+u.y*(h-.5))));
        g=max(g,smoothstep(.16,.07,s));
    }
    float c2=a*10./6.2831853+ph*1.6;
    vec2 w=vec2(fract(c2)-.5,(r-.62)/.10);
    if(length(w)<.62&&length(w)>.42)g=max(g,1.);
    if(length(w)<.18)g=max(g,1.);
    return g;
}
bool lenyapG(int k,vec3 P,float v){
    if(k==301&&burst.y>.02)return abs(P.x+.55*sin(.31*P.z)+.28*sin(.83*P.z+1.)+.12*sin(2.1*P.z+2.))<burst.y*smoothstep(75.,35.,abs(P.z));
    if((k==312||k==313)&&burst.y>.02&&k==312)return abs(P.x+2.2*sin(.045*P.z)+1.1*sin(.13*P.z+1.)+.6*sin(.31*P.z))<burst.y*smoothstep(30.,-20.,P.z);
    if((k==304||k==305)&&v>.01){float n=noise(P.xy*.55+P.z*.31+vec2(0.,-tm*.05))*.6+noise(P.zy*1.3+2.)*.4;return n<v*1.1-.05;}
    return false;
}
bool lenyap(int k,vec3 Q,float v){
    if(k==205){if(v>=.5)return false;float n=noise(Q.xy*.95+vec2(Q.z*.8,-tm*1.1))*.62+noise(Q.zy*2.3+vec2(tm*.7,-tm*1.7))*.38;return n<.47-.80*v;}   // prajurit bayangan: 0 asap, 0,5 ke atas padat
    if(k==209&&glint<.02){float n=noise(vec2(atan(Q.x,Q.z)*3.,Q.y*2.2-tm*.8));return Q.y<.62&&n<.95-1.5*Q.y;}                                         // tepi bawah jubah The Hush berasap
    if(k==163)return noise(Q.xy*.085+Q.z*.07+v*.03)<fract(v)*.92+.06;               // gumpalan asap ungu yang larut
    if(k==164){float r=length(Q.xy);if(r>1.||r>Q.z-floor(Q.z/10.)*10.)return true;return rune(Q.xy,floor(Q.z/10.)*.01)<.5;}
    if(k==165){float t=Q.y,n=noise(vec2(Q.x*.30,t*.18-tm*.35))*.6+noise(vec2(Q.x*.9,t*.5-tm*.8))*.4;return n<.22+.62*t+.55*fract(v);}
    if(k==166){float n=noise(vec2(Q.x*.55-tm*.5,Q.y*.33));return n<.16+.75*fract(v)+.5*abs(Q.y-.5)*(1.-Q.x*.3)-.12-(v>=4.?.12:0.);}
    if(k==172){float n=abs(noise(Q.xy*.17+v)-.5)+.5*abs(noise(Q.xy*.41+v)-.5);return length(Q.xy)>1.||n*2.2+.35*length(Q.xy)>Q.z*.42;}
    return false;
}
// cahaya setempat di malam hari: iring-iringan ungu, lampion jalan, gelombang sihir
vec3 sinar(vec3 P,vec3 n){                    // cahaya obor di sekitar pusat adegan malam
    if(storm<.5)return vec3(0.);
    return vec3(.62,.40,.24)*exp(-length(P.xz-burst.xz)*.040)*exp(-max(0.,P.y-4.)*.05)*(.92+.08*sin(tm*7.));
}
vec3 segiN;                                  // arah bidang datar, diisi makro paint (dFdx hanya ada di tahap gambar)
float bulanRetak(vec3 q,float r){            // retakan menjalar dari bekas telapak
    float n=min(abs(noise(q.xy*.52+3.)-.5)*1.5,abs(noise(q.yx*.31+q.z*.2)-.5)*2.1);
    return step(n,.055*r)*step(length(q.xy-vec2(.05,.05)),1.5*r);
}
float telapak(vec2 p){                       // cap tangan bercakar di muka bulan
    float d=length(p*vec2(1.,.92))-.20;
    for(int i=0;i<4;i++){float a=-.62+.40*float(i);vec2 e=vec2(sin(a),cos(a));float L=.44+.05*float(1-abs(i*2-3)/3);vec2 q=p-e*clamp(dot(p,e),.10,L);d=min(d,length(q)-.058);}
    vec2 e=normalize(vec2(.95,.10));vec2 q=p-e*clamp(dot(p,e),.05,.36);d=min(d,length(q)-.062);
    return d;
}
vec3 terang(){return mix(mix(vec3(1.),vec3(1.05,.84,.80),dawn),storm>.45?vec3(.70,.60,.86):vec3(.80,.72,.88),smoothstep(0.,.25,storm));}
vec3 kabutku(){vec3 a=mix(vec3(1.,.83,.70),vec3(1.10,.56,.42),dawn);return mix(a,storm>.45?vec3(.50,.26,.48):vec3(.56,.38,.52),smoothstep(0.,.25,storm));}
vec3 udara(vec3 c,vec3 P,float s){float f=1.-exp(-.0030*s*max(0.,length(eye-P)-18.));return pancar(mix(c,kabutku(),f*.85),P);}
const vec3 BULAN_D=vec3(.0195,.2385,-.9709);                                       // arah bulan; sama dengan malam.ARAH_BULAN
float lubang(vec2 p){                         // lubang keju
    vec2 i=floor(p),f=fract(p);float d=9.;
    for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){vec2 g=vec2(x,y),o=vec2(hash(i+g),hash(i+g+7.))*.7+.15;d=min(d,length(g+o-f)/(.20+.26*hash(i+g+3.)));}
    return d;
}
float shG=1.;
void malam(inout vec3 col,int k,vec3 P,vec3 n,float nl,float grit,vec3 Q,float v,vec3 L){
    vec3 e=normalize(eye-P);
    if(k==288){                                 // kubah langit malam terang
        vec3 d=normalize(Q);float h=d.y,l=acos(clamp(dot(d,BULAN_D),-1.,1.));
        vec3 c=mix(vec3(.40,.74,.98),vec3(.19,.40,.86),smoothstep(-.02,.20,h));c=mix(c,vec3(.085,.15,.50),smoothstep(.16,.62,h));c=mix(c,vec3(.05,.07,.30),smoothstep(.55,1.,h));
        c+=vec3(.34,.40,.44)*exp(-l*4.6);
        vec2 p=vec2(atan(d.x,-d.z)*1.3,h*6.5+.5*sin(atan(d.x,-d.z)*2.));float a1=awanh(p*.052+vec2(tm*.0016,0.)),a2=awanh(p*.15+a1*.3-vec2(tm*.002,0.)),aw=a1*.6+a2*.4;
        float bima=exp(-pow((d.x*.75+h*.66-.30)*3.4,2.))*smoothstep(.10,.45,h);
        c+=vec3(.20,.16,.42)*bima*(.5+.9*a2);
        for(int j=0;j<2;j++){                   // bintang
            float sk=j==0?26.:54.;vec2 g=vec2(atan(d.x,-d.z)*sk,asin(clamp(h,-1.,1.))*sk*1.12),i=floor(g),f=fract(g)-.5;float r=hash(i+float(j)*31.);
            if(r>(j==0?.80:.72)-.12*bima&&abs(h)<.93){vec2 o=(vec2(hash(i+3.),hash(i+5.))-.5)*.6;float q=length(f-o),z=(j==0?.055:.075)*(.5+hash(i+9.));
                float kd=.72+.28*sin(tm*(1.5+3.*hash(i+2.))+20.*r);c+=vec3(.95,1.0,1.15)*smoothstep(z,z*.25,q)*kd*smoothstep(-.01,.10,h)*(j==0?1.:.6);
                if(j==0&&r>.95)c+=vec3(.7,.85,1.1)*kd*(smoothstep(.016,.0,abs(f.x-o.x))*smoothstep(.20,.0,abs(f.y-o.y))+smoothstep(.016,.0,abs(f.y-o.y))*smoothstep(.20,.0,abs(f.x-o.x)));}
        }
        vec3 w=mix(vec3(.26,.40,.80),vec3(.80,.94,1.16),exp(-l*2.2));c=mix(c,w,smoothstep(.535,.64,aw)*smoothstep(.02,.16,h)*smoothstep(.75,.35,h)*.42*step(-.999,-d.z));
        c=mix(c,c*vec3(.34,.38,.62)+vec3(.0,.01,.05),glint);
        col=pancar(c,P);
    }
    if(k==289){                                 // laut malam: riak bergaris dan jalur cahaya bulan
        float j=length(P.xz-eye.xz),dk=1./(1.+j*.012);vec3 a_=normalize(P-eye);
        float r1=awanh(P.xz*vec2(.010,.026)+vec2(tm*.010,tm*.016)),r2=noise(P.xz*vec2(.034,.10)-vec2(tm*.03,tm*.02)),r3=noise(P.xz*vec2(.11,.30)+vec2(.0,tm*.07));
        float r=r1*.5+r2*.32+r3*.18*dk;
        vec3 c=mix(vec3(.06,.20,.50),vec3(.13,.36,.72),smoothstep(.40,.62,r));
        c=mix(c,vec3(.30,.62,.94),smoothstep(60.,620.,j)*.62);
        float az=atan(a_.x,-a_.z)-atan(BULAN_D.x,-BULAN_D.z),lb=.055+.10*smoothstep(500.,30.,j);
        float jl=exp(-pow(az/lb,2.)),kl=smoothstep(.60-.20*jl,.63-.20*jl,r2*.55+r3*.45);
        c=mix(c,vec3(.78,.96,1.16),kl*jl*.95*step(0.,-a_.z));c+=vec3(.10,.16,.20)*jl*step(0.,-a_.z);
        c=mix(c,vec3(.72,.90,1.08),smoothstep(.655,.675,r)*smoothstep(240.,20.,j)*.55);
        if(v>.01){float b=length(P.xz-burst.xz);}
        c=mix(c,c*vec3(.42,.46,.72),glint);
        col=pancar(c,P);
    }
    if(k==290){                                 // rumput bukit dan tebing batu; v 1 = gundukan
        float n1=noise(P.xz*.055),n2=noise(P.xz*.21+4.),n3=noise(P.xz*.75);float t=smoothstep(.30,.72,n1*.48+n2*.44+n3*.08+.10*nl);
        vec3 c=mix(palet(84.),palet(85.),t);c=mix(c,vec3(.34,.74,.56),smoothstep(.62,.66,n2*.6+n3*.4)*.45);
        vec2 f=fract(P.xz*.62)-.5;vec2 i=floor(P.xz*.62);float hh=hash(i);if(hh>.90&&length(f-(vec2(hash(i+2.),hash(i+4.))-.5)*.5)<.055)c=hh>.95?palet(88.):vec3(1.,.98,1.1);
        float tb=smoothstep(.74,.60,n.y)*(1.-v);       // tebing
        float ly=noise(vec2(P.x*.05+P.z*.05,P.y*.24));vec3 bt=mix(palet(80.),palet(81.),smoothstep(.40,.60,ly*.7+.3*noise(P.xy*.3)));bt*=.72+.40*smoothstep(-.4,.7,nl);
        c=mix(c*mix(vec3(.58,.60,.86),vec3(1.06,1.08,1.04),smoothstep(-.10,.55,nl)*(.35+.65*shG)),bt,tb);
        col=c+.03*grit;
    }
    if(k==291){                                 // bulan: kawah lembut
        vec3 q=normalize(Q);float b=awanh(q.xy*.16+.4)*.6+noise(q.xy*.62)*.4;
        vec3 c=mix(vec3(1.10,1.10,1.02),vec3(.80,.86,1.0),smoothstep(.47,.58,b));
        for(int j=0;j<7;j++){vec2 o=vec2(hash(vec2(float(j),1.)),hash(vec2(float(j),2.)))*1.3-.65;float r=.05+.10*hash(vec2(float(j),3.)),d=length(q.xy-o)/r;c=mix(c,vec3(.72,.78,.96),smoothstep(1.,.86,d)*.75);c+=.10*smoothstep(.16,.0,abs(d-1.05));}
        col=pancar(c,P);
    }
    if(k==292){                                 // isi bulan: keju
        float d=lubang(Q.xy*.040);vec3 c=mix(vec3(1.16,.92,.36),vec3(1.06,.74,.20),noise(Q.xy*.02));
        c=mix(c,mix(vec3(.72,.42,.10),vec3(.94,.62,.18),smoothstep(.55,1.,d)),step(d,1.));c=mix(c,vec3(1.28,1.10,.62),smoothstep(.16,.02,abs(d-1.08)));
        col=pancar(c,P);
    }
    if(k==293){                                 // isi kapal terbelah: lantai, dinding kamar menyala, balok. Q = letak di kapal; v = pijar tepi
        float y=Q.y,x=Q.x;float lt=fract((y+20.)/2.55);vec3 c=mix(vec3(1.16,.74,.36),vec3(.98,.50,.24),smoothstep(.25,.95,lt));
        c*=.92+.10*step(.5,fract(x*.9));c=mix(c,vec3(.50,.25,.18),step(lt,.10));
        c=mix(c,vec3(.58,.30,.20),step(abs(fract(x/3.1+.5)-.5)*3.1,.13));
        vec2 w=vec2(fract(x/3.1+.5)-.5,lt-.60);if(abs(w.x)<.13&&abs(w.y)<.13)c=vec3(1.5,1.2,.66);if(abs(w.x)<.13&&abs(w.y)<.13&&(abs(w.x)<.018||abs(w.y)<.02))c=vec3(.5,.25,.18);
        c=mix(c,vec3(.55,1.15,1.7),clamp(v,0.,1.)*.75);
        col=pancar(c,P);
    }
    if(k==294){                                 // penampang pejal: v = warna palet; lingkaran tahun
        float r=length(Q.xz);vec3 c=palet(mod(v,90.))*1.16;c=mix(c,c*.74,smoothstep(.20,.05,abs(fract(r*3.4+.25*noise(Q.xz*.9))-.5)));
        col=c*mix(L,vec3(1.),.55);
    }
    if(k==295){                                 // awan gempal
        float t=smoothstep(-.55,.85,n.y*.75+.35*nl+.35*(noise(P.xy*.03+P.z*.02)-.5));float l=dot(normalize(P-eye),BULAN_D);
        vec3 c=mix(vec3(.30,.44,.84),vec3(.82,.94,1.14),t);c+=vec3(.16,.20,.22)*smoothstep(.55,1.,l)*(1.-clamp(dot(n,e),0.,1.));
        c=mix(c,vec3(.34,.62,.95),(1.-exp(-.0020*max(0.,length(eye-P)-60.)))*.8);
        c=mix(c,c*vec3(.42,.46,.72),glint);col=pancar(c,P);
    }
    if(k==296){                                 // papan kayu kapal; Q = letak di kapal, v = warna palet
        float g=Q.y*1.15,i=floor(g);vec3 c=palet(v)*(.88+.20*hash(vec2(i,floor(Q.z*.22+hash(vec2(i,2.))*5.))));c*=1.-.30*smoothstep(.10,.03,abs(fract(g)-.5)<.5?min(fract(g),1.-fract(g)):1.);
        col=c*L+.03*grit;
    }
    if(k==297)col=pancar(mix(vec3(.95,.16,.05),vec3(1.75,.86,.30),clamp(v,0.,1.)),P);   // cahaya hangat nyamuk
    if(k==298){                                 // layar: Q.xy -1..1, lambang kumis jenderal
        vec2 q=Q.xy;vec3 c=palet(79.);if(abs(abs(q.x)-.86)<.085)c=palet(74.);
        vec2 p=vec2(abs(q.x),q.y+.02);float u=clamp(p.x/.56,0.,1.),yy=.10-.30*u+.52*u*u*u,w=.155*(1.-pow(u,2.2))+.012;if(p.x<.58&&abs(p.y-yy)<w)c=palet(75.);
        c*=.90+.12*smoothstep(-.9,.9,q.y)+.05*sin(q.x*9.);col=c*mix(L,vec3(1.),.45);
    }
    if(k==299){                                 // sayap nyamuk
        vec3 c=vec3(.76,.95,1.16);float a=atan(Q.x,Q.y),r=length(Q.xy);if(abs(fract(a*2.2)-.5)<.09||abs(r-.72)<.05)c=vec3(.42,.62,.92);col=pancar(c*.96,P);
    }
}

// ------------------------------------------------------------ gurun senja (video "Zems's Shadow Just Quit"). normalBlend = jam: 0 senja, .25 malam, .6 siang, 1 senja lagi
float malamku(){return smoothstep(.05,.20,normalBlend)*smoothstep(.45,.32,normalBlend);}
float siangku(){return smoothstep(.45,.58,normalBlend)*smoothstep(.92,.78,normalBlend);}
vec3 jamku(vec3 c){return mix(mix(c,c*vec3(.22,.27,.58),malamku()),c*vec3(1.10,1.22,1.24),siangku());}
vec3 langitGurun(vec3 d){
    float h=d.y,s=dot(normalize(vec3(d.x,0.,d.z)+1e-5),normalize(vec3(light.x,0.,light.z)))*.5+.5,l=acos(clamp(dot(d,light),-1.,1.));
    vec3 a=mix(vec3(1.02,.56,.46),vec3(.80,.38,.52),smoothstep(.02,.20,h));a=mix(a,vec3(.42,.24,.56),smoothstep(.14,.46,h));a=mix(a,vec3(.16,.13,.40),smoothstep(.40,.95,h));       // sisi yang membelakangi matahari
    vec3 b=mix(vec3(1.50,.92,.40),vec3(1.22,.52,.24),smoothstep(.0,.20,h));b=mix(b,vec3(.84,.28,.38),smoothstep(.16,.46,h));b=mix(b,vec3(.34,.17,.46),smoothstep(.42,.95,h));
    vec3 c=mix(a,b,smoothstep(.35,.95,s));
    vec2 p=vec2(atan(d.x,-d.z)*1.15,h*9.+.35*sin(atan(d.x,-d.z)*3.));float w=awanh(p*vec2(.16,.13)+vec2(tm*.0022,0.))*.62+awanh(p*vec2(.42,.40)+3.-vec2(tm*.003,0.))*.38;      // awan panjang tipis
    float aw=smoothstep(.525,.60,w)*smoothstep(.015,.10,h)*smoothstep(.80,.35,h);
    c=mix(c,mix(vec3(1.18,.62,.50),vec3(1.52,.98,.50),smoothstep(.3,1.,s)),aw*.62);c=mix(c,mix(vec3(.62,.30,.50),vec3(1.05,.40,.26),s),smoothstep(.60,.66,w)*aw*.55);
    vec3 m=mix(vec3(.10,.16,.40),vec3(.03,.05,.20),smoothstep(0.,.6,h));
    vec3 t=mix(vec3(.96,.86,.70),vec3(.26,.58,.96),smoothstep(.0,.42,h));t=mix(t,vec3(1.10,1.08,1.02),aw*.7);
    for(int j=0;j<2;j++){float sk=j==0?26.:54.;vec2 g=vec2(atan(d.x,-d.z)*sk,asin(clamp(h,-1.,1.))*sk*1.12),i=floor(g),f=fract(g)-.5;float r=hash(i+float(j)*31.);      // bintang: malam, dan samar di puncak langit senja
        if(r>.74&&abs(h)<.93){vec2 o=(vec2(hash(i+3.),hash(i+5.))-.5)*.6;float q=length(f-o),z=.065*(.5+hash(i+9.));float bt=smoothstep(z,z*.25,q);m+=vec3(.95,1.,1.15)*bt*smoothstep(.0,.10,h);c+=vec3(.8,.7,.9)*bt*smoothstep(.45,.85,h)*.7;}}
    c=mix(mix(c,m,malamku()),t,siangku());
    float sj=(1.-malamku())*(1.-siangku());
    c+=sj*(vec3(1.10,.46,.14)*.75*exp(-l*3.2)+vec3(1.2,.75,.30)*.55*exp(-l*9.));c=mix(c,vec3(2.10,1.52,.78),sj*smoothstep(.1235,.1190,l));c=mix(c,vec3(2.2,1.9,1.3),sj*smoothstep(.12,.02,l)*.6);
    return c;
}
float sobek(float z){return .55*sin(.31*z)+.28*sin(.83*z+1.)+.12*sin(2.1*z+2.);}              // garis jurang; sama dengan gurun.sobek
void gurun(inout vec3 col,int k,vec3 P,vec3 n,float nl,float grit,vec3 Q,float v){
    vec3 e=normalize(eye-P);float j=length(P-eye);vec3 hz=normalize(vec3(P.x-eye.x,.0,P.z-eye.z));
    vec3 tepi=jamku(mix(vec3(.96,.50,.46),vec3(1.40,.78,.36),smoothstep(.3,1.,dot(hz,normalize(vec3(light.x,0.,light.z)))*.5+.5)));
    float kb=1.-exp(-.0042*max(0.,j-34.));
    if(k==300){vec3 c=langitGurun(normalize(Q));col=pancar(mix(c,c*vec3(.34,.28,.58),glint),P);}
    if(k==301){                                 // pasir merah beriak
        float n1=awanh(P.xz*.020),n2=awanh(P.xz*.045+4.);
        float rk=sin((P.x*.55+P.z*1.9)*1.15+2.6*n2+1.6*n1),dk=smoothstep(60.,10.,j);
        float lit=smoothstep(.02,.24,nl+.055*rk*dk)*shG;
        vec3 t=mix(vec3(1.13,.55,.30),vec3(1.25,.68,.38),smoothstep(.25,.75,awanh(P.xz*.020)*.6+awanh(P.xz*.06+4.)*.4));t=mix(t,vec3(1.08,.47,.27),smoothstep(.50,.72,awanh(P.xz*.030+9.))*.35);
        vec3 s=mix(vec3(.46,.19,.32),vec3(.56,.25,.34),smoothstep(.35,.65,n2));
        vec3 c=mix(s,t,lit);c+=vec3(.10,.065,.035)*smoothstep(.55,.95,rk)*dk*lit;c-=vec3(.055,.05,.02)*smoothstep(-.60,-.97,rk)*dk;
        vec2 f=fract(P.xz*.9)-.5,i=floor(P.xz*.9);float hh=hash(i);if(hh>.93&&length((f-(vec2(hash(i+2.),hash(i+4.))-.5)*.5)*vec2(1.,1.5))<.07*hash(i+6.)+.02)c*=.62;     // kerikil
        if(v<-.5)c*=.9;
        c=jamku(c)+.03*grit;
        if(burst.y>.02){float b=abs(P.x+sobek(P.z))-burst.y;c=mix(c,vec3(.45,1.02,1.55),smoothstep(1.6,.0,b)*burst.z*.55);}
        col=pancar(mix(c,tepi,kb*.92),P);
    }
    if(k==302||k==303||k==308){                 // batu pilar berlapis; 303 penampang; 308 dinding jurang
        float y=Q.y+.35*noise(Q.xz*.10+v)*3.+.25*sin(atan(Q.x,Q.z)*3.+v);float b=fract(y*.155+v*.31),b2=noise(vec2(y*.11,v*.7+.2));
        vec3 c=mix(vec3(.98,.42,.20),vec3(1.12,.60,.32),b2);c=mix(c,vec3(.80,.27,.17),smoothstep(.10,.06,abs(b-.30)));c=mix(c,vec3(1.22,.82,.52),smoothstep(.07,.045,abs(b-.72)));c=mix(c,vec3(.70,.22,.17),smoothstep(.03,.015,abs(b-.52)));
        float cr=noise(vec2(atan(Q.x,Q.z)*1.6+v,Q.y*.035));c*=.90+.16*smoothstep(.40,.60,cr);c*=1.-.28*smoothstep(.030,.0,abs(cr-.5))*step(k,302.);
        float lit=smoothstep(-.10,.42,nl)*(k==302?mix(.45,1.,shG):1.);
        vec3 w=c*mix(vec3(.46,.34,.58),vec3(1.16,1.04,.90),lit);w+=vec3(.50,.20,.26)*.35*pow(1.-clamp(dot(n,e),0.,1.),3.);
        if(k==303){float r=length(Q.xz);w=mix(vec3(1.22,.72,.42),vec3(1.05,.54,.30),smoothstep(.20,.06,abs(fract(r*.75+.3*noise(Q.xz*.5))-.5)))*mix(.80,1.,lit);if(v>50.)w=mix(w,vec3(.5,1.05,1.6),.0);}
        if(k==308){w=c*mix(vec3(.50,.40,.62),vec3(.85,.72,.66),smoothstep(-14.,0.,P.y));w=mix(w,vec3(.30,.95,1.70),smoothstep(-4.,-24.,P.y)*.95*burst.z+.12*burst.z);}
        w=jamku(w)+.02*grit;col=pancar(mix(w,tepi,kb),P);
    }
    if(k==304||k==305||k==306||k==307){         // bayangan Zems: 304 badan, 305 garis tepi, 306 mata dan mulut, 307 cahaya ungu
        float nv=clamp(dot(n,e),0.,1.);
        vec3 c=mix(vec3(.075,.040,.150),vec3(.135,.070,.260),smoothstep(-.5,.9,n.y*.6+.5*nl)+.25*(noise(P.xy*.25+tm*.06)-.5));
        c+=vec3(.42,.18,.95)*pow(1.-nv,2.4)*.85;
        if(k==305)c=mix(vec3(.42,.17,.98),vec3(.74,.42,1.45),.5+.5*sin(P.y*3.-tm*4.+P.x*2.));
        if(k==306)c=mix(vec3(1.05,1.0,1.25),vec3(1.5,1.45,1.6),clamp(v,0.,1.));
        if(k==307)c=mix(vec3(.34,.08,.80),vec3(1.00,.62,1.75),clamp(v,0.,1.));
        if(k!=306&&k!=307&&glint>.001)c=mix(c,c*.9,glint);
        col=pancar(c,P);
    }
    if(k==309)col=pancar(mix(vec3(1.5,.55,.12),vec3(1.8,1.2,.45),clamp(v,0.,1.)),P);      // mata raksasa batu
}

// ------------------------------------------------------------ kuil di atas awan (video "Zems Has No Powers for 60 Seconds"). normalBlend = jam: 0 pagi, .25 malam, .6 siang
vec3 jamkuil(vec3 c){return mix(c,c*vec3(.20,.27,.60),malamku());}
vec3 langitKuil(vec3 d){
    float h=d.y,l=acos(clamp(dot(d,light),-1.,1.));
    vec3 c=mix(vec3(1.16,.90,.74),vec3(.66,.86,1.06),smoothstep(-.06,.20,h));c=mix(c,vec3(.22,.56,.98),smoothstep(.14,.62,h));c=mix(c,vec3(.10,.34,.84),smoothstep(.55,1.,h));
    float az=atan(d.x,-d.z)/6.2831853;float w=awanh(vec2(az*2.+tm*.0030,h*1.08))*.62+awanh(vec2(az*5.-tm*.004,h*2.9)+3.)*.38;
    float aw=smoothstep(.535,.60,w)*smoothstep(-.02,.08,h)*smoothstep(.95,.55,h);
    vec3 a=mix(vec3(.84,.84,1.0),vec3(1.16,1.10,1.06),smoothstep(.56,.70,w));c=mix(c,a,aw*.92);
    vec3 m=mix(vec3(.16,.24,.54),vec3(.03,.06,.24),smoothstep(0.,.6,h));
    for(int j=0;j<2;j++){float sk=j==0?26.:54.;vec2 g=vec2(atan(d.x,-d.z)*sk,asin(clamp(h,-1.,1.))*sk*1.12),i=floor(g),f=fract(g)-.5;float r=hash(i+float(j)*31.);
        if(r>.74&&abs(h)<.93){vec2 o=(vec2(hash(i+3.),hash(i+5.))-.5)*.6;float q=length(f-o),z=.065*(.5+hash(i+9.));m+=vec3(.95,1.,1.15)*smoothstep(z,z*.25,q)*smoothstep(.0,.10,h);}}
    c+=(vec3(1.0,.72,.40)*.34*exp(-l*3.)+vec3(1.,.8,.5)*.4*exp(-l*10.))*(1.-malamku());c=mix(c,vec3(2.0,1.8,1.35),smoothstep(.085,.080,l)*(1.-malamku()));
    return mix(c,m,malamku());
}
float hl(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);}   // derau halus
vec2 bata(vec2 p,vec2 u){p/=u;p.x+=.5*mod(floor(p.y),2.);vec2 f=fract(p),i=floor(p);vec2 d=min(f,1.-f)*u;return vec2(min(d.x,d.y),hash(i));}   // jarak ke siar, acakan per bata
void ruangMenara(inout vec3 col,int k,vec3 P,vec3 n,float nl,float grit,float v,vec3 W){
    bool lt=abs(n.y)>.6;vec2 p=lt?P.xz:abs(n.x)>.6?P.zy:P.xy;float n1=hl(p*.35+v),n2=hl(p*1.3+4.);vec3 c;float j=length(W-eye);
    if(k==323){vec2 b=bata(p,vec2(1.9,.95));c=mix(vec3(.50,.52,.80),vec3(.70,.66,.92),b.y*.7+.3*n1);c=mix(c,vec3(.30,.28,.52),smoothstep(.09,.04,b.x));
        float lp=exp(-.55*length(vec2(mod(P.y,8.)-4.,min(abs(P.z-2.9),abs(P.z+2.9)))));c*=.86+.95*lp*vec3(1.3,1.0,.55);c=mix(c,vec3(.22,.17,.40),smoothstep(14.,60.,j)*.80);col=pancar(c+.015*grit,W);return;}
    if(v<.5){vec2 b=bata(p,lt?vec2(2.2,2.2):vec2(1.7,.95));c=mix(vec3(.40,.50,.52),vec3(.60,.68,.62),b.y*.65+.35*n1);c=mix(c,vec3(.20,.27,.34),smoothstep(.10,.045,b.x));if(!lt)c=mix(c,vec3(.34,.62,.34),smoothstep(.60,.72,n1)*.7);
        float ob=0.;for(int i=0;i<3;i++)ob+=exp(-.42*length(vec2(P.y-4.9,P.z-(2.9+4.45*float(i)))));if(abs(n.x)>.6)c+=c*vec3(.55,1.4,.55)*min(ob,1.3)*.75;}
    else if(v<1.5){float f=abs(fract(p.x*.22+.35*hl(p*.35))-.5)*2.;float g=abs(fract(p.y*.16+p.x*.10+.3*n1)-.5)*2.;c=mix(vec3(.52,.80,1.06),vec3(.84,.98,1.16),smoothstep(.25,.75,.5*f+.5*g));c=mix(c,vec3(1.10,1.14,1.20),smoothstep(.035,.0,abs(f-.5))+.5*smoothstep(.03,.0,abs(g-.4)));if(lt)c*=vec3(.86,.94,1.02);}
    else if(v<2.5){float f=min(abs(hl(p*.52+3.)-.5)*1.5,abs(hl(p.yx*.95+1.)-.5)*2.1);c=mix(vec3(.34,.19,.24),vec3(.50,.27,.28),n1);c=mix(c,vec3(1.7,.62,.12),smoothstep(.075,.030,f)*(.85+.15*sin(tm*3.+P.x)));c+=vec3(.26,.08,.02)*smoothstep(.22,.04,f);}
    else if(v<3.5){c=mix(vec3(.16,.44,.30),vec3(.34,.66,.34),smoothstep(.35,.65,n1*.6+n2*.4));c=mix(c,vec3(.62,.84,.40),smoothstep(.68,.74,n2)*.8);if(lt)c=mix(c,vec3(.46,.38,.26),smoothstep(.45,.6,hl(p*.5+9.))*.7);}
    else if(v<4.5){vec2 f=fract(p/1.05),i=floor(p/1.05);float s=min(min(f.x,1.-f.x),min(f.y,1.-f.y));bool q=mod(i.x+i.y,2.)<.5;c=lt?(q?vec3(1.02,.66,.74):vec3(1.06,1.02,1.0)):P.y<3.2?(q?vec3(1.03,.70,.77):vec3(1.05,.78,.83)):vec3(1.06,1.03,1.0);c=mix(c,vec3(.80,.62,.72),smoothstep(.045,.02,s)*.8);c+=.08*smoothstep(.3,.1,length(f-vec2(.25,.75)));}
    else if(v<5.5){c=lt?(P.y<1.?mix(vec3(.30,.46,.66),vec3(.36,.54,.74),step(.5,hash(floor(p*.8)))):vec3(1.,.96,.88)):mix(vec3(1.04,.92,.70),vec3(1.0,.86,.58),step(.5,fract(p.x*.55)));if(!lt&&P.y<2.4)c=mix(vec3(.66,.42,.28),vec3(.52,.32,.22),step(.94,fract(p.x*.55)));if(!lt&&abs(P.y-2.45)<.12)c=vec3(.46,.28,.20);}
    else if(v<6.5){vec2 b=bata(p,lt?vec2(3.,3.):vec2(3.4,1.8));c=mix(vec3(.42,.28,.62),vec3(.60,.42,.78),b.y*.6+.4*n1);c=mix(c,vec3(.24,.14,.42),smoothstep(.13,.06,b.x));c*=mix(1.25,.72,smoothstep(8.,40.,P.z*sign(P.z)));}
    else if(v<7.5){float f=hl(p*.6+vec2(0.,tm*.5))*.6+hl(p*1.7-vec2(tm*.3,tm*.6))*.4;c=mix(vec3(1.5,.42,.08),vec3(1.9,1.25,.30),smoothstep(.45,.62,f));col=pancar(c,P);return;}
    else if(v<8.5){vec2 b=bata(p,lt?vec2(3.2,3.2):vec2(3.6,1.8));c=mix(vec3(.62,.34,.44),vec3(.80,.46,.50),b.y*.6+.4*n1);c=mix(c,vec3(.36,.16,.32),smoothstep(.13,.06,b.x));}
    else {vec2 f=fract(p/2.0),i=floor(p/2.0);float s=min(min(f.x,1.-f.x),min(f.y,1.-f.y));c=lt?(mod(i.x+i.y,2.)<.5?vec3(1.02,.94,.82):vec3(.34,.62,.66)):mix(vec3(.92,.84,.72),vec3(1.02,.94,.82),n1);if(!lt)c=mix(c,vec3(.70,.56,.50),smoothstep(.03,.012,s)*.7);if(!lt&&P.y<2.2)c=mix(vec3(.28,.56,.60),c,.15);}
    c*=mix(vec3(.80,.76,.94),vec3(1.06,1.03,.99),smoothstep(-.5,.6,nl));if(n.y>.6)c*=1.04;
    if(n.y>.6)c*=mix(vec3(.60,.56,.80),vec3(1.),shG);
    col=pancar(c+.012*grit,P);
}
void kuil(inout vec3 col,int k,vec3 P,vec3 n,float nl,float grit,vec3 Q,float v){
    vec3 e=normalize(eye-P);float j=length(P-eye);
    vec3 tepi=jamkuil(vec3(.96,.92,.96));float kb=1.-exp(-.0052*max(0.,j-60.));
    if(k==310){vec3 c=langitKuil(normalize(Q));col=pancar(mix(c,c*vec3(.26,.30,.62),glint),P);return;}
    if(k==320){                                 // menyala: 0 kuning lampu, 1 merah, 2 hijau, 3 putih hangat, 4 biru, 5 merah muda, 6 kaca jendela
        vec3 c=v<.5?vec3(1.55,.92,.28):v<1.5?vec3(1.7,.26,.18):v<2.5?vec3(.45,1.55,.50):v<3.5?vec3(1.45,1.36,1.14):v<4.5?vec3(.45,1.02,1.62):v<5.5?vec3(1.55,.40,1.10):mix(vec3(1.45,.70,.40),vec3(.95,.38,1.05),.5+.5*sin(P.y*.55+P.z*.9));
        col=pancar(c*(.94+.06*nl),P);return;}
    if(k==321||k==323){ruangMenara(col,k,k==323?Q:P,n,nl,grit,v,P);return;}
    if(k==322){vec3 d=normalize(Q);float h=d.y;vec3 c=mix(vec3(1.35,.62,.52),vec3(.86,.34,.66),smoothstep(-.10,.22,h));c=mix(c,vec3(.32,.18,.56),smoothstep(.16,.75,h));
        float az=atan(d.x,-d.z)/6.2831853,w=awanh(vec2(az*2.4+tm*.004,h*1.3))*.62+awanh(vec2(az*6.-tm*.005,h*3.4)+3.)*.38;c=mix(c,mix(vec3(.42,.20,.52),vec3(1.25,.62,.72),smoothstep(.56,.72,w)),smoothstep(.52,.60,w)*.85);col=pancar(c,P);return;}
    if(k==311){                                 // garis Zems: v 0 padam .. 1 menyala
        vec3 c=mix(vec3(.24,.28,.40),vec3(.34,.40,.54),smoothstep(-.3,.8,nl));
        vec3 b=mix(vec3(.05,.34,1.05),vec3(.50,1.10,1.75),clamp(v*1.1-.1,0.,1.));col=pancar(mix(c,b,smoothstep(.02,.30,v)),P);return;}
    if(k==312){                                 // lautan awan dan awan gempal
        float a=awanh(P.xz*.030+vec2(tm*.004,0.)),b=awanh(P.xz*.095+a-vec2(tm*.006,0.)),h=(P.y+17.)/6.;
        float t=smoothstep(-.35,.95,nl+.30*n.y+.55*(b-.5));
        vec3 c=mix(vec3(.66,.72,1.0),vec3(1.14,1.08,1.06),t);if(v<.5)c=mix(c*vec3(.90,.92,1.),c,smoothstep(.35,.62,a*.5+b*.5));
        c=mix(c,vec3(1.20,1.06,.94),.35*pow(1.-clamp(dot(n,e),0.,1.),2.5));c=jamkuil(c);
        if(burst.y>.02){float q=abs(P.x+2.2*sin(.045*P.z)+1.1*sin(.13*P.z+1.)+.6*sin(.31*P.z))-burst.y*smoothstep(30.,-20.,P.z);c=mix(c,vec3(.50,1.06,1.6),smoothstep(5.,0.,q)*burst.z);}
        col=pancar(mix(c,tepi,kb*.8),P);}
    if(k==313){                                 // lembah hijau jauh di bawah awan
        float a=noise(P.xz*.012),b=noise(P.xz*.045+4.);vec3 c=mix(vec3(.30,.62,.34),vec3(.66,.82,.40),smoothstep(.3,.7,a));c=mix(c,vec3(.16,.44,.36),smoothstep(.55,.66,b));
        float s=abs(P.x+22.*sin(P.z*.021)+9.*sin(P.z*.05));c=mix(c,vec3(.36,.78,1.1),smoothstep(7.,5.,s));
        col=pancar(mix(jamkuil(c),vec3(.62,.80,1.0),.28),P);}
    if(k==314){                                 // ubin batu melingkar
        float r=length(P.xz),a=atan(P.x,P.z),n1=noise(P.xz*.05),n2=noise(P.xz*.21+3.),n3=noise(P.xz*.7);
        float R=r/1.55,br=floor(R),nk=max(6.,floor(br*5.2)),s=a*nk/6.2831853+.5*mod(br,2.)+hash(vec2(br,2.)),h=hash(vec2(floor(s),br));
        float sm=min(min(fract(s),1.-fract(s))*6.2831853*r/nk,min(fract(R),1.-fract(R))*1.55)+.05*(n3-.5);
        vec3 c=mix(vec3(.84,.76,.74),vec3(1.0,.92,.84),h*.7+.3*n1);c=mix(c,vec3(.72,.70,.82),step(.86,h)*.6);c*=1.-.07*smoothstep(.45,.7,n3);
        float g=smoothstep(.115,.05,sm);c=mix(c,vec3(.52,.46,.56),g*.85);c+=.06*smoothstep(.20,.13,sm)*(1.-g);
        float w=smoothstep(.13,.07,abs(r-4.35))+smoothstep(.13,.07,abs(r-5.05));float z=abs(fract(a*16./6.2831853)-.5)*2.;w+=smoothstep(.16,.06,abs(r-4.7-.24*(z*2.-1.)))*.9;
        c=mix(c,vec3(.30,.52,.62)*(.85+.3*n3),clamp(w,0.,1.)*.75);
        c=mix(c,vec3(.50,.66,.42),smoothstep(.60,.70,n2)*smoothstep(13.,20.,r)*.75);
        float lit=smoothstep(.05,.40,nl)*shG;c*=mix(vec3(.52,.52,.80),vec3(1.10,1.03,.94),lit);
        col=pancar(mix(jamkuil(c)+.02*grit,tepi,kb),P);}
    if(k==315||k==316||k==317||k==318||k==319){
        float n1=noise(Q.xy*.16+Q.z*.11+v),n2=noise(Q.xz*.45+Q.y*.33);vec3 c,sh_=vec3(.54,.50,.78),hi=vec3(1.12,1.04,.94);
        if(k==315){c=v<.5?vec3(.82,.74,.74):v<1.5?vec3(.94,.86,.80):v<2.5?vec3(.86,.78,.80):vec3(.96,.89,.84);c*=.90+.20*n1;c*=1.-.14*smoothstep(.56,.66,n2);if(v>2.5)c=mix(c,vec3(.62,.72,.56),smoothstep(.55,.72,n1)*smoothstep(2.2,.4,Q.y)*.6);}
        if(k==316){c=mix(vec3(1.05,.96,.88),vec3(.86,.78,.78),smoothstep(.3,.7,n2));}
        if(k==317){float x=abs(fract(Q.x*1.55)-.5)*2.,y=fract(length(Q.yz)*1.7+.1*x);c=mix(vec3(.07,.30,.40),vec3(.20,.60,.66),smoothstep(.95,.25,x));c*=.80+.32*smoothstep(.0,.25,y);}
        if(k==318){float y=Q.y+5.*noise(Q.xz*.05);c=mix(vec3(.50,.46,.62),vec3(.72,.66,.74),n1);c=mix(c,vec3(.42,.38,.56),smoothstep(.10,.03,abs(fract(y*.11)-.5)));c=mix(c,vec3(.40,.58,.44),smoothstep(.35,.75,n.y)*step(v,.5)*.8);if(v>.5)c=mix(c,vec3(1.08,1.08,1.14),smoothstep(41.,44.,Q.y+9.*noise(Q.xz*.10)));}
        if(k==319){float s=sin(Q.y*13.+3.2*noise(Q.xz*1.1+v)+2.4*sin(atan(Q.x,Q.z)*2.+v));c=mix(vec3(1.04,.55,.13),vec3(.17,.10,.13),smoothstep(.45,.62,s));if(v>.5)c=mix(c,vec3(1.04,.94,.78),smoothstep(.1,-.25,Q.y+.25*abs(Q.x)));}
        float lit=smoothstep(-.12,.45,nl)*(k==319?1.:mix(.55,1.,shG));
        vec3 w=c*mix(sh_,hi,lit);w+=vec3(.26,.24,.34)*.40*pow(1.-clamp(dot(n,e),0.,1.),3.);
        col=pancar(mix(jamkuil(w)+.015*grit,tepi,kb*(k==318?.62:1.)),P);}
}
void lukis(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit,vec3 Q,float v){
    if(k==20){
        float lit=smoothstep(.42,1.02,col.r);
        vec3 L=mix(vec3(.50,.46,.70),vec3(1.12,1.04,.94),lit);
        vec2 p=P.xz*vec2(1.75,2.5);
        p.x+=.5*mod(floor(p.y),2.);
        vec2 f=abs(fract(p)-.5),i=floor(p);
        float h=hash(i),tepi=max(f.x,f.y)+.07*(noise(P.xz*.6)-.5);
        vec3 c=mix(vec3(.40,.38,.50),vec3(.66,.61,.70),h*.8+.2*a);
        c*=1.-.55*smoothstep(.40,.47,tepi);
        c*=.86+.28*noise(P.xz*.035);
        float trotoar=smoothstep(6.4,6.6,abs(P.x))*step(abs(P.x),60.);
        c=mix(c,c*vec3(.92,.90,.86)*1.12,trotoar);
        if(P.x>100.&&P.x<300.){                 // halaman rumah tukang sapu: tanah dan rumput
            float g=smoothstep(.42,.60,noise(P.xz*.05+.2));
            c=mix(vec3(.72,.54,.40)*(.9+.2*a),vec3(.34,.52,.24)*(.85+.3*a),g);
        }
        c*=mix(vec3(1.),vec3(.40,.36,.52)/vec3(.249,.363,.647),storm*step(P.x,300.));
        col=c*L+.04*grit;
        // batu basah memantulkan cahaya
        col+=storm*.10*vec3(.5,.35,.9)*smoothstep(.55,.75,noise(P.xz*.09))*(1.-smoothstep(.36,.44,tepi));
    }
    if(k==21){
        vec3 g=mix(vec3(.34,.30,.48),vec3(.46,.42,.62),smoothstep(-2.,40.,P.y));
        col=g*(.62+.55*smoothstep(-.3,.7,nl))+.06*(a-.5);
    }
    if(k==47||k==44)col*=1.22;
    if(k>=80&&k<=160){
        vec3 L=max((col-.067*grit)/ink,vec3(0.));
        vec3 c=vec3(.5);
        if(k<=83){
            float t=smoothstep(.1,1.7,P.y);
            c=k==80?mix(vec3(.19,.50,.11),vec3(.56,.85,.22),t)
             :k==81?mix(vec3(.09,.36,.13),vec3(.30,.70,.17),t)
             :k==82?mix(vec3(.38,.48,.10),vec3(.95,.78,.20),t)
             :vec3(1.,.74,.23);
            L=mix(L,vec3(.95,.93,.9),.25);
        }
        if(k==84)c=mix(vec3(.60,.41,.20),vec3(.93,.72,.40),.5+.35*sin(P.y*31.+4.*sin(P.x*7.+P.z*5.))+.4*(a-.5));
        if(k==85)c=vec3(.13,.11,.20);
        if(k==86||k==92||k==98){
            vec2 q=vec2(atan(n.x,n.z)*.6121,P.y);
            c=vec3(.13,.40,.42);
            if(abs(fract(q.x*2.6)-.5)<.13)c=vec3(.08,.22,.31);
            if(abs(fract(q.y*2.6)-.5)<.13)c*=.62;
            if(abs(fract(q.x*2.6)-.5)<.025||abs(fract(q.y*2.6)-.5)<.025)c=vec3(.98,.86,.55);
        }
        if(k==92)c=c.grb*vec3(1.35,.62,.9);
        if(k==98)c=c.bbr*vec3(1.75,1.25,.75);
        if(k==89)c=vec3(1.05);
        if(k==90)c=mix(vec3(.10,.40,.16),vec3(.40,.72,.20),smoothstep(-.3,.8,n.y));
        if(k==91)c=mix(vec3(.80,.62,.33),vec3(.95,.80,.48),.5+.5*sin(P.y*9.));
        if(k==93)c=mix(vec3(.55,.37,.17),vec3(.93,.74,.36),smoothstep(.0,.6,P.y));
        if(k==94)c=mix(vec3(.42,.47,.58),vec3(.90,.95,1.02),smoothstep(-.5,.8,nl+.3*n.y));
        if(k==95)c=mix(vec3(.80,.62,.38),vec3(.95,.80,.55),.5+.5*sin(P.y*40.)*sin(P.x*40.));
        if(k==96)c=vec3(1.,.55,.10);
        if(k==97)c=mix(vec3(.16,.48,.52),vec3(.24,.62,.63),.5+.5*sin(P.y*29.));
        if(k==100){                             // bulu serak: cokelat emas, ujung sayap bergaris
            c=mix(vec3(.80,.47,.20),vec3(.98,.70,.34),smoothstep(-.4,.9,n.y));
        }
        if(k==109)c=mix(vec3(.46,.25,.14),vec3(.66,.40,.20),smoothstep(-.4,.9,n.y));
        if(k==113)c=mix(vec3(.50,.48,.58),vec3(.86,.83,.86),smoothstep(-.6,.8,n.y));
        if(k==112)c=vec3(.30,.13,.12);
        if(k==87)c=vec3(.34,.36,.52);
        if(k==88)c=vec3(.84,.86,.98);
        if(k==110)c=vec3(.11,.17,.42);
        if(k==111)c=mix(vec3(.86,.12,.12),vec3(1.,.27,.18),smoothstep(-.5,.8,nl));
        if(k==101)c=vec3(1.04,.97,.86);
        if(k==103)c=mix(vec3(.60,.50,.47),vec3(.82,.70,.62),smoothstep(-.5,.8,n.y));
        if(k==104)c=vec3(1.,.63,.60);
        if(k==108)c=vec3(1.,.74,.34);
        if(k==95||k==101||k==103||k==100||k==109)L=mix(L,vec3(1.,.97,.92),.45);
        if(k==120||k==121||k==130){
            float d=Q.x;
            float r1=noise(vec2(P.x*.012+tm*.008,P.z*.036-tm*.014));
            float r2=noise(vec2(P.x*.028-tm*.010,P.z*.075+tm*.009));
            c=mix(vec3(.24,.78,.80),vec3(.03,.36,.64),smoothstep(0.,4.5,d));
            c=mix(c,vec3(.05,.30,.58),v);
            c+=vec3(.05,.09,.09)*smoothstep(.56,.66,r1)*(1.-smoothstep(.70,.80,r1));
            c+=vec3(.30,.32,.30)*smoothstep(.70,.75,r2)*smoothstep(.50,.62,r1)*(1.-smoothstep(60.,220.,length(eye-P)));
            if(k==120){
                float g=d+.07*sin(P.x*.23+tm*.9)+.035*sin(P.x*.71-tm*.6);
                float buih=1.-smoothstep(.10,.30,g);
                float g2=abs(g-(.62+.22*sin(tm*.8)));
                buih=max(buih,.75*(1.-smoothstep(.03,.12,g2)));
                buih=max(buih,Q.z*smoothstep(.35,.62,noise(P.xz*.034+vec2(tm*.03,-tm*.05))));
                c=mix(c,vec3(1.04),buih);
            }
            if(k==121){                         // muka ombak besar: alur air ke atas dan bibir berbuih
                float s=Q.x,h=Q.y;
                c=mix(vec3(.02,.27,.52),vec3(.12,.66,.78),smoothstep(.05,.95,h));
                float alur=sin(P.x*1.35+1.6*sin(h*5.+P.x*.31)-2.*h);
                c+=vec3(.10,.17,.17)*smoothstep(.35,.95,alur);
                c-=vec3(.02,.08,.09)*smoothstep(.45,.98,-alur);
                float tepi=.085+.05*sin(P.x*.9+tm*2.)+.045*sin(P.x*2.3-tm*3.);
                tepi=max(tepi,.03);
                float buih=1.-smoothstep(tepi*.55,tepi,abs(s-.5)-.02);
                buih=max(buih,.9*(1.-smoothstep(.03,.10,s))*smoothstep(.30,.55,noise(vec2(P.x*.08,tm*.3))));
                buih=max(buih,.8*step(.55,s)*smoothstep(.52,.64,noise(vec2(P.x*.04,P.z*.03-tm*.05))));
                c=mix(c,vec3(1.05),clamp(buih,0.,1.));
                L=mix(L,vec3(1.,.99,.97),.45);
            }
            if(k==130){                         // potongan samping kolam contoh
                c=mix(vec3(.03,.30,.60),vec3(.20,.72,.84),smoothstep(-2.6,.6,Q.y));
                if(Q.z>-.10)c=vec3(1.05);
                L=mix(L,vec3(1.),.7);
            }else L=mix(L,vec3(1.03,1.,.97),.55);
        }
        if(k==122){                             // beton
            c=mix(vec3(.66,.65,.68),vec3(.84,.81,.78),a);
            if(abs(n.y)<.5){
                float u=abs(n.z)>.5?P.x:P.z;
                float g=min(abs(fract(u/4.)-.5)*4.,abs(fract(P.y/2.5)-.5)*2.5);
                c*=1.-.30*(1.-smoothstep(.02,.06,.5*min(2.-abs(fract(u/4.)-.5)*4.,1.25-abs(fract(P.y/2.5)-.5)*2.5)));
                c*=1.-.10*smoothstep(.55,.85,noise(vec2(u*.08,P.y*.011)));
                if(v>0.)c*=mix(vec3(1.),vec3(.52,.58,.68),smoothstep(v+.4,v-.4,P.y+.5*noise(vec2(u*.07,.3)))*step(n.z,-.5));
            }
        }
        if(k==123)c=mix(vec3(.80,.12,.06),vec3(1.05,.36,.14),smoothstep(-.4,.9,n.y));
        if(k==124){                             // penggaris
            c=vec3(1.,.79,.17);
            float y=Q.y*v;                      // v = garis per satuan
            float t=abs(fract(y)-.5);
            float panjang=mod(floor(y)+30.,5.)<.5?.24:.42;
            if(t>.38&&Q.x>.17-panjang&&abs(n.z)>.5)c=vec3(.16,.10,.16);
        }
        if(k==125)c=mix(vec3(.45,.55,.68),vec3(.93,.92,.90),smoothstep(-.5,.7,nl));
        if(k==126){                             // daun pintu baja
            c=mix(vec3(.12,.36,.42),vec3(.18,.47,.50),a);
            if(abs(n.z)>.5){
                if(Q.y<-2.75)c=fract((Q.x+Q.y)*.55)<.5?vec3(1.,.74,.10):vec3(.13,.11,.17);
                else if(abs(fract(Q.y*.45)-.5)>.45||abs(fract(Q.x*.34+.5)-.5)>.46)c*=.6;
            }
        }
        if(k==127)c=mix(vec3(.60,.60,.68),vec3(.84,.83,.86),a+.2*n.y);
        if(k==128){float g=atan(Q.x,Q.z)*8./6.2832;c=fract(g)<.5?vec3(1.05,.98,.88):(v==0.?vec3(1.,.33,.24):v==1.?vec3(.08,.66,.70):vec3(1.,.68,.12));}
        if(k==129)c=palet(v);
        if(k==129&&v<9.5)c*=.95+.05*sin(P.y*11.);
        if(k==131)c=mix(vec3(.62,.44,.26),vec3(.96,.78,.50),smoothstep(-3.,0.,Q.y)+.12*sin(Q.y*9.));
        if(k==132)c=v==0.?vec3(1.10,.16,.10):vec3(1.15,.55,.06);
        if(k==134){                             // rompi proyek
            c=vec3(1.,.42,.08);
            if(abs(Q.y-.40)<.050||abs(Q.y-.70)<.050)c=vec3(.93,.95,.72);
            if(abs(Q.x)<.050&&Q.z>0.)c=palet(1.);
            if(abs(abs(Q.x)-.055)<.008&&Q.z>0.)c=ink*1.6;
        }
        if(k==135)c=v<.5?bunga(Q,vec3(.86,.22,.42),vec3(1.,.90,.80)):v<1.5?bunga(Q,vec3(.06,.52,.62),vec3(1.,.62,.36)):bunga(Q,vec3(1.,.80,.30),vec3(.95,.34,.40));
        if(k==136)c=v<.5?(fract(Q.y*5.2)<.5?palet(0.):palet(4.)):(fract(Q.y*6.)<.42?palet(3.):palet(4.));
        if(k==138){                             // seragam dinas
            c=palet(10.)*1.06;
            if(v<.5&&Q.z>0.){
                float x=abs(Q.x);
                if(x<.011)c*=.62;
                if(x<.022&&abs(fract(Q.y*5.5)-.5)<.075)c=vec3(.45,.32,.18);
                vec2 s_=vec2(x-.175,Q.y-.69);
                float kotak=max(abs(s_.x)/.082,abs(s_.y)/.082);
                if(kotak<1.&&(kotak>.86||abs(s_.y-.040)<.007))c*=.62;
                if(abs(Q.x+.175)<.055&&abs(Q.y-.835)<.022)c=Q.y>.835?vec3(.9,.12,.12):vec3(1.);
            }
            if(abs(Q.y-.245)<.030&&v<.5)c=vec3(.28,.17,.12);
        }
        if(k>=134&&k<=138)L=mix(L,vec3(1.,.98,.95),.25);
        if(k==129&&(v>17.5&&v<19.5||v>14.5&&v<15.5))L=mix(L,vec3(1.,.98,.95),.5);
        if(k==125||k==123||k==132)L=mix(L,vec3(1.,.98,.95),k==132?.8:.35);
        if(k==141){                             // cat truk yang mengilap
            c=v==0.?vec3(.90,.07,.07):vec3(1.,.97,.90);
            float g=fract((Q.x+Q.y*1.1+Q.z*.55)*.42+.12);
            c+=vec3(.50,.40,.40)*smoothstep(.0,.03,g)*(1.-smoothstep(.10,.13,g))+vec3(.32,.26,.26)*smoothstep(.17,.19,g)*(1.-smoothstep(.21,.23,g));
            L=mix(L,vec3(1.),.35);
        }
        if(k==142){                             // kaca
            float g=fract((Q.x+Q.y)*.55);
            c=mix(vec3(.16,.30,.46),vec3(.50,.76,.92),smoothstep(-.5,.6,Q.y));
            if(g<.16||(g>.24&&g<.29))c+=vec3(.35);
            
            L=mix(L,vec3(1.),.5);
        }
        if(k==145){                             // kemeja kotak-kotak
            vec2 q=vec2(atan(Q.x,Q.z)*2.2,Q.y*4.6);
            float g=step(.5,fract(q.x*1.2))+step(.5,fract(q.y));
            c=g<.5?vec3(.86,.16,.13):g<1.5?vec3(.60,.08,.10):vec3(.24,.06,.10);
        }
        if(k==146){                             // jaket pemadam
            c=v<.5?vec3(.78,.60,.34):vec3(.20,.20,.27);
            if(abs(Q.y-.36)<.060||abs(Q.y-.74)<.060)c=abs(Q.y-.36)<.030||abs(Q.y-.74)<.030?vec3(.93,.96,1.):vec3(.90,1.,.18);
            if(abs(Q.x)<.012&&Q.z>0.)c*=.5;
        }
        if(k==148){                             // papan bahaya api
            c=Q.x<.2?vec3(.25,.70,.28):Q.x<.4?vec3(.16,.48,.84):Q.x<.6?vec3(1.,.84,.18):Q.x<.8?vec3(1.,.50,.10):vec3(.92,.12,.10);
            if(abs(fract(Q.x*5.+.5)-.5)<.035)c=ink;
            L=mix(L,vec3(1.),.5);
        }
        if(k==149){                             // domino
            c=vec3(1.04,1.,.92);
            if((v<.5&&abs(Q.z)>.16)||(v>.5&&abs(Q.x)>.16)){
                vec2 q=vec2(v>.5?Q.z:Q.x,Q.y);
                if(abs(q.y)<.025)c=ink*1.5;
                vec2 t=vec2(abs(q.x)-.26,abs(abs(q.y)-.55)-.27);
                if(length(t)<.095)c=ink*1.4;
                if(q.y>0.&&length(vec2(q.x,q.y-.55))<.095)c=ink*1.4;
            }
            L=mix(L,vec3(1.),.35);
        }
        if(k==150){                             // bulu kambing
            c=palet(v)*(.97+.05*smoothstep(.45,.6,noise(Q.xy*.9+Q.zx*.7)));
            if(v>33.5)L=mix(L,vec3(1.,.97,.93),.45);
        }
        if(k==151)c=mix(vec3(.62,.66,.76),vec3(1.10,1.12,1.16),smoothstep(-.5,.8,nl))+.35*step(.62,fract((Q.x+Q.y)*1.3)); // krom
        if(k==152){vec2 q=vec2(atan(Q.x,Q.z)*4.,Q.y*9.);c=v<.5?vec3(.60,.50,.80):palet(v);if(v<.5&&abs(fract(q.x+q.y*.5)-.5)+abs(fract(q.y*.5)-.5)<.32)c=vec3(.98,.90,.62);}
        if(k==153){c=palet(v)*(.93+.09*step(.5,fract(P.y*1.7)));}            // papan kayu dinding
        if(k==154){float g=step(.5,fract(Q.x*1.15));c=mix(palet(v),palet(34.),g);}      // tenda bergaris
        if(k==155)c=palet(v)*(.88+.16*step(.5,fract(P.y*2.4+.5*floor(P.x+P.z))));   // atap sirap
        if(k==145||k==146||k==152||k==155)L=mix(L,vec3(1.,.98,.95),.25);
        if(k==133)c=vec3(.72,.92,.98);
        if(k==133)L=mix(L,vec3(1.),.7);
        if(k==89||k==103||k==104)L=mix(L,vec3(1.,.97,.95),k==89?.75:.35);
        if(k==113)L=mix(L,vec3(1.,.97,.95),.7);
        if((k==129||k==153)&&(v>3.5&&v<4.5||v>33.5))L=mix(L,vec3(1.,.97,.92),.45);
        col=c*L+.03*grit;
        col*=mix(vec3(1.),(k==153||k==155||k==122?vec3(.46,.38,.62):k==129||k==133||k==150||k==154?vec3(.66,.60,.74):vec3(.58,.54,.68))/vec3(.249,.363,.647),storm);
        if(k==157||k==158){                      // rambut Zems: v = kuatnya wujud kekuatan. 157 gumpal (Q.x 0 pangkal .. 1 ujung), 158 dasar rambut. v+10 = helai khasnya
            float w=mod(v,10.),u=k==157?clamp(Q.x,0.,1.):.12,un=k==157?.22+.78*u:.24,h=step(9.5,v),s=smoothstep(-.35,.75,nl);
            vec3 biasa=mix(mix(vec3(.50,.58,.78),palet(58.),smoothstep(-.10,.45,nl)),mix(vec3(.05,.30,.74),palet(65.),s),h);   // putih dengan bayangan biru abu
            biasa*=mix(vec3(.74,.79,.90),vec3(1.),smoothstep(.02,.42,u))*mix(vec3(1.),L,.40);biasa+=.02*grit;
            vec3 nyala=mix(mix(vec3(.03,.16,.62),vec3(.07,.44,1.16),s),mix(vec3(.10,.46,1.10),vec3(.36,.92,1.56),s),smoothstep(.30,.95,un));   // sisi terang dan gelap tetap terbaca seperti rambut putihnya
            nyala=mix(nyala,mix(vec3(.30,.70,1.24),vec3(.92,1.16,1.40),s),h);
            col=mix(biasa*mix(vec3(1.),vec3(1.02,1.02,1.16)/vec3(.249,.363,.647),storm),pancar(nyala,P),clamp(w,0.,1.));
        }
        if(k==156)col=pancar(mix(vec3(.05,.34,.95),vec3(.45,1.02,1.62),clamp(v,0.,1.)),P);   // cahaya biru Zems, v = terang
        if(k==120){                             // laut jauh: kabut mesin diimbangi supaya warnanya menyatu dengan langit
            float jauh=length(eye-P),f=1.-exp(-mix(.0068,.00153,wide)*max(0.,jauh-6.));
            col*=mix(vec3(1.),vec3(.80,.66,.74),dawn);
            vec3 kabut=mix(air,vec3(1.,.745,.671),dawn*.69),laut_=mix(vec3(.50,.76,.96),vec3(.93,.60,.50),dawn);
            vec3 mau=mix(col,laut_,.80*f);
            col=(mau-kabut*f)/max(1.-f,.004);
        }
    }
    if(k==50||k==51||k==37)col*=1.25;
    if(k>=20&&k!=21&&k<161)col+=(.35+.65*min(col*1.6,vec3(1.)))*sinar(P,n)*(.62+.38*n.y)/kaliMalam()*.85;
    if(k==142&&v>.5&&(storm>.5||P.x>300.))col=pancar(mix(vec3(1.22,.70,.20),vec3(1.30,.98,.42),smoothstep(-.5,.5,Q.y))*(.75+.3*hash(floor(P.xz*.5))),P);
    if(k==105){                                 // bulan
        vec3 q=normalize(Q);float b=noise(q.xy*.30+.4)*.6+noise(q.xy*.8)*.4;
        col=pancar(mix(vec3(1.12,.84,.98),vec3(.86,.58,.86),smoothstep(.45,.60,b)),P);
    }
    if(k==161){                                 // api berwarna: v 0 api, 1 ungu, 2 merah gelap, 3 emas
        float nv=clamp(dot(n,normalize(eye-P)),0.,1.),t=Q.y+.10*sin(Q.x*9.+tm*6.);
        vec3 inti=v<.5?vec3(1.55,1.22,.46):v<1.5?vec3(1.10,.80,1.70):v<2.5?vec3(1.50,.60,.14):v<3.5?vec3(1.62,1.40,.74):vec3(1.25,1.50,1.70);
        vec3 badan=v<.5?vec3(1.40,.60,.08):v<1.5?vec3(.78,.18,1.35):v<2.5?vec3(1.10,.13,.06):v<3.5?vec3(1.40,.86,.18):vec3(.40,.95,1.55);
        vec3 ujung=v<.5?vec3(1.05,.20,.05):v<1.5?vec3(.36,.07,.86):v<2.5?vec3(.16,.02,.06):v<3.5?vec3(1.15,.55,.08):vec3(.12,.38,1.10);
        vec3 c=mix(inti,badan,smoothstep(.10,.45,t));
        c=mix(c,ujung,smoothstep(.45,.95,t));
        c=mix(ujung,c,smoothstep(.15,.55,nv));
        c=mix(c,inti,smoothstep(.72,.92,nv)*(1.-smoothstep(.20,.55,t)));
        col=pancar(c,P);
    }
    if(k==162)col=pancar(pijar(v),P);
    if(k==163){
        float nv=clamp(dot(n,normalize(eye-P)),0.,1.),w=floor(v);
        vec3 g=w<.5?vec3(.24,.07,.44):w<1.5?vec3(.13,.10,.19):w<2.5?vec3(1.10,.70,.20):vec3(.62,.70,.84),t=w<.5?vec3(.86,.34,1.36):w<1.5?vec3(.50,.42,.62):w<2.5?vec3(1.5,1.2,.6):vec3(1.12,1.16,1.22);
        if(w>3.5){g=vec3(.20,.18,.20);t=vec3(.60,.55,.55);}
        float s=noise(Q.xy*.16+Q.z*.11+tm*.03);
        float d=noise(Q.xy*.085+Q.z*.07+v*.03)-(fract(v)*.92+.06);
        vec3 c=mix(g,t,clamp(.10+.62*smoothstep(-.35,.85,n.y+.9*(s-.5))+.25*smoothstep(.45,.1,nv),0.,1.));
        c=mix(w>.5&&w<1.5?vec3(.62,.52,.74):w>3.5?vec3(.95,.55,.32):w>2.5?vec3(.95,1.02,1.12):vec3(1.05,.55,1.55)*(w<.5?1.:.8),c,smoothstep(.0,.045,d));
        col=pancar(c,P);
    }
    if(k==164)col=pancar(pijar(v)*1.12*(.9+.15*sin(tm*9.)),P);
    if(k==165){float t=Q.y;col=pancar(mix(pijar(floor(v))*1.25,floor(v)>.5&&floor(v)<1.5?vec3(.30,.06,.85):vec3(1.,.16,.05),smoothstep(.05,.7,t)),P);}
    if(k==166){float t=abs(Q.y-.5)*2.;col=pancar(mix(vec3(1.6,1.35,.75),v>=1.&&v<2.?vec3(.80,.2,1.4):v>=3.&&v<4.?vec3(1.50,.92,.14):v>=4.?vec3(.18,.62,1.55):vec3(1.32,.30,.06),smoothstep(.05,.75,t)),P);if(v>=4.)col=mix(col,pancar(vec3(1.35,1.6,1.75),P),smoothstep(.45,.0,t));}
    if(k==167){                                 // kulit Raja Iblis: arang dengan retakan lava
        vec3 q=Q*2.3;
        float n1=abs(noise(q.xy*.13+q.z*.05)-.5),n2=abs(noise(q.zy*.21+q.x*.07+.3)-.5);
        float r=min(n1*1.1,n2*1.5+.01);
        float nv=clamp(dot(n,normalize(eye-P)),0.,1.);
        vec3 batu=mix(vec3(.13,.07,.12),vec3(.34,.15,.20),smoothstep(-.4,.8,nl+.3*n.y));
        batu+=vec3(.55,.10,.22)*pow(1.-nv,2.5)*(.4+.6*v);
        float panas=smoothstep(.034+.02*sin(tm*3.+q.y),.0,r)*v;
        vec3 c=mix(batu,mix(vec3(1.25,.26,.05),vec3(1.65,1.05,.32),smoothstep(.5,1.,panas)),smoothstep(.12,.6,panas));
        col=pancar(c,P);
    }
    if(k==168)col=pancar(v<.5?vec3(1.35,1.02,.30):v<1.5?vec3(1.05,.62,1.60):v<2.5?vec3(.75,1.25,1.15):v<3.5?vec3(1.62,1.38,.55):vec3(1.5,.32,.12),P);
    if(k==169){                                 // kubah langit malam negeri iblis
        vec3 d=normalize(Q);float h=d.y;
        vec2 p=d.xz/max(h+.22,.08);
        float s=noise(p*.055+vec2(tm*.0030,tm*.0016)),s2=noise(p*.15+s*.35-vec2(tm*.004,0.)),aw=s*.62+s2*.38;
        vec3 c=mix(vec3(.62,.17,.46),vec3(.27,.09,.45),smoothstep(-.02,.20,h));
        c=mix(c,vec3(.055,.035,.17),smoothstep(.14,.72,h));
        c=mix(c,mix(vec3(.38,.12,.52),vec3(.92,.36,.72),smoothstep(.55,.72,aw)),smoothstep(.47,.66,aw)*.62*smoothstep(.0,.16,h)*(1.-.5*smoothstep(.5,.9,h)));
        vec2 g=vec2(atan(d.x,d.z)*26.,h*46.),gi=floor(g),gf=fract(g)-.5;float hs=hash(gi);
        if(hs>.80)c+=vec3(1.05,.95,1.15)*exp(-dot(gf,gf)*(60.+140.*fract(hs*37.)))*(.6+.4*sin(tm*2.+hs*90.))*smoothstep(.05,.25,h)*(1.-smoothstep(.46,.60,aw));
        col=pancar(c,P);
    }
    if(k==170)col=pancar(vec3(1.25,1.10,1.75),P);
    if(k==171){                                 // emas zirah
        float g=clamp(dot(n,normalize(eye-P)),0.,1.);
        vec3 c=mix(vec3(.52,.24,.07),vec3(1.12,.72,.18),smoothstep(-.6,.5,nl+.25*n.y));
        c=mix(c,vec3(1.5,1.24,.62),smoothstep(.80,.96,dot(n,normalize(light+vec3(0.,.5,0.)+normalize(eye-P)))));
        c+=vec3(.42,.20,.05)*pow(1.-g,2.);
        col=c*mix(vec3(1.),vec3(.80,.66,.70)/vec3(.249,.363,.647),storm)+sinar(P,n)*.5/kaliMalam();
    }
    if(k==175){                                 // jubah Raja Iblis: lambang tanduk emas dan ujung menyala
        vec2 p=vec2(Q.x,(Q.y-.40)*1.55);
        vec3 c=mix(vec3(.78,.10,.16),vec3(.46,.05,.14),smoothstep(.1,.9,Q.y));
        float lipat=.5+.5*sin(Q.x*17.+2.*Q.y);c*=.80+.28*lipat;
        float r=length(p),t=0.;
        t=max(t,smoothstep(.035,.018,abs(r-.52)));
        vec2 h=vec2(abs(p.x),p.y);
        t=max(t,smoothstep(.02,.0,max(length(h-vec2(.10,-.06))-.27,-(length(h-vec2(.02,-.12))-.235)))*step(.05,h.x)*step(h.y,.10));
        t=max(t,smoothstep(.02,.0,length(p*vec2(1.,.85)-vec2(0.,.12))-.17));
        t*=1.-smoothstep(.0,.02,.045-length(h-vec2(.07,.11)))*1.;
        t*=1.-smoothstep(.0,.015,.03-abs(p.y-.23))*step(abs(p.x),.07)*step(.5,fract(p.x*18.));
        t=max(t,smoothstep(.93,.95,abs(Q.x)));
        c=mix(c,vec3(1.15,.74,.20),t);
        float api_=Q.y-.86+.07*abs(sin(Q.x*13.))+.02*sin(tm*5.+Q.x*9.);
        c=mix(c,vec3(1.3,.52,.10),smoothstep(.0,.03,api_));c=mix(c,vec3(1.5,1.1,.4),smoothstep(.07,.10,api_));
        col=c*mix(vec3(1.),vec3(.86,.70,.78)/vec3(.249,.363,.647),storm)*(.72+.35*smoothstep(-.4,.7,nl));
        col+=.35*sinar(P,n)/kaliMalam();
    }
    if(k==172)col=pancar(mix(vec3(1.5,.62,.10),vec3(1.7,1.3,.5),smoothstep(.5,.0,length(Q.xy))),P);
    if(k==173)col=pancar(vec3(1.45,.80,.26)*(v<.5?1.:.8),P);                          // lampion
    if(k==174){float g=.5+.5*sin(Q.x*9.);col=mix(vec3(1.02,.62,.30),vec3(.70,.33,.15),smoothstep(.6,-.4,nl+.2*n.y));col+=vec3(.45,.32,.22)*smoothstep(.02,.0,abs(fract(Q.x*.16+.1)-.18)-.035)+vec3(.05)*g;col*=mix(vec3(1.),vec3(.80,.74,.60)/vec3(.249,.363,.647),storm);col+=.4*sinar(P,n)/kaliMalam();} // panci tembaga
    if(k>=180&&k<=187){
        vec3 L=clamp((col-.067*grit)/ink,vec3(0.),vec3(1.6));
        vec3 e=normalize(eye-P);
        if(k==180){                             // kaca hitam bersegi
            vec3 f=segiN;if(dot(f,e)<0.)f=-f;
            float nv=clamp(dot(f,e),0.,1.),sp=pow(max(dot(reflect(-normalize(light),f),e),0.),14.);
            vec3 c=mix(vec3(.055,.045,.13),vec3(.27,.20,.52),smoothstep(-.35,.95,dot(f,normalize(light))));
            c+=vec3(.30,.55,.95)*.55*smoothstep(.55,.95,abs(f.y))+vec3(.95,.98,1.25)*sp*.9+vec3(.62,.30,1.10)*pow(1.-nv,3.)*.8;
            vec3 q=Q*2.6;float n1=abs(noise(q.xy*.17+q.z*.09)-.5),n2=abs(noise(q.zy*.23+q.x*.1+.3)-.5);
            float r=smoothstep(.030,.0,min(n1,n2*1.4+.008))*v;
            c=mix(c,vec3(.80,.42,1.75),r);
            col=c;
        }
        if(k==181){                             // naga: v 0 badan, 2 selaput sayap; Q.x panjang, Q.y perut ke punggung
            vec3 c=mix(vec3(.04,.46,.52),vec3(.16,.76,.72),smoothstep(-.4,.9,n.y));
            vec2 u=vec2(Q.x*46.,Q.z*9.);u.x+=.5*mod(floor(u.y),2.);vec2 w=fract(u)-.5;
            c*=.86+.20*smoothstep(.55,.20,length(w));
            if(Q.y<-.42)c=mix(vec3(1.,.80,.42),vec3(.92,.62,.30),step(.5,fract(Q.x*30.)));
            if(v>1.5){c=mix(vec3(1.05,.46,.24),vec3(1.10,.74,.34),clamp(Q.y,0.,1.));c*=.90+.12*sin(Q.x*22.);}
            col=c*mix(L,vec3(1.,.98,.95),v>1.5?.55:.30);
        }
        if(k==182){                             // lautan awan
            float a1=noise(P.xz*.010+tm*.004),a2=noise(P.xz*.027-tm*.006),h=.6*a1+.4*a2;
            vec3 c=mix(vec3(.66,.72,.94),vec3(1.03,1.01,1.02),smoothstep(.34,.62,h));
            c=mix(c,vec3(1.,.90,.88),smoothstep(.60,.78,h)*.5);
            c=mix(c,c*vec3(1.02,.66,.66),dawn*.75);c=mix(c,vec3(.24,.20,.44)*(.7+.6*h),storm);
            col=c;
        }
        if(k==183){                             // bulan: v = parahnya retakan 0..1
            vec3 q=normalize(Q);float b=noise(q.xy*.30+.4)*.6+noise(q.yz*.8)*.4;
            vec3 c=mix(vec3(1.03,.99,.90),vec3(.84,.80,.86),smoothstep(.45,.60,b));
            c*=.74+.30*smoothstep(-.6,.6,dot(n,normalize(light)));
            float r=clamp(v,0.,1.);
            if(r>.01&&q.z>0.){
                if(bulanRetak(q,r)>.5)c=vec3(.20,.16,.34);
                float d=telapak(q.xy);if(d<0.)c=mix(vec3(.34,.28,.50),vec3(.52,.46,.66),smoothstep(-.06,0.,d));else if(d<.022)c=vec3(.18,.14,.30);
            }
            col=pancar(c*.93,P);                 // tanpa kabut, supaya bulan tetap terang
        }
        if(k==184){                             // pulau melayang: rumput di atas, batu berlapis di bawah
            float g=smoothstep(.55,.78,n.y);
            vec3 r_=mix(vec3(.60,.44,.42),vec3(.84,.66,.55),.5+.5*sin(P.y*1.7+2.*noise(P.xz*.08)));
            vec3 h=mix(vec3(.36,.66,.24),vec3(.62,.86,.32),noise(P.xz*.06));
            h=mix(h,vec3(.78,.90,.42),smoothstep(.62,.72,noise(P.xz*.16+4.)));
            if(v>.5&&v<1.5)h=mix(vec3(.70,.66,.62),vec3(.86,.80,.70),noise(P.xz*.06));     // tandus
            if(v>1.5){h=vec3(.33,.28,.46)*(.9+.3*noise(P.xz*.07));r_=mix(vec3(.24,.19,.36),vec3(.40,.31,.52),.5+.5*sin(P.y*1.7));}
            col=mix(r_,h,g)*mix(L,vec3(1.,.98,.95),.22);
        }
        if(k==185){                             // batu: 0 pualam hangat, 1 kastel gelap, 2 aspal, 3 lantai awan
            vec3 c=v<.5?vec3(.94,.87,.76):v<1.5?vec3(.37,.32,.52):v<2.5?vec3(.25,.24,.34):vec3(.95,.95,1.03);
            c*=.92+.14*noise(P.xz*.22+P.y*.31);
            if(v>.5&&v<1.5&&n.y>.7){vec2 p=P.xz*.42;p.x+=.5*mod(floor(p.y),2.);vec2 f=abs(fract(p)-.5);c*=1.-.45*smoothstep(.455,.49,max(f.x,f.y));c*=.9+.2*hash(floor(p));}
            if(v>1.5&&v<2.5&&n.y>.7){c*=1.;if(abs(P.x-600.)<.14&&fract(P.z*.16)<.55)c=vec3(.98,.86,.50);if(abs(abs(P.x-600.)-6.6)<.12)c=vec3(.80,.78,.82);}
            col=c*mix(L,vec3(1.,.98,.95),v>2.5?.6:.20);
        }
        if(k==186){                             // keju
            float a_=noise(Q.xz*3.1);
            vec3 c=mix(vec3(1.08,.80,.26),vec3(1.10,.62,.16),smoothstep(.52,.70,a_));
            c=mix(c,vec3(.93,.25,.10),smoothstep(.40,.44,length(Q.xz)));
            col=c*mix(L,vec3(1.),.62);
        }
        if(k==187)col=palet(v)*mix(L,vec3(1.),.75);                                        // warna rata, terang
    }
    if(k>=190&&k<=198){
        vec3 L=clamp((col-.067*grit)/ink,vec3(0.),vec3(1.6));
        vec3 malam=mix(vec3(1.),vec3(.66,.60,.78)/vec3(.249,.363,.647),storm);
        if(k==190){                             // tanah: 0 menurut letak, 2 batu tembok
            vec3 c;
            float n1=noise(P.xz*.055),n2=noise(P.xz*.21+3.),n3=noise(P.xz*.62);
            if(v>1.5){
                vec2 p=vec2(P.z*.42,P.y*.80);p.x+=.5*mod(floor(p.y),2.);vec2 f=abs(fract(p)-.5);
                c=mix(vec3(.55,.53,.60),vec3(.74,.70,.70),hash(floor(p)))*(1.-.5*smoothstep(.42,.49,max(f.x,f.y)));
            }else if(P.z>500.){                 // taman latihan
                c=mix(vec3(.42,.70,.28),vec3(.66,.86,.36),n1);
                c=mix(c,vec3(.78,.90,.44),smoothstep(.60,.72,n2)*.6);
                float r=length(P.xz-vec2(0.,1000.));
                float g=smoothstep(13.5,13.1,r+1.2*(n2-.5));
                vec3 k_=vec3(.93,.88,.78)*(.93+.10*step(.5,fract(r*.9)));
                c=mix(c,k_,g);
                c=mix(c,vec3(.45,.40,.34),smoothstep(.35,.0,abs(r-13.4)));
            }else{
                float x=P.x;
                vec3 p_=mix(vec3(.34,.50,.22),vec3(.58,.66,.28),n1);
                p_=mix(p_,vec3(.86,.12,.14),smoothstep(.50,.60,n2)*.85);
                p_=mix(p_,vec3(1.05,.30,.20),smoothstep(.62,.72,n3)*smoothstep(.46,.56,n2));
                float jalan=smoothstep(5.6,4.4,abs(P.z)+1.4*(n1-.5));
                p_=mix(p_,vec3(.72,.55,.40)*(.88+.22*n3),jalan);
                vec3 h=vec3(.80,.74,.70)*(.90+.14*n3);
                vec2 q=P.xz*.34;q.x+=.5*mod(floor(q.y),2.);vec2 f=abs(fract(q)-.5);
                h*=1.-.30*smoothstep(.44,.49,max(f.x,f.y));h*=.92+.14*hash(floor(q));
                c=mix(p_,h,smoothstep(-4.2,-3.6,x));
            }
            col=c*mix(L,vec3(1.,.98,.95),.18)*malam;
        }
        if(k==192){                             // genting: 0 biru kelabu, 1 kelabu tua, 2 hijau tembaga, 3 bubungan
            vec3 c=v<.5?vec3(.27,.36,.50):v<1.5?vec3(.30,.31,.42):v<2.5?vec3(.24,.50,.46):vec3(.40,.44,.54);
            if(v<2.5&&Q.y>0.){float g=abs(fract(Q.x*1.15)-.5);c*=.72+.62*smoothstep(.12,.34,g);c*=1.-.28*step(.86,fract(Q.y*9.));}
            if(Q.y<0.)c=vec3(.52,.32,.24)*(.8+.3*step(.5,fract(Q.x*.9)));
            col=c*mix(L,vec3(1.,.98,.95),.22)*malam;
        }
        if(k==194){                             // kulit oni: 0 merah, 1 biru, 2 hijau, 3 kelabu ungu, 4 cawat harimau, 6 semangka
            vec3 c=v<.5?vec3(.90,.24,.18):v<1.5?vec3(.24,.46,.82):v<2.5?vec3(.36,.66,.36):v<3.5?vec3(.56,.48,.66):vec3(1.,.70,.20);
            if(v<3.5)c*=.88+.20*smoothstep(-.4,.9,n.y);
            if(v>3.5&&v<5.){float g=sin(Q.x*17.+3.*sin(Q.y*13.));c=mix(c,vec3(.14,.10,.12),step(.55,g));}
            if(v>5.){float a_=atan(Q.y,Q.z)*8./6.2832;c=mix(vec3(.30,.66,.24),vec3(.08,.30,.13),smoothstep(.12,.04,abs(fract(a_+.16*noise(Q.xy*4.))-.5)-.10));}
            col=c*mix(L,vec3(1.,.97,.94),.25)*malam;
        }
        if(k==195){                             // zirah laka bersusun: 0 hitam emas, 1 merah, 2 biru, 3 putih
            vec3 c=v<.5?vec3(.12,.11,.17):v<1.5?vec3(.80,.12,.13):v<2.5?vec3(.16,.27,.50):vec3(.95,.93,.88);
            vec3 t=v<.5?vec3(.98,.70,.22):v<1.5?vec3(1.,.90,.66):vec3(.92,.94,1.);
            float b=fract(Q.y*7.5);
            c*=.80+.42*smoothstep(.0,.8,b);
            float x=abs(n.x)>abs(n.z)?Q.z:Q.x;
            if(b<.20)c=mix(c,t,step(.42,fract(x*11.))*.92);
            c+=vec3(.34,.32,.38)*pow(max(0.,dot(n,normalize(normalize(light)+normalize(eye-P)))),22.);
            col=c*mix(L,vec3(1.,.98,.96),v<.5?.45:.25)*mix(malam,malam*1.15,step(v,.5));
        }
        if(k==196){                             // gunung jauh, kabut mesin diimbangi
            float nn=noise(P.xz*.05)+.5*noise(P.xy*.09),t=Q.y+.10*(nn-.75);
            vec3 b=mix(vec3(.30,.42,.42),vec3(.42,.46,.66),smoothstep(.10,.45,t));
            vec3 c=mix(b,vec3(1.04,1.04,1.10),smoothstep(.60,.66,t+.05*sin(atan(Q.x,Q.z)*11.)));
            c*=.62+.52*smoothstep(-.35,.75,nl);
            vec3 udara=mix(vec3(.66,.80,.98),vec3(1.02,.72,.62),dawn);
            c=mix(c,udara,mix(.30,.40,smoothstep(.5,.0,Q.y)));
            c*=mix(vec3(1.),vec3(1.,.82,.80),dawn*.8);
            c=mix(c,c*vec3(.16,.20,.38),storm);
            col=pancar(c,P);
        }
        if(k==197){                             // bilah: v 0 kelabu tumpul, 1 emas menyala
            float g=.5+.5*dot(n,normalize(light));
            vec3 baja=mix(vec3(.42,.45,.54),vec3(.84,.88,.96),g)+.22*step(.55,fract(Q.y*3.+Q.x*.3))*step(Q.x,.1);
            baja*=mix(.80,1.,smoothstep(.0,.3,v+.2));
            if(Q.x>.45)baja=mix(baja,vec3(1.02),.55);
            vec3 emas=mix(vec3(1.50,1.02,.30),vec3(1.70,1.58,1.10),smoothstep(-.2,.9,Q.x));
            col=mix(baja*malam*mix(L,vec3(1.),.5),pancar(emas,P),smoothstep(.02,.98,v));
        }
        if(k==198){                             // kubah badai; glint = lebar belahan langit
            vec3 d=normalize(Q);float h=d.y;
            vec2 p=d.xz/max(h+.20,.07);
            float a1=noise(p*.055+vec2(tm*.010,tm*.006)),a2=noise(p*.16+a1*.28-vec2(tm*.014,0.)),aw=a1*.55+a2*.45;
            vec3 c=mix(vec3(.06,.08,.18),vec3(.26,.30,.50),smoothstep(.36,.66,aw));
            c=mix(c,vec3(.44,.36,.60),smoothstep(.62,.76,aw)*.7);
            c=mix(mix(kabutMesin(),vec3(.95,.60,.48),v*.6),c,smoothstep(-.01,.16,h));
            float ufuk=smoothstep(.15,.98,-d.x)*smoothstep(.62,-.02,h)*v;
            vec3 pagi=mix(vec3(1.45,.80,.36),vec3(1.05,.42,.46),smoothstep(.0,.36,h));
            c=mix(c,pagi*(.80+.45*smoothstep(.40,.62,aw)),ufuk);
            c+=vec3(.34,.20,.16)*v*smoothstep(.62,.78,aw)*smoothstep(-.4,.8,-d.x);
            if(glint>0.){
                float w=glint,x=abs(.995*d.z+.099*d.x+.05*(a2-.5)*w)-w*(.28+.9*max(h,0.));
                vec3 biru=mix(vec3(1.18,.86,.66),vec3(.42,.68,1.02),smoothstep(.02,.55,h));
                c=mix(biru,c,smoothstep(-.004,.004,x)*1.);
                c=mix(c,vec3(1.6,1.30,.70),smoothstep(.030,.0,abs(x))*step(-.03,h));
            }
            col=pancar(c,P);
        }
    }
    if(k>=200&&k<=250){
        vec3 L=clamp((col-.067*grit)/ink,vec3(0.),vec3(1.6));
        vec3 malam=mix(vec3(1.),vec3(.60,.70,.78)/vec3(.249,.363,.647),storm);
        vec3 e=normalize(eye-P);float nv=clamp(dot(n,e),0.,1.);
        if(k==200){                             // batang bambu: Q.y tinggi, v 0 hijau giok, 1 kekuningan, 2 jauh
            float y=Q.y/1.55,f=fract(y),b=noise(vec2(Q.y*.7,Q.x*.9));
            vec3 c=v<.5?mix(vec3(.20,.58,.34),vec3(.46,.80,.38),b):v<1.5?mix(vec3(.52,.64,.22),vec3(.84,.80,.32),b):mix(vec3(.16,.44,.40),vec3(.28,.58,.46),b);
            c*=1.-.42*smoothstep(.10,.0,min(f,1.-f));c=mix(c,vec3(.92,.96,.74),smoothstep(.06,.03,abs(f-.075))*.75);
            c*=.84+.20*step(.5,fract(Q.x*1.27));
            col=c*mix(L,vec3(1.,.98,.95),.22)*malam;
        }
        if(k==201){                             // lautan kabut di bawah desa
            float a1=noise(P.xz*.018+tm*.010),a2=noise(P.xz*.045-tm*.013),h=.6*a1+.4*a2,d=length(eye-P);
            vec3 c=mix(vec3(.62,.84,.84),vec3(.98,1.02,.98),.25+.55*smoothstep(.30,.70,h));
            c=mix(c,vec3(.80,.93,.96),smoothstep(60.,220.,d));
            c=mix(c,mix(vec3(1.04,.80,.66),vec3(1.16,.98,.82),.25+.6*smoothstep(.25,.75,h)),dawn*.8);
            c=mix(c,mix(vec3(.055,.13,.20),vec3(.17,.31,.38),smoothstep(.36,.70,h)),storm);
            col=pancar(c,P);
        }
        if(k==202){                             // gong perunggu: Q.xy pada bidangnya (jari-jari 1), v = getaran menyala
            float r=length(Q.xy);
            vec3 c=mix(vec3(.62,.40,.16),vec3(1.02,.74,.30),smoothstep(-.4,.8,nl+.4*n.y+.25*sin(atan(Q.x,Q.y)*2.+1.)));
            c*=1.-.36*smoothstep(.020,.004,abs(fract(r*5.)-.5)*.2);
            c=mix(c,vec3(1.22,.96,.46),smoothstep(.27,.24,r)*.55);
            float a_=atan(Q.x,Q.y)*14./6.2832;vec2 u=vec2(fract(a_)-.5,(r-.80)/.10);
            c=mix(c,vec3(.36,.22,.12),step(length(u),.34)*.8);
            c+=vec3(.40,.34,.24)*pow(max(0.,dot(n,normalize(normalize(light)+e))),18.);
            col=c*mix(L,vec3(1.,.98,.95),.35)*malam;
            col=mix(col,pancar(vec3(1.55,1.12,.42)*(.80+.30*sin(r*34.-tm*30.)),P),clamp(v,0.,1.)*.85);
        }
        if(k==203){                             // lantai hutan: lumut, daun kering, jalan setapak
            float n1=noise(P.xz*.06),n2=noise(P.xz*.24+3.),n3=noise(P.xz*.8);
            vec3 c=mix(vec3(.16,.40,.26),vec3(.40,.62,.30),n1);
            c=mix(c,vec3(.62,.72,.30),smoothstep(.60,.72,n2)*.6);
            float r=length(P.xz-floor(P.xz/1000.+.5)*1000.);
            c=mix(c,vec3(.56,.46,.32)*(.88+.24*n3),smoothstep(15.,11.,r+5.*(n2-.5)));
            vec2 w=P.xz*1.3,i=floor(w),f=fract(w)-.5;float h=hash(i),t=h*6.;f=mat2(cos(t),-sin(t),sin(t),cos(t))*f;
            if(h>.62&&length(f*vec2(1.,3.4))<.34)c=mix(vec3(.80,.62,.22),vec3(.56,.66,.24),fract(h*17.));
            col=c*mix(L,vec3(1.,.98,.95),.20)*malam;
        }
        if(k==204){                             // papan lantai: 0 kayu hangat, 1 atap jerami, 2 batu gunung, 3 batu lantai kuil
            vec3 c;
            if(v<.5){float x=P.x*1.05,f=abs(fract(x)-.5);c=mix(vec3(.62,.42,.25),vec3(.84,.62,.38),hash(vec2(floor(x),floor(P.z*.21+.37*floor(x)))));c*=.93+.10*sin(P.z*7.+4.*noise(P.xz*.7));c*=1.-.60*smoothstep(.44,.49,f);}
            else if(v<1.5){c=mix(vec3(.72,.56,.28),vec3(.98,.82,.44),.5+.5*sin(atan(Q.x,Q.z)*70.+3.*noise(Q.xz*3.)));c*=.72+.34*fract(Q.y*2.1);}
            else if(v<2.5){float s_=noise(vec2(P.y*.35,atan(P.x,P.z)*3.))+.4*noise(P.xy*.3);c=mix(vec3(.34,.40,.44),vec3(.62,.66,.62),s_*.8);c=mix(c,vec3(.34,.56,.32),smoothstep(.35,.75,n.y)*.85);}
            else{vec2 p=P.xz*.40;p.x+=.5*mod(floor(p.y),2.);vec2 f=abs(fract(p)-.5);c=mix(vec3(.62,.66,.68),vec3(.80,.82,.78),hash(floor(p)));c*=1.-.45*smoothstep(.44,.49,max(f.x,f.y));c*=.93+.12*noise(P.xz*.4);if(n.y<.5)c*=.75;}
            col=c*mix(L,vec3(1.,.98,.95),.20)*malam;
        }
        if(k==205){                             // prajurit bayangan
            float tepi=pow(1.-nv,2.2);
            if(v<.5){
                vec3 c=mix(vec3(.10,.05,.20),vec3(.24,.13,.42),noise(Q.xy*.7+vec2(0.,-tm)));
                c+=vec3(.28,.42,.72)*tepi*.75;col=pancar(c,P);
            }else{
                vec3 f=segiN;if(dot(f,e)<0.)f=-f;
                vec3 c=mix(vec3(.10,.10,.22),vec3(.36,.36,.66),smoothstep(-.3,.9,dot(f,normalize(light))));
                c+=vec3(.55,.62,1.)*pow(max(0.,dot(reflect(-normalize(light),f),e)),10.)*.7+vec3(.35,.25,.75)*tepi*.6;
                float u=clamp((v-.5)*2.,0.,1.);
                c=mix(c,vec3(1.5,1.08,.42),u*(.16+.84*smoothstep(.15,.75,tepi+.35*smoothstep(.6,1.,u))));
                col=pancar(c,P);
            }
        }
        if(k==207){                             // lapangan stadion
            float g=step(.5,fract(P.x*.10));vec3 c=mix(vec3(.20,.56,.24),vec3(.30,.68,.30),g)*(.94+.12*noise(P.xz*.9));
            float x=abs(fract(P.x*.10+.5)-.5)*10.;c=mix(c,vec3(1.02),smoothstep(.13,.09,x));
            col=c*mix(L,vec3(1.,.98,.95),.30)*malam;
        }
        if(k==208){                             // langit malam hijau kebiruan dengan bintang dan awan tipis; v = fajar
            vec3 d=normalize(Q);float h=d.y;vec2 p=d.xz/max(h+.24,.08);
            float s1=noise(p*.050+vec2(tm*.0040,0.)),s2=noise(p*.15+s1*.4-vec2(tm*.006,0.)),aw=s1*.6+s2*.4;
            vec3 c=mix(vec3(.13,.32,.40),vec3(.045,.12,.24),smoothstep(-.02,.30,h));c=mix(c,vec3(.018,.040,.12),smoothstep(.20,.80,h));
            c=mix(c,vec3(.16,.36,.46),smoothstep(.52,.70,aw)*.55*smoothstep(0.,.14,h));
            vec2 q=vec2(atan(d.x,d.z)*30.,h*52.),gi=floor(q),gf=fract(q)-.5;float hs=hash(gi);
            if(hs>.78)c+=vec3(.95,1.05,1.12)*exp(-dot(gf,gf)*(70.+150.*fract(hs*37.)))*(.65+.35*sin(tm*2.2+hs*90.))*smoothstep(.04,.22,h)*(1.-smoothstep(.48,.62,aw));
            vec3 pagi=mix(vec3(1.35,.86,.48),vec3(.46,.74,1.02),smoothstep(-.02,.42,h));pagi=mix(pagi,vec3(1.25,1.0,.88),smoothstep(.52,.66,aw)*.7);
            col=pancar(mix(c,pagi,clamp(v,0.,1.)),P);
        }
        if(k==209||k==210){                     // The Hush: 209 jubah (Q.y tinggi), 210 badan; v 0 kulit gelap, 1 telinga dalam, 2 kuku. glint 0..1 menjalar padat dari pusat, 1..2 retak
            float R=clamp(glint,0.,1.)*72.,pd=glint<=.0?0.:smoothstep(R+1.2,R-1.2,length(P-burst)),rt=clamp(glint-1.,0.,1.);
            vec3 c=k==209?mix(vec3(.16,.08,.30),vec3(.30,.17,.50),noise(Q.xy*vec2(1.3,.5)+Q.z)):v<.5?vec3(.24,.17,.40):v<1.5?vec3(.62,.24,.62):vec3(.72,.70,.88);
            if(k==209){c*=.78+.34*sin(atan(Q.x,Q.z)*15.+Q.y*1.5);c=mix(c,vec3(.95,.70,.28),step(abs(Q.y-2.02),.045)+step(abs(Q.y-.74+.06*sin(atan(Q.x,Q.z)*12.)),.022));}
            c*=.62+.62*smoothstep(-.5,.8,nl+.2*n.y);c+=vec3(.20,.46,.62)*pow(1.-nv,3.)*.75;
            vec3 b=mix(vec3(.17,.17,.32),vec3(.52,.52,.84),smoothstep(-.4,.9,dot(n,normalize(light))));
            b+=vec3(.40,.46,.70)*pow(max(0.,dot(reflect(-normalize(light),n),e)),12.);
            c=mix(c,b,pd);
            float ru=min(abs(noise(Q.xy*.34+Q.z*.17)-.5),abs(noise(Q.zy*.43+Q.x*.16+.3)-.5)*1.3+.004);
            c=mix(c,mix(vec3(1.45,.72,.20),vec3(1.70,1.42,.80),smoothstep(.03,.0,ru)),smoothstep(.012+.075*rt,.002+.03*rt,ru)*step(.001,rt));
            c+=vec3(1.4,.95,.35)*smoothstep(1.0,.0,abs(length(P-burst)-R))*step(.001,glint)*step(glint,.999)*.8;
            col=pancar(c,P);
        }
        if(k==231||k==232||k==233||k==234){     // tanah: 231 salju, 232 danau beku, 233 sungai (glint 0..1 membeku, 1..2 terbakar dari burst), 234 tepi sungai musim gugur
            float n1=noise(P.xz*.055),n2=noise(P.xz*.20+3.),n3=noise(P.xz*.75+7.);vec3 c;float ter=.30;
            vec3 hangat=vec3(1.10,.96,.88),dingin=vec3(.88,.98,1.14),kub=mix(hangat,dingin,smoothstep(-26.,26.,P.x-1000.*floor(P.x/1000.+.5)));
            if(k==231){c=mix(vec3(.74,.82,.98),vec3(1.04,1.05,1.06),smoothstep(.30,.62,n1*.6+n2*.4))*mix(vec3(1.),kub,.6);c+=.22*step(.985,hash(floor(P.xz*7.)));ter=.35;}
            if(k==232){
                float r=min(abs(noise(P.xz*.035)-.5),abs(noise(P.zx*.050+5.)-.5)*1.2),r2=abs(noise(P.xz*.11+2.)-.5);
                c=mix(vec3(.20,.42,.60),vec3(.38,.66,.80),n2)*mix(vec3(1.),kub,.8);
                c=mix(c,vec3(.80,.94,1.05),smoothstep(.016,.003,r)*.85+smoothstep(.014,.003,r2)*.40);
                vec3 R=reflect(normalize(P-eye),vec3(0.,1.,0.));float s_=pow(1.-clamp(R.y,0.,1.),3.);
                c=mix(c,mix(vec3(1.05,.62,.42),vec3(.52,.80,1.10),smoothstep(-.35,.35,R.x)),.18+.42*s_);
                c=mix(c,vec3(.98,1.02,1.08)*kub,smoothstep(.50,.60,n1*.75+n2*.25)*.92);
                if(glint>0.){float d=length(P.xz-burst.xz),w=abs(noise(P.xz*.070+9.)-.5);c=mix(c,vec3(1.6,.75,.25),smoothstep(.028,.0,w)*smoothstep(glint*30.,glint*30.-6.,d)*step(P.x,burst.x+4.*(n2-.5)));c=mix(c,vec3(.7,1.35,1.7),smoothstep(.028,.0,w)*smoothstep(glint*30.,glint*30.-6.,d)*step(burst.x+4.*(n2-.5),P.x));}
                ter=.45;
            }
            if(k==233){
                float a_=noise(vec2(P.x*.10-tm*.55,P.z*.42))*.6+noise(vec2(P.x*.28-tm*.95,P.z*.9))*.4;
                c=mix(vec3(.07,.30,.42),vec3(.16,.50,.60),a_);c=mix(c,vec3(.92,1.,1.02),smoothstep(.62,.70,a_));
                float d=length(P-burst)+5.*(n2-.5);
                float be=glint>0.?smoothstep(min(glint,1.)*90.,min(glint,1.)*90.-3.,d):0.;
                float r=min(abs(noise(P.xz*.20)-.5),abs(noise(P.zx*.31+5.)-.5));
                vec3 es=mix(vec3(.42,.74,.92),vec3(.80,.96,1.06),n2);es=mix(es,vec3(1.1,1.2,1.25),smoothstep(.035,.0,r));
                c=mix(c,es,be);c+=vec3(.5,.9,1.1)*smoothstep(3.,0.,abs(d-min(glint,1.)*90.))*step(.001,glint)*step(glint,.999);
                if(glint>1.){float q=smoothstep((glint-1.)*90.,(glint-1.)*90.-5.,d);float f=noise(vec2(P.x*.16+tm*.3,P.z*.3-tm*.9))*.6+noise(P.xz*.5+vec2(0.,-tm*1.6))*.4;c=mix(c,mix(vec3(.62,.10,.04),mix(vec3(1.45,.52,.08),vec3(1.7,1.3,.5),smoothstep(.55,.72,f)),smoothstep(.34,.56,f)),q*.94);ter=mix(ter,1.,q);}
                ter=max(ter,.45);
            }
            if(k==234){c=mix(vec3(.46,.50,.24),vec3(.72,.60,.30),n1);c=mix(c,vec3(.86,.26,.12),smoothstep(.50,.60,n2)*.85);c=mix(c,vec3(1.06,.56,.16),smoothstep(.60,.68,n3)*.8);}
            col=c*mix(L,vec3(1.,.98,.96),ter)*mix(malam,vec3(1.),.10);
            if(k==233&&glint>1.||k==232&&glint>0.)col=mix(col,pancar(c,P),.55);
        }
        if(k==235){                             // naga: v 0 api, 1 es, +.5 = perut; Q.x sepanjang badan (satuan panjang), Q.y keliling 0..1
            float per=step(.25,fract(v)),es=v<1.8?step(1.,v):smoothstep(.40,.60,.5+.5*sin(6.2832*Q.y+Q.x*.62));
            vec2 u=vec2(Q.x*1.9,Q.y*16.);u.x+=.5*mod(floor(u.y),2.);vec2 w=fract(u)-.5;float si=smoothstep(.52,.30,length(w*vec2(1.,.9)));
            float f=noise(vec2(Q.x*.22-tm*1.4,Q.y*3.))*.6+noise(vec2(Q.x*.6-tm*2.6,Q.y*7.))*.4;
            vec3 api=mix(vec3(.55,.06,.03),vec3(1.40,.40,.06),smoothstep(.30,.62,f));api=mix(api,vec3(1.75,1.35,.55),smoothstep(.60,.78,f));api*=.62+.55*si;
            float r=min(abs(noise(vec2(Q.x*.30,Q.y*5.))-.5),abs(noise(vec2(Q.x*.55+4.,Q.y*9.))-.5));
            vec3 be=mix(vec3(.10,.34,.66),vec3(.52,.86,1.16),smoothstep(-.6,.9,n.y+.6*(f-.5)));be*=.72+.42*si;be=mix(be,vec3(1.35,1.6,1.75),smoothstep(.05,.0,r)*.8);
            be+=vec3(.55,.75,.9)*pow(max(0.,dot(reflect(-normalize(light),n),e)),10.);
            api=mix(api,vec3(1.75,1.20,.42),per*.75);be=mix(be,vec3(.92,1.12,1.25),per*.75);
            vec3 c=mix(api,be,es);c+=mix(vec3(1.,.35,.05),vec3(.25,.6,1.),es)*pow(1.-nv,2.5)*.8;
            col=pancar(c,P);
        }
        if(k==236){                             // es bening bersegi
            vec3 c=mix(vec3(.16,.44,.78),vec3(.56,.86,1.08),smoothstep(-.5,.95,nl+.35*n.y));
            c+=vec3(.26,.44,.58)*pow(1.-nv,2.);c+=vec3(.45,.5,.55)*pow(max(0.,dot(reflect(-normalize(light),n),e)),14.);
            if(v>.5)c=mix(c,vec3(.95,.55,.30),.35);
            col=pancar(c*mix(vec3(1.),vec3(.62,.74,.95),storm*.6),P);
        }
        if(k==238){                             // besi hitam jenderal oni: v 0..1 membara, 1..2 membeku, 2..3 retak bercahaya
            float pa=clamp(v,0.,1.)*(1.-smoothstep(1.02,1.7,v)),be=smoothstep(1.,1.9,v)*step(v,3.),re=v>=3.?v-3.:clamp(v-2.,0.,1.);if(v>=3.)pa=0.;
            float n1=noise(vec2(Q.x*.30+Q.z*.17,Q.y*.30)),n2=noise(vec2(Q.z*.62-Q.x*.40,Q.y*.70)+3.);
            vec3 c=mix(vec3(.050,.055,.085),vec3(.34,.37,.48),smoothstep(-.35,.95,nl+.25*n.y+.30*(n2-.5)));
            c+=vec3(.42,.48,.62)*pow(max(0.,dot(reflect(-normalize(light),n),e)),9.)*.55;c+=vec3(.62,.13,.08)*pow(1.-nv,2.6)*.75;
            float r=min(abs(n1-.5),abs(n2-.5)*1.3);c=mix(c,vec3(1.05,.30,.07),smoothstep(.016,.0,r)*.50);
            vec3 h=mix(vec3(.85,.13,.03),vec3(1.65,.70,.14),smoothstep(.30,.62,n1+.2*sin(tm*3.+Q.y*3.)));h=mix(h,vec3(1.9,1.5,.70),smoothstep(.58,.76,n1)*pa);
            c=mix(c,h,smoothstep(0.,1.,pa));
            vec3 f=mix(vec3(.30,.58,.86),vec3(.90,1.06,1.20),smoothstep(-.4,.9,nl+.5*n.y+.6*(n2-.5)));f+=vec3(.3,.5,.65)*pow(1.-nv,2.);
            c=mix(c,f,be*.92);
            if(re>0.){float q=min(abs(noise(vec2(Q.x*.22+Q.z*.17,Q.y*.21)+7.)-.5),abs(noise(vec2(Q.z*.38+Q.x*.12,Q.y*.35-Q.x*.16)+1.)-.5));c=mix(c,vec3(.03,.05,.10),smoothstep(.050*re,.020*re,q));c=mix(c,vec3(2.0,1.25,.45),smoothstep(.022*re,.0,q));}
            if(v>4.5){c=mix(vec3(.022,.014,.030),vec3(.095,.045,.075),smoothstep(-.2,1.,nl+.3*n.y));c+=vec3(1.25,.26,.06)*pow(1.-nv,2.4);c=mix(c,vec3(1.3,.34,.06),smoothstep(.020,.0,r)*(.55+.35*sin(tm*1.7+Q.y)));}
            col=pancar(c,P);
        }
        if(k==243){                             // kulit sembilan jenderal
            vec3 w_[9]=vec3[9](vec3(.66,.12,.12),vec3(.16,.30,.62),vec3(.18,.44,.26),vec3(.46,.20,.58),vec3(.78,.74,.70),vec3(.72,.44,.12),vec3(.12,.46,.50),vec3(.62,.26,.40),vec3(.26,.27,.34));
            vec3 b=w_[int(clamp(v+.5,0.,8.))];float n2=noise(vec2(Q.z*.62-Q.x*.40,Q.y*.70)+3.);
            vec3 c=mix(b*vec3(.34,.30,.44),b*1.22,smoothstep(-.30,.85,nl+.25*n.y+.30*(n2-.5)));
            c+=vec3(.9,.8,.8)*pow(max(0.,dot(reflect(-normalize(light),n),e)),12.)*.22;c+=vec3(1.0,.32,.10)*pow(1.-nv,2.8)*.75;col=pancar(c,P);
        }
        if(k==244){                             // yin-yang: v 0 perisai cahaya, 1 lantai batu, 2 portal; pecahan v = retak / buka
            float jn=floor(v+.001),fr=fract(v+.001);vec2 p=Q.xy;float r=length(p),an=atan(p.y,p.x);
            float pt=jn<.5?tm*1.1:jn<1.5?0.:-tm*2.6+3.2*(1.-r)*(1.-r)*2.;float cs=cos(pt),sn=sin(pt);p=vec2(cs*p.x-sn*p.y,sn*p.x+cs*p.y);
            float w=step(0.,p.x);if(length(p-vec2(0.,.46))<.46)w=1.;if(length(p+vec2(0.,.46))<.46)w=0.;if(length(p-vec2(0.,.46))<.13)w=0.;if(length(p+vec2(0.,.46))<.13)w=1.;
            float n1=noise(Q.xy*.42+tm*.05),n2=noise(Q.xy*2.2);vec3 c;
            if(jn<.5){
                c=mix(vec3(.035,.025,.10)+vec3(.30,.16,.70)*pow(n1,3.),vec3(1.45,1.42,1.30)-.25*n1,w);
                float g=smoothstep(.055,.0,abs(r-.93));c=mix(c,w>.5?vec3(1.7,1.5,.9):vec3(.75,.55,1.7),g);
                float rt=min(abs(noise(Q.xy*.34+4.)-.5),abs(noise(Q.xy*.62+9.)-.5)*.8);c=mix(c,vec3(1.9,1.0,.35),smoothstep(.055*fr,.0,rt)*step(.01,fr));
            }else if(jn<1.5){
                c=mix(vec3(.14,.15,.21),vec3(.86,.84,.80),w)*mix(vec3(.62,.62,.78),vec3(1.1,1.04,.96),smoothstep(-.2,.7,nl))*(.86+.26*n2);
                float g=max(smoothstep(.022,.010,abs(r-.965)),smoothstep(.012,.004,abs(r-.90)));c=mix(c,vec3(.80,.58,.22)*(.8+.4*n2),g);
                c+=vec3(1.0,.75,.35)*fr*pow(max(0.,1.-abs(r-tm*.0)),0.)*0.;
            }else{
                c=mix(vec3(.04,.03,.10),vec3(1.35,1.32,1.30),w);c=mix(c,vec3(1.5,1.2,.72),smoothstep(.55,.0,r)*.75*(.7+.5*n1));
                c=mix(c,vec3(1.8,1.6,1.1),smoothstep(.12,.0,1.-r));
            }
            col=pancar(c,P);
        }
        if(k==245){                             // laut awan di bawah kuil
            float a_=noise(P.xz*.0040+vec2(tm*.004,0.)),b_=noise(P.xz*.0125-vec2(tm*.007,tm*.003)+.4*a_),c_=noise(P.xz*.034+b_*.3);
            float h=a_*.5+b_*.34+c_*.16;vec3 c=mix(vec3(.62,.56,.76),vec3(1.10,.94,.90),smoothstep(.34,.60,h));c=mix(c,vec3(1.24,1.12,1.0),smoothstep(.56,.72,h));if(v>.5){c=mix(vec3(.40,.58,.92),vec3(.86,.93,1.04),smoothstep(.32,.60,h));c=mix(c,vec3(1.10,1.05,1.0),smoothstep(.58,.76,h));c=mix(c,mix(vec3(.13,.09,.26),vec3(.50,.24,.40),smoothstep(.36,.72,h)),smoothstep(.40,1.,clamp(glint,0.,1.)));}
            col=pancar(c,P);
        }
        if(k==246){                             // medan perang sesudah semalam: abu kelabu dengan bara yang hampir padam
            float n1=noise(P.xz*.050),n2=noise(P.xz*.19+3.),n3=noise(P.xz*.75+7.);float r=min(abs(n1-.5),abs(n2-.5)*1.7);
            vec3 c=mix(vec3(.17,.15,.18),vec3(.40,.37,.39),n3*.6+n2*.4);c*=mix(vec3(.72,.70,.86),vec3(1.10,1.0,.94),smoothstep(-.2,.8,nl));
            c=mix(c,vec3(.55,.52,.54),smoothstep(.56,.70,n2)*.5);c=mix(c,vec3(.95,.24,.06),smoothstep(.014,.002,r)*(.35+.30*sin(tm*1.4+n2*22.)));
            col=pancar(c,P);
        }
        if(k==248){                             // tanah wilayah monster: lumut gelap dengan jamur cahaya dan genangan toska
            float n1=noise(P.xz*.045),n2=noise(P.xz*.17+3.),n3=noise(P.xz*.62+7.);
            vec3 c=mix(vec3(.07,.13,.13),vec3(.20,.30,.20),n3*.55+n2*.45);c*=mix(vec3(.70,.80,1.02),vec3(1.12,1.08,.92),smoothstep(-.2,.8,nl));
            c=mix(c,vec3(.24,.18,.34),smoothstep(.55,.70,n2)*.7);float g=smoothstep(.60,.66,n1*.6+n2*.4);c=mix(c,mix(vec3(.05,.30,.34),vec3(.20,.85,.78),noise(P.xz*.5+tm*.2)),g*.8);
            float b=smoothstep(.75,.83,noise(P.xz*1.1+11.));c=mix(c,vec3(.55,1.3,.85),b*.40*(1.-g));
            if(v>.5){                           // wilayah lain: 1 perkemahan orc, 2 gurun merah, 3 padang tinggi, 4 rawa merah muda, 5 lembah batu, 6 gua emas
                float n4=noise(P.xz*1.7+21.);
                if(v<1.5){c=mix(vec3(.30,.19,.13),vec3(.52,.34,.21),n3*.6+n2*.4);c=mix(c,vec3(.16,.11,.10),smoothstep(.56,.70,n2)*.8);c=mix(c,vec3(.34,.38,.18),smoothstep(.60,.72,n1*.5+n4*.5)*.6);}
                else if(v<2.5){float d_=sin(P.x*.55+P.z*.35+5.*n2)*.5+.5;c=mix(vec3(.66,.28,.17),vec3(.98,.55,.31),n2*.5+d_*.3+n3*.2);c=mix(c,vec3(.46,.16,.13),smoothstep(.62,.74,n4)*.5);}
                else if(v<3.5){c=mix(vec3(.17,.36,.25),vec3(.46,.62,.30),n3*.5+n2*.5);c=mix(c,vec3(.74,.70,.40),smoothstep(.60,.74,n1)*.6);c=mix(c,vec3(.95,.72,.90),smoothstep(.79,.85,noise(P.xz*1.9+4.))*.7);}
                else if(v<4.5){c=mix(vec3(.18,.09,.20),vec3(.40,.20,.36),n3*.5+n2*.5);float g_=smoothstep(.56,.62,n1*.6+n2*.4);c=mix(c,mix(vec3(.55,.16,.40),vec3(1.05,.52,.78),noise(P.xz*.5+tm*.2)),g_*.85);}
                else if(v>7.5){                 // lantai batu balairung dwarf: ubin besar bersela, garis kuningan
                    vec2 q_=P.xz*vec2(.42,.42);q_.x+=.5*mod(floor(q_.y),2.);vec2 w_=floor(q_),f_=abs(fract(q_)-.5);float h_=hash(w_);c=mix(vec3(.26,.27,.36),vec3(.44,.42,.48),h_*.7+n3*.3);
                    c*=1.-.30*smoothstep(.40,.50,max(f_.x,f_.y));c=mix(c,vec3(.10,.09,.15),smoothstep(.470,.488,max(f_.x,f_.y)));if(h_>.86)c=mix(c,vec3(.86,.60,.22),smoothstep(.20,.17,abs(f_.x+f_.y-.05))*smoothstep(.02,.06,abs(f_.x+f_.y-.22))*.8);}
                else if(v>6.5){c=mix(vec3(.12,.13,.10),vec3(.27,.27,.17),n3*.6+n2*.4);c=mix(c,vec3(.09,.07,.08),smoothstep(.52,.66,n2)*.85);float e_=min(abs(noise(P.xz*.30+4.)-.5)*1.3,abs(noise(P.zx*.55+9.)-.5)*1.9);c=mix(c,mix(vec3(.75,.16,.04),vec3(1.5,.70,.18),noise(P.xz*.9+tm*.6)),smoothstep(.040,.008,e_)*smoothstep(.50,.66,n1*.5+n2*.5)*(1.-.92*glint));}
                else if(v<5.5){vec2 w_=floor(P.xz*.42+.35*vec2(n2,n1));float h_=hash(w_);vec2 f_=abs(fract(P.xz*.42+.35*vec2(n2,n1))-.5);c=mix(vec3(.27,.23,.33),vec3(.50,.42,.50),h_*.5+n3*.5);c=mix(c,vec3(.13,.10,.17),smoothstep(.44,.49,max(f_.x,f_.y)));}
                else{float h_=hash(floor(P.xz*2.6));vec2 f_=fract(P.xz*2.6)-.5;float r_=length(f_);c=mix(vec3(.30,.20,.16),vec3(.20,.14,.15),n2);float em=smoothstep(.40,.52,n1*.5+n2*.6);c=mix(c,mix(vec3(1.18,.80,.18),vec3(.72,.40,.07),smoothstep(.26,.44,r_)+.5*h_*step(.6,h_)),em);c+=em*vec3(1.2,1.0,.5)*step(.93,hash(floor(P.xz*2.6)+floor(tm*3.)))*.5;}
                c*=mix(vec3(.72,.80,1.02),vec3(1.10,1.06,.96),smoothstep(-.2,.8,nl));
            }
            col=pancar(c,P);
        }
        if(k==239){                             // air danau yang gelap di sela es pecah
            float a_=noise(vec2(P.x*.16+tm*.10,P.z*.20-tm*.07)),b_=noise(vec2(P.x*.52-tm*.22,P.z*.46+tm*.15));
            vec3 c=mix(vec3(.02,.09,.17),vec3(.07,.26,.38),a_*.6+b_*.4);c=mix(c,vec3(.42,.70,.84),smoothstep(.66,.74,b_*.7+a_*.35));
            vec3 R=reflect(normalize(P-eye),vec3(0.,1.,0.));c=mix(c,mix(vec3(.85,.42,.26),vec3(.30,.56,.86),smoothstep(-.35,.35,R.x)),.10+.30*pow(1.-clamp(R.y,0.,1.),3.));
            col=pancar(c,P);
        }
        if(k==240){                             // robekan langit: Q.x -1..1 dari tepi ke tepi, Q.y sepanjang; v = kuat
            float x=abs(Q.x),s1=noise(vec2(Q.z*2.0+tm*.35,Q.y*.9-tm*.9)),s2=noise(vec2(Q.z*4.2-tm*.5,Q.y*2.+tm*1.2));
            vec3 c=mix(vec3(.10,.01,.05),vec3(.78,.14,.05),smoothstep(.35,.70,s1));c=mix(c,vec3(1.7,.80,.22),smoothstep(.60,.80,s1*.6+s2*.4));
            c=mix(c,vec3(2.0,1.35,.55),smoothstep(.74,.96,x+.18*(s2-.5)));if(v>2.5){                              // dilihat dari dunia iblis: dunia manusia yang bersalju
                float a1=noise(vec2(Q.z*.10+tm*.02,Q.y*.05-tm*.04)),a2=noise(vec2(Q.z*.22-tm*.03,Q.y*.12+tm*.05));
                c=mix(vec3(.16,.42,.70),vec3(.55,.88,1.05),smoothstep(-.9,1.4,Q.y*.5+a1));c=mix(c,vec3(1.15,1.28,1.32),smoothstep(.50,.85,a1*.6+a2*.4)*.8);
                c=mix(c,vec3(1.8,1.55,1.0),smoothstep(.86,1.0,x+.08*(a2-.5)));col=pancar(c*(v-2.),P);}
            else col=pancar(c*v,P);
        }
        if(k==241){                             // tanah dunia iblis: batu hitam bersela lava
            float n1=noise(P.xz*.060),n2=noise(P.xz*.21+3.),n3=noise(P.xz*.8+7.);float r=min(abs(n1-.5)*1.0,abs(n2-.5)*1.7);
            vec3 c=mix(vec3(.10,.05,.07),vec3(.24,.13,.14),n3);c=mix(c,vec3(.95,.20,.04),smoothstep(.060,.020,r));c=mix(c,vec3(1.8,1.0,.28),smoothstep(.026,.004,r)*(.75+.25*sin(tm*2.+n2*20.)));
            col=pancar(c,P);
        }
        if(k==237){                             // kubah langit: 0 danau (merah emas lawan biru), 1 senja musim gugur, 2 malam bersalju, 3 fajar kelabu
            vec3 d=normalize(Q);float h=d.y;vec2 p=d.xz/max(h+.22,.08);float m0=floor(v+.01);vec3 c;
            float s1=noise(p*.055+vec2(tm*.012,0.)),s2=noise(p*.16+s1*.5-vec2(tm*.018,0.)),s3=noise(p*.42+s2*.6),aw=s1*.5+s2*.33+s3*.17;
            if(m0<.5){
                float x=d.x+.55*(s1-.5);float b=smoothstep(-.30,.30,x);
                vec3 A=mix(vec3(1.25,.62,.26),vec3(.52,.12,.12),smoothstep(-.02,.55,h)),B=mix(vec3(.55,.86,1.12),vec3(.08,.16,.38),smoothstep(-.02,.55,h));
                c=mix(A,B,b);vec3 a1=mix(vec3(1.45,.80,.36),vec3(.80,1.05,1.30),b),a0=mix(vec3(.34,.08,.12),vec3(.06,.10,.26),b);
                c=mix(c,a1,smoothstep(.50,.66,aw)*.75);c=mix(c,a0,smoothstep(.50,.36,aw)*.65*smoothstep(0.,.18,h));
                float g_=exp(-x*x*120.)*smoothstep(.02,.3,h);c+=vec3(1.05,.95,1.15)*g_*(.35+.8*smoothstep(.45,.62,s3));
            }else if(m0<1.5){
                c=mix(vec3(1.35,.70,.30),vec3(.50,.42,.66),smoothstep(-.02,.42,h));c=mix(c,vec3(.20,.24,.50),smoothstep(.35,.95,h));
                c=mix(c,vec3(1.40,.78,.50),smoothstep(.50,.64,aw)*.75);c=mix(c,vec3(.42,.22,.40),smoothstep(.46,.36,aw)*.35);
            }else if(m0<2.5){
                c=mix(vec3(.16,.30,.52),vec3(.05,.10,.26),smoothstep(-.02,.35,h));c=mix(c,vec3(.02,.04,.14),smoothstep(.25,.85,h));
                c=mix(c,vec3(.22,.36,.58),smoothstep(.54,.70,aw)*.5*smoothstep(0.,.14,h));
                vec2 q=vec2(atan(d.x,d.z)*30.,h*52.),gi=floor(q),gf=fract(q)-.5;float hs=hash(gi);
                if(hs>.78)c+=vec3(1.,1.05,1.15)*exp(-dot(gf,gf)*(70.+150.*fract(hs*37.)))*(.65+.35*sin(tm*2.2+hs*90.))*smoothstep(.04,.22,h)*(1.-smoothstep(.50,.62,aw));
            }else if(m0>8.5){                       // langit valkyrie di atas awan; glint 0..1 = gerhana
                vec3 SD=normalize(vec3(-.30,.42,-.86));float g=clamp(glint,0.,1.);
                c=mix(vec3(1.16,1.02,.86),vec3(.60,.83,1.10),smoothstep(-.02,.11,h));c=mix(c,vec3(.22,.50,.96),smoothstep(.12,.52,h));c=mix(c,vec3(.09,.26,.66),smoothstep(.5,1.,h));
                c=mix(c,vec3(1.28,1.22,1.16),smoothstep(.53,.70,aw)*.70);
                c=mix(c,vec3(.52,.72,1.0),smoothstep(.0,-.16,h));
                vec3 k_=mix(vec3(.62,.20,.30),vec3(.13,.08,.28),smoothstep(-.02,.24,h));k_=mix(k_,vec3(.035,.025,.12),smoothstep(.18,.8,h));k_=mix(k_,vec3(.30,.13,.32),smoothstep(.52,.68,aw)*.55);
                c=mix(c,k_,smoothstep(.45,1.,g));
                float r0=.125,a_=acos(clamp(dot(d,SD),-1.,1.));vec3 sx=normalize(cross(SD,vec3(0.,1.,0.)));vec3 MD=normalize(SD+(1.-min(1.,g/.75))*.34*normalize(sx+.35*vec3(0.,1.,0.)));float b_=acos(clamp(dot(d,MD),-1.,1.));
                c+=vec3(1.25,.95,.55)*exp(-a_*6.5)*(.85-.62*g);c=mix(c,vec3(2.0,1.8,1.35),smoothstep(r0,r0-.006,a_));
                float an=atan(dot(d-SD,sx),dot(d-SD,cross(sx,SD)));float rs=.55+.75*noise(vec2(an*5.,3.))*noise(vec2(an*13.+tm*.15,9.));
                c+=vec3(1.7,.95,.62)*smoothstep(.62,1.,g)*exp(-max(0.,a_-r0)*17.)*rs*1.5;
                if(g>.001)c=mix(c,vec3(.012,.006,.03),smoothstep(r0*1.05,r0*1.05-.005,b_)*smoothstep(0.,.05,g));
            }else if(m0>7.5){                       // sesudah segel menutup: fajar pucat menembus abu
                c=mix(vec3(1.25,.92,.66),vec3(.74,.66,.72),smoothstep(-.02,.20,h));c=mix(c,vec3(.40,.50,.68),smoothstep(.14,.62,h));c=mix(c,vec3(.24,.33,.52),smoothstep(.55,1.,h));
                c=mix(c,vec3(.62,.56,.62),smoothstep(.50,.64,aw)*.55);c=mix(c,vec3(.30,.28,.36),smoothstep(.46,.36,aw)*.35);
            }else if(m0>6.5){                       // wilayah monster: malam hijau toska dengan tirai cahaya
                c=mix(vec3(.10,.46,.44),vec3(.05,.17,.27),smoothstep(-.02,.30,h));c=mix(c,vec3(.05,.05,.17),smoothstep(.24,.85,h));
                vec2 q=vec2(atan(d.x,d.z)*30.,h*52.),gi=floor(q),gf=fract(q)-.5;float hs=hash(gi);
                if(hs>.80)c+=vec3(1.,1.05,1.05)*exp(-dot(gf,gf)*(70.+150.*fract(hs*37.)))*(.65+.35*sin(tm*2.2+hs*90.))*smoothstep(.10,.30,h);
                float w1=noise(vec2(atan(d.x,d.z)*2.2+tm*.03,tm*.05)),t1=h-.22-.30*w1;c+=vec3(.16,.95,.55)*exp(-t1*t1*90.)*(.45+.55*noise(vec2(atan(d.x,d.z)*14.,tm*.25)))*.55;
                float t2=h-.42-.26*noise(vec2(atan(d.x,d.z)*1.7-tm*.02,7.));c+=vec3(.55,.25,.95)*exp(-t2*t2*60.)*.35;
                c=mix(c,vec3(.08,.22,.26),smoothstep(.54,.70,aw)*.45*smoothstep(.02,.2,h));
            }else if(m0>5.5){                       // dunia iblis sesudah semalam: kelabu, redup, merah hanya di kaki langit
                c=mix(vec3(.80,.34,.22),vec3(.26,.20,.28),smoothstep(-.02,.24,h));c=mix(c,vec3(.10,.09,.15),smoothstep(.22,.80,h));
                c=mix(c,vec3(.36,.30,.36),smoothstep(.50,.66,aw)*.6);c=mix(c,vec3(.07,.06,.10),smoothstep(.48,.36,aw)*.5);
            }else if(m0>4.5){                       // langit kuil di atas awan: matahari terbit keemasan
                c=mix(vec3(1.38,1.0,.66),vec3(.98,.70,.74),smoothstep(-.02,.22,h));c=mix(c,vec3(.44,.62,.92),smoothstep(.16,.62,h));c=mix(c,vec3(.20,.36,.72),smoothstep(.55,1.,h));
                c=mix(c,vec3(1.30,1.06,.92),smoothstep(.52,.68,aw)*.65);
            }else if(m0>3.5){                       // dunia iblis: langit bara dengan awan hitam
                c=mix(vec3(1.30,.42,.10),vec3(.42,.06,.08),smoothstep(-.02,.34,h));c=mix(c,vec3(.10,.02,.06),smoothstep(.28,.85,h));
                c=mix(c,vec3(.09,.03,.07),smoothstep(.50,.62,aw)*.85);c=mix(c,vec3(1.5,.62,.16),smoothstep(.46,.36,aw)*.55*smoothstep(.0,.2,h));
            }else{
                c=mix(vec3(.94,.80,.74),vec3(.48,.56,.70),smoothstep(-.02,.40,h));c=mix(c,vec3(.32,.40,.56),smoothstep(.35,.95,h));c=mix(c,vec3(.98,.92,.90),smoothstep(.50,.64,aw)*.6);
            }
            col=pancar(c,P);
        }
        if(k==211)col=pancar(v<.5?vec3(1.62,1.18,.36):v<1.5?vec3(.80,.40,1.45):vec3(1.35,1.35,1.25),P);                          // cincin gema: emas, ungu, putih
        if(k==212){                             // air terjun: Q.y tinggi
            float y=Q.y*.045+tm*.42,a_=noise(vec2(Q.x*.26,y))*.6+noise(vec2(Q.x*.62,y*1.7))*.4;
            col=mix(vec3(.42,.74,.86),vec3(1.05),smoothstep(.45,.65,a_))*mix(vec3(1.),malam,.8);
        }
    }
    if(flash>0.){                        // benda yang sangat dekat sumber cahaya tidak ikut silau
        float r=length(P-burst);
        col-=vec3(2.61,1.22,.243)*flash*exp(-r*.174)*(.79+.61*sat(dot(n,normalize(burst-P))))*(k>=161&&k!=171&&k!=174?1.:smoothstep(15.,8.,r)*.86)/kaliMalam()*(1.-.0*v);
    }
    if(k>=260&&k<=299){                         // ---------------- cerita ini
        vec3 L=clamp((col-.067*grit)/ink,vec3(0.),vec3(1.5));
        vec3 e=normalize(eye-P);float nv=clamp(dot(n,e),0.,1.);
        vec3 sua=terang();
        float redup=1.-.55*glint;               // glint 0..1: dunia meredup kebiruan saat kekuatan Zems keluar
        if(k==273){                             // jalan batu kota, lalu padang rumput dengan jalan tanah ke gunung
            float n1=noise(P.xz*.05),n2=noise(P.xz*.19+3.),n3=noise(P.xz*.6);
            float w=mix(7.6,30.,smoothstep(-27.,-34.,P.z))*(1.-smoothstep(-52.,-60.,P.z)),kota=smoothstep(.5,-.5,abs(P.x)-w-2.*(n2-.5)*step(P.z,-28.))*step(-60.,P.z);
            vec2 p=P.xz*vec2(.92,1.25);p.x+=.5*mod(floor(p.y),2.);vec2 f=abs(fract(p)-.5),i=floor(p);float h=hash(i),tepi=max(f.x,f.y)+.05*(n3-.5);
            vec3 b=mix(vec3(.83,.68,.52),vec3(1.02,.88,.68),h*.75+.25*n1);b=mix(b,vec3(.70,.62,.60),step(.86,h)*.7);b*=1.-.38*smoothstep(.41,.475,tepi);
            b*=mix(1.,.80,smoothstep(5.6,6.4,abs(P.x))*step(-27.,P.z));if(abs(abs(P.x)-5.9)<.16&&P.z>-27.)b=vec3(.60,.52,.52);
            float jl=smoothstep(1.4,-.6,abs(P.x-9.*sin(P.z*.018)*smoothstep(-60.,-140.,P.z))-(5.5+2.*n2)*mix(1.,2.2,smoothstep(-200.,-60.,P.z)));
            vec3 r=mix(vec3(.38,.66,.30),vec3(.66,.86,.36),n1);r=mix(r,vec3(.84,.90,.44),smoothstep(.58,.70,n2)*.6);r=mix(r,vec3(.30,.56,.30),smoothstep(.62,.72,n3)*.45);
            vec2 w2=P.xz*.5,i2=floor(w2),f2=fract(w2)-.5;float h2=hash(i2+7.);if(h2>.86&&length(f2)<.14)r=h2>.95?vec3(1.05,.95,.98):h2>.90?vec3(1.05,.55,.45):vec3(1.05,.84,.30);
            r=mix(r,vec3(.95,.76,.52)*(.93+.12*n3),jl);
            vec3 c=mix(r,b,kota);
            col=udara(c*mix(L,vec3(1.,.98,.95),.18)*sua,P,.55)*mix(vec3(1.),vec3(.42,.50,.86),glint);
        }
        if(k==274){                             // langit: biru cerah, awan gumpal, ufuk hangat; glint = meredup
            vec3 d=normalize(Q);float h=d.y;vec2 p=d.xz/max(h+.24,.09);
            float a1=noise(p*.052+vec2(tm*.003,tm*.001)),a2=noise(p*.16+a1*.4-vec2(tm*.004,0.)),aw=a1*.58+a2*.42;
            vec3 c=mix(vec3(1.10,.86,.62),vec3(.50,.82,1.),smoothstep(-.02,.30,h));c=mix(c,vec3(.16,.48,.92),smoothstep(.26,.95,h));
            c=mix(c,mix(vec3(1.02,.86,.80),vec3(1.14,1.10,1.04),smoothstep(.54,.68,aw)),smoothstep(.52,.58,aw)*smoothstep(.02,.16,h));
            c=mix(c,vec3(1.40,1.10,.66),exp(-pow(length(vec2(d.x*1.2,h-.10))*5.2,2.))*step(d.z,0.)*v);   // terang hangat di balik celah gunung
            c=mix(c,c*vec3(.20,.30,.62)+vec3(.0,.02,.07),glint);
            col=pancar(c,P);
        }
        if(k==275){                             // penampang gunung: lapisan batu, tepinya masih menyala biru; v = nyala
            float y=Q.y+7.*(noise(Q.zy*.03)-.5),b=y*.16,i=floor(b),f=fract(b),h=hash(vec2(i,5.)),n=noise(Q.zy*.11);
            vec3 c=h<.25?vec3(.44,.36,.46):h<.5?vec3(.62,.50,.50):h<.75?vec3(.52,.44,.56):vec3(.74,.60,.52);
            c*=.86+.26*n;c*=1.-.35*smoothstep(.12,.0,min(f,1.-f));c=mix(c,vec3(.90,.62,.40),smoothstep(.70,.74,noise(Q.zy*.05+4.))*.5);
            c=mix(c,vec3(.40,.95,1.6),clamp(v*(.75+.5*n),0.,1.));
            col=udara(c*mix(vec3(1.),vec3(.52,.60,.95),glint*(1.-clamp(v,0.,1.))),P,.35);
        }
        if(k==276){                             // gunung: hutan di kaki, batu ungu, salju di atas; v 1 pelataran puncak, 2 gunung jauh
            float nn=noise(P.xz*.045)+.5*noise(P.xy*.085),t=Q.y+.12*(nn-.75);
            vec3 b=mix(vec3(.30,.52,.34),vec3(.50,.46,.62),smoothstep(.12,.30,t));b=mix(b,vec3(.62,.54,.66),smoothstep(.55,.72,noise(vec2(P.x*.05+P.z*.05,P.y*.16)))*.6*smoothstep(.2,.35,t));
            vec3 c=mix(b,vec3(1.06,1.06,1.12),smoothstep(.60,.65,t+.05*sin(atan(Q.x,Q.z)*11.)));if(v>.5&&v<1.5)c=vec3(.80,.78,.86);
            c*=.60+.55*smoothstep(-.35,.80,nl);
            c=mix(c,vec3(.74,.84,1.),v>1.5?.52:mix(.16,.30,smoothstep(.5,.0,Q.y)));
            c*=mix(vec3(1.),vec3(.30,.40,.78),glint);
            col=pancar(c,P);
        }
        if(k==260||k==270){                     // 260 tanah gurun dan dinding ngarai, 270 lembar tanah yang dilipat
            float n1=noise(P.xz*.045),n2=noise(P.xz*.17+3.),n3=noise(P.xz*.55);
            vec3 c;
            if(n.y>.70||k==270){
                c=mix(vec3(.93,.52,.29),vec3(1.03,.69,.41),n1);
                c=mix(c,vec3(.98,.78,.50),smoothstep(.58,.70,n2)*.7);
                c=mix(c,vec3(.80,.40,.24),smoothstep(.66,.74,n3)*.6);
                vec2 w=P.xz*.42,i=floor(w),f=fract(w)-.5;float h=hash(i);
                if(h>.80&&length(f-.25*vec2(sin(h*40.),cos(h*70.)))<.13)c=mix(vec3(.46,.58,.26),vec3(.66,.70,.32),fract(h*31.));
                if(v>.5&&v<1.5){                 // bukit hijau berbunga
                    c=mix(vec3(.40,.70,.26),vec3(.66,.86,.34),n1);c=mix(c,vec3(.82,.92,.42),smoothstep(.60,.70,n2)*.6);
                    vec2 w2=P.xz*.62,i2=floor(w2),f2=fract(w2)-.5;float h2=hash(i2+7.);
                    if(h2>.74){float r=length(f2);if(r<.17)c=h2>.90?vec3(1.05,.95,.98):h2>.82?vec3(1.02,.40,.50):vec3(1.05,.80,.22);if(r<.06)c=vec3(1.,.72,.16);}
                    c=mix(c,vec3(.97,.62,.37),smoothstep(22.,27.,length(P.xz-vec2(0.,1000.))+6.*(n2-.5)));
                }
                if(v<.5&&abs(P.x)<400.&&abs(P.z)<200.){
                    float jl=smoothstep(4.5,4.2,abs(P.z-13.));             // jalan utama
                    vec2 q=abs(P.xz-vec2(30.,-12.))-vec2(13.5,14.);float lot=smoothstep(.15,-.15,max(q.x,q.y));   // lapangan parkir di tepi ngarai
                    float as=max(jl,lot);
                    vec3 a_=mix(vec3(.27,.25,.34),vec3(.36,.33,.42),n3)*(.93+.12*n2);
                    if(jl>.5&&abs(P.z-13.)<.17&&fract(P.x*.16)<.55)a_=vec3(1.02,.80,.26);
                    if(jl>.5&&abs(abs(P.z-13.)-3.9)<.10)a_=vec3(.92,.88,.86);
                    if(lot>.5&&jl<.5){float g=abs(max(q.x,q.y)+.8);if(g<.14)a_=vec3(1.02,.80,.26);if(P.z>-6.&&abs(fract((P.x-16.5)/4.5)-.5)>.472&&P.z<-.5)a_=vec3(.94,.92,.92);}
                    c=mix(c,a_,as);
                }
            }else{                               // lapisan batu
                float y=P.y+2.2*(noise(P.xz*.020)-.5)*3.+.6*(noise(vec2(P.x*.10+P.z*.10,P.y*.05))-.5);
                float b=y*.145,i=floor(b),f=fract(b);float h=hash(vec2(i,5.));
                c=h<.22?vec3(.74,.27,.18):h<.44?vec3(.92,.46,.26):h<.62?vec3(1.02,.68,.42):h<.80?vec3(.84,.36,.24):vec3(.60,.22,.22);
                c*=.90+.16*noise(vec2(P.x*.22+P.z*.22,P.y*.03));
                c*=1.-.34*smoothstep(.10,.0,min(f,1.-f));
                c=mix(c,c*vec3(.62,.44,.66),smoothstep(-8.,-66.,P.y)*.75);
            }
            col=udara(c*mix(L,vec3(1.,.98,.95),.22)*sua,P,1.);
        }
        if(k==261){                             // batu meteor: v 0 dingin, 1 membara
            vec3 q=Q*1.0;float n1=abs(noise(q.xy*.40+q.z*.19)-.5),n2=abs(noise(q.zy*.52+q.x*.21+.3)-.5),r=min(n1,n2*1.3+.006),g=noise(q.xy*.9+q.z);
            vec3 c=mix(vec3(.34,.22,.24),vec3(.66,.46,.40),smoothstep(-.5,.9,nl+.35*n.y+.4*(g-.5)));
            c+=vec3(1.1,.34,.10)*pow(1.-nv,2.)*v;
            c=mix(c,mix(vec3(1.4,.46,.08),vec3(1.75,1.35,.55),smoothstep(.022,.0,r)),smoothstep(.052,.022,r)*v);
            c=mix(c,c*.66,smoothstep(.024,.010,r)*(1.-v));
            col=pancar(c*mix(sua,vec3(1.),v),P);
        }
        if(k==262){                             // langit: v 0 siang, 1 senja awal, 2 badai (glint = belahan awan), 3 petang berbintang
            vec3 d=normalize(Q);float h=d.y;vec2 p=d.xz/max(h+.24,.09);
            float a1=noise(p*.050+vec2(tm*.0035,tm*.0012)),a2=noise(p*.15+a1*.4-vec2(tm*.005,0.)),aw=a1*.58+a2*.42;
            vec3 c;
            if(v<.5){c=mix(vec3(1.02,.88,.70),vec3(.36,.76,.98),smoothstep(-.04,.34,h));c=mix(c,vec3(.14,.50,.90),smoothstep(.30,.95,h));c=mix(c,mix(vec3(1.,.90,.84),vec3(1.12,1.10,1.06),smoothstep(.54,.68,aw)),smoothstep(.52,.58,aw)*smoothstep(.02,.16,h));}
            else if(v<1.5){c=mix(vec3(1.40,.66,.28),vec3(.92,.30,.46),smoothstep(-.02,.26,h));c=mix(c,vec3(.32,.14,.48),smoothstep(.20,.60,h));c=mix(c,vec3(.12,.07,.30),smoothstep(.50,1.,h));c=mix(c,mix(vec3(.98,.36,.42),vec3(1.40,.78,.44),smoothstep(.56,.70,aw)),smoothstep(.50,.57,aw)*(1.-.75*smoothstep(.2,.9,h))*smoothstep(.0,.12,h));}
            else if(v<2.5){
                c=mix(vec3(.30,.20,.40),vec3(.17,.13,.30),smoothstep(.0,.5,h));
                c=mix(c,vec3(.44,.33,.56),smoothstep(.44,.56,aw)*.9);c=mix(c,vec3(.68,.50,.70),smoothstep(.58,.70,aw)*.8);
                c=mix(vec3(.92,.42,.36),c,smoothstep(-.03,.20,h));
                if(glint>0.){                    // awan terbelah lurus menjauh
                    float w=glint,x=abs(d.x-.10*d.z*0.+.035*(a2-.5)*w)-w*(.10+.55*max(h,0.));
                    vec3 bi=mix(vec3(1.30,.92,.62),vec3(.40,.74,1.06),smoothstep(.02,.50,h));
                    c=mix(bi,c,smoothstep(-.004,.004,x));c=mix(c,vec3(1.7,1.45,.95),smoothstep(.026,.0,abs(x))*step(-.03,h));
                }
            }
            else{c=mix(vec3(.96,.42,.44),vec3(.42,.20,.52),smoothstep(-.03,.20,h));c=mix(c,vec3(.12,.10,.34),smoothstep(.16,.56,h));c=mix(c,vec3(.05,.05,.20),smoothstep(.50,1.,h));
                c=mix(c,mix(vec3(.60,.28,.54),vec3(1.05,.52,.56),smoothstep(.56,.70,aw)),smoothstep(.52,.62,aw)*.75*smoothstep(.0,.10,h)*(1.-smoothstep(.25,.60,h)));}
            if(v>.5&&(v<1.5||v>2.5)){vec2 g=vec2(atan(d.x,d.z)*26.,h*46.),gi=floor(g),gf=fract(g)-.5;float hs=hash(gi);if(hs>.80)c+=vec3(1.05,1.,1.1)*exp(-dot(gf,gf)*(60.+140.*fract(hs*37.)))*(.6+.4*sin(tm*2.+hs*90.))*smoothstep(.22,.55,h)*(1.-smoothstep(.46,.60,aw));}
            col=pancar(c,P);
        }
        if(k==263){                             // bulan: Q = titik bola asli; v = 0 utuh, 1 bagian dalam yang patah
            vec3 q=normalize(Q);float b=noise(q.xy*.34+.4)*.6+noise(q.xy*.95+q.z*.2)*.4;
            vec3 c=mix(vec3(1.16,1.08,.88),vec3(.92,.82,.78),smoothstep(.45,.60,b));
            for(int i=0;i<9;i++){float fi=float(i);vec2 z=1.5*vec2(hash(vec2(fi,2.))-.5,hash(vec2(fi,9.))-.5);float R=.07+.10*hash(vec2(fi,4.)),r=length(q.xy-z);if(q.z>0.){c=mix(c,vec3(.80,.70,.70),smoothstep(R,R-.012,r)*.75);c=mix(c,vec3(1.24,1.17,.98),smoothstep(.020,.0,abs(r-R-.004))*step(0.,z.y+.4*r-q.y*.2));}}
            c*=.78+.30*smoothstep(-.75,.6,dot(n,normalize(vec3(-.45,.5,.9))));
            if(v>.5){float r=length(Q);c=mix(vec3(.80,.52,.52),vec3(.50,.30,.42),smoothstep(.95,.2,r+.25*(noise(Q.yz*.7)-.5)));c*=.80+.35*noise(Q.yz*1.6);c=mix(c,vec3(1.3,.78,.42),smoothstep(.022,.0,abs(noise(Q.yz*.45)-.5))*.8);}
            col=pancar(c,P);
        }
        if(k==264){                             // aspal terangkat; Q.xz pada keping, v 1 = keping dengan garis kuning, 2 sisi bawah tanah
            float n3=noise(Q.xz*.5);vec3 c=mix(vec3(.27,.25,.34),vec3(.36,.33,.42),n3);
            if(v>1.5)c=mix(vec3(.62,.36,.24),vec3(.86,.54,.34),n3);
            else if(v>.5&&abs(Q.x)<.10)c=vec3(1.05,.82,.24);
            col=udara(c*mix(L,vec3(1.,.98,.95),.30)*sua,P,.6);
        }
        if(k==265){                             // cahaya gunting: Q.y sepanjang bilah
            float r=pow(1.-nv,1.5);vec3 c=mix(vec3(1.55,1.75,1.80),vec3(.30,1.05,1.60),clamp(r+.25*sin(Q.y*3.-tm*20.)*.4,0.,1.));
            col=pancar(c*(.6+.5*v),P);
        }
        if(k==266){                             // Raja Iblis: 0 kulit nila berbintik bintang, 1 tanduk bulan sabit, 2 jubah malam, 3 bulu putih, 4 emas, 5 ungu gelap (bibir), 6 kuku
            vec3 c;float ter=.25;
            if(v<.5){
                c=mix(vec3(.13,.17,.50),vec3(.26,.44,.86),smoothstep(-.6,.9,n.y+.25*nl));
                vec3 g=Q*4.2,i=floor(g),f=fract(g)-.5;float h=hash(i.xy+i.z*7.3);
                if(h>.62)c=mix(c,vec3(.86,.98,1.12),smoothstep(.16,.08,length(f-.22*vec3(sin(h*50.),cos(h*70.),sin(h*90.)))));
                c+=vec3(.55,.30,.80)*pow(1.-nv,2.6)*.55;
            }else if(v<1.5){c=mix(vec3(.96,.88,.66),vec3(1.28,1.22,1.02),smoothstep(-.5,.9,n.y))*(.92+.14*step(.5,fract(Q.y*2.2)));ter=.6;}
            else if(v<2.5){
                c=mix(vec3(.20,.08,.30),vec3(.36,.13,.46),smoothstep(-.5,.8,nl));c*=.80+.30*(.5+.5*sin(atan(Q.x,Q.z)*13.));
                vec2 g=vec2(atan(Q.x,Q.z)*3.2,Q.y*1.7),i=floor(g),f=fract(g)-.5;float h=hash(i);
                if(h>.45){float r=length(f),r2=length(f-vec2(.10,.05));if(r<.27&&r2>.22)c=vec3(1.12,.82,.30);}
            }else if(v<3.5){c=mix(vec3(.70,.68,.86),vec3(1.06,1.04,1.06),smoothstep(-.5,.6,n.y+.4*nl));ter=.45;}
            else if(v<4.5){c=mix(vec3(.72,.40,.10),vec3(1.18,.84,.28),smoothstep(-.5,.7,nl+.3*n.y));c+=vec3(.5,.42,.25)*pow(max(0.,dot(n,normalize(normalize(light)+e))),18.);}
            else if(v<5.5)c=vec3(.20,.06,.20);
            else c=vec3(1.04,.94,.76);
            col=udara(c*mix(L,vec3(1.,.98,.96),ter)*mix(sua,vec3(1.),.45),P,.22);
        }
        if(k==267){                             // pedang raksasa: baja biru, tepi terang
            vec3 c=mix(vec3(.34,.40,.58),vec3(.86,.93,1.06),smoothstep(-.4,.9,dot(n,normalize(light))));
            c+=.22*step(.62,fract(Q.y*.7+Q.x*.8));if(v>.5)c=mix(vec3(1.6,.70,.22),vec3(1.7,1.4,.8),.5);
            col=udara(c*mix(sua,vec3(1.),.4),P,.42);
        }
        if(k==268){                             // lantai catur restoran
            vec2 g=floor(P.xz*.62);float q=mod(g.x+g.y,2.);vec2 f=abs(fract(P.xz*.62)-.5);
            vec3 c=q<.5?vec3(.96,.92,.86):vec3(.86,.24,.24);c*=1.-.25*smoothstep(.47,.495,max(f.x,f.y));
            c+=.10*smoothstep(.55,.70,noise(P.xz*.12));
            col=c*mix(L,vec3(1.),.35)*sua;
        }
        if(k==269){                             // busa sabun dan cahaya lembut
            vec3 c=mix(vec3(.80,.92,1.05),vec3(1.12),smoothstep(-.3,.8,n.y));c+=vec3(.35,.20,.45)*pow(1.-nv,2.);
            col=c*mix(L,vec3(1.),.7)*sua;
        }
        if(k==277){                             // salju kota: alun-alun terinjak dengan batu mengintip, lalu padang salju
            float n1=noise(P.xz*.05),n2=noise(P.xz*.19+3.),n3=noise(P.xz*.6);
            float jl=smoothstep(1.2,-1.2,abs(P.x+2.2*sin(P.z*.03)*smoothstep(-30.,-70.,P.z))-6.6-2.4*(n2-.5))*smoothstep(-95.,-60.,P.z);
            vec2 p=P.xz*vec2(.92,1.25);p.x+=.5*mod(floor(p.y),2.);vec2 f=abs(fract(p)-.5),i=floor(p);float h=hash(i),tepi=max(f.x,f.y)+.05*(n3-.5);
            vec3 b=mix(vec3(.66,.68,.84),vec3(.80,.81,.94),h*.75+.25*n1);b*=1.-.22*smoothstep(.41,.475,tepi);
            vec3 sl=mix(vec3(.80,.88,1.04),vec3(1.08,1.08,1.10),smoothstep(.25,.65,n1*.55+n2*.45));
            vec3 inj=mix(vec3(.88,.92,1.03),vec3(.99,1.0,1.06),n2*.6+n3*.4);
            float ling=smoothstep(.58,.80,n1*.35+n2*.40+n3*.25)*.75;
            vec3 c=mix(sl,mix(inj,b,ling*.85),jl);
            c+=.16*step(.988,hash(floor(P.xz*7.)))*(1.-ling*jl);
            col=udara(c*mix(L,vec3(1.,.99,1.02),.30)*sua,P,.45);
        }
        if(k==278){                             // langit musim dingin. v: 0-9 tebal badai, 10-98 lebar belahan 0-1
            vec3 d=normalize(Q);float h=d.y;vec2 p=d.xz/max(h+.24,.09);float bad=clamp(v/9.,0.,1.),cel=v>9.5?max(.0005,(v-10.)/88.):0.;
            float a1=awanh(p*.052+vec2(tm*.003,tm*.001)),a2=awanh(p*.16+a1*.4-vec2(tm*.004,0.)),aw=a1*.58+a2*.42;
            vec3 c=mix(vec3(1.12,.92,.84),vec3(.64,.86,1.06),smoothstep(-.02,.24,h));c=mix(c,vec3(.26,.56,.94),smoothstep(.22,.95,h));
            c=mix(c,mix(vec3(.94,.92,1.02),vec3(1.12,1.10,1.10),smoothstep(.54,.68,aw)),smoothstep(.50,.56,aw)*smoothstep(.02,.16,h));
            vec2 q=p*mat2(cos(.35),-sin(.35),sin(.35),cos(.35));float b1=awanh(q*.050+vec2(tm*.030,tm*.012)),b2=awanh(q*.15+b1*.9-vec2(tm*.050,0.)),b3=noise(q*.42+b2*.8+vec2(tm*.08,0.)),bw=b1*.45+b2*.36+b3*.19;
            vec3 g=mix(vec3(.10,.11,.27),vec3(.34,.36,.62),smoothstep(.34,.62,bw));g=mix(g,vec3(.56,.54,.84),smoothstep(.58,.74,bw)*.75);g=mix(vec3(.50,.54,.80),g,smoothstep(-.03,.20,h));
            float maju=mix(1.,smoothstep(0.,.25,bad-.62*(1.-bw)),step(bad,.995));
            if(cel>0.){                         // awan terbelah lurus di atas Zems, tepinya keemasan, matahari di dalamnya
                float w=cel*1.15,x=abs(d.x+.10*(b3-.5)*min(1.,w*3.)+.05*(b2-.5))-w*(.20+.95*max(h,0.))*step(d.z,.35+w);
                vec3 cer=c+vec3(.85,.62,.30)*exp(-pow(length(vec2(d.x,h-.40))*6.5,2.))*step(d.z,0.);
                float r_=length(vec2(d.x,h-.40));cer=mix(cer,vec3(1.75,1.62,1.25),smoothstep(.095,.080,r_)*step(d.z,0.));
                float buka=smoothstep(.012,-.012,x);
                g=mix(g,vec3(1.45,1.12,.72),smoothstep(.13,.0,x)*(1.-buka)*.85);
                g=mix(g,cer,buka);
            }
            c=mix(c,g,cel>0.?1.:maju);
            c=mix(c,c*vec3(.30,.38,.70)+vec3(.0,.02,.07),glint*(1.-min(1.,cel*3.)));
            col=pancar(c,P);
        }
        if(k==279){                             // es pasukan: 0 es, 1 zirah es gelap, 2 es pucat, 3 es Zems (biru terang)
            float n_=noise(P.xy*.13+P.z*.09),sv=clamp(dot(segiN,normalize(light)),-1.,1.);
            vec3 a_=v<.5?vec3(.16,.44,.70):v<1.5?vec3(.13,.17,.40):v<2.5?vec3(.52,.74,.96):vec3(.16,.50,1.1);
            vec3 b_=v<.5?vec3(.60,.88,1.06):v<1.5?vec3(.34,.42,.80):v<2.5?vec3(.96,1.06,1.14):vec3(.50,1.0,1.5);
            vec3 c=mix(a_,b_,smoothstep(-.55,.95,sv+.30*segiN.y+.25*(n_-.5)));
            c+=(v<1.5&&v>.5?.35:.8)*vec3(.30,.42,.50)*pow(1.-clamp(dot(segiN,e),0.,1.),2.2);
            c+=vec3(.55,.6,.65)*pow(max(0.,dot(reflect(-normalize(light),segiN),e)),12.);
            col=pancar(c*mix(vec3(1.),sua,.5),P);
        }
        if(k==280){                             // naga es: 0 badan, 1 perut, 2 duri, 3 selaput sayap, 4 penampang belahan. Pecahan v*2 = nyala retakan biru
            float j=floor(v),ret=fract(v)*2.,n_=noise(Q.xy*.012+Q.z*.009),sv=clamp(dot(segiN,normalize(light)),-1.,1.);
            vec3 a_=j<.5?vec3(.12,.24,.52):j<1.5?vec3(.38,.56,.82):j<2.5?vec3(.46,.66,.95):vec3(.22,.24,.58);
            vec3 b_=j<.5?vec3(.46,.72,1.02):j<1.5?vec3(.86,1.0,1.12):j<2.5?vec3(1.02,1.12,1.20):vec3(.60,.62,1.06);
            vec3 c=mix(a_,b_,smoothstep(-.60,.95,sv+.32*segiN.y+.35*(n_-.5)));
            c+=vec3(.28,.40,.52)*pow(1.-clamp(dot(segiN,e),0.,1.),2.4)*.8;c+=vec3(.5,.55,.6)*pow(max(0.,dot(reflect(-normalize(light),segiN),e)),12.);
            if(j>3.5){float y=abs(fract(Q.y*.085+Q.z*.05+.8*noise(Q.yz*.006))-.5);c=mix(vec3(.24,.62,1.20),vec3(.80,1.16,1.5),smoothstep(.12,.40,y));}
            float r_=min(abs(noise(Q.xy*.0068+Q.z*.0050)-.5),abs(noise(Q.zy*.0050+vec2(.37,Q.x*.004))-.5)*2.);
            c=mix(c,vec3(.55,1.2,1.75),smoothstep(.030*ret,.010*ret,r_)*step(.01,ret));
            c=mix(c,vec3(.60,.72,1.0),(1.-exp(-.0022*max(0.,length(eye-P)-40.)))*.55);
            col=pancar(c*mix(vec3(1.),vec3(.72,.78,1.0),glint),P);
        }
        if(k==281){                             // salju tebal di atap, pagar, topi
            float n_=noise(P.xz*.5+P.y*.3);vec3 c=mix(vec3(.66,.76,1.0),vec3(1.10,1.10,1.12),smoothstep(-.45,.55,nl+.35*n.y+.25*(n_-.5)));
            col=udara(c*sua,P,.45);
        }
        if(k==282)col=pancar(mix(vec3(.42,.10,.86),vec3(1.25,.72,1.62),clamp(v,0.,1.)),P);   // cahaya ungu Vorna
        if(k==283){                             // rajutan wol: v = warna palet, +100 tidak dipakai; pola V rapat
            vec2 q=vec2(atan(Q.x,Q.z)*4.2,Q.y*17.);float z_=abs(fract(q.x)-.5)*2.,y_=fract(q.y*.62+z_*.55);
            vec3 c=palet(v)*(.74+.34*smoothstep(.05,.45,y_)*smoothstep(1.02,.80,y_));c*=1.-.16*smoothstep(.12,.0,abs(fract(q.x)-.5));
            col=c*mix(L,vec3(1.,.98,.98),.30)*sua;
        }
        if(k==284){                             // langit senja. v 0..1 = waktu sedang diputar: pusaran jam kuning sawo berputar di belakang menara
            vec3 d=normalize(Q);float h=d.y;vec2 p=d.xz/max(h+.24,.09);
            float a1=awanh(p*.050+vec2(tm*.004,tm*.002)),a2=awanh(p*.15+a1*.4-vec2(tm*.005,0.)),aw=a1*.58+a2*.42;
            vec3 c=mix(vec3(1.22,.84,.46),vec3(1.10,.66,.56),smoothstep(-.02,.20,h));c=mix(c,vec3(.74,.62,.86),smoothstep(.16,.44,h));c=mix(c,vec3(.24,.50,.88),smoothstep(.38,.95,h));
            vec3 aws=mix(vec3(.98,.62,.60),vec3(1.24,1.04,.84),smoothstep(.54,.68,aw));aws=mix(aws,mix(vec3(.80,.74,.94),vec3(1.14,1.06,1.06),smoothstep(.54,.68,aw)),smoothstep(.30,.70,h));
            c=mix(c,aws,smoothstep(.50,.56,aw)*smoothstep(.0,.14,h));
            c=mix(c,vec3(1.45,1.16,.66),exp(-pow(length(vec2(d.x*.9,h-.06))*3.6,2.))*step(d.z,0.)*.75);
            float u=clamp(v,0.,1.);
            if(u>.003){vec2 q=vec2(d.x,h-.34);float r=length(q)*(d.z<0.?1.:9.),a=atan(q.x,q.y)+burst.y*1.8,sp=sin(a*5.+log(r+.02)*7.);
                vec3 g=mix(vec3(.62,.26,.10),vec3(1.20,.66,.20),smoothstep(-.7,.8,sp));g=mix(g,vec3(1.6,1.25,.62),smoothstep(.030,.012,abs(r-.52))+smoothstep(.022,.008,abs(r-.86)));
                float jm=abs(fract(a*12./6.2832)-.5);g=mix(g,vec3(1.6,1.25,.62),step(.44,jm)*step(.56,r)*step(r,.80));
                c=mix(c,g,u*.85*smoothstep(-.05,.12,h));}
            c=mix(c,c*vec3(.20,.28,.62)+vec3(.0,.02,.08),glint);
            col=pancar(c,P);
        }
        if(k==285){                             // alun-alun: batu hangat dengan jam raksasa dari batu dan kuningan di tengahnya; v = nyala jam lantai
            float n1=noise(P.xz*.05),n2=noise(P.xz*.19+3.),n3=noise(P.xz*.6);
            vec2 p=P.xz*vec2(.92,1.25);p.x+=.5*mod(floor(p.y),2.);vec2 f=abs(fract(p)-.5),i=floor(p);float h=hash(i),tepi=max(f.x,f.y)+.05*(n3-.5);
            vec3 b=mix(vec3(.80,.62,.56),vec3(1.0,.82,.68),h*.75+.25*n1);b=mix(b,vec3(.66,.56,.66),step(.84,h)*.7);b*=1.-.36*smoothstep(.41,.475,tepi);
            vec2 q=P.xz-vec2(0.,-4.);float r=length(q),a=atan(q.x,-q.y);
            if(r<9.3){
                float sk=fract(a*36./6.2832+.5*floor(r*1.1)),rk=fract(r*1.1),sm=min(min(sk,1.-sk)*r*.17,min(rk,1.-rk)*.9);
                vec3 l=mix(vec3(.92,.80,.66),vec3(1.06,.94,.78),.5*n3+.5*hash(floor(vec2(a*36./6.2832+.5*floor(r*1.1),r*1.1))));l*=1.-.28*smoothstep(.07,.02,sm);
                vec3 gl=mix(vec3(.84,.56,.18),vec3(1.1,.82,.34),n3);
                float w=smoothstep(.16,.10,abs(r-9.1))+smoothstep(.11,.05,abs(r-6.6))+smoothstep(.10,.05,abs(r-2.1));
                float j=abs(fract(a*12./6.2832+.5)-.5)*6.2832/12.*r;w+=smoothstep(.30,.24,j)*step(7.0,r)*step(r,8.7);
                float j2=abs(fract(a*60./6.2832+.5)-.5)*6.2832/60.*r;w+=smoothstep(.09,.05,j2)*step(8.72,r)*step(r,9.02);
                l=mix(l,vec3(.28,.40,.48)*(.85+.3*n3),smoothstep(6.66,6.60,r)*smoothstep(2.05,2.15,r)*step(.5,fract(a*6./6.2832+.25))*.55);
                b=mix(l,gl*1.05,clamp(w,0.,1.));b+=vec3(1.1,.62,.16)*clamp(w,0.,1.)*clamp(v,0.,1.)*1.2;
            }
            vec3 r2=mix(vec3(.50,.64,.34),vec3(.82,.84,.42),n1);r2=mix(r2,vec3(.92,.70,.44),smoothstep(.56,.70,n2)*.5);
            vec3 c=mix(r2,b,smoothstep(.5,-.5,max(abs(P.x)-22.,abs(P.z-8.)-62.)-2.*(n2-.5)));
            col=udara(c*mix(L,vec3(1.,.97,.94),.20)*sua,P,.45)*mix(vec3(1.),vec3(.42,.50,.90),glint);
        }
        if(k==286){                             // muka jam. Q.xy pada cakram berjari-jari 1; v: bagian bulat 0 menyala biasa, 1 terang sekali; pecahan*2 = retak
            float r=length(Q.xy),a=atan(Q.x,Q.y),rt=fract(v)*2.,ny=floor(v);
            vec3 c=mix(vec3(1.22,1.10,.84),vec3(1.06,.86,.56),smoothstep(.2,1.,r));
            float j=abs(fract(a*12./6.2832+.5)-.5)*6.2832/12.*r,j2=abs(fract(a*60./6.2832+.5)-.5)*6.2832/60.*r,t=mod(floor(a*12./6.2832+.5),3.);
            float w=smoothstep(.045,.037,j)*step(.66,r)*step(r,.88)*step(t,.5)+smoothstep(.026,.018,j)*step(.72,r)*step(r,.88)*step(.5,t)+smoothstep(.011,.006,j2)*step(.905,r)*step(r,.955)+smoothstep(.012,.006,abs(r-.895))+smoothstep(.014,.008,abs(r-.60));
            c=mix(c,vec3(.10,.16,.24),clamp(w,0.,1.));
            c=mix(c,vec3(.86,.62,.26),smoothstep(.02,.012,abs(r-.30))*.8);
            c=mix(c,vec3(1.75,1.35,.72),ny*.45);
            if(rt>.01){float g=0.;for(int n_=0;n_<11;n_++){float b_=float(n_)*.571+.35*hash(vec2(float(n_),3.)),d_=a-b_+.16*sin(r*9.+float(n_)*2.)+.10*sin(r*23.+float(n_));d_=abs(mod(d_+3.1416,6.2832)-3.1416)*r;g=max(g,smoothstep(.016*rt+.004,.004,d_)*step(r,rt*(.75+.5*hash(vec2(float(n_),8.)))));}
                g=max(g,smoothstep(.016,.004,abs(r-.34-.05*sin(a*7.)))*step(.34,rt)*step(.4,hash(vec2(floor(a*3.),2.))));
                g=max(g,smoothstep(.016,.004,abs(r-.66-.05*sin(a*9.+1.)))*step(.72,rt)*step(.45,hash(vec2(floor(a*4.),5.))));c=mix(c,vec3(.13,.10,.14),g);}
            col=pancar(c*mix(vec3(1.),vec3(.45,.55,.95),glint*.7),P);
        }
        if(k==287)col=pancar(mix(vec3(.90,.34,.04),vec3(1.62,1.18,.46),clamp(v,0.,1.)),P);   // cahaya waktu Raja Tock
        if(k>=288)malam(col,k,P,n,nl,grit,Q,v,L);
        if(k==271){                             // kertas kado pita: v 0 kuning, 1 merah
            vec3 c=v<.5?vec3(1.08,.82,.20):vec3(.96,.18,.20);c*=.82+.30*smoothstep(-.4,.8,nl+.3*n.y);col=c*mix(L,vec3(1.),.4)*mix(sua,vec3(1.),.4);
        }
        if(k==272){                             // keramik: piring; v = kotornya 0..1
            vec3 c=vec3(1.05,1.03,1.);float r=length(Q.xz);c*=1.-.14*smoothstep(.03,.0,abs(r-.70));if(abs(r-.90)<.035)c=vec3(.26,.56,.78);
            if(v>.02){                          // sisa saus: usapan, tetesan, dan remah
                float s=noise(Q.xz*.55+2.),s2=noise(Q.xz*2.1),a_=atan(Q.x,Q.z);
                float us=smoothstep(.05,.0,abs(r-.46-.10*sin(a_*2.+1.)-.05*(s-.5))-.10-.05*s)*smoothstep(-2.4,-1.6,a_)*smoothstep(2.5,1.9,a_);
                us=max(us,smoothstep(.17,.14,length(Q.xz-vec2(-.30,-.42))+.12*(s2-.5)));us=max(us,smoothstep(.11,.08,length(Q.xz-vec2(.10,.08))+.08*(s2-.5)));us=max(us,smoothstep(.08,.05,length(Q.xz-vec2(.62,-.38))));
                c=mix(c,mix(vec3(.72,.16,.07),vec3(.96,.36,.10),s2),us*v);
                float eg=smoothstep(.13,.10,length(Q.xz-vec2(-.05,.50))+.10*(s-.5));c=mix(c,vec3(1.05,.76,.18),eg*v);
                if(hash(floor(Q.xz*13.))>.955&&r<.70)c=vec3(.52,.34,.18);
            }
            col=c*mix(L,vec3(1.),.5)*sua;
        }
    }
}
// ------------------------------------------------------------ kota senja dan kereta terakhir (video "Zems Has 60 Seconds to Catch the Last Train")
vec3 langitKota(vec3 d){
    float h=d.y,az=atan(d.x,-d.z)/6.2831853;
    vec3 c=mix(vec3(1.62,.92,.46),vec3(1.42,.52,.56),smoothstep(-.03,.13,h));c=mix(c,vec3(.66,.34,.78),smoothstep(.10,.32,h));c=mix(c,vec3(.14,.34,.78),smoothstep(.28,.62,h));c=mix(c,vec3(.05,.16,.50),smoothstep(.58,1.,h));
    for(int j=0;j<2;j++){float sk=j==0?26.:54.;vec2 g=vec2(az*6.2831853*sk,asin(clamp(h,-1.,1.))*sk*1.12),i=floor(g),f=fract(g)-.5;float r=hash(i+float(j)*31.);
        if(r>.78&&abs(h)<.93){vec2 o=(vec2(hash(i+3.),hash(i+5.))-.5)*.6;float q=length(f-o),z=.062*(.5+hash(i+9.));c+=vec3(.95,1.,1.15)*smoothstep(z,z*.25,q)*smoothstep(.34,.60,h);}}
    float w=awanh(vec2(az*2.+tm*.0035,h*1.25))*.60+awanh(vec2(az*5.-tm*.005,h*3.3)+3.)*.40;
    float aw=smoothstep(.525,.585,w)*smoothstep(-.02,.07,h)*smoothstep(.85,.45,h);
    vec3 a=mix(vec3(.72,.26,.62),vec3(1.50,.74,.60),smoothstep(.55,.70,w));a=mix(a,mix(vec3(.30,.26,.72),vec3(.86,.48,.92),smoothstep(.55,.70,w)),smoothstep(.22,.50,h));
    return mix(c,a,aw*.90);
}
void kotaKereta(inout vec3 col,int k,vec3 P,vec3 n,float nl,float grit,vec3 Q,float v){
    vec3 e=normalize(eye-P);float j=length(P-eye);
    vec3 tepi=mix(vec3(.98,.44,.62),vec3(1.30,.70,.52),smoothstep(30.,0.,P.y));float kb=1.-exp(-.0062*max(0.,j-26.));
    float lit=mix(.60,1.,shG);vec3 c=vec3(1.);
    if(k==340){vec3 q=langitKota(normalize(Q));col=pancar(mix(q,q*vec3(.24,.26,.62),glint),P);return;}
    if(k==341){                                 // jalan: v 0 kota, 1 jembatan
        float n1=hl(P.xz*.22),n2=hl(P.xz*1.7);c=mix(vec3(.27,.29,.47),vec3(.36,.37,.57),n1*.7+.3*n2);
        float x=abs(P.x);float t=smoothstep(.16,.11,abs(x-.0))*step(.42,fract(P.z/7.));t=max(t,smoothstep(.13,.09,abs(x-5.9)));t=max(t,smoothstep(.14,.10,abs(x-2.95))*step(.60,fract(P.z/4.+.3)));
        c=mix(c,vec3(1.06,.90,.56),t*(.82+.18*n2));
        if(v<.5){float zb=mod(P.z+300.,62.);if(zb<4.4&&x<6.4)c=mix(c,vec3(1.02,.98,.96),smoothstep(.06,.12,.5-abs(fract(P.x*.52)-.5)-.24)*.92);
            vec2 m=vec2(P.x-3.9,mod(P.z+11.,38.)-19.);float r=length(m);c=mix(c,vec3(.20,.21,.34),smoothstep(.95,.90,r));c=mix(c,vec3(.44,.45,.62),smoothstep(.06,.03,abs(r-.84))+smoothstep(.05,.03,abs(fract(m.x*3.)-.5)*.33)*step(r,.7)*.5);}
        else{float q=abs(fract(P.z/8.)-.5)*8.;c=mix(c,vec3(.17,.18,.32),smoothstep(3.90,3.95,q));}
        c*=mix(vec3(.66,.60,.92),vec3(1.10,1.02,1.04),lit);c+=vec3(.30,.12,.16)*pow(1.-clamp(dot(n,e),0.,1.),4.)*.9;
    }
    if(k==342){                                 // trotoar dan beton: v = warna 0 krem, 1 ungu kelabu, 2 biru, 3 kuning garis tepi peron
        vec2 p=n.y>.6?P.xz:abs(n.x)>.6?P.zy:P.xy;vec2 b=bata(p,n.y>.6?vec2(2.1,2.1):vec2(2.6,1.3));
        c=v<.5?vec3(.90,.74,.74):v<1.5?vec3(.62,.54,.76):v<2.5?vec3(.42,.50,.76):vec3(1.1,.84,.26);c*=.88+.20*b.y;c*=1.-.30*smoothstep(.09,.04,b.x);
        c*=mix(vec3(.60,.56,.88),vec3(1.10,1.03,1.),smoothstep(-.2,.5,nl)*(n.y>.6?lit:1.));
    }
    if(k==343){                                 // muka gedung: Q.xy pada dinding, Q.z = tinggi lantai dasar; v = warna + acakan pecahan
        int w_=int(floor(v));float sd=fract(v)*97.;c=w_==0?vec3(.20,.46,.66):w_==1?vec3(.62,.30,.58):w_==2?vec3(.92,.44,.36):w_==3?vec3(.30,.32,.66):w_==4?vec3(.96,.66,.36):vec3(.16,.56,.58);
        float y=P.y-5.4;c*=1.+.05*(hl(P.zy*.5+P.x)-.5);
        if(y>0.){float ux=abs(n.x)>.6?P.z:P.x;vec2 u=vec2(2.5,3.1),g=vec2(ux+50.*2.5,y)/u,i=floor(g),f=(fract(g)-.5)*u;vec2 d=abs(f)-vec2(.72,.98);float q=max(d.x,d.y);float h=hash(i+sd);
            vec3 g1=h>.52?mix(vec3(1.62,1.06,.44),vec3(1.50,.78,.34),hash(i+sd+4.)):mix(vec3(.16,.22,.50),vec3(.62,.40,.70),smoothstep(-.9,.9,f.y+.4*f.x));
            if(h>.52&&f.y<-.35+.5*hash(i+2.)*step(.8,h))g1*=.84;
            c=mix(c,c*1.34,smoothstep(.30,.26,q)*step(f.y,-.9));c=mix(c,vec3(.13,.12,.26),smoothstep(.16,.13,q));c=mix(c,g1,smoothstep(.03,.0,q));if(q<0.&&(abs(f.x)<.045||abs(f.y-.2)<.04))c=vec3(.13,.12,.26);
            if(q<.0&&h>.52){col=pancar(mix(c,tepi,kb*.55),P);return;}
            c=mix(c,c*.72,smoothstep(.10,.05,abs(fract(y/3.1)-.02)*3.1));
        }
        c*=mix(vec3(.62,.54,.90),vec3(1.12,1.02,1.),smoothstep(-.35,.55,nl));c*=mix(.80,1.,smoothstep(0.,7.,Q.y));
    }
    if(k==344){                                 // sungai: riak memantulkan senja
        float r1=awanh(P.xz*vec2(.020,.050)+vec2(tm*.012,tm*.020)),r2=hl(P.xz*vec2(.16,.55)-vec2(tm*.5,tm*.3))*.6+hl(P.xz*vec2(.42,1.5)+vec2(tm*.7,0.))*.4;float r=r1*.50+r2*.50;
        c=mix(vec3(.12,.24,.62),vec3(.30,.42,.84),smoothstep(.40,.60,r));c=mix(c,vec3(1.34,.66,.60),smoothstep(.57,.61,r)*.85);c=mix(c,vec3(1.25,.60,.66),smoothstep(30.,260.,j)*.6);col=pancar(mix(c,tepi,kb*.6),P);return;
    }
    if(k==345){                                 // raksasa batu: v 0 batu, 1 batu terang, 2 lumut, 3 retakan kristal. Q = letak pada bongkahnya
        float s=clamp(dot(segiN,normalize(light)),-1.,1.);float n1=noise(Q.xy*.16+Q.z*.11+v),n2=noise(Q.zy*.42+v*.3);
        c=v<.5?vec3(.50,.50,.72):v<1.5?vec3(.68,.66,.86):v<2.5?vec3(.30,.62,.44):vec3(.42,.42,.62);c*=.86+.30*n1;c=mix(c,c*.66,smoothstep(.56,.64,n2)*.6);
        c=mix(c,vec3(.34,.70,.42)*(.85+.3*n2),smoothstep(.45,.80,n.y+.35*(n1-.5))*(v<1.5?.9:0.));
        c*=mix(vec3(.50,.42,.78),vec3(1.16,1.06,1.02),smoothstep(-.45,.60,s*.6+nl*.5));c+=vec3(.70,.28,.40)*pow(1.-clamp(dot(n,e),0.,1.),2.6)*.5;
        float cr=abs(noise(Q.xy*.24+Q.z*.17+3.)-.5);if(v<.5)c=mix(c,vec3(1.7,1.05,.30),smoothstep(.016,.004,cr)*clamp(burst.z,0.,1.));
    }
    if(k==346){                                 // bantaran rel: kerikil, bantalan, rumput di tepi
        float n1=noise(P.xz*.30),n2=noise(P.xz*1.4);float x=abs(abs(P.x-2000.)-0.);c=mix(vec3(.44,.38,.58),vec3(.62,.54,.72),n2);c*=.9+.2*n1;
        float r=min(abs(P.x-2000.),min(abs(P.x-2013.),abs(P.x-1987.)));if(r<2.3&&fract(P.z/1.6)<.40)c=mix(vec3(.46,.27,.30),vec3(.58,.36,.34),n1);
        float g=smoothstep(6.,9.,abs(P.x-2000.)-13.+3.*(n1-.5));c=mix(c,mix(vec3(.18,.44,.46),vec3(.36,.62,.46),smoothstep(.35,.65,n1*.6+n2*.4)),g);
        c*=mix(vec3(.60,.54,.88),vec3(1.10,1.02,1.),lit);
    }
    if(k==347){                                 // badan kereta: Q.x sepanjang, Q.y tinggi; v 0 samping, 1 atap, 2 muka
        if(v<.5||v>1.5){float y=Q.y;c=y<.9?vec3(.20,.20,.34):y<1.9?vec3(.90,.22,.30):y<2.1?vec3(1.06,.82,.30):y<4.4?vec3(1.04,.96,.86):vec3(.90,.22,.30);
            if(v<.5){float u=mod(Q.x+2.,4.)-2.;vec2 d=abs(vec2(u,y-3.25))-vec2(1.35,.78);float q=max(d.x,d.y);c=mix(c,vec3(.16,.14,.26),smoothstep(.16,.12,q));if(q<0.){vec3 g=mix(vec3(1.62,1.16,.56),vec3(1.42,.86,.42),smoothstep(-.7,.7,y-3.25))*(hash(vec2(floor((Q.x+2.)/4.),7.))>.25?1.:.55);if(abs(u)<.05)g=vec3(.16,.14,.26);col=pancar(g,P);return;}}
            c*=mix(vec3(.62,.54,.88),vec3(1.10,1.03,1.),smoothstep(-.4,.5,nl));}
        else{float q=abs(fract(Q.x/3.)-.5)*3.;c=mix(vec3(.60,.64,.86),vec3(.72,.76,.96),hash(vec2(floor(Q.x/3.),3.)));c=mix(c,vec3(.34,.36,.58),smoothstep(1.43,1.46,q));c=mix(c,vec3(.44,.46,.68),smoothstep(.10,.06,abs(abs(Q.z)-1.75)));
            vec2 pk=abs(vec2(q-1.3,abs(Q.z)-1.45));if(max(pk.x,pk.y)<.07)c=vec3(.34,.36,.56);c*=mix(vec3(.62,.58,.90),vec3(1.10,1.03,1.02),lit);}
    }
    if(k==348){                                 // kota jauh: siluet berjendela kecil
        vec2 g=vec2(Q.x/2.6,Q.y/3.4),i=floor(g),f=abs(fract(g)-.5);c=mix(vec3(.44,.24,.60),vec3(.30,.20,.56),smoothstep(0.,60.,Q.y));if(f.x<.22&&f.y<.26&&hash(i+v)>.58)c=vec3(1.55,.96,.48);col=pancar(mix(c,tepi,.30+.25*smoothstep(40.,0.,Q.y)),P);return;
    }
    col=pancar(mix(c+.014*grit,tepi,kb*.9)*mix(vec3(1.),vec3(.34,.36,.70),glint),P);
}
// tubuh yang luruh menjadi abu dari atas ke bawah; kemajuan 0..1 dititipkan pada v (lihat luruh() di scene.py)
float sisaLuruh(vec3 P,float u){float n=noise(vec2(P.x*.060+P.z*.033,P.y*.057))*.62+noise(vec2(P.z*.16-P.x*.19,P.y*.18)+5.)*.38;return (1.-P.y/32.)*.80+.36*n-1.22*u+.06;}   // di bawah 0: sudah menjadi abu
// Mesin memanggil paint(...) di tempat Q dan v sudah dikenal; makro ini meneruskannya.
#define paint(col,k,P,n,nl,a,grit) {shG=sh;if(k==321)shG=shadow(actor,localSun*vec4(P,1.),.00156,.00086);if(k==341||k==342||k==346||k==347||k==301||k==302||k==314||k==315||k==316||k==317)shG=min(sh,shadow(actor,localSun*vec4(P,1.),.00156,.00086));float lr=9.;if(v>99.5){float q_=floor((v+.5)/100.);v-=100.*q_;lr=sisaLuruh(P,(q_-1.)/200.);if(lr<0.||(k==242&&gl_FrontFacing))discard;}if(k>=300&&(lenyapG(k,P,v)||k==305&&gl_FrontFacing))discard;if(lenyap(k,k==205?P-1000.*floor(P/1000.+.5):Q,v))discard;segiN=(k==345||k==180||k==205||k==279||k==280)?normalize(cross(dFdx(P),dFdy(P))):n;if(k>=340)kotaKereta(col,k,P,n,nl,grit,Q,v);else if(k>=310)kuil(col,k,P,n,nl,grit,Q,v);else if(k>=300)gurun(col,k,P,n,nl,grit,Q,v);else lukis(col,k,P,n,nl,a,grit,Q,v);if(k==349)col=pancar(mix(vec3(.92,.13,.15),vec3(1.06,1.,.95),texture(letters,vec2(Q.z+.5,.5-Q.y)).r)*mix(vec3(.80,.72,.92),vec3(1.05),smoothstep(-.4,.4,nl)),P);if(k==273||k==277){float bd=shadow(actor,localSun*vec4(P,1.),.00156,.00086);col*=mix(vec3(.50,.47,.70),vec3(1.),1.-max(0.,sh-bd));}if(glint>.001&&k<340&&k!=320&&k!=322&&k!=300&&k!=310&&k!=311&&k!=304&&k!=305&&k!=306&&k!=307&&k!=309&&k!=156&&k!=157&&k!=158&&k!=162&&k!=163&&k!=166&&k!=170&&k!=278&&k!=280&&k!=282&&(k<273||k>276)&&(k<288||k==290||k==294||k==296||k==298||k>=301))col*=mix(vec3(1.),vec3(.50,.50,.82),glint);if(k==129||k==157||k==158||k==153||k==296||k==298||k==171||k==294){vec3 e_=normalize(eye-P);float rm=pow(1.-clamp(dot(n,e_),0.,1.),2.6)*smoothstep(-.15,.75,dot(n,normalize(vec3(BULAN_D.x,.55,BULAN_D.z))));col*=mix(mix(vec3(1.07,.97,.93),vec3(.50,.58,.95),malamku()),vec3(1.08),siangku());col+=vec3(1.05,.46,.62)*rm*(k==129?.80:.45);}if(lr<1.&&k!=242){col=mix(col,vec3(.17,.15,.17)+.10*nl,smoothstep(.16,.05,lr)*.85);col=mix(col,vec3(1.7,.74,.20),smoothstep(.034,.012,lr));}}
