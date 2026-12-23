void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k==20){
        float lit=smoothstep(.42,1.02,col.r);
        vec3 L=mix(vec3(.42,.43,.66),vec3(1.12,1.05,.92),lit);
        float pematang=smoothstep(.10,.21,P.y);
        vec3 air_=mix(vec3(.20,.30,.25),vec3(.36,.52,.50),noise(P.xz*.03));
        vec3 rumput=mix(vec3(.30,.55,.13),vec3(.47,.70,.20),noise(P.xz*.06));
        vec3 tanah=mix(vec3(.58,.40,.24),vec3(.76,.55,.34),a);
        float kosong=smoothstep(-28.5,-31.,P.z)*smoothstep(-64.,-62.,P.z);   // ladang yang sudah dipanen
        air_=mix(air_,mix(vec3(.44,.31,.19),vec3(.60,.44,.27),a),kosong*(1.-smoothstep(10.,11.,abs(P.x))));
        float jalur=(1.-smoothstep(1.0,2.2,abs(P.x)+.8*(noise(P.xz*.05)-.5)))*(1.-smoothstep(-18.7,-18.5,P.z));
        rumput=mix(rumput,tanah,max(jalur,smoothstep(-62.5,-64.5,P.z)));
        if(P.z<-62.5)pematang=1.;
        float halaman=smoothstep(-18.6,-19.6,P.z)*smoothstep(-29.4,-28.4,P.z)*(1.-smoothstep(5.,6.,abs(P.x)));
        pematang=max(pematang,halaman);
        rumput=mix(rumput,tanah,halaman);
        col=mix(air_,rumput,pematang)*L+.05*grit;
    }
    if(k==21){
        float h=smoothstep(-2.,34.,P.y);
        vec3 g=mix(vec3(.16,.42,.34),vec3(.27,.42,.60),h);
        col=g*(.62+.55*smoothstep(-.3,.7,nl))+.06*(a-.5);
    }
    if(k==47||k==44)col*=1.22;
    if(k>=80&&k<=113){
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
        if(k==89||k==103||k==104)L=mix(L,vec3(1.,.97,.95),k==89?.75:.35);
        if(k==113)L=mix(L,vec3(1.,.97,.95),.7);
        col=c*L+.03*grit;
    }
    // terang bulan: mesin menggelapkan malam terlalu jauh untuk layar ponsel, jadi warna diangkat di sini
    if(storm>.3)col*=mix(vec3(1.),vec3(1.62,1.42,1.12),storm);
    if(storm>.3&&(k==37||k==50))col*=1.9;
    if(k==102)col=vec3(1.9,1.35,.30);            // mata menyala
    if(k==105)col=vec3(16.,14.2,9.5);            // bulan
    if(k==107)col=vec3(13.,13.5,15.);            // bintang
    if(k==106)col=mix(vec3(2.6,.62,.06),vec3(3.2,1.9,.42),n.y*.5+.5);   // api
}
