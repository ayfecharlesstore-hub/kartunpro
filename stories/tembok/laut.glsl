void deform(inout vec3 p,inout vec3 n){}
vec3 palet(float v){
    vec3 w[22]=vec3[22](vec3(.90,.20,.16),vec3(.12,.42,.78),vec3(1.,.74,.16),vec3(.16,.62,.36),vec3(1.02,.98,.90),vec3(.10,.66,.68),vec3(1.,.50,.14),vec3(.96,.50,.58),vec3(.52,.32,.20),vec3(.70,.30,.20),
        vec3(.78,.64,.40),vec3(.14,.20,.40),vec3(.52,.54,.60),vec3(.16,.11,.14),vec3(.40,.22,.13),vec3(1.02,1.,1.),vec3(.26,.44,.70),vec3(.52,.34,.72),vec3(.40,.06,.11),vec3(1.,.46,.45),vec3(.95,.80,.56),vec3(.10,.07,.12));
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
void lukis(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit,vec3 Q,float v){
    if(k==20){
        float lit=smoothstep(.42,1.02,col.r);
        vec3 L=mix(vec3(.46,.47,.68),vec3(1.12,1.05,.93),lit);
        float nz=noise(P.xz*.021);
        vec3 pasir=mix(vec3(.90,.70,.43),vec3(1.,.84,.57),a);
        vec3 lumpur=mix(vec3(.42,.33,.27),vec3(.62,.50,.38),a+.25*(nz-.5));
        vec3 rumput=mix(vec3(.24,.52,.17),vec3(.48,.72,.24),noise(P.xz*.045));
        vec3 tanah=mix(vec3(.68,.49,.31),vec3(.83,.63,.41),a);
        float dasar=smoothstep(-.70,-1.00,P.y+.22*(nz-.5));
        vec3 c=mix(pasir,lumpur,dasar);
        c=mix(c,vec3(.30,.44,.24),dasar*smoothstep(.62,.72,noise(P.xz*.022+.7))*.8);
        c+=dasar*.10*sin(P.z*2.4+3.*sin(P.x*.21)+2.*nz);
        float darat=smoothstep(3.,8.,P.z+3.*(nz-.5));
        c=mix(c,mix(tanah,rumput,smoothstep(.38,.52,nz)),darat);
        c=mix(c,rumput,smoothstep(1.2,3.2,P.y+2.*(nz-.5)));
        float curam=1.-smoothstep(.62,.80,n.y);
        c=mix(c,mix(vec3(.47,.42,.44),vec3(.66,.58,.55),a),curam*smoothstep(1.,4.,P.y));
        if(P.x<-300.)c=mix(tanah,rumput,smoothstep(.30,.45,nz));
        col=c*L+.05*grit;
    }
    if(k==21){
        float h=smoothstep(-2.,34.,P.y);
        vec3 g=mix(vec3(.16,.42,.34),vec3(.27,.42,.60),h);
        col=g*(.62+.55*smoothstep(-.3,.7,nl))+.06*(a-.5);
    }
    if(k==47||k==44)col*=1.22;
    if(k>=80&&k<=140){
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
        if(k==133)c=vec3(.72,.92,.98);
        if(k==133)L=mix(L,vec3(1.),.7);
        if(k==89||k==103||k==104)L=mix(L,vec3(1.,.97,.95),k==89?.75:.35);
        if(k==113)L=mix(L,vec3(1.,.97,.95),.7);
        if(k==129&&v>3.5&&v<4.5)L=mix(L,vec3(1.,.97,.92),.45);
        col=c*L+.03*grit;
        if(k==120){                             // laut jauh: kabut mesin diimbangi supaya warnanya menyatu dengan langit
            float jauh=length(eye-P),f=1.-exp(-mix(.0068,.00153,wide)*max(0.,jauh-6.));
            col*=mix(vec3(1.),vec3(.80,.66,.74),dawn);
            vec3 kabut=mix(air,vec3(1.,.745,.671),dawn*.69),laut_=mix(vec3(.50,.76,.96),vec3(.93,.60,.50),dawn);
            vec3 mau=mix(col,laut_,.80*f);
            col=(mau-kabut*f)/max(1.-f,.004);
        }
    }
    if(k==50||k==51||k==37)col*=1.25;
    if(k==102)col=vec3(1.9,1.35,.30);            // mata menyala
    if(k==105)col=vec3(16.,14.2,9.5);            // bulan
    if(k==107)col=vec3(13.,13.5,15.);            // bintang
    if(k==106)col=mix(vec3(2.6,.62,.06),vec3(3.2,1.9,.42),n.y*.5+.5);   // api
}
// Mesin memanggil paint(...) di tempat Q dan v sudah dikenal; makro ini meneruskannya.
#define paint(col,k,P,n,nl,a,grit) lukis(col,k,P,n,nl,a,grit,Q,v)
