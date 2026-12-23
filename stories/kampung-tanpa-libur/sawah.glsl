float kering(vec3 p){
    float t=tm-27.7;
    if(p.x>200.)return 1.;
    if(p.x<-200.||tm>45.)return 0.;
    float batas=mix(30.,-95.,smoothstep(6.3,9.4,t));
    return t>9.0?1.:smoothstep(-3.5,3.5,p.z-batas+9.*(noise(p.xz*.013)-.5));
}
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 P,vec3 n,float nl,float a,float grit){
    if(k==20){
        float lit=smoothstep(.42,1.02,col.r);
        vec3 L=mix(vec3(.42,.43,.66),vec3(1.12,1.05,.92),lit);
        float pematang=smoothstep(.10,.21,P.y);
        vec3 air_=mix(vec3(.20,.30,.25),vec3(.36,.52,.50),noise(P.xz*.03));
        vec3 rumput=mix(vec3(.30,.55,.13),vec3(.47,.70,.20),noise(P.xz*.06));
        float jalan=(1.-smoothstep(1.0,1.45,abs(P.z-.15)))*step(-1.6,P.z);
        rumput=mix(rumput,mix(vec3(.63,.42,.24),vec3(.78,.56,.33),a),jalan);
        float d=kering(P);
        air_=mix(air_,mix(vec3(.38,.25,.15),vec3(.50,.34,.20),a),d);
        rumput=mix(rumput,mix(vec3(.55,.42,.20),vec3(.66,.49,.27),a),d*(1.-jalan)*.8);
        if(P.x>200.){                       // sawah kosong: lumpur basah dan genangan langit
            float g_=smoothstep(.50,.60,noise(P.xz*.021)+.10*(a-.5));
            air_=mix(mix(vec3(.45,.29,.18),vec3(.60,.41,.26),a),mix(vec3(.36,.60,.80),vec3(.62,.83,.95),nl),g_*.85);
            rumput=mix(mix(vec3(.38,.60,.17),vec3(.55,.74,.25),a),rumput,jalan);
        }
        if(P.x<-200.){pematang=1.;rumput=mix(vec3(.70,.50,.31),vec3(.84,.64,.41),a);
            rumput=mix(rumput,vec3(.42,.66,.22),smoothstep(6.,9.,abs(P.z-2.)+4.*(noise(P.xz*.02)-.5)));}
        col=mix(air_,rumput,pematang)*L+.05*grit;
    }
    if(k==21){
        float h=smoothstep(-2.,34.,P.y);
        vec3 g=mix(vec3(.16,.42,.34),vec3(.27,.42,.60),h);
        col=g*(.62+.55*smoothstep(-.3,.7,nl))+.06*(a-.5);
    }
    if(k==47||k==44)col*=1.22;
    if(k>=80&&k<=99){
        vec3 L=max((col-.067*grit)/ink,vec3(0.));
        vec3 c=vec3(.5);
        if(k<=83){
            float t=smoothstep(.1,1.7,P.y);
            c=k==80?mix(vec3(.19,.50,.11),vec3(.56,.85,.22),t)
             :k==81?mix(vec3(.09,.36,.13),vec3(.30,.70,.17),t)
             :k==82?mix(vec3(.38,.48,.10),vec3(.95,.78,.20),t)
             :vec3(1.,.74,.23);
            vec3 mati=mix(vec3(.30,.17,.09),vec3(.67,.42,.17),t)*(k==82?1.1:1.);
            c=mix(c,mati,kering(P));
            L=mix(L,vec3(.95,.93,.9),.25);
        }
        if(k==84)c=mix(vec3(.60,.41,.20),vec3(.93,.72,.40),.5+.35*sin(P.y*31.+4.*sin(P.x*7.+P.z*5.))+.4*(a-.5));
        if(k==85)c=vec3(.13,.11,.20);
        if(k==86||k==92||k==98){
            vec2 q=vec2(atan(n.x,n.z)*.6121,P.y);   // melingkari badan: 10 kotak penuh, motif tidak melar
            c=vec3(.13,.40,.42);
            if(abs(fract(q.x*2.6)-.5)<.13)c=vec3(.08,.22,.31);
            if(abs(fract(q.y*2.6)-.5)<.13)c*=.62;
            if(abs(fract(q.x*2.6)-.5)<.025||abs(fract(q.y*2.6)-.5)<.025)c=vec3(.98,.86,.55);
        }
        if(k==92)c=c.grb*vec3(1.35,.62,.9);
        if(k==98)c=c.bbr*vec3(1.75,1.25,.75);
        if(k==99)c=mix(vec3(.50,.80,.96),vec3(.78,.94,1.),noise(vec2(P.x*.35,P.y*.12+tm*.9)));
        if(k==87)c=vec3(.66,.31,.10);
        if(k==88)c=vec3(.90,.70,.42);
        if(k==89)c=vec3(1.05);
        if(k==90)c=mix(vec3(.10,.40,.16),vec3(.40,.72,.20),smoothstep(-.3,.8,n.y));
        if(k==93)c=mix(vec3(.55,.37,.17),vec3(.93,.74,.36),smoothstep(.0,.6,P.y));
        if(k==94)c=mix(vec3(.42,.47,.58),vec3(.90,.95,1.02),smoothstep(-.5,.8,nl+.3*n.y));
        if(k==95)c=mix(vec3(.80,.62,.38),vec3(.95,.80,.55),.5+.5*sin(P.y*40.)*sin(P.x*40.));
        if(k==96)c=vec3(1.,.55,.10);
        if(k==97)c=mix(vec3(.16,.48,.52),vec3(.24,.62,.63),.5+.5*sin(P.y*29.));
        if(k==95)L=mix(L,vec3(1.,.97,.92),.55);
        if(k==91)c=mix(vec3(.80,.62,.33),vec3(.95,.80,.48),.5+.5*sin(P.y*9.));
        col=c*L+.03*grit;
    }
}
